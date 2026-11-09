"""How the optical chopper is wired into the rig, and what that wiring obliges.

The Thorlabs MC2000B (thorlabs-mc2000b, mounted at /chopper) is its own
subsystem, but two of its connectors are cabled to the other instruments, and
the panel is the only place that knows it (operator, 2026-11-02):

    DG822 CH2  ->  chopper EXT REF IN   TTL/CMOS, 0-5 V, 200 ohm input
    chopper REF OUT  ->  PicoScope input E   TTL 0-5 V, 200 ohm source

Everything here follows from those two cables:

- **CH2 is reserved** (``protect_ext_ref``). Thorlabs' manual says sustained
  over- or under-voltage on EXT REF IN "will degrade or damage the unit", and
  the generator's defaults are a sine about 0 V. The DG822 session's
  reservation refuses to switch CH2 on, or rewrite its levels while it is on,
  unless the open-circuit EMF stays inside 0-5 V into High-Z. It is installed
  whenever the generator is present, with or without --chopper: the cable is
  there either way.
- **CH2 as the chopper's reference** (``RigolReference``), the hook behind the
  chopper page's "external reference" panel: a 0-5 V square into High-Z, set
  up with the output off and only ever retuned in frequency while it is on.
  0-5 V EMF into a 200 ohm input from the DG822's 50 ohm source is ~0-4.0 V at
  the BNC: a clear TTL high, and never above 5 V whatever the input really is.
- **One snapshot of the chopper** (``ChopperLink``), refreshed off the request
  path, which is what the run records, rig_status and every DAQ file read.
  The scope's acquisition thread must never wait on the chopper's serial
  link, so nothing it calls does I/O.
- **The simulators cabled the same way** (``sim_external``): with --rigol sim
  and --chopper sim, the simulated chopper's EXT REF IN sees what the
  simulated CH2 puts out, so the "lock to CH2" path is exercised end to end.

The wiring can be overridden with a top-level "chopper" block in
experiment.json (see ``wiring``); without one, the cabling above applies.
"""

from __future__ import annotations

import logging
import math
import threading
import time
from typing import Callable, Optional

log = logging.getLogger(__name__)

# The cabling as of 2026-11-02 (docs/system-model.md section 5.4).
EXT_REF_RIGOL_CHANNEL = 2
REF_OUT_SCOPE_INPUT = "E"

# EXT REF IN accepts 0-5 V (MC2000B user guide TTN102010-D02, section 12.2).
# The envelope is open-circuit EMF at High-Z: an upper bound on what the input
# sees for any real load, so no assumption about its 200 ohm is needed.
EXT_REF_VMIN = 0.0
EXT_REF_VMAX = 5.0
EXT_REF_OWNER = "the MC2000B chopper's EXT REF IN (TTL 0-5 V, 200 ohm)"

# What CH2 is set to as the reference. Programmed into High-Z this is the EMF;
# the 200 ohm input sees 0.8 x it, so the high level lands near 4.0 V, double
# TTL's 2.0 V threshold.
TTL_HIGH_V = 5.0
TTL_LOW_V = 0.0

# The 200 ohm EXT REF IN against the DG822's 50 ohm source (sim coupling only).
_INPUT_DIVIDER = 200.0 / (200.0 + 50.0)

# How often the link refreshes its chopper snapshot, and re-reads CH2 so the
# DG822 session's watchdog runs even with no page open (it only judges what a
# read returns).
SNAPSHOT_S = 2.0
WATCH_S = 5.0


def wiring(config: Optional[dict] = None) -> dict:
    """The chopper's cabling, from experiment.json's "chopper" block or the defaults.

    {"ext_ref_rigol_channel": 2, "ref_out_scope_input": "E"}. Raises ValueError
    for a block that would put the reference on the nebulizer's channel: that is
    a cabling mistake to fix, not a configuration to run with.
    """
    cfg = config or {}
    block = cfg.get("chopper") or {}
    neb = int((cfg.get("nebulizer") or {}).get("rigol_channel", 1))
    ch = int(block.get("ext_ref_rigol_channel", EXT_REF_RIGOL_CHANNEL))
    scope = str(block.get("ref_out_scope_input", REF_OUT_SCOPE_INPUT)).strip().upper()
    if ch not in (1, 2):
        raise ValueError(f"chopper.ext_ref_rigol_channel must be 1 or 2, got {ch}")
    if ch == neb:
        raise ValueError(f"chopper.ext_ref_rigol_channel is {ch}, the nebulizer's channel: "
                         f"the chopper's reference cannot share it")
    if len(scope) != 1 or scope not in "ABCDEFGH":
        raise ValueError(f"chopper.ref_out_scope_input must be one of A-H, got {scope!r}")
    return {"ext_ref_rigol_channel": ch, "ref_out_scope_input": scope,
            "nebulizer_channel": neb}


def protect_ext_ref(rigol, channel: int = EXT_REF_RIGOL_CHANNEL) -> bool:
    """Reserve the generator channel that drives EXT REF IN. Never raises.

    True when the reservation stands. A session without ``reserve`` (an older
    rigol_dg822) is reported and left alone: the panel must still start.
    """
    if rigol is None:
        return False
    reserve = getattr(rigol, "reserve", None)
    if reserve is None:
        log.warning("the DG822 session has no reserve(): CH%d, which drives the chopper's "
                    "EXT REF IN, is NOT protected; update xsphere-rigol-dg822", channel)
        return False
    try:
        reserve(channel, owner=EXT_REF_OWNER, vmin=EXT_REF_VMIN, vmax=EXT_REF_VMAX,
                load="high-z")
        return True
    except Exception as exc:
        log.error("could not reserve DG822 CH%d for the chopper's EXT REF IN: %s", channel, exc)
        return False


def generator_busy(rig, rigol, neb_channel: int) -> str:
    """Why the generator must not be written to right now, or "".

    A write to CH2 holds the DG822 session lock, and a nebulizer burst's timed
    switch-off waits for that lock: every hold lengthens the burst the shot
    record believes was exact. So nothing here writes while a capture or burst
    holds the rig (rig.action_lock, checked without blocking: a burst holds it
    and then takes the session lock, so waiting for it here could deadlock) or
    while CH1 has a timed switch-off pending.
    """
    try:
        lock = getattr(rig, "action_lock", None)
        if lock is not None and lock.locked():
            return "a burst or capture is using the generator: try again when it has finished"
        if rigol is not None and rigol.channel(neb_channel).get("off_at"):
            return "a nebulizer burst is running on CH1: try again when it has finished"
    except Exception as exc:                  # a check that cannot run refuses
        return f"cannot tell whether the generator is busy ({type(exc).__name__}: {exc})"
    return ""


class RigolReference:
    """DG822 CH2 as the chopper's external reference: the chopper page's hook.

    Duck-typed to mc2000b.webapp's ``reference`` contract (label, state(),
    set()). Refusals raise ``NotAllowed`` (409 on the page) for a state
    conflict and ``ValueError`` (422) for a bad value.
    """

    def __init__(self, rigol, channel: int = EXT_REF_RIGOL_CHANNEL, *,
                 busy: Optional[Callable[[], str]] = None) -> None:
        self.rigol = rigol
        self.channel = int(channel)
        self.busy = busy or (lambda: "")
        self.label = f"Rigol DG822 CH{self.channel}"

    # -- reading: the session's cache only, never SCPI -------------------------
    def state(self) -> dict:
        d = {"available": False, "on": False, "frequency": None, "error": "", "note": "",
             "channel": self.channel, "function": None, "envelope_emf": None, "safe": False,
             "reserved": False}
        if self.rigol is None:
            d["error"] = "no signal generator in this panel (--rigol off or unavailable)"
            return d
        try:
            st = self.rigol.state(refresh=False)
            ch = self.rigol.channel(self.channel)
        except Exception as exc:
            d["error"] = f"{type(exc).__name__}: {exc}"
            return d
        env = ch.get("envelope_emf")
        safe = bool(env) and EXT_REF_VMIN - 0.02 <= env[0] and env[1] <= EXT_REF_VMAX + 0.02 \
            and ch.get("impedance") == "high-z"
        d.update({"available": bool(st.get("connected")), "on": bool(ch.get("output")),
                  "frequency": ch.get("frequency"), "function": ch.get("function"),
                  "envelope_emf": env, "safe": safe, "reserved": bool(ch.get("reserved")),
                  "error": st.get("error") or "", "sim": bool(st.get("sim"))})
        notes = []
        trip = ch.get("tripped")
        if trip:
            notes.append(trip.get("message") or "the generator's watchdog switched this channel off")
        if not d["reserved"]:
            notes.append(f"CH{self.channel} is NOT reserved for the chopper's input: its levels "
                         f"are not being guarded")
        if d["available"] and not safe:
            notes.append(f"CH{self.channel} is not set up as the chopper's reference yet (it needs "
                         f"a 0-5 V square into High-Z); setting a frequency here does that")
        d["note"] = "; ".join(notes)
        return d

    # -- writing ---------------------------------------------------------------
    def set(self, *, frequency=None, on=None) -> dict:
        from mc2000b.errors import NotAllowed

        if self.rigol is None:
            raise NotAllowed("no signal generator in this panel (--rigol off or unavailable)")
        if frequency is not None:
            try:
                frequency = float(frequency)
            except (TypeError, ValueError):
                raise ValueError(f"'frequency' must be a number of Hz, not {frequency!r}")
            if not (math.isfinite(frequency) and frequency > 0):
                raise ValueError(f"'frequency' must be above 0 Hz, not {frequency!r}")
        why = self.busy()
        if why:
            raise NotAllowed(why)
        try:
            self._set(frequency, on)
        except NotAllowed:
            raise
        except ValueError:
            raise
        except Exception as exc:
            # The DG822 session's own exceptions are not chopper errors; map them
            # onto the chopper page's contract so it shows what the generator said:
            # a reservation refusal is a conflict (409), an unreachable generator
            # a link failure (503).
            from mc2000b.errors import TransportError
            name = type(exc).__name__
            if name == "ReservationError":
                raise NotAllowed(str(exc))
            if name == "_Unavailable":
                raise TransportError(f"the generator: {exc}")
            raise
        return self.state()

    def _set(self, frequency: Optional[float], on: Optional[bool]) -> None:
        s, n = self.rigol, self.channel
        with s.lock:                          # one hold: nothing can interleave set-up and switch-on
            if on is False:
                s.set_output(n, False)
                if frequency is not None:
                    s.set_params(n, {"frequency": frequency})
                return
            ch = s.read_channel(n)
            was_on = bool(ch.get("output"))
            ready = (ch.get("function") == "square" and ch.get("impedance") == "high-z"
                     and _near(ch.get("amplitude"), TTL_HIGH_V - TTL_LOW_V)
                     and _near(ch.get("offset"), (TTL_HIGH_V + TTL_LOW_V) / 2.0))
            if ready and frequency is not None:
                # Already the TTL square: a frequency-only change is safe live
                # (it can only clamp the amplitude down), and keeps the chopper
                # locked instead of dropping its reference.
                s.set_params(n, {"frequency": frequency})
            elif not ready:
                if was_on:
                    s.set_output(n, False)    # levels change only with the output off
                s.set_load(n, "high-z")
                s.apply(n, {"waveform": "square",
                            "frequency": frequency if frequency is not None
                            else (ch.get("frequency") or 1000.0),
                            "amplitude": TTL_HIGH_V - TTL_LOW_V,
                            "offset": (TTL_HIGH_V + TTL_LOW_V) / 2.0,
                            "phase": 0.0, "duty_cycle": 50.0})
            if on or (on is None and was_on and not ready):
                # Back on if it was on before the set-up switched it off. The
                # reservation re-reads CH2 and refuses unless it is the 0-5 V
                # square into High-Z just set up.
                s.set_output(n, True)


def _near(value, target: float, tol: float = 0.02) -> bool:
    try:
        return abs(float(value) - target) <= tol
    except (TypeError, ValueError):
        return False


def sim_external(rigol, channel: int = EXT_REF_RIGOL_CHANNEL) -> Callable[[], dict]:
    """What a simulated chopper's EXT REF IN sees from the simulated generator.

    The volts AT the input: the channel's EMF envelope through the 50 ohm source
    into the 200 ohm input. Off, unbounded or unreadable is no signal.
    """
    def source() -> dict:
        try:
            ch = rigol.channel(channel)
        except Exception:
            return {"frequency": 0.0, "high_v": 0.0, "low_v": 0.0}
        env = ch.get("envelope_emf")
        if not ch.get("output") or not env:
            return {"frequency": 0.0, "high_v": 0.0, "low_v": 0.0}
        return {"frequency": float(ch.get("frequency") or 0.0),
                "high_v": env[1] * _INPUT_DIVIDER, "low_v": env[0] * _INPUT_DIVIDER}
    return source


class ChopperLink:
    """The chopper's state as the rest of the panel sees it, and CH2's watch.

    A background thread refreshes one chopper snapshot every SNAPSHOT_S and
    re-reads the reference channel every WATCH_S (when the generator is not
    busy), so the DG822 session's watchdog judges CH2 even with no page open.
    Readers (run records, rig_status, the scope's DAQ files) take the snapshot
    and never touch a serial port.
    """

    def __init__(self, chopper=None, rigol=None, *, wiring_: Optional[dict] = None,
                 busy: Optional[Callable[[], str]] = None) -> None:
        self.chopper = chopper
        self.rigol = rigol
        self.wiring = dict(wiring_ or wiring())
        self.busy = busy or (lambda: "")
        self._snap: Optional[dict] = None
        self._snap_at = 0.0
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    # -- the snapshot ----------------------------------------------------------
    def refresh(self) -> None:
        """Take a new snapshot now. Never raises."""
        if self.chopper is None:
            return
        try:
            snap = self.chopper.state(refresh=True, max_age=SNAPSHOT_S / 2)
        except Exception as exc:              # Chopper.state never raises; belt and braces
            snap = {"connected": False, "error": f"{type(exc).__name__}: {exc}"}
        self._snap, self._snap_at = snap, time.time()

    def summary(self) -> dict:
        """The chopper for rig.conditions(): compact, JSON-ready, no I/O."""
        if self.chopper is None:
            return {"available": False, "error": "no chopper in this panel (--chopper off "
                                                 "or unavailable)"}
        s = self._snap or {}
        if not s:
            return {"available": False, "error": "no reading yet"}
        ref = s.get("reference") or {}
        out = s.get("output") or {}
        blade = s.get("blade") or {}
        d = {"available": bool(s.get("connected")), "sim": bool(s.get("simulated")),
             "error": s.get("error") or "", "running": s.get("running"),
             "locked": s.get("locked"), "blade": blade.get("model"),
             "reference": ref.get("name"), "external": ref.get("external"),
             "ring": ref.get("ring"), "frequency_hz": s.get("frequency"),
             "nharmonic": s.get("nharmonic"), "dharmonic": s.get("dharmonic"),
             "phase_deg": s.get("phase"), "ref_out": out.get("name"),
             "refout_hz": s.get("refout_hz"), "ext_input_hz": s.get("ext_input_hz"),
             "chop_hz": s.get("chop_hz"), "age_s": round(time.time() - self._snap_at, 1),
             "ext_ref_channel": self.wiring["ext_ref_rigol_channel"],
             "ref_out_scope_input": self.wiring["ref_out_scope_input"]}
        if ref.get("external") and self.rigol is not None:
            try:                              # the session's cache: no SCPI
                ch = self.rigol.channel(self.wiring["ext_ref_rigol_channel"])
                d["ext_ref"] = {k: ch.get(k) for k in ("output", "function", "frequency",
                                                       "envelope_emf")}
            except Exception:
                pass
        return d

    def daq_modules(self) -> dict:
        """The PicoScope DAQ's metadata provider: {"Chopper": flat attrs}. No I/O."""
        d = self.summary()
        chop = d.pop("chop_hz", None) or {}
        ext = d.pop("ext_ref", None) or {}
        flat = {k: v for k, v in d.items() if v is not None}
        for ring, hz in chop.items():
            flat[f"chop_{ring}_hz"] = hz
        if ext:
            flat["ext_ref_output"] = ext.get("output")
            flat["ext_ref_frequency_hz"] = ext.get("frequency")
        flat["instrument"] = "Thorlabs MC2000B"
        flat["snapshot_unix"] = self._snap_at or None
        return {"Chopper": {k: v for k, v in flat.items() if v is not None}}

    # -- the thread ------------------------------------------------------------
    def start(self) -> None:
        if self._thread is not None or (self.chopper is None and self.rigol is None):
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="chopper-link", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 3.0) -> None:
        self._stop.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout)

    def _run(self) -> None:
        next_watch = 0.0
        while not self._stop.is_set():
            self.refresh()
            now = time.monotonic()
            if self.rigol is not None and now >= next_watch:
                next_watch = now + WATCH_S
                self._watch()
            self._stop.wait(SNAPSHOT_S)

    def _watch(self) -> None:
        """Re-read the reference channel so a front-panel change trips the watchdog."""
        try:
            if not getattr(self.rigol, "ok", False) or self.busy():
                return
            self.rigol.read_channel(self.wiring["ext_ref_rigol_channel"])
        except Exception as exc:
            log.debug("CH%s watch read failed: %s", self.wiring["ext_ref_rigol_channel"], exc)
