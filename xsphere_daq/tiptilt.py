"""The tip-tilt mirror: a Thorlabs KC1-PZ on an MDT693A, driven by two generators.

Wiring (Lucas, 2026-11-17)::

    MDT693A X  <- modulation input <- DG822 DG8A253704064 CH1
    MDT693A Y  <- modulation input <- DG822 DG8A253704064 CH2
    MDT693A Z  <- modulation input <- DG1022Z CH2   (CH1 is the laser's MOD IN)
    MDT693A    <- COM3 (its own FTDI adapter, serial FTCL27DS): the DC levels
    IR pickoff before the trap -> quadrant diode -> KPA101 69254645 (the QPD)

Each axis's output is the MDT693A's DC level (set over serial, or the knob)
PLUS its modulation input times the gain the rear range switch sets (7.5 V/V
at 75 V), clamped by the controller to 0..range. So this module works in PIEZO
volts throughout: the operator asks for "a 6 Vpp sine at 40 Hz on X, 2 V up",
and it computes what the generator must put out (0.8 Vpp on 0.27 V) and refuses
anything that would clip at 0 or at the range, because clipped motion is not
the motion asked for.

The safe state is "modulation off": every generator output off, so each piezo
sits at its DC level. That is what stop, the panel's shutdown and a lost link
leave. DC levels are moved in steps of at most :data:`BIAS_STEP_V` at
:data:`BIAS_SLEW_V_PER_S`, so a new operating point never jerks the IR across
the trap.

Every write is appended to ``<data root>/tiptilt/<YYYY-MM-DD>.jsonl`` (when the
data root exists), so analysis can tell what the mirror was doing when.

Each axis has a SETPOINT, the level written over serial, and an OUTPUT, which
the MDT693A reads back. The output adds the front knob (2026-11-18: +0.4 / +2.4
/ +0.2 V) and the modulation input. The controller cannot report the setpoint,
so the driver remembers what it wrote. After a restart it is taken from this
log if the read-back still matches the last write. Steps move the setpoint, so
a step of 1 V moves the output by exactly 1 V, whatever the knob adds.

The HTTP API under /tiptilt (the page and the dashboard card use only this,
so a script or the AI session can do everything they do):

    GET  /api/state                   everything: per axis "setpoint", "read"
                                      (the output), "bias" (the output less a
                                      DC drive), "knob", "drive", "span"
    GET  /api/qpd?since=<t>           the pickoff QPD's reading and trace
    POST /api/step   {axis, volts}    move an axis's setpoint BY volts (the
                                      jog arrows; |volts| <= MAX_STEP_V)
    POST /api/bias   {axis, volts}    move an axis's setpoint TO volts (ramped)
    POST /api/drive  {axis, mode, ...}  a sine or a DC offset on the input
    POST /api/stop   {axis?}          modulation off (one axis, or all)
    POST /api/sync | /api/reconnect | /api/qpd/connect
"""

from __future__ import annotations

import json
import math
import os
import threading
import time
from datetime import datetime
from typing import Callable, Dict, Optional

AXES = ("x", "y", "z")
#: Which generator and channel feeds each axis's modulation input.
WIRING = {"x": ("xy", 1), "y": ("xy", 2), "z": ("z", 2)}
GEN_LABEL = {"xy": "DG822 DG8A253704064", "z": "DG1022Z"}
QPD_SERIAL = "69254645"

GEN_MAX_V = 10.0              # the modulation inputs take 0 to +10 V (a generator's EMF into High-Z)
#: The modulation inputs follow ONLY positive voltages. Measured 2026-11-17 on
#: Y: +1 V -> +7.7 V, +2 V -> +15.4 V, but -1 V -> -5.3 V and -2 V -> -6.0 V
#: (a clamp near -0.7 V, a protection diode). A generator level below this is
#: refused: the motion would not be the one asked for. A sine therefore sits on
#: an offset of at least half its amplitude, ABOVE the DC level.
GEN_MIN_V = 0.0
GEN_TOLERANCE_V = 0.01
MAX_FREQUENCY_HZ = 1000.0     # piezo current grows with f x amplitude; raise deliberately
MIN_FREQUENCY_HZ = 0.001
BIAS_STEP_V = 1.0             # largest single DC step
BIAS_SLEW_V_PER_S = 20.0      # DC level ramp rate
MAX_STEP_V = 20.0             # largest relative move one /step accepts
#: After a restart, the last logged setpoint is believed only if the output
#: still reads what it read just after that write (nothing has moved since).
RECOVER_READ_TOLERANCE_V = 0.25
RECOVER_DAYS = 14             # how many daily logs to look back through
SPAN_TOLERANCE_V = 0.05
#: Whether the MDT693A's XR? reads the output (DC level + modulation) rather
#: than the setpoint alone. Measured 2026-11-17: it does (Y read 47.5, 55.2,
#: 62.9 V with 0, +1, +2 V on its input). It also includes the front-panel
#: knob, which ADDS to the level set over serial.
READBACK_INCLUDES_INPUT = True
MDT_POLL_S = 1.0
GEN_POLL_S = 2.0


class Refused(Exception):
    """A request that is well formed but not safe or possible now (HTTP 409)."""


class Unavailable(Exception):
    """An instrument this needs is not connected (HTTP 503)."""


# --------------------------------------------------------------- generators --
def _high_z(load) -> bool:
    if load is None:
        return False
    if isinstance(load, str):
        s = load.strip().lower()
        return "high" in s or s in ("inf", "infinity")
    try:
        return float(load) >= 1e6
    except (TypeError, ValueError):
        return False


class DG822Channels:
    """X and Y: the DG822 session's channels, as this module needs them."""

    def __init__(self, session):
        self.s = session

    @property
    def ok(self) -> bool:
        return bool(self.s is not None and getattr(self.s, "ok", False))

    @property
    def error(self) -> str:
        if self.s is None:
            return "not in this panel"
        return getattr(self.s, "error", "") or ""

    def read(self, n: int) -> dict:
        c = self.s.read_channel(n)
        fn = str(c.get("function") or "").lower()
        return {"function": "sine" if fn.startswith("sin") else fn,
                "frequency": c.get("frequency"), "vpp": c.get("amplitude"),
                "offset": c.get("offset"), "phase": c.get("phase"),
                "on": bool(c.get("output")), "high_z": _high_z(c.get("impedance"))}

    def ensure_high_z(self, n: int, cur: dict) -> None:
        if not cur["high_z"]:
            self.s.set_load(n, "high-z")

    def sine(self, n: int, f: float, vpp: float, off: float, phase: float, cur: dict) -> None:
        if cur["on"] and cur["function"] == "sine":
            self.s.set_params(n, {"frequency": f, "amplitude": vpp, "offset": off, "phase": phase})
        else:
            self.s.apply(n, {"waveform": "sine", "frequency": f, "amplitude": vpp,
                             "offset": off, "phase": phase})

    def dc(self, n: int, v: float, cur: dict) -> None:
        if cur["on"] and cur["function"] == "dc":
            self.s.set_params(n, {"offset": v})
        else:
            self.s.apply(n, {"waveform": "dc", "offset": v})

    def output(self, n: int, on: bool) -> None:
        self.s.set_output(n, on)

    def sync_phases(self) -> None:
        self.s.sync_phases()


class DG1022ZChannel:
    """Z: CH2 of the DG1022Z the laser card shares (its CH1 is MOD IN)."""

    def __init__(self, session):
        self.s = session

    @property
    def ok(self) -> bool:
        return bool(self.s is not None and getattr(self.s, "ok", False))

    @property
    def error(self) -> str:
        if self.s is None:
            return "not in this panel"
        return getattr(self.s, "error", "") or ""

    def read(self, n: int) -> dict:
        with self.s.lock:
            c = self.s.gen.channel_state(n)
        fn = str(c.get("function") or "").upper()
        return {"function": "sine" if fn.startswith("SIN") else ("dc" if fn.startswith("DC") else fn.lower()),
                "frequency": c.get("frequency_hz"), "vpp": c.get("amplitude_vpp"),
                "offset": c.get("offset_v"), "phase": c.get("phase_deg"),
                "on": bool(c.get("output_on")), "high_z": _high_z(c.get("load"))}

    def ensure_high_z(self, n: int, cur: dict) -> None:
        if not cur["high_z"]:
            with self.s.lock:
                self.s.gen.set_load(n, "INF")

    def sine(self, n: int, f: float, vpp: float, off: float, phase: float, cur: dict) -> None:
        gen = self.s.gen
        with self.s.lock:
            if cur["on"] and cur["function"] == "sine":
                # Live, one parameter at a time: :APPLy would restart the phase.
                gen.write(f":SOUR{n}:FREQ {f:.6f}")
                gen.write(f":SOUR{n}:VOLT {vpp:.6f}")
                gen.write(f":SOUR{n}:VOLT:OFFS {off:.6f}")
                gen.write(f":SOUR{n}:PHAS {phase:.3f}")
                gen.check("tip-tilt Z sine")
            else:
                gen.set_sine(f, vpp, off, phase, channel=n)

    def dc(self, n: int, v: float, cur: dict) -> None:
        with self.s.lock:
            if cur["on"] and cur["function"] == "dc":
                self.s.gen.set_dc_level(v, channel=n)
            else:
                self.s.gen.set_dc(v, channel=n)

    def output(self, n: int, on: bool) -> None:
        with self.s.lock:
            self.s.gen.set_output(n, on)


# ------------------------------------------------------------------ helpers --
def data_dir() -> Optional[str]:
    """``<data root>/tiptilt``, or None if the data root is not there (never C:)."""
    root = os.environ.get("XSPHERE_DATA_ROOT") or r"D:\xsphere-data"
    if not os.path.isdir(root):
        return None
    return os.path.join(root, "tiptilt")


def _num(payload: dict, key: str, default=None) -> Optional[float]:
    v = payload.get(key, default)
    if v is None or v == "":
        return default
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a number, got {v!r}")
    if not math.isfinite(f):
        raise ValueError(f"{key} must be finite, got {v!r}")
    return f


class TipTilt:
    """The three axes, the DC levels, the generators and the QPD, as one thing."""

    def __init__(self, mdt, xy_session=None, z_session=None, cubes=None, *,
                 qpd_serial: str = QPD_SERIAL, log_dir: Optional[Callable[[], Optional[str]]] = data_dir,
                 sleep: Optional[Callable[[float], None]] = None):
        self.mdt = mdt
        self.gens = {"xy": DG822Channels(xy_session) if xy_session is not None else None,
                     "z": DG1022ZChannel(z_session) if z_session is not None else None}
        self.cubes = cubes
        self.qpd_serial = str(qpd_serial)
        self._log_dir = log_dir
        self._sleep = sleep
        self.lock = threading.RLock()
        self.max_frequency_hz = MAX_FREQUENCY_HZ
        self._read: Dict[str, Optional[float]] = {a: None for a in AXES}   # XR? as read
        self._bias: Dict[str, Optional[float]] = {a: None for a in AXES}   # the DC level
        self._gen: Dict[str, Optional[dict]] = {a: None for a in AXES}     # channel reads
        self._gen_err: Dict[str, str] = {a: "" for a in AXES}
        self._t_mdt = 0.0
        self._t_gen = 0.0
        self.last_action: Optional[dict] = None
        self.setpoint_from: Dict[str, str] = {a: "" for a in AXES}   # where a setpoint came from
        self.mdt_read_error = ""
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    # --- lifecycle --------------------------------------------------------------
    def start(self, poll: bool = True) -> None:
        """Open the MDT693A (reads only) and read everything. Never raises."""
        try:
            self.mdt.open()
        except Exception:
            pass
        self.refresh()
        try:
            self._recover_setpoints()
        except Exception:
            pass
        if poll:
            self._stop.clear()
            self._thread = threading.Thread(target=self._poll, name="tiptilt", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        """Modulation off on every axis, then release the MDT693A. Never raises.

        The generator outputs go off, so each piezo sits at its DC level, which
        the MDT693A keeps after the port closes.
        """
        self._stop.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=3.0)
        for a in AXES:
            try:
                self._output(a, False)
            except Exception:
                pass
        try:
            self.mdt.close()
        except Exception:
            pass

    def _poll(self) -> None:
        while not self._stop.wait(MDT_POLL_S):
            try:
                self.refresh(generators=time.monotonic() - self._t_gen >= GEN_POLL_S)
            except Exception:
                pass

    # --- reading ----------------------------------------------------------------
    def gain(self) -> Optional[float]:
        return self.mdt.gain if getattr(self.mdt, "connected", False) else None

    def range_v(self) -> Optional[float]:
        return self.mdt.range_v if getattr(self.mdt, "connected", False) else None

    def _gen_for(self, axis: str):
        kind, n = WIRING[axis]
        return self.gens.get(kind), n

    def refresh(self, generators: bool = True) -> None:
        with self.lock:
            if generators:
                for a in AXES:
                    g, n = self._gen_for(a)
                    if g is None or not g.ok:
                        self._gen[a] = None
                        self._gen_err[a] = (g.error if g is not None else "not in this panel") or "not connected"
                        continue
                    try:
                        self._gen[a] = g.read(n)
                        self._gen_err[a] = ""
                    except Exception as exc:
                        self._gen[a] = None
                        self._gen_err[a] = f"{type(exc).__name__}: {exc}"
                self._t_gen = time.monotonic()
            if getattr(self.mdt, "connected", False):
                # Axis by axis: a failed read leaves that axis's DC level as it
                # was and says so, rather than feeding a stale or misattributed
                # number into the clipping checks (2026-11-17).
                errors = []
                for a in AXES:
                    try:
                        v = self.mdt.read(a)
                    except Exception as exc:
                        errors.append(f"{a.upper()}: {exc}")
                        continue
                    self._read[a] = v
                    self._bias[a] = self._bias_from(a, v)
                self.mdt_read_error = "; ".join(errors)
                self._t_mdt = time.monotonic()

    def _bias_from(self, axis: str, read: float) -> Optional[float]:
        """The DC level behind a read-back, or the last one known."""
        g = self._gen[axis]
        if not READBACK_INCLUDES_INPUT or g is None or not g["on"]:
            return read
        gain = self.gain()
        if g["function"] == "dc" and gain and g["offset"] is not None:
            return read - gain * g["offset"]
        return self._bias[axis]            # a sine: the read is a sample of it

    # --- the setpoint -------------------------------------------------------------
    def _setpoint(self, axis: str) -> Optional[float]:
        sp = getattr(self.mdt, "setpoint", None)
        return sp.get(axis) if isinstance(sp, dict) else None

    def _knob(self, axis: str) -> Optional[float]:
        """What the front knob adds: the output (less any DC drive) less the
        setpoint. None while unknown, or while a sine makes the read a sample."""
        sp, bias, g = self._setpoint(axis), self._bias[axis], self._gen[axis]
        if sp is None or bias is None or self._read[axis] is None:
            return None
        if g is not None and g["on"] and g["function"] != "dc":
            return None
        return round(bias - sp, 2)

    def _recover_setpoints(self) -> None:
        """After a restart, take each unknown setpoint from the log's last write,
        if the output still reads what it read right after that write. Anything
        else (a knob turned, the /piezo page, a power cycle) leaves it unknown:
        steps then wait for one absolute level, which settles it."""
        sp = getattr(self.mdt, "setpoint", None)
        d = self._log_dir() if self._log_dir else None
        if not isinstance(sp, dict) or not d or not os.path.isdir(d):
            return
        want = [a for a in AXES if sp.get(a) is None and self._read[a] is not None]
        if not want:
            return
        last: Dict[str, dict] = {}
        files = sorted((f for f in os.listdir(d) if f.endswith(".jsonl")), reverse=True)
        for name in files[:RECOVER_DAYS]:
            try:
                with open(os.path.join(d, name), encoding="utf-8") as fh:
                    entries = [json.loads(line) for line in fh if line.strip()]
            except Exception:
                continue
            for e in reversed(entries):
                a = e.get("axis")
                if a in want and a not in last and e.get("action") in ("bias", "step") \
                        and isinstance(e.get("volts"), (int, float)):
                    last[a] = e
            if len(last) == len(want):
                break
        with self.lock:
            for a, e in last.items():
                then = e.get("read")
                if isinstance(then, (int, float)) and abs(then - self._read[a]) <= RECOVER_READ_TOLERANCE_V:
                    sp[a] = round(float(e["volts"]), 2)
                    self.setpoint_from[a] = f"log {e.get('time', '?')}"

    def _drive(self, axis: str) -> dict:
        """What the generator adds on this axis, in piezo volts."""
        g, gain = self._gen[axis], self.gain()
        if g is None or not g["on"] or not gain:
            return {"mode": "off", "offset": 0.0, "amplitude": 0.0}
        off = round(gain * (g["offset"] or 0.0), 4)
        amp = round(gain * (g["vpp"] or 0.0), 4)
        if g["function"] == "dc":
            return {"mode": "dc", "offset": off, "amplitude": 0.0}
        if g["function"] == "sine":
            return {"mode": "sine", "offset": off, "amplitude": amp,
                    "frequency": g["frequency"], "phase": g["phase"]}
        return {"mode": g["function"] or "other", "offset": off,
                "amplitude": amp, "frequency": g["frequency"]}

    def state(self) -> dict:
        with self.lock:
            rng, gain = self.range_v(), self.gain()
            axes = {}
            for a in AXES:
                kind, n = WIRING[a]
                d = self._drive(a)
                bias = self._bias[a]
                span = None
                if bias is not None and rng:
                    span = [bias + d["offset"] - d["amplitude"] / 2,
                            bias + d["offset"] + d["amplitude"] / 2]
                axes[a] = {"bias": bias, "read": self._read[a], "drive": d, "span": span,
                           "setpoint": self._setpoint(a), "knob": self._knob(a),
                           "setpoint_from": self.setpoint_from[a],
                           "generator": {"name": GEN_LABEL[kind], "channel": n,
                                         "state": self._gen[a], "error": self._gen_err[a]}}
            return {"mdt": self.mdt.state(), "range_v": rng, "gain": gain, "axes": axes,
                    "generators": {k: {"connected": bool(g is not None and g.ok),
                                       "error": "" if g is not None and g.ok else
                                       ((g.error if g is not None else "not in this panel") or "not connected")}
                                   for k, g in self.gens.items()},
                    "limits": {"max_frequency_hz": self.max_frequency_hz,
                               "generator_min_v": GEN_MIN_V, "generator_max_v": GEN_MAX_V, "bias_slew_v_per_s": BIAS_SLEW_V_PER_S,
                               "max_step_v": MAX_STEP_V},
                    "readback_includes_input": READBACK_INCLUDES_INPUT,
                    "mdt_read_error": self.mdt_read_error,
                    "qpd_serial": self.qpd_serial, "last_action": self.last_action,
                    "age_s": round(time.monotonic() - self._t_mdt, 1) if self._t_mdt else None}

    def snapshot(self) -> dict:
        """Compact, from the cache: what the acquisition manifest records."""
        s = self.state()
        return {"range_v": s["range_v"], "gain": s["gain"],
                "axes": {a: {"bias": v["bias"], **v["drive"]} for a, v in s["axes"].items()}}

    # --- the QPD ----------------------------------------------------------------
    def _cube(self):
        if self.cubes is None:
            return None
        return self.cubes.get(self.qpd_serial)

    def qpd(self, since: Optional[float] = None) -> dict:
        cube = self._cube()
        if cube is None:
            return {"serial": self.qpd_serial, "connected": False,
                    "error": "no K-Cubes in this panel" if self.cubes is None
                             else f"K-Cube {self.qpd_serial} is not on the panel's list"}
        st = cube.state(since)
        r = st.get("reading") or {}
        out = {"serial": self.qpd_serial, "id": st.get("id"), "label": st.get("label"),
               "connected": st.get("connected"), "error": st.get("error"),
               "mode": st.get("mode_label"), "reading": r, "t": time.time()}
        if "trace" in st:
            out["trace"] = st["trace"]          # [t, sum, x_diff, y_diff]
        return out

    def qpd_connect(self) -> dict:
        cube = self._cube()
        if cube is None:
            raise Unavailable(f"K-Cube {self.qpd_serial} is not in this panel")
        if not cube.connect():
            raise Unavailable(cube.error or "could not connect")
        return self.qpd()

    # --- writes -----------------------------------------------------------------
    def _axis(self, axis) -> str:
        a = str(axis or "").strip().lower()
        if a not in AXES:
            raise ValueError(f"axis must be x, y or z, got {axis!r}")
        return a

    def _need_mdt(self):
        if not getattr(self.mdt, "connected", False):
            raise Unavailable("the MDT693A is not connected"
                              + (f" ({self.mdt.error})" if getattr(self.mdt, "error", "") else ""))
        return self.mdt.range_v, self.mdt.gain

    def _need_gen(self, axis: str):
        g, n = self._gen_for(axis)
        if g is None or not g.ok:
            kind = WIRING[axis][0]
            raise Unavailable(f"{axis.upper()}'s generator ({GEN_LABEL[kind]}) is not connected"
                              + (f": {g.error}" if g is not None and g.error else ""))
        return g, n

    def _check_span(self, axis: str, bias: float, offset: float, amplitude: float, rng: float) -> list:
        lo, hi = bias + offset - amplitude / 2, bias + offset + amplitude / 2
        if lo < -SPAN_TOLERANCE_V or hi > rng + SPAN_TOLERANCE_V:
            raise Refused(
                f"{axis.upper()} would swing {lo:.2f} to {hi:.2f} V, outside the MDT693A's 0-{rng:g} V: "
                f"it would clip. Move the DC level (now {bias:.2f} V) or ask for less.")
        return [lo, hi]

    def _log(self, action: str, **fields) -> None:
        entry = {"t": round(time.time(), 3), "time": datetime.now().isoformat(timespec="milliseconds"),
                 "action": action, **fields}
        self.last_action = entry
        d = self._log_dir() if self._log_dir else None
        if not d:
            return
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, datetime.now().strftime("%Y-%m-%d") + ".jsonl"), "a",
                      encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

    def set_bias(self, axis, volts, *, _action: str = "bias", **extra) -> dict:
        """Move an axis's setpoint (the level written over serial; the output
        adds the knob) to ``volts``, ramped. Refused if the modulation would
        clip there."""
        a = self._axis(axis)
        target = _num({"volts": volts}, "volts")
        if target is None:
            raise ValueError("volts is required")
        with self.lock:
            rng, _ = self._need_mdt()
            if not (0.0 <= target <= rng):
                raise ValueError(f"{a.upper()}: {target:g} V is outside the MDT693A's 0-{rng:g} V")
            self.refresh()
            d = self._drive(a)
            knob = self._knob(a) or 0.0
            if d["mode"] != "off":
                # The output is setpoint + knob + drive: the knob counts too.
                self._check_span(a, target + knob, d["offset"], d["amplitude"], rng)
            # The ramp walks the SETPOINT, so it starts from the setpoint. The
            # read-back adds the knob: starting from it would put the first
            # step off by the knob's amount (2.4 V on Y, 2026-11-18).
            start = self._setpoint(a)
            if start is None:
                start = self._bias[a]
            if start is None:
                start = self.mdt.read(a)
            n_steps = max(1, int(math.ceil(abs(target - start) / BIAS_STEP_V)))
            dt = abs(target - start) / n_steps / BIAS_SLEW_V_PER_S
            t0 = time.monotonic()
            for i in range(1, n_steps + 1):
                v = start + (target - start) * i / n_steps
                self.mdt.set(a, round(v, 2), readback=False)
                if i < n_steps and dt > 0:
                    # On a schedule, so the serial exchange's own time counts.
                    wait = t0 + i * dt - time.monotonic()
                    if wait > 0:
                        (self._sleep or time.sleep)(wait)
            self._bias[a] = target
            self.refresh(generators=False)
            if d["mode"] == "off":
                self._bias[a] = self._read[a] if self._read[a] is not None else target + knob
            elif d["mode"] == "dc":
                pass                       # refresh() derived it: read less the DC drive
            else:
                self._bias[a] = target + knob   # a sine: the read is only a sample
            self.setpoint_from[a] = "written"
            self._log(_action, axis=a, volts=target, start=start, read=self._read[a], **extra)
        return self.state()

    def step(self, axis, volts) -> dict:
        """Move an axis's setpoint BY ``volts`` (the jog arrows), ramped like
        :meth:`set_bias`. The output moves by exactly that, whatever the knob
        adds. Refused while the setpoint is not known; one absolute level
        (:meth:`set_bias`) settles it."""
        a = self._axis(axis)
        dv = _num({"volts": volts}, "volts")
        if dv is None:
            raise ValueError("volts (the step, + or -) is required")
        if abs(dv) > MAX_STEP_V:
            raise ValueError(f"a step is at most {MAX_STEP_V:g} V; for more, set the level")
        with self.lock:
            rng, _ = self._need_mdt()
            sp = self._setpoint(a)
            if sp is None:
                raise Refused(
                    f"{a.upper()}'s setpoint is not known, so a step cannot be relative to it: the "
                    f"MDT693A reads back the output, which adds the front knob. Set {a.upper()}'s level "
                    f"once (POST /api/bias, or Enter in the position box); steps work from then on.")
            target = round(sp + dv, 2)
            if not (0.0 <= target <= rng):
                raise Refused(f"{a.upper()} is at {sp:g} V: {dv:+g} V would pass "
                              f"{'0' if target < 0 else f'{rng:g}'} V")
            return self.set_bias(a, target, _action="step", delta=dv)

    def drive(self, payload: dict) -> dict:
        """Put a sine or a DC offset on an axis, in piezo volts, and switch it on.

        ``{"axis": "x", "mode": "sine", "amplitude": 6 (Vpp), "offset": 3,
        "frequency": 40, "phase": 0}`` or ``{"axis": "y", "mode": "dc",
        "offset": 2.5}``. A channel already running the same shape is updated
        live (no output off/on, so no kick).

        The modulation inputs only follow positive voltages, so the offset must
        be at least half the amplitude (and never negative); a sine sent
        without an offset gets exactly that: it rises from the DC level.
        """
        a = self._axis(payload.get("axis"))
        mode = str(payload.get("mode") or "sine").strip().lower()
        if mode in ("offset",):
            mode = "dc"
        if mode not in ("sine", "dc"):
            raise ValueError("mode must be sine or dc (offset)")
        amp = _num(payload, "amplitude", 0.0) if mode == "sine" else 0.0
        offset = _num(payload, "offset", None)
        if offset is None:
            offset = (amp or 0.0) / 2 if mode == "sine" else 0.0
        freq = _num(payload, "frequency", None) if mode == "sine" else None
        phase = _num(payload, "phase", 0.0) if mode == "sine" else 0.0
        if mode == "sine":
            if amp is None or amp <= 0:
                raise ValueError("a sine needs an amplitude above 0 (piezo Vpp)")
            if freq is None or not (MIN_FREQUENCY_HZ <= freq <= self.max_frequency_hz):
                raise ValueError(f"frequency must be {MIN_FREQUENCY_HZ:g}-{self.max_frequency_hz:g} Hz "
                                 f"(the cap keeps the piezo current down; raise it deliberately)")
        with self.lock:
            rng, gain = self._need_mdt()
            g, n = self._need_gen(a)
            self.refresh()
            bias = self._bias[a]
            if bias is None:
                raise Refused(f"{a.upper()}'s DC level is unknown: set it first")
            span = self._check_span(a, bias, offset, amp, rng)
            off_in, vpp_in = offset / gain, amp / gain
            lo_in, hi_in = off_in - vpp_in / 2, off_in + vpp_in / 2
            if lo_in < GEN_MIN_V - GEN_TOLERANCE_V:
                raise Refused(
                    f"{a.upper()} would need the generator to go down to {lo_in:.2f} V, and the "
                    f"MDT693A's modulation input only follows positive voltages (it clamps near "
                    f"-0.7 V). Use an offset of at least half the amplitude "
                    f"({amp / 2:.2f} V here) and lower the DC level to put the motion where you want it.")
            if hi_in > GEN_MAX_V + GEN_TOLERANCE_V:
                raise Refused(f"{a.upper()} needs the generator up to {hi_in:.2f} V, beyond the "
                              f"modulation input's +{GEN_MAX_V:g} V")
            cur = g.read(n)
            if cur["on"] and not cur["high_z"]:
                raise Refused(f"{a.upper()}'s generator channel is on with a 50-ohm load setting, "
                              f"so its levels are not what they read: stop it first")
            g.ensure_high_z(n, cur)
            cur = g.read(n)
            if mode == "sine":
                g.sine(n, freq, vpp_in, off_in, phase, cur)
            else:
                g.dc(n, off_in, cur)
            if not cur["on"]:
                g.output(n, True)
            self.refresh()
            self._log("drive", axis=a, mode=mode, amplitude=amp, offset=offset, frequency=freq,
                      phase=phase, bias=bias, span=span,
                      generator={"name": GEN_LABEL[WIRING[a][0]], "channel": n,
                                 "vpp": vpp_in, "offset": off_in})
        return self.state()

    def _output(self, axis: str, on: bool) -> None:
        g, n = self._gen_for(axis)
        if g is not None and g.ok:
            g.output(n, on)

    def stop_axis(self, axis=None) -> dict:
        """Modulation off (generator output off): the piezo sits at its DC level."""
        axes = AXES if axis in (None, "", "all") else (self._axis(axis),)
        errors = []
        with self.lock:
            for a in axes:
                try:
                    self._output(a, False)
                except Exception as exc:
                    errors.append(f"{a.upper()}: {exc}")
            self.refresh()
            self._log("stop", axes=list(axes), errors=errors)
        if errors:
            raise Unavailable("; ".join(errors))
        return self.state()

    def sync_xy(self) -> dict:
        """Restart X and Y in phase (they share the DG822's clock; Z does not)."""
        g, _ = self._need_gen("x")
        with self.lock:
            g.sync_phases()
            self._log("sync_xy")
            self.refresh()
        return self.state()

    def reconnect(self) -> dict:
        with self.lock:
            try:
                self.mdt.close()
            except Exception:
                pass
            self.mdt.open()
            for kind, g in self.gens.items():
                s = getattr(g, "s", None)
                if s is not None and not getattr(s, "ok", False) and hasattr(s, "start"):
                    try:
                        s.start()
                    except Exception:
                        pass
            self.refresh()
        return self.state()


def sim_inputs(tt: "TipTilt"):
    """For a simulated MDT693A: its modulation inputs follow the (simulated)
    generators as last read, so the read-back behaves as on the rig."""
    def ext(axis: str) -> float:
        g = tt._gen.get(axis)
        if not g or not g["on"]:
            return 0.0
        v = g["offset"] or 0.0
        if g["function"] == "sine" and g["vpp"] and g["frequency"]:
            v += g["vpp"] / 2 * math.sin(2 * math.pi * g["frequency"] * time.time())
        return v
    return ext


# --------------------------------------------------------------------- app --
def create_app(tt: Optional[TipTilt], generator_app=None, reason: str = ""):
    """The /tiptilt sub-app: the page, the API, and the X/Y generator's own page
    at /tiptilt/generator."""
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import FileResponse, HTMLResponse

    app = FastAPI(title="tip-tilt")
    app.state.tiptilt = tt
    page = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "tiptilt.html")

    @app.get("/")
    def index():
        if tt is None:
            return HTMLResponse(
                "<!doctype html><meta charset='utf-8'><body style='background:#111;color:#ddd;"
                "font-family:system-ui;padding:24px'><h2 style='color:#c77'>Tip-tilt is unavailable"
                f"</h2><pre style='color:#bbb;white-space:pre-wrap'>{reason}</pre></body>",
                status_code=503)
        return FileResponse(page, headers={"Cache-Control": "no-cache"})

    def need():
        if tt is None:
            raise HTTPException(503, reason or "tip-tilt is not in this panel")
        return tt

    def call(fn, *args):
        try:
            return fn(*args)
        except HTTPException:
            raise
        except Exception as exc:
            code = (422 if isinstance(exc, ValueError) else 409 if isinstance(exc, Refused)
                    else 503)
            detail = str(exc) if code != 503 or isinstance(exc, Unavailable) \
                else f"{type(exc).__name__}: {exc}"
            # Refusals go in the log too: what was asked and why it did not
            # happen is half of troubleshooting "it doesn't move".
            if tt is not None:
                try:
                    tt._log("refused", call=getattr(fn, "__name__", "?"),
                            args=[a if isinstance(a, (str, int, float, dict, type(None))) else str(a)
                                  for a in args], status=code, detail=detail)
                except Exception:
                    pass
            raise HTTPException(code, detail)

    @app.get("/api/state")
    def get_state():
        return need().state()

    @app.get("/api/qpd")
    def get_qpd(since: Optional[float] = None):
        return need().qpd(since)

    @app.post("/api/qpd/connect")
    def post_qpd_connect():
        return call(need().qpd_connect)

    @app.post("/api/bias")
    def post_bias(payload: dict = Body(default_factory=dict)):
        """Move an axis's setpoint TO ``volts``, ramped."""
        return call(need().set_bias, payload.get("axis"), payload.get("volts"))

    @app.post("/api/step")
    def post_step(payload: dict = Body(default_factory=dict)):
        """Move an axis's setpoint BY ``volts`` (+ or -): the jog arrows."""
        return call(need().step, payload.get("axis"), payload.get("volts"))

    @app.post("/api/drive")
    def post_drive(payload: dict = Body(default_factory=dict)):
        return call(need().drive, payload)

    @app.post("/api/stop")
    def post_stop(payload: dict = Body(default_factory=dict)):
        return call(need().stop_axis, payload.get("axis"))

    @app.post("/api/sync")
    def post_sync():
        return call(need().sync_xy)

    @app.post("/api/reconnect")
    def post_reconnect():
        return call(need().reconnect)

    if generator_app is not None:
        app.mount("/generator", generator_app)
    return app
