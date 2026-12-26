"""The rig's optics as they are now, against what the model expects. Reads only.

``sources`` is a dict of calls, each returning the state its instrument's page shows (/wfg/api/laser,
/laserpower/waveplate/api/state, /tiptilt/api/state, /kcube/api/state, /chopper/api/state, /lens/api/state): in the
panel they are the objects themselves, beside a running panel http_sources() asks for them.
"""
import glob
import json
import os
import threading
import time
from typing import Callable, Dict, Optional

import numpy as np

SOURCES = {"laser": "/wfg/api/laser", "waveplate": "/laserpower/waveplate/api/state", "tiptilt": "/tiptilt/api/state",
           "kcubes": "/kcube/api/state", "chopper": "/chopper/api/state", "lens": "/lens/api/state"}
STALE_S = 15.0
TILT_OFF_V = 1.5             # further than this from the aligned point is worth saying


def http_sources(panel: str, timeout: float = 3.0) -> Dict[str, Callable[[], dict]]:
    """The same states over HTTP from a running panel."""
    import urllib.request

    def ask(path):
        def get():
            with urllib.request.urlopen(panel.rstrip("/") + path, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        return get
    return {k: ask(p) for k, p in SOURCES.items()}


def angle_from_log(folder: Optional[str]) -> Optional[dict]:
    """The waveplate's angle from the log of its moves (<data root>/waveplate/<day>.jsonl), since it was last homed.

    The KDC101 counts from 0 again each time it is powered up; every logged move says where it started from, so
    the moves add up to the true angle across power-ups. None without a homing in the log."""
    if not folder:
        return None
    deg, t = None, None
    for path in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
        try:
            with open(path, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                e = json.loads(line)
                act = e.get("action")
                if act == "home":
                    deg, t = 0.0, e.get("time")
                elif deg is not None and act == "move_to":
                    deg, t = deg + float(e["target_deg"]) - float(e["from_deg"]), e.get("time")
                elif deg is not None and act == "move_by":
                    deg, t = deg + float(e["delta_deg"]), e.get("time")
            except (ValueError, KeyError, TypeError):
                continue
    return None if deg is None else {"deg": round(deg % 360, 2), "time": t}


def _num(v) -> Optional[float]:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v) else None


class Live:
    """Reads the sources (at most every ``hold`` s, however many pages ask) and compares them with the model."""

    def __init__(self, model, sources: Dict[str, Callable[[], dict]], log_folder: Optional[Callable] = None,
                 hold: float = 0.5):
        self.m, self.sources, self.log_folder, self.hold = model, sources, log_folder, hold
        self.lock = threading.Lock()
        self._last, self._at = None, -1e9
        self._angle, self._angle_at = None, -1e9

    def _read(self) -> dict:
        raw = {}
        for k in SOURCES:
            try:
                raw[k] = self.sources[k]() if k in self.sources else {"error": "not in this panel"}
            except Exception as exc:
                raw[k] = {"error": f"{type(exc).__name__}: {exc}", "unread": True}
            if not isinstance(raw[k], dict):
                raw[k] = {"error": "no state", "unread": True}
        return raw

    def _logged_angle(self) -> Optional[dict]:
        if time.monotonic() - self._angle_at > 30:
            try:
                self._angle = angle_from_log(self.log_folder() if self.log_folder else None)
            except Exception:
                self._angle = None
            self._angle_at = time.monotonic()
        return self._angle

    def get(self) -> dict:
        with self.lock:
            if self._last is None or time.monotonic() - self._at > self.hold:
                self._last, self._at = self.compare(self._read()), time.monotonic()
            return self._last

    # ---------------------------------------------------------------- what the instruments say
    def readings(self, raw: dict) -> dict:
        p, out = self.m.p, {}
        la = raw["laser"]
        mod = la.get("modulation") or {}
        out["laser"] = {"ok": bool(la.get("available")), "current_a": _num(la.get("current_a")),
                        "enabled": bool(la.get("enabled")),
                        "modulation": ({"amplitude_a": _num(mod.get("amplitude_a")), "hz": _num(mod.get("frequency_hz")),
                                        "kind": mod.get("kind")} if mod.get("on") else None),
                        "error": la.get("error") or la.get("reason") or ""}
        wp = raw["waveplate"]
        ok, pos, homed = bool(wp.get("connected")), _num(wp.get("position")), bool(wp.get("homed"))
        plate = {"ok": ok, "homed": homed, "counter_deg": pos, "moving": bool(wp.get("moving")),
                 "error": wp.get("error") or ""}
        if ok and homed and pos is not None:
            plate.update(deg=pos, how="read")
        else:
            lg = self._logged_angle() or {"deg": p["waveplate"]["last_deg"], "time": p["waveplate"]["last_t"]}
            plate.update(deg=lg["deg"], how="log", since=lg["time"])
        out["waveplate"] = plate
        tt = raw["tiptilt"]
        axes = tt.get("axes") or {}
        volts, drives = {}, {}
        for a in "xyz":
            ax = axes.get(a) or {}
            v = _num(ax.get("read"))
            volts[a] = v if v is not None else _num(ax.get("bias"))
            d = ax.get("drive") or {}
            if d.get("mode") not in (None, "off") and _num(d.get("amplitude")):
                st = (ax.get("generator") or {}).get("state") or {}
                drives[a] = {"vpp": _num(d.get("amplitude")), "hz": _num(d.get("frequency") or st.get("frequency")),
                             "mode": d.get("mode")}
        out["tiptilt"] = {"ok": all(v is not None for v in volts.values()), "v": volts, "drives": drives,
                          "age_s": _num(tt.get("age_s")),
                          "error": tt.get("error") or (tt.get("mdt") or {}).get("error") or ""}
        cubes = {str(c.get("serial")): c for c in raw["kcubes"].get("cubes") or []}
        now = _num(raw["kcubes"].get("t")) or time.time()
        for key in ("pickoff_qpd", "readout_qpd"):
            c = cubes.get(p[key]["serial"]) or {}
            r = c.get("reading") or {}
            s, t = _num(r.get("sum")), _num(r.get("t"))
            row = {"ok": bool(c.get("connected")) and s is not None, "sum_v": s, "x_v": _num(r.get("x_diff")),
                   "y_v": _num(r.get("y_diff")), "x": None, "y": None, "age_s": None if t is None else max(0.0, now - t),
                   "error": c.get("error") or raw["kcubes"].get("error") or ("" if c else "not in this panel")}
            if s is not None and s > 0.05 and row["x_v"] is not None and row["y_v"] is not None:
                row["x"], row["y"] = row["x_v"] / s, row["y_v"] / s
            out[key] = row
        ch = raw["chopper"]
        out["chopper"] = {"ok": bool(ch.get("connected")), "running": bool(ch.get("running")),
                          "hz": _num((ch.get("chop_hz") or {}).get("inner")) or _num(ch.get("frequency")),
                          "error": ch.get("error") or ""}
        ln = raw["lens"]
        z1 = (ln.get("z") or {}).get("z1") or {}
        out["lens"] = {"ok": bool(ln.get("connected")), "mm": _num(z1.get("mm")), "homed": bool(ln.get("homed")),
                       "error": ln.get("error") or ""}
        return out

    # ---------------------------------------------------------------- against the model
    def compare(self, raw: dict) -> dict:
        m, r = self.m, self.readings(raw)
        state = {"drop_um": 0.0, "plate_deg": r["waveplate"]["deg"], "drive": "none"}
        amps = r["laser"]["current_a"]
        state["laser_a"] = min(max(amps, 0.0), 2.0) if r["laser"]["ok"] and amps is not None else 0.0
        if r["tiptilt"]["ok"]:
            state.update({f"tt_{a}": min(max(r["tiptilt"]["v"][a], 0.0), 75.0) for a in "xyz"})
        want = m.solve(state)
        checks, got, seen = [], {}, {"1064": None, "532": None}      # seen: does its QPD see this colour at all

        def say(level, text, ref=None):
            checks.append({"level": level, "text": text, "ref": ref})

        for key, name, ref in (("laser", "laser current", "LAS1064"), ("waveplate", "waveplate", "HWP1"),
                               ("tiptilt", "tip-tilt mirror", "TT1"), ("pickoff_qpd", "IR pick-off QPD", "QPD1"),
                               ("readout_qpd", "green readout QPD", "QPD2"), ("chopper", "chopper", "CHOP")):
            if not r[key]["ok"]:
                say("warn", f"The {name} cannot be read{': ' + r[key]['error'] if r[key]['error'] else ''}.", ref)
            elif (r[key].get("age_s") or 0) > STALE_S:
                say("warn", f"The {name}'s last reading is {r[key]['age_s']:.0f} s old.", ref)

        running = r["chopper"]["ok"] and r["chopper"]["running"]
        known = r["laser"]["ok"] and amps is not None
        for key, col, ref, unit in (("pickoff_qpd", "IR", "QPD1", want["pickoff"]["A_v"]),
                                    ("readout_qpd", "green", "QPD2", want["readout"]["empty_v"])):
            v = r[key]["sum_v"]
            if not (r[key]["ok"] and known) or (running and col == "IR"):
                continue
            place = "pick-off" if col == "IR" else "readout"
            extra = " with nothing in the trap" if col == "green" else ""
            if unit >= 0.02:
                seen["1064" if col == "IR" else "532"] = v >= 0.03 * unit
            if unit < 0.02:
                say("info", f"At {amps:.2f} A the model expects no {col} on the {place} QPD; it reads {v:.3f} V.", ref)
            elif v < 0.03 * unit:
                say("bad", f"No {col} on the {place} QPD: {v:.3f} V, where the settings give {unit:.2f} V{extra}.", ref)
            elif col == "green" and v < 0.9 * unit:
                d = self.size_from_light(v / unit)
                say("info", f"The readout QPD gets {100 * v / unit:.0f} % of the {unit:.2f} V expected with an empty trap"
                            + (f": a droplet of about {d:.0f} um in the middle of the beam would do that." if d else "."), ref)
            elif abs(v / unit - 1) > 0.15:
                say("warn", f"The {place} QPD reads {v:.2f} V, {100 * v / unit:.0f} % of the {unit:.2f} V "
                            f"of the 4 December alignment.", ref)
            else:
                say("ok", f"The {place} QPD reads {v:.2f} V; the settings give {unit:.2f} V{extra}.", ref)
        if any(c["level"] == "bad" for c in checks):
            say("info", "The panel sets the laser's current but cannot read whether the laser itself is on.", "LAS1064")
        if r["pickoff_qpd"]["ok"] and known and not running and want["pickoff"]["A_v"] > 0.02:
            got["ir_mw"] = max(r["pickoff_qpd"]["sum_v"], 0.0) * want["ir_mw"] / want["pickoff"]["A_v"]
        if r["waveplate"]["ok"] and not r["waveplate"]["homed"]:
            say("warn", f"The waveplate has not been homed since its controller was switched on: its counter says "
                        f"{r['waveplate']['counter_deg'] or 0:.1f} deg. The angle used here, {r['waveplate']['deg']:.1f} deg, "
                        f"adds up its logged moves (the last one {(r['waveplate']['since'] or '')[:16].replace('T', ' ')}).",
                "HWP1")
        if r["tiptilt"]["ok"]:
            al = m.p["pickoff_qpd"]["aligned_v"]
            off = {a: r["tiptilt"]["v"][a] - al[a] for a in "xyz"}
            if any(abs(v) > TILT_OFF_V for v in off.values()):
                bx, by = want["ir_offset_um"]
                say("warn", "The tip-tilt mirror is off its aligned point by "
                    + ", ".join(f"{a.upper()} {v:+.1f} V" for a, v in off.items() if abs(v) > TILT_OFF_V)
                    + f": the IR lands about {np.hypot(bx, by):.0f} um away at the trap.", "TT1")
        for a, d in r["tiptilt"]["drives"].items():
            say("info", f"Tip-tilt {a.upper()} is being driven, {d['vpp']:.0f} V peak to peak"
                        + (f" at {d['hz']:.1f} Hz." if d["hz"] else "."), "TT1")
        if running:
            say("info", f"The chopper is running at {r['chopper']['hz'] or 0:.0f} Hz: the IR is on half the time, so the "
                        "pick-off is not compared.", "CHOP")
        elif r["chopper"]["ok"]:
            say("info", "The chopper is stopped. It was parked open; the panel cannot read where the blade is.", "CHOP")
        md = r["laser"]["modulation"]
        if md:
            say("info", f"The laser current is modulated, +- {md['amplitude_a'] or 0:.2f} A"
                        + (f" at {md['hz']:.1f} Hz" if md["hz"] else "") + "; the mean is shown.", "LAS1064")
        if r["lens"]["ok"] and not r["lens"]["homed"]:
            say("info", "The lens stage is not homed. It was aligned at 0.5 mm on 25 November.", "L1")
        return {"t": time.time(), "readings": r, "expected": want, "measured": got, "seen": seen, "checks": checks}

    def size_from_light(self, passed: float) -> Optional[float]:
        """Diameter of a centred droplet that leaves this share of the green on the readout QPD."""
        d = np.arange(20.0, 141.0, 5.0)
        w = self.m.p["green_at_trap"]["w_um"]
        if not hasattr(self, "_shadow"):
            self._shadow = np.array([self.m.readout(x, w, 0, 0)[0][0] for x in d])
        if not self._shadow[-1] < passed < self._shadow[0]:
            return None
        return float(np.interp(-passed, -self._shadow, d))
