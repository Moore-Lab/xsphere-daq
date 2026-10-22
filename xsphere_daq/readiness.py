"""Is the rig fit to nebulize, and are its readings believable?

Two questions the panel answers before anyone (above all the AI) fires the
nebulizer, because the AI has twice been ready to burst into a cube that could
not hold liquid: once it simply had not looked at the temperature and pressure,
and once the numbers it looked at were placeholders.

PLAUSIBILITY (``flags``): readings that are present and "fresh" but cannot be
right, so they must not be reasoned about as if they were:

* ``pid_surrogate``: a PID zone showing PV 500 K and setpoint 3 K. Those are the
  slow-control PV interlock's safe surrogate values, not temperatures: the zone
  is not regulating on a real reading, its "error" (497 K) means nothing, and
  gradient_base 3.0 K is the same surrogate mirrored back. Blocks readiness:
  temperature control is not working.
* ``stuck``: a measured temperature, pressure or voltage that has not changed by
  a single digit for ``stuck_minutes`` (default 30) while reported fresh, e.g.
  t_top_clamp at 200.75 K. Warns; blocks if it is one the readiness check uses.
* ``range``: a temperature outside ``range_k`` (default 3-400 K) or a negative
  pressure. Blocks if readiness uses it, else warns.

READINESS (``evaluate``): every item must be True for an AI burst, and for any
nebulizing step of a run list, to go ahead:

* built in (physics and plumbing, no thresholds): slow control reachable; the
  readings it uses fresh; interlocks ok and not tripped; no blocking flag;
  liquid xenon possible at all (saturation.assess: pressure above the triple
  point, walls below the critical temperature); the generator connected with
  the nebulizer output off.
* the operator's thresholds, in experiment.json -> readiness: the cube
  pressure window, the wall-temperature window, how close the coldest wall
  must be to the dew point (so liquid can sit there), the largest wall spread,
  and the LN2 vessel base temperature that means cooling is on. A threshold
  left null fails its item ("not set by the operator"), so the AI cannot burst
  at all until the operator has said what ready means.

The operator's own burst may override a failed check (the page asks first, and
the override is filed in the journal); the AI's may not.
"""

from __future__ import annotations

import time
from typing import Dict, List, Optional

DEFAULT_PLAUSIBILITY = {
    "pid_surrogate_pv_k": 500.0,
    "pid_surrogate_sp_k": 3.0,
    "stuck_minutes": 30.0,
    "range_k": [3.0, 400.0],
}
# Cube walls and the cube pressure must also be physically sensible for liquid
# xenon work: a cube RTD reading 12 K is a fault, not a cold wall.
WALL_RANGE_K = (60.0, 400.0)

ZONES = ("top", "bottom", "nozzle")


def _num(v):
    if isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f == f else None


class StuckTracker:
    """Remembers when each watched reading last changed.

    A sample with no fresh value neither changes nor restarts the clock: the
    live cube pressure drops out for a sample every few minutes, and resetting
    on each one meant a frozen reading never reached stuck_minutes. A gap
    longer than MAX_GAP_S does restart it, so a value is never called
    "unchanged" across an outage nobody saw.
    """

    MAX_GAP_S = 300.0

    def __init__(self) -> None:
        self._seen: Dict[str, list] = {}              # sid -> [value, since, last_fresh]

    def update(self, states: dict, sids, now: Optional[float] = None) -> None:
        now = time.time() if now is None else now
        for sid in sids:
            st = states.get(sid) or {}
            v = _num(st.get("value"))
            if v is None or st.get("freshness") not in ("fresh", None):
                continue                              # unknown: neither moved nor stuck
            old = self._seen.get(sid)
            if old is None or old[0] != v or now - old[2] > self.MAX_GAP_S:
                self._seen[sid] = [v, now, now]
            else:
                old[2] = now

    def unchanged_for(self, sid: str, now: Optional[float] = None) -> Optional[float]:
        now = time.time() if now is None else now
        old = self._seen.get(sid)
        return None if old is None else now - old[1]


def watched_signals(config: dict) -> List[str]:
    """Measured quantities worth watching for a stuck sensor (not setpoints)."""
    out = []
    for s in config.get("signals", []):
        if s.get("group") in ("cube", "cryostat", "pressure"):
            out.append(s["id"])
    for sid in readiness_signals(config):
        if sid not in out:
            out.append(sid)
    return out


def readiness_signals(config: dict) -> List[str]:
    sat = config.get("saturation") or {}
    r = config.get("readiness") or {}
    out = [sat.get("pressure", "p_xe_cube"), *(sat.get("walls") or {}).values()]
    if r.get("lnvessel_signal"):
        out.append(r["lnvessel_signal"])
    return out


def flags(config: dict, states: dict, tracker: Optional[StuckTracker] = None,
          now: Optional[float] = None) -> List[dict]:
    """Readings that cannot be right. Each: {id, severity, signals, msg}."""
    p = {**DEFAULT_PLAUSIBILITY, **(config.get("plausibility") or {})}
    critical = set(readiness_signals(config))
    out: List[dict] = []

    def val(sid):
        return _num((states.get(sid) or {}).get("value"))

    parked = []
    for z in ZONES:
        pv, sp = val(f"pid_{z}_pv"), val(f"pid_{z}_setpoint")
        if pv is not None and sp is not None and abs(pv - p["pid_surrogate_pv_k"]) < 1e-6 \
                and abs(sp - p["pid_surrogate_sp_k"]) < 1e-6:
            parked.append(z)
    if parked:
        out.append({
            "id": "pid_surrogate", "severity": "block",
            "signals": [f"pid_{z}_pv" for z in parked],
            "msg": (f"PID zone(s) {', '.join(parked)} show PV "
                    f"{p['pid_surrogate_pv_k']:g} K / setpoint {p['pid_surrogate_sp_k']:g} K: "
                    f"the PV interlock's safe surrogates, not temperatures. Those zones are "
                    f"not regulating on a real reading; their PID error is meaningless"
                    + (" and gradient_base is the same surrogate"
                       if abs((val("gradient_base") or -1) - p["pid_surrogate_sp_k"]) < 1e-6
                       else "") + "."),
        })

    lo_k, hi_k = p["range_k"]
    walls = set(((config.get("saturation") or {}).get("walls") or {}).values())
    for sid, st in states.items():
        v = _num((st or {}).get("value"))
        if v is None or (st or {}).get("unit") != "K":
            continue
        if sid.startswith(("pid_", "gradient_", "dt_", "pv_interlock")):
            continue                                  # setpoints, differences, limits
        lo, hi = WALL_RANGE_K if sid in walls else (lo_k, hi_k)
        if not lo <= v <= hi:
            out.append({"id": "range", "severity": "block" if sid in critical else "warn",
                        "signals": [sid],
                        "msg": f"{sid} reads {v:g} K, outside the believable {lo:g}-{hi:g} K"})
    for sid in critical:
        v = val(sid)
        if v is not None and (states.get(sid) or {}).get("unit") == "mbar" and v < 0:
            out.append({"id": "range", "severity": "block", "signals": [sid],
                        "msg": f"{sid} reads {v:g} mbar"})

    if tracker is not None:
        limit = float(p["stuck_minutes"]) * 60.0
        # Only readings whose noise always moves them may BLOCK when frozen: the
        # cube pressure and the calibrated cube RTDs. A coarse sensor (the PLC's
        # LN2-vessel RTD steps in 0.1 K and sits on one step in boiling LN2)
        # legitimately holds a value for an hour; it only warns.
        sat = config.get("saturation") or {}
        stuck_block = {sat.get("pressure", "p_xe_cube"), *(sat.get("walls") or {}).values()}
        for sid in watched_signals(config):
            dt = tracker.unchanged_for(sid, now)
            if dt is None or dt < limit:
                continue
            st = states.get(sid) or {}
            v = _num(st.get("value"))
            if v is None or st.get("freshness") not in ("fresh", None):
                continue          # no current reading: "fresh" reports that, not "stuck"
            unit = st.get("unit") or ""
            out.append({
                "id": "stuck", "severity": "block" if sid in stuck_block else "warn",
                "signals": [sid],
                "msg": (f"{sid} has read exactly {v:g} {unit} for {dt / 60:.0f} min: "
                        f"a stuck or disconnected sensor?"),
            })
    return out


def evaluate(config: dict, snap: dict, sat: dict, flag_list: List[dict],
             nebulizer: dict) -> dict:
    """Readiness to nebulize. ``ready`` only when every item is True."""
    r = config.get("readiness") or {}
    states = snap.get("states") or {}
    items: List[dict] = []

    def item(iid, ok, msg):
        items.append({"id": iid, "ok": ok, "msg": msg})

    def threshold(key):
        return r.get(key)

    # -- built in --------------------------------------------------------------
    max_age = float(r.get("max_age_s") or 15)
    snap_age = _num(snap.get("age_s"))
    slow_ok = bool(snap.get("ok")) and (snap_age is None or snap_age <= max_age)
    item("slow", slow_ok,
         "slow control answering" if slow_ok else
         (f"slow control's snapshot is {snap_age:.0f} s old" if snap.get("ok")
          else f"slow control not answering: {snap.get('error') or 'no reply'}"))
    stale = []
    for sid in readiness_signals(config):
        st = states.get(sid)
        if not st or st.get("freshness") not in ("fresh", None) \
                or (_num(st.get("age_s")) or 0) > max_age or _num(st.get("value")) is None:
            stale.append(sid)
    item("fresh", not stale, "readings fresh" if not stale
         else f"no fresh reading (≤{max_age:g} s) of {', '.join(stale)}")
    il = states.get("interlocks_ok") or {}
    il_live = il.get("freshness") in ("fresh", None)
    ok_il = il_live and il.get("value") is True
    tr = states.get("pv_interlock_tripped") or {}
    tripped = tr.get("value") is True
    item("interlocks", ok_il and not tripped and tr.get("value") is not None,
         "interlocks ok" if ok_il and not tripped and tr.get("value") is not None else
         ("PV interlock TRIPPED" if tripped else
          "interlock status not current" if not il_live else
          "PV interlock state unknown" if tr.get("value") is None else
          "interlocks not reported ok"))
    blocking = [f for f in flag_list if f.get("severity") == "block"]
    item("plausible", not blocking, "no implausible readings" if not blocking
         else "; ".join(f["msg"] for f in blocking))
    item("liquid", bool(sat.get("ok") and sat.get("liquid_possible")),
         sat.get("summary") or sat.get("reason") or "no saturation picture")
    neb_ok = bool(nebulizer.get("available")) and not nebulizer.get("output")
    item("generator", neb_ok,
         "generator connected, nebulizer output off" if neb_ok else
         ("nebulizer output is already ON" if nebulizer.get("output") else
          f"generator not available: {nebulizer.get('error') or 'not connected'}"))

    # -- the operator's thresholds ----------------------------------------------
    p = _num(sat.get("p_mbar"))
    win = threshold("pressure_mbar") or {}
    if win.get("min") is None or win.get("max") is None:
        item("pressure", None, "pressure window not set by the operator "
                               "(experiment.json -> readiness.pressure_mbar)")
    else:
        ok = p is not None and win["min"] <= p <= win["max"]
        item("pressure", ok, f"cube {p if p is None else round(p, 1)} mbar "
                             f"{'within' if ok else 'outside'} {win['min']:g}-{win['max']:g} mbar")
    win = threshold("wall_k") or {}
    temps = {k: w.get("t_k") for k, w in (sat.get("walls") or {}).items()}
    if win.get("min") is None or win.get("max") is None:
        item("walls", None, "wall-temperature window not set by the operator "
                            "(experiment.json -> readiness.wall_k)")
    else:
        bad = {k: t for k, t in temps.items() if t is None or not win["min"] <= t <= win["max"]}
        item("walls", not bad and bool(temps),
             f"walls within {win['min']:g}-{win['max']:g} K" if not bad and temps else
             "walls outside " + f"{win['min']:g}-{win['max']:g} K: "
             + ", ".join(f"{k} {t}" for k, t in bad.items()))
    lim = threshold("max_coldest_superheat_k")
    if lim is None:
        item("dew_point", None, "how close the coldest wall must be to the dew point is not "
                                "set by the operator (readiness.max_coldest_superheat_k)")
    else:
        sh = sat.get("min_superheat_k")
        ok = sh is not None and sh <= lim
        item("dew_point", ok, f"coldest wall {('n/a' if sh is None else f'{sh:+.2f} K')} "
                              f"from the dew point (need ≤ {lim:+g} K)")
    lim = threshold("max_wall_spread_k")
    if lim is None:
        item("spread", None, "largest wall spread not set by the operator "
                             "(readiness.max_wall_spread_k)")
    else:
        sp = _num(sat.get("spread_k"))
        ok = sp is not None and sp <= lim
        item("spread", ok, f"wall spread {('n/a' if sp is None else f'{sp:.2f} K')} "
                           f"(need ≤ {lim:g} K)")
    lim = threshold("lnvessel_base_max_k")
    sid = r.get("lnvessel_signal") or "t_lnvessel_base"
    if lim is None:
        item("ln2", None, "LN2 cooling threshold not set by the operator "
                          "(readiness.lnvessel_base_max_k)")
    else:
        v = _num((states.get(sid) or {}).get("value"))
        ok = v is not None and v <= lim
        item("ln2", ok, f"{sid} {('n/a' if v is None else f'{v:.1f} K')} (need ≤ {lim:g} K)")

    ready = all(i["ok"] is True for i in items)
    unset = [i["id"] for i in items if i["ok"] is None]
    failing = [i["id"] for i in items if i["ok"] is False]
    return {"ready": ready, "configured": not unset, "unset": unset, "failing": failing,
            "items": items}


def summary(res: dict) -> str:
    if res.get("ready"):
        return "READY to nebulize"
    parts = [i["msg"] for i in res.get("items", []) if i["ok"] is False]
    if res.get("unset"):
        parts.append("operator thresholds not set: " + ", ".join(res["unset"]))
    return "NOT READY: " + " | ".join(parts)
