"""The model kept beside the rig, for the Thermal page's Read-states view.

Every EVERY_S it reads the register matrix (the same rig.registers() the gas page and the AI
read) and advances a model of its own with what the rig measured: each heater's watts (the NGE
channel's measured power, or the PID output times 28.9 W when the supply has no reading) and
the tree root at RTD4. The walls, the clamps and the trap are then the model's, set against the
RTDs, so the page shows how far the model has drifted and what the trap (no sensor) is doing.

It starts in the steady state that matches the walls it first reads, and starts again that way
after a gap (the panel was down, or the registers stopped) or when asked (Re-sync). A what-if
runs a copy from the model's state with the PLC's PI loops emulated (sim.Zone) at the gains the
registers report, and the setpoints and times you give.

Nothing here writes to the rig. The page's controls go through the panel's /slow/api/set, the
dashboard's own door to slow control, which only signed-in people may use.
"""
from __future__ import annotations

import collections
import math
import threading
import time
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

from . import sim as S

EVERY_S = 5.0
KEEP_S = 8 * 3600.0
RESYNC_GAP_S = 600.0
NGE_CH = {"bottom": 1, "top": 2, "nozzle": 3}      # NGE103 channel of each heater
WALL_REG = {"top": "t_cube_top", "bottom": "t_cube_bottom", "nozzle": "t_cube_nozzle"}
TREE_REG = "t_lnvessel_base"


def utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def flatten(regs: Optional[dict]) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for rows in ((regs or {}).get("groups") or {}).values():
        for r in rows:
            if isinstance(r, dict) and "id" in r:
                out[r["id"]] = r
    return out


def _num(v) -> Optional[float]:
    if isinstance(v, bool):
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _fresh(row: Optional[dict]) -> bool:
    return bool(row) and row.get("freshness") == "fresh" and row.get("value") is not None


def measure(flat: Dict[str, dict]) -> dict:
    """What the rig reads that the model needs or is compared with. Temperatures are the
    calibrated ones where they exist (the model is in true kelvin); the PID setpoints and PVs
    are raw, as the PLC takes them."""
    def val(rid, avg=False):
        r = flat.get(rid)
        if not _fresh(r):
            return None
        if avg and _num(r.get("avg60")) is not None:
            return _num(r.get("avg60"))
        return _num(r.get("value"))

    def row(rid):
        r = flat.get(rid) or {}
        return {"id": rid, "value": r.get("value"), "freshness": r.get("freshness") or "missing",
                "age_s": r.get("age_s"), "label": r.get("label") or "", "flags": r.get("flags") or []}

    # "sensors_avg": the 60 s means, for starting the model (RTD3 jitters ~0.8 K per sample)
    m: dict = {"sensors": {}, "sensors_avg": {}, "zones": {}, "ln2": {}, "rows": {}}
    for z, reg in WALL_REG.items():
        v, a = val(reg + "_cal"), val(reg + "_cal", avg=True)
        src = reg + "_cal"
        if v is None and val(reg) is not None:
            v, a, src = val(reg) - S.RAW_MINUS_TRUE[z], val(reg, avg=True) - S.RAW_MINUS_TRUE[z], reg + " - raw offset"
        m["sensors"][reg] = v
        m["sensors_avg"][reg] = a
        m["rows"][reg] = {**row(reg + "_cal"), "used": src}
    for reg in (TREE_REG, "t_top_clamp", "t_bottom_clamp"):
        m["sensors"][reg] = val(reg)
        m["sensors_avg"][reg] = val(reg, avg=True)
        m["rows"][reg] = row(reg)
    m["rows"]["t_bottom_clamp"]["note"] = "stuck since October (PLC RTD5)"
    for z in S.ZONES:
        ch = NGE_CH[z]
        out = val(f"pid_{z}_output")
        mode = (flat.get(f"pid_{z}_mode") or {}).get("value")
        sp = val(f"pid_{z}_setpoint")
        p_nge = val(f"nge_ch{ch}_power", avg=True)
        rail = (flat.get(f"nge_ch{ch}_output") or {}).get("value")
        full = S.PARAMS[{"top": "P_top_W", "bottom": "P_bot_W", "nozzle": "P_noz_W"}[z]]
        if p_nge is not None:
            w, wsrc = p_nge, f"NGE ch{ch} measured (60 s mean)"
        elif out is not None:
            w, wsrc = full * out / 100.0, "PID output x 28.9 W"
        else:
            w, wsrc = None, "no reading"
        if rail is False:
            w, wsrc = 0.0, f"NGE ch{ch} output off"
        kp, ti = S.plc_gains(val(f"pid_{z}_kp"), val(f"pid_{z}_ki"), z)
        sp_expr = (flat.get(f"pid_{z}_setpoint_expr") or {}).get("value")
        pv_expr = (flat.get(f"pid_{z}_pv_expr") or {}).get("value")
        parked = sp is not None and sp < 50.0
        m["zones"][z] = {
            "mode": mode, "sp_raw": sp, "sp_true": None if sp is None else S.true_from_raw(z, sp),
            "sp_expr": sp_expr, "pv_expr": pv_expr, "pv_raw": val(f"pid_{z}_pv"), "out": out,
            "W": w, "W_source": wsrc, "full_W": full, "kp_reg": val(f"pid_{z}_kp"),
            "ki_reg": val(f"pid_{z}_ki"), "kp_pct_per_K": kp, "ti_s": ti, "bias": val(f"pid_{z}_bias"),
            "parked": parked, "label": S.ZONE_LABEL[z],
            "nge_V": val(f"nge_ch{ch}_voltage"), "nge_A": val(f"nge_ch{ch}_current"),
            "nge_mode": (flat.get(f"nge_ch{ch}_mode") or {}).get("value"), "rail_on": rail}
    lv = val("level_cryostat_probe")
    m["ln2"] = {
        "probe_V": lv,
        "frac": None if lv is None else min(1.0, max(0.0, (lv - S.PROBE_EMPTY_V) / (S.PROBE_FULL_V - S.PROBE_EMPTY_V))),
        "xv3": (flat.get("valve_cryostat") or {}).get("value"),
        "xv3_desired": (flat.get("valve_cryostat_desired") or {}).get("value"),
        "auto_open": (flat.get("valve_cryostat_auto_open") or {}).get("value"),
        "auto_close": (flat.get("valve_cryostat_auto_close") or {}).get("value")}
    m["gradient_mode"] = (flat.get("gradient_mode") or {}).get("value")
    m["interlock"] = {"ok": (flat.get("interlocks_ok") or {}).get("value"),
                      "pv_tripped": (flat.get("pv_interlock_tripped") or {}).get("value")}
    # the cube's pressure is Setra #4 only: Setra #1 (p_xe_cube) reads the
    # ballast since 12-21, so no cube pressure rather than the wrong one
    m["pressure_mbar"] = val("p_chamber_setra4")
    return m


class LiveTwin:
    """See the module docstring. ``registers()`` returns the register matrix."""

    def __init__(self, registers: Callable[[], dict], every_s: float = EVERY_S,
                 clock: Callable[[], float] = time.time):
        self.registers_fn = registers
        self.every_s = every_s
        self.clock = clock
        self.lock = threading.RLock()
        self.sim: Optional[S.ThermalSim] = None
        self.rows: "collections.deque" = collections.deque(maxlen=int(KEEP_S / every_s) + 1)
        self.t_last: Optional[float] = None
        self.synced_at: Optional[float] = None
        self.sync_why = ""
        self.meas: dict = {}
        self.status: dict = {"ok": False, "error": "not read yet"}
        self.error = ""
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._want_sync = False
        self._settle_cache: Tuple[float, tuple, Optional[dict]] = (0.0, (), None)

    # ------------------------------------------------------------------ the loop
    def start(self) -> None:
        if self._thread is not None:
            return
        self._stop.clear()

        def loop():
            while not self._stop.is_set():
                try:
                    self.tick()
                except Exception as exc:              # noqa: BLE001 - a sampler must never die
                    self.error = f"{type(exc).__name__}: {exc}"
                self._stop.wait(self.every_s)

        self._thread = threading.Thread(target=loop, name="thermal-twin", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=self.every_s + 5)

    def read(self) -> Tuple[Dict[str, dict], dict]:
        try:
            regs = self.registers_fn() or {}
        except Exception as exc:                      # noqa: BLE001 - reported, not raised
            return {}, {"ok": False, "error": f"cannot read the registers: {exc}"}
        status = dict(regs.get("slow") or {})
        status.setdefault("ok", bool(regs.get("groups")))
        return flatten(regs), status

    def resync(self, why: str = "asked for") -> None:
        with self.lock:
            self._want_sync = True
            self.sync_why = why

    def _init_sim(self, m: dict, now: float, why: str) -> None:
        avg = m.get("sensors_avg") or {}
        tree = avg.get(TREE_REG) if avg.get(TREE_REG) is not None else m["sensors"].get(TREE_REG)
        walls = {z: avg.get(WALL_REG[z]) if avg.get(WALL_REG[z]) is not None else m["sensors"].get(WALL_REG[z])
                 for z in S.ZONES}
        sim = S.ThermalSim("held", tree if tree is not None else 295.0)
        for z in S.ZONES:
            sim.zones[z].mode = "external"
            sim.zones[z].watts_ext = m["zones"][z]["W"] or 0.0
        have = {z: v for z, v in walls.items() if v is not None}
        if len(have) == 3:
            try:
                sim.settle_to(have)
                if not np.all((sim.T > 30) & (sim.T < 420)):
                    raise ValueError("no sensible steady state")
            except Exception:                      # noqa: BLE001 - fall back to a uniform start
                sim.set_uniform(float(np.mean(list(have.values()))))
        else:
            sim.set_uniform(tree if tree is not None else 295.0)
        for z in S.ZONES:                          # settle_to set outputs; the twin uses watts
            sim.zones[z].mode = "external"
        self.sim = sim
        self.synced_at = now
        self.sync_why = why
        self.t_last = now

    def tick(self) -> None:
        flat, status = self.read()
        now = self.clock()
        m = measure(flat) if flat else {}
        with self.lock:
            self.status = status
            if not flat:
                return
            self.meas = m
            tree = m["sensors"].get(TREE_REG)
            if self.sim is None or self._want_sync:
                self._init_sim(m, now, "first reading" if self.sim is None else self.sync_why)
                self._want_sync = False
            elif self.t_last is not None and now - self.t_last > RESYNC_GAP_S:
                self._init_sim(m, now, f"no reading for {(now - self.t_last) / 60:.0f} min")
            else:
                dt = max(0.0, now - (self.t_last or now))
                if tree is not None:
                    self.sim.tree_K = tree
                for z in S.ZONES:
                    w = m["zones"][z]["W"]
                    if w is not None:
                        self.sim.zones[z].watts_ext = w
                if dt > 0:
                    self.sim.step(dt)
                self.t_last = now
            self.rows.append(self._row(now))
            self.error = ""

    def _row(self, now: float) -> dict:
        sim, m = self.sim, self.meas
        r = {"t": round(now, 1)}
        for k in S.SENSORS:
            v = sim.sensor(k)
            if v is not None:
                r["T:" + k] = round(v, 3)
        for k, v in (m.get("sensors") or {}).items():
            if v is not None:
                r["m:" + k] = round(v, 3)
        for z, zz in (m.get("zones") or {}).items():
            if zz.get("W") is not None:
                r["W:" + z] = round(zz["W"], 2)
            if zz.get("sp_true") is not None and not zz.get("parked"):
                r["sp:" + z] = round(zz["sp_true"], 3)
        lv = (m.get("ln2") or {}).get("frac")
        if lv is not None:
            r["LN2:frac"] = round(lv, 3)
        return r

    # ------------------------------------------------------------------ reading it
    def drift(self, minutes: float = 10.0) -> Dict[str, Optional[float]]:
        """Model minus RTD, averaged over the last few minutes (true kelvin)."""
        with self.lock:
            rows = list(self.rows)
        if not rows:
            return {}
        t0 = rows[-1]["t"] - minutes * 60
        out = {}
        for k in ("t_cube_top", "t_cube_bottom", "t_cube_nozzle", "t_top_clamp"):
            d = [r["T:" + k] - r["m:" + k] for r in rows if r["t"] >= t0 and "m:" + k in r and "T:" + k in r]
            out[k] = (sum(d) / len(d)) if d else None
        return out

    def tree_slope(self, minutes: float = 30.0) -> Optional[float]:
        """RTD4's slope over the last half hour [K/s], or None."""
        with self.lock:
            rows = [r for r in self.rows if "m:" + TREE_REG in r]
        if len(rows) < 10:
            return None
        t0 = rows[-1]["t"] - minutes * 60
        rows = [r for r in rows if r["t"] >= t0]
        if len(rows) < 10:
            return None
        t = np.array([r["t"] for r in rows])
        y = np.array([r["m:" + TREE_REG] for r in rows])
        return float(np.polyfit(t - t[0], y, 1)[0])

    def history(self, since: float = 0.0, max_rows: int = 3000) -> List[dict]:
        with self.lock:
            rows = [r for r in self.rows if r["t"] > since]
        if len(rows) > max_rows:
            step = math.ceil(len(rows) / max_rows)
            rows = rows[::step] + ([rows[-1]] if (len(rows) - 1) % step else [])
        return rows

    def _sim_with_pid(self, base: S.ThermalSim) -> S.ThermalSim:
        """A copy whose zones run the PLC's PI as the registers say: mode, setpoint, gains and
        the present output (bumpless)."""
        c = base.clone()
        zm = (self.meas or {}).get("zones") or {}
        for z in S.ZONES:
            zz = zm.get(z) or {}
            zone = c.zones[z]
            zone.kp, zone.ti = zz.get("kp_pct_per_K") or zone.kp, zz.get("ti_s") or zone.ti
            mode = zz.get("mode") or "auto"
            zone.out = zz.get("out") if zz.get("out") is not None else \
                100.0 * base.zones[z].watts() / zone.full_w
            if zz.get("rail_on") is False:
                zone.mode, zone.out = "off", 0.0
            elif mode == "auto":
                zone.mode = "auto"
                zone.sp_raw = zz.get("sp_raw") if zz.get("sp_raw") is not None else 3.0
                zone.bumpless(c.pv_raw(z))
            elif mode == "manual":
                zone.mode = "manual"
            else:
                zone.mode, zone.out = "off", 0.0
        return c

    def settle(self, sp_raw: Optional[Dict[str, float]] = None) -> Optional[dict]:
        """Where it settles with the tree where it is, the registers' modes and these setpoints
        (default: the registers'). Cached for 20 s per setpoint set."""
        with self.lock:
            if self.sim is None:
                return None
            zm = (self.meas or {}).get("zones") or {}
            sp = {z: (sp_raw or {}).get(z, (zm.get(z) or {}).get("sp_raw") or 3.0) for z in S.ZONES}
            modes = {}
            for z in S.ZONES:
                zz = zm.get(z) or {}
                if zz.get("rail_on") is False:
                    modes[z] = "off"
                elif sp_raw and z in sp_raw:
                    modes[z] = "auto"
                else:
                    modes[z] = zz.get("mode") or "auto"
            key = (tuple(round(sp[z], 3) for z in S.ZONES), tuple(modes[z] for z in S.ZONES),
                   round(self.sim.tree_K, 1))
            t, k0, res = self._settle_cache
            if res is not None and k0 == key and time.monotonic() - t < 20.0:
                return res
            manual = {z: (zm.get(z) or {}).get("W") or 0.0 for z in S.ZONES}
            res = S.settle(self.sim, sp, modes, manual)
            res["sp_raw"] = sp
            res["modes"] = modes
            self._settle_cache = (time.monotonic(), key, res)
            return res

    def forecast(self, actions: List[dict], horizon_s: float, tree=None) -> dict:
        """A what-if from the model's state now. actions: [{ref, value, at_min}] (sim.act refs;
        a setpoint is raw K, as the PLC takes it). tree: "hold" (default), "trend" (RTD4's last
        half hour, carried on), or a number (K)."""
        with self.lock:
            if self.sim is None:
                raise ValueError("the model has not read the rig yet")
            c = self._sim_with_pid(self.sim)
        return run_forecast(c, actions, horizon_s, tree, slope=self.tree_slope())

    def state(self, since: float = 0.0) -> dict:
        with self.lock:
            sim = self.sim
            out = {"utc": utc(), "slow": self.status, "error": self.error,
                   "meas": self.meas, "synced_at": self.synced_at, "sync_why": self.sync_why,
                   "rows": self.history(since)}
            if sim is not None:
                out["model"] = {"sensors": {k: sim.sensor(k) for k in S.SENSORS},
                                "nodes": sim.node_temps(), "budget": sim.budget(),
                                "tree_K": sim.tree_K, "t_s": sim.t}
        notes = []
        ms = (self.meas or {}).get("sensors") or {}
        if self.meas and ms.get(TREE_REG) is None and self.sim is not None:
            notes.append(f"RTD4 (the tree) has no reading: the model holds the tree at "
                         f"{self.sim.tree_K:.1f} K, so its walls mean little until it reads again.")
        for z in S.ZONES:
            if self.meas and ms.get(WALL_REG[z]) is None:
                notes.append(f"{WALL_REG[z]} has no reading.")
        out["notes"] = notes
        out["drift"] = self.drift()
        out["tree_slope_K_per_h"] = None if self.tree_slope() is None else self.tree_slope() * 3600
        return out


def run_forecast(c: S.ThermalSim, actions: List[dict], horizon_s: float, tree=None,
                 slope: Optional[float] = None) -> dict:
    """Run a prepared copy for horizon_s with the actions scheduled; summarise it."""
    horizon_s = float(min(max(horizon_s, 60.0), 48 * 3600.0))
    t0 = c.t
    notes = []
    if c.tree_mode == "held":
        tree0 = c.tree_K
        if tree == "trend" and slope is not None:
            rate = max(-0.05, min(0.05, slope))            # K/s, kept physical
            c.tree_K = tree0
            c._tree_rate = rate
            notes.append(f"tree carried on at {rate * 3600:+.1f} K/h (RTD4, last half hour)")
        elif isinstance(tree, (int, float)) and not isinstance(tree, bool):
            c.tree_K = float(tree)
            notes.append(f"tree held at {float(tree):.1f} K")
        else:
            notes.append(f"tree held at {tree0:.1f} K (where RTD4 reads now)")
    sched = []
    for a in actions or []:
        at = 60.0 * float(a.get("at_min") or 0.0)
        sched.append({"at_s": t0 + at, "ref": a["ref"], "value": a.get("value")})
    for a in sched:                                      # check them before running
        S.act(c.clone(), a["ref"], a["value"])
    c.schedule = sorted(c.schedule + sched, key=lambda a: a["at_s"])
    every = max(30.0, horizon_s / 400.0)
    rows = []
    ev0 = len(c.events)
    rate = getattr(c, "_tree_rate", None)
    end = t0 + horizon_s
    rows.append(_rel(c.record(), t0))
    while c.t < end - 1e-9:
        h = min(every, end - c.t)
        if rate is not None:
            c.tree_K = min(320.0, max(60.0, c.tree_K + rate * h))
        c.step(h)
        rows.append(_rel(c.record(), t0))
    keys = ["t_cube_top", "t_cube_bottom", "t_cube_nozzle", "t_top_clamp", "trap_lower", "trap_upper",
            "bottom_flange", "t_lnvessel_base"]
    last_act = max([a["at_s"] - t0 for a in sched], default=0.0)
    summary = {}
    for k in keys:
        ys = np.array([r.get("T:" + k) for r in rows if r.get("T:" + k) is not None], float)
        ts = np.array([r["t_s"] for r in rows if r.get("T:" + k) is not None], float)
        if not len(ys):
            continue
        y0 = float(ys[0])
        y_act = float(np.interp(last_act, ts, ys))
        fin = float(ys[-1])
        d = fin - y_act
        within = None
        if abs(d) > 0.05:
            after = ts >= last_act
            ok = np.abs(ys - fin) <= max(0.1, 0.05 * abs(d))
            # the first time after the last action from which it stays within the band
            idx = np.where(after & ~ok)[0]
            first = (idx[-1] + 1) if len(idx) else np.argmax(after)
            if first < len(ts):
                within = float(ts[first] - last_act)
        moving = float((ys[-1] - ys[-2]) / max(ts[-1] - ts[-2], 1) * 3600) if len(ys) > 1 else 0.0
        if abs(moving) > 0.1:                 # still drifting at the end: not settled within the run
            within = None
        summary[k] = {"start": y0, "end": fin, "change": fin - y0, "settled_s": within,
                      "still_moving_K_per_h": moving}
    events = [{"t_s": t - t0, "kind": k, "text": s} for t, k, s in c.events[ev0:]]
    W_end = {z: c.zones[z].watts() for z in S.ZONES}
    return {"horizon_s": horizon_s, "rows": rows, "summary": summary, "events": events,
            "heater_W_end": W_end, "notes": notes, "nodes_end": c.node_temps(),
            "assumed": [
                "the PLC's PI loops at the gains the registers give, scaled as fitted on the hold logs",
                "setpoints are raw RTD kelvin (the wall sits 0.26-0.51 K below them)",
                "heaters 28.9 W at 100 % (24 V / 36 W cartridges at 21.5 V)",
                "the PID reads its RTD (an empty PV expression on the rig would freeze it)"]}


def _rel(r: dict, t0: float) -> dict:
    r = dict(r)
    r["t_s"] = round(r["t_s"] - t0, 1)
    return r
