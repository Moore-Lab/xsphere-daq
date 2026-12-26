"""The xenon cell as one model: how much xenon is where, and where the operating points sit (2026-11-05).

The cell is a closed system with a fixed inventory n. While any xenon is condensed, the pressure is pinned at the
saturation pressure of the coldest condensed xenon, and the gas fills the cube side (cold) plus whatever warm volume
is open (lines, the primary bottle, the ballast):

    n_gas = P * S / R,      S = V_cold / T_walls + V_warm / T_room  (+ 1 L / T_room for each open bottle)
    n_condensed = n - n_gas

So the pressure measures how much is condensed. With both bottles open, S is about 9.5 mL/K: 1 mmol more liquid
means 8.7 mbar less, and 1 K on the coldest liquid moves about 7 mmol between gas and liquid.

The three skills are three points on this curve:
  - a misting film: liquid between "none" and the amount that floods the nebulizer (drum modes). The flooding amount
    (~15 mmol) belongs to the nebulizer and the cell, not to the inventory, so the film's pressure follows the
    inventory and the valves: P_film = (n - n_flood) * R / S;
  - three phases: P = 817.7 mbar true, with enough condensed xenon to buffer the heat (its melting enthalpy);
  - a growing sphere: needs the film (mist), and loses to evaporation at K = 8 k dT / (rho L) (~94 um^2/s per K of
    superheat at the trap); with a fixed volume gained per burst it stalls at d* = 2 gain / (3 K tau).

The numbers that change with the rig live in cell_conditions.json, each with its source and when it expires.

    python -m xsphere_daq.xecell now              # one look at the live cell (read-only)
    python -m xsphere_daq.xecell now --secs 60    # ... with the pressure's slope and the gauge's freshness
    python -m xsphere_daq.xecell plan             # the operating points for every valve configuration
    python -m xsphere_daq.xecell plan --n 120     # ... if the inventory were 120 mmol
    python -m xsphere_daq.xecell inventory --all-gas 1256 --walls 173   # n from an all-gas reading
    python -m xsphere_daq.xecell growth --k 20    # stall size for another evaporation rate
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.request
from typing import Dict, Optional

from . import saturation

HERE = os.path.dirname(os.path.abspath(__file__))
CONDITIONS = os.path.join(HERE, "cell_conditions.json")
STATE_URL = "http://xbox-pi:8088/api/state"
SETRA4 = "xsphere/sensors/pressure/ghs/setra/4"

R = 0.0831446            # L bar / (mol K); n_mmol = P_mbar * S[L/K] / R
T_TP = 161.405           # K
P_TP = 817.7             # mbar true, the lab's 10-25 calibration point
LSUB_R = 1900.0          # K, solid: ln P linear in 1/T below the triple point
M_XE = 131.293           # g/mol
RHO_L = 2.94             # g/cm^3, liquid near 165 K
H_VAP = 12.64            # kJ/mol
H_FUS = 2.27             # kJ/mol
MARGIN_DT_K = 1.5        # walls above the coldest liquid, for the cold volume's temperature
SETRA_FLOOR_MBAR = 1.0   # the Setras bottom out around 1 mbar (Lucas 12-21); below it, the CCG (vac_ghs)


# ---------------------------------------------------------------- vapour curves

def _p_tp_curve() -> float:
    return saturation.psat_mbar(T_TP)


def psat(t_k: float) -> float:
    """Saturation pressure (mbar): the liquid's Antoine curve above the triple point, the solid's below."""
    if t_k >= T_TP:
        return saturation.psat_mbar(t_k)
    return _p_tp_curve() * math.exp(-LSUB_R * (1.0 / t_k - 1.0 / T_TP))


def tsat(p_mbar: float) -> float:
    """Temperature (K) of condensed xenon in equilibrium with p_mbar: liquid above the triple point, solid below."""
    if p_mbar >= _p_tp_curve():
        return saturation.tsat_k(p_mbar)
    return 1.0 / (1.0 / T_TP - math.log(p_mbar / _p_tp_curve()) / LSUB_R)


def dpsat_dt(t_k: float) -> float:
    """mbar per K along the curve."""
    if t_k >= T_TP:
        return saturation.dpsat_dt(t_k)
    return psat(t_k) * LSUB_R / t_k ** 2


# ---------------------------------------------------------------- conditions and volumes

def load(path: str = CONDITIONS) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def s_l_per_k(c: dict, bottle: bool, ballast: bool, t_walls: float, t_room: Optional[float] = None) -> float:
    """S = sum of V/T over the gas volume open to the cube (L/K)."""
    v, tr = c["volumes_l"], t_room or c["room_k"]
    s = v["cube_cold"] / t_walls + v["cube_warm"] / tr
    if bottle:
        s += v["bottle"] / tr
    if ballast:
        s += v["ballast"] / tr
    return s


def warm_volume_l(c: dict, bottle: bool, ballast: bool) -> float:
    v = c["volumes_l"]
    return v["cube_warm"] + (v["bottle"] if bottle else 0.0) + (v["ballast"] if ballast else 0.0)


def n_gas_mmol(p_mbar: float, s: float) -> float:
    return p_mbar * s / R


def mbar_per_mmol(s: float) -> float:
    return R / s


def _solve_p(n_gas: float, c: dict, bottle: bool, ballast: bool, t_room: Optional[float] = None) -> float:
    """The pressure at which n_gas mmol fills the open volume, with the walls MARGIN_DT_K above the coldest liquid."""
    p = 1000.0
    for _ in range(30):
        t_w = tsat(max(p, 1.0)) + MARGIN_DT_K
        p_new = n_gas * mbar_per_mmol(s_l_per_k(c, bottle, ballast, t_w, t_room))
        if abs(p_new - p) < 0.01:
            return p_new
        p = p_new
    return p


def valves_now(c: dict, st: Optional[dict]) -> Dict[str, bool]:
    """Which bottles are open: the conditions file's override, else the pneumatic's register."""
    out = {}
    for k, reg in (("bottle", "pneumatic_bottle"), ("ballast", "pneumatic_ballast")):
        want = c.get("valves", {}).get(k, "auto")
        if isinstance(want, bool):
            out[k] = want
        else:
            out[k] = bool((st or {}).get(reg, True))
    return out


# ---------------------------------------------------------------- operating points

def operating_points(c: dict, n_mmol: float, bottle: bool, ballast: bool,
                     t_room: Optional[float] = None, rtd_offset: Optional[float] = None,
                     n_flood: Optional[float] = None) -> dict:
    """Where the film, the triple point and the all-gas point sit with n_mmol in the open volume."""
    lim, film = c["limits"], c["film"]
    off = c["rtd_offset_k"]["bottom_raw"] if rtd_offset is None else rtd_offset
    tr = t_room or c["room_k"]
    n_flood = film["liquid_at_drum_mmol"] if n_flood is None else n_flood

    p_drum = _solve_p(n_mmol - n_flood, c, bottle, ballast, tr)           # the film's low edge (flooding)
    p_dry = _solve_p(n_mmol, c, bottle, ballast, tr)                       # all gas: the last liquid goes
    t_drum = tsat(p_drum)
    s_film = s_l_per_k(c, bottle, ballast, t_drum + MARGIN_DT_K, tr)
    s_tp = s_l_per_k(c, bottle, ballast, T_TP + MARGIN_DT_K, tr)
    cond_tp = n_mmol - n_gas_mmol(P_TP, s_tp)
    v_total = c["volumes_l"]["cube_cold"] + warm_volume_l(c, bottle, ballast)
    p_room = n_mmol * R / (v_total / tr)                                    # everything warmed to room temperature
    mpm = mbar_per_mmol(s_film)
    v_warm = warm_volume_l(c, bottle, ballast)
    room_mmol_per_k = p_drum * v_warm / (R * tr * tr)                       # gas leaving the warm volume per K

    out = {
        "n_mmol": n_mmol, "bottle": bottle, "ballast": ballast,
        "s_ml_per_k": round(s_film * 1e3, 3),
        "mbar_per_mmol": round(mpm, 2),
        "mmol_per_k": round(dpsat_dt(t_drum) * s_film / R, 2),
        "p_drum": round(p_drum, 1), "t_liquid_at_drum": round(t_drum, 2),
        "bottom_sp_at_drum": round(t_drum + off, 2),
        "p_dry": round(p_dry, 1), "t_liquid_at_dry": round(tsat(p_dry), 2),
        "film_window_k": round(tsat(p_dry) - t_drum, 2),
        "condensed_at_tp_mmol": round(cond_tp, 1),
        "tp_buffer_j": round(max(cond_tp, 0.0) * H_FUS, 0),
        "p_all_warm": round(p_room, 0),
        "film_drift_mbar_per_k_room": round(room_mmol_per_k * mpm, 2),
        "lxe_ml_at_drum": round(n_flood * M_XE / RHO_L / 1000.0, 2),
        "issues": [],
    }
    if p_drum < P_TP + lim["triple_margin_mbar"]:
        if p_dry < P_TP:
            out["issues"].append("no liquid film possible: all the xenon is gas before the triple point")
        else:
            out["issues"].append(f"the film sits within {lim['triple_margin_mbar']:.0f} mbar of the triple point: "
                                 "an over-cool freezes it")
    if p_drum > lim["chamber_guard_mbar"]:
        out["issues"].append(f"the film needs more than the {lim['chamber_guard_mbar']:.0f} mbar chamber guard")
    if p_room > lim["burst_disk_abs_mbar"]:
        out["issues"].append(f"warmed to room temperature it would reach {p_room:.0f} mbar: over the burst disk "
                             f"({lim['burst_disk_abs_mbar']:.0f} abs). Never warm up in this configuration")
    if cond_tp <= 0:
        out["issues"].append("no condensed xenon at the triple point: a three-phase hold is impossible")
    return out


def stranded_mmol(c: dict, p_mbar: float, bottle_shut: bool, ballast_shut: bool,
                   t_room: Optional[float] = None) -> float:
    """Xenon kept in the bottles that are shut at p_mbar (they are warm and hold gas only)."""
    v, tr = c["volumes_l"], t_room or c["room_k"]
    vol = (v["bottle"] if bottle_shut else 0.0) + (v["ballast"] if ballast_shut else 0.0)
    return p_mbar * vol / tr / R


def flood_mmol_today(c: dict, t_room: Optional[float] = None) -> float:
    """Liquid at the middle of today's mist band: the inventory minus the gas at that pressure, with the valves the
    conditions file pins (a bottle written as shut stays shut; 'auto' counts as open)."""
    f = c["film"]
    p = 0.5 * (f["band_lo"] + f["band_hi"])
    vv = c.get("valves", {})
    bottle, ballast = (vv.get(k) if isinstance(vv.get(k), bool) else True for k in ("bottle", "ballast"))
    return c["inventory_mmol"]["value"] - n_gas_mmol(p, s_l_per_k(c, bottle, ballast, tsat(p) + MARGIN_DT_K, t_room))


def inventory_range(c: dict, bottle: bool, ballast: bool, n_flood: float, t_room: Optional[float] = None) -> dict:
    """Inventories (mmol, all on the open side) for which this configuration gives a usable film."""
    lim, tr = c["limits"], t_room or c["room_k"]
    p_lo, p_hi = P_TP + lim["triple_margin_mbar"], lim["chamber_guard_mbar"]
    n_lo = n_flood + n_gas_mmol(p_lo, s_l_per_k(c, bottle, ballast, tsat(p_lo) + MARGIN_DT_K, tr))
    n_hi = n_flood + n_gas_mmol(p_hi, s_l_per_k(c, bottle, ballast, tsat(p_hi) + MARGIN_DT_K, tr))
    v_total = c["volumes_l"]["cube_cold"] + warm_volume_l(c, bottle, ballast)
    return {"n_lo": n_lo, "n_hi": n_hi, "n_disk": lim["burst_disk_abs_mbar"] * v_total / tr / R}


def inventory_from_all_gas(c: dict, p_mbar: float, t_walls: float, bottle: bool, ballast: bool,
                           t_room: Optional[float] = None) -> float:
    return n_gas_mmol(p_mbar, s_l_per_k(c, bottle, ballast, t_walls, t_room))


# ---------------------------------------------------------------- growth

def k_gas(t_k: float) -> float:
    """Thermal conductivity of xenon vapour (W/m/K): 5.65 mW/m/K at 300 K, ~T^0.88."""
    return 5.65e-3 * (t_k / 300.0) ** 0.88


def evap_um2_s_per_k(t_k: float = 167.0) -> float:
    """d(d^2)/dt per K of superheat for a heat-conduction-limited droplet in its own vapour: 8 k / (rho L)."""
    rho = RHO_L * 1000.0                       # kg/m^3
    lat = H_VAP * 1000.0 / (M_XE / 1000.0)     # J/kg
    return 8.0 * k_gas(t_k) / (rho * lat) * 1e12


def stall_um(gain_d3_um3: float, k_um2_s: float, cycle_s: float) -> float:
    """Size at which one burst's gain (a fixed volume, in d^3) equals one cycle's evaporation (1.5 K d tau)."""
    return 2.0 * gain_d3_um3 / (3.0 * k_um2_s * cycle_s)


# ---------------------------------------------------------------- live state (read-only)

def read_state(url: str = STATE_URL, timeout: float = 8.0) -> dict:
    with urllib.request.urlopen(url, timeout=timeout) as r:
        d = json.loads(r.read().decode("utf-8"))
    st = (d.get("snapshot") or {}).get("states") or {}
    out = {k: (v or {}).get("value") for k, v in st.items()}
    e4 = (d.get("state") or {}).get(SETRA4) or {}
    p4, ts4 = (e4.get("payload") or {}).get("value"), e4.get("ts")
    out["_p4_raw"] = p4
    out["_p4_ts"] = ts4 if isinstance(ts4, (int, float)) else None
    out["_p4_age"] = (time.time() - ts4) if isinstance(ts4, (int, float)) else None
    out["_mqtt"] = d.get("mqtt_connected")
    out["_snapshot_age"] = d.get("snapshot_age")
    out["_t"] = time.time()
    return out


def _f(x) -> Optional[float]:
    return float(x) if isinstance(x, (int, float)) else None


def ballast_line(c: dict, p1t: float, st: dict) -> str:
    """The ballast from Setra #1, or, below its floor, what the CCG says (Lucas 12-21: a manometer
    above ~1 mbar, the CCG below; the CCG sees the ballast through the open needle PV-2)."""
    head = "ballast (Setra #1, on it since 12-21): "
    if p1t >= SETRA_FLOOR_MBAR:
        nb = n_gas_mmol(p1t, c["volumes_l"]["ballast"] / c["room_k"])
        return head + f"{p1t:.1f} mbar true, ~{nb:.1f} mmol at room temperature"
    nmax = n_gas_mmol(SETRA_FLOOR_MBAR, c["volumes_l"]["ballast"] / c["room_k"])
    s = head + f"below ~{SETRA_FLOOR_MBAR:g} mbar (Setra #1 at its floor, {p1t:.2f}), under {nmax:.2f} mmol"
    vac = _f(st.get("vac_ghs"))
    if vac is not None and vac < 0.9:
        s += (f"; the CCG reads {vac:.2g} mbar, which is the ballast while AV-1, PV-2, XV-7 and AV-2 are open "
              f"(the gas page knows the hand valves)")
    return s


def assess(c: dict, st: dict, slope: Optional[float] = None, p4_ages=None) -> dict:
    """Read the live state against the model. Returns a dict with 'lines' for printing."""
    g = c["gauges"]
    p4 = _f(st.get("_p4_raw"))
    p4 = p4 * g["setra4_true_per_raw"] if p4 is not None else None
    # Setra #1 (p_xe_cube) reads the BALLAST since 2026-12-21 (Lucas moved it to a new cross between the ballast
    # pneumatic and BD3). Before that it sat on the lines by the pump pneumatic. It is never the cube.
    p1 = _f(st.get("p_xe_cube"))
    p1t = p1 * g["setra1_true_per_raw"] if p1 is not None else None
    age = st.get("_p4_age")
    walls = {z: _f(st.get(f"pid_{z}_pv")) for z in ("bottom", "top", "nozzle")}
    sps = {z: _f(st.get(f"pid_{z}_setpoint")) for z in ("bottom", "top", "nozzle")}
    outs = {z: _f(st.get(f"pid_{z}_output")) for z in ("bottom", "top", "nozzle")}
    tree = _f(st.get("t_lnvessel_base"))
    vv = valves_now(c, st)
    lines, warn = [], []

    if not st.get("_mqtt") or (st.get("_snapshot_age") or 0) > 30:
        warn.append(f"slow control may be frozen: mqtt {st.get('_mqtt')}, snapshot {st.get('_snapshot_age')} s old")
    use, src = p4, "Setra #4 true"
    if p4 is None or (age is not None and age > 45):
        warn.append((f"Setra #4 is {age:.0f} s old" if age is not None else "no Setra #4 reading")
                    + ": no cube pressure. Setra #1 reads the ballast since 12-21, so it cannot stand in")
        return {"lines": ["no cube pressure reading"], "warnings": warn}
    if use < g["setra4_useless_below_mbar"]:
        lines.append(f"P {use:.1f} mbar: near vacuum on the cube side (Setra #4 is useless below 30 mbar)")
        if p1t is not None:
            lines.append(ballast_line(c, p1t, st))
        return {"lines": lines, "warnings": warn, "ballast_mbar": p1t}

    ts = tsat(use)
    phase = "liquid" if use > P_TP + 1.5 else ("solid" if use < P_TP - 1.5 else "at the triple point")
    lines.append(f"P {use:.1f} mbar ({src}, age {age:.0f} s)" if age is not None else f"P {use:.1f} mbar ({src})")
    if slope is not None:
        lines[-1] += f"; slope {slope:+.2f} mbar/min"
    lines.append(f"coldest condensed xenon at {ts:.2f} K ({phase})")
    if phase == "at the triple point":
        lines[-1] += ": three phases only if flat within +/-0.5 mbar for a minute or more"
    offs = {z: (w - ts) for z, w in walls.items() if w is not None}
    lines.append("walls (PID PV, raw RTD) minus that: " + ", ".join(f"{z} {o:+.2f} K" for z, o in offs.items()) +
                 f"; setpoints {sps['top']}/{sps['bottom']}/{sps['nozzle']} (top/bottom/nozzle), outputs " +
                 "/".join(f"{outs[z]:.0f}" if outs[z] is not None else "?" for z in ("top", "bottom", "nozzle")) +
                 f" %, tree {tree} K")

    # inventory accounting
    n = c["inventory_mmol"]["value"]
    tw = walls["bottom"] or (ts + MARGIN_DT_K)
    s = s_l_per_k(c, vv["bottle"], vv["ballast"], tw)
    ng = n_gas_mmol(use, s)
    cond = n - ng
    unc = c["inventory_mmol"]["uncertainty"] + 0.04 * ng
    open_s = " + ".join(["cube side"] + [k for k in ("bottle", "ballast") if vv[k]])
    lines.append(f"gas {ng:.0f} mmol in {open_s} (S {s * 1e3:.2f} mL/K, {mbar_per_mmol(s):.1f} mbar/mmol); "
                 f"condensed {cond:+.0f} +/- {unc:.0f} mmol of the {n:.0f} mmol inventory "
                 f"(from {c['inventory_mmol']['date']})")
    if not (vv["bottle"] and vv["ballast"]):
        warn.append("a bottle is shut: 'condensed' counts the gas stranded behind it as liquid (about 46 mmol per "
                    "1 L bottle at 1130 mbar); judge the film by the pressure band, which stays where it was")
    # The ballast has its own gauge now (Setra #1): what is in it, and whether it is really joined to the cell.
    if p1t is not None:
        lines.append(ballast_line(c, p1t, st))
        joined = abs(p1t - use) <= max(5.0, 0.03 * use)
        if vv["ballast"] and not joined:
            warn.append(f"the inventory counts the ballast as open, but it reads {p1t:.0f} mbar against the cube's "
                        f"{use:.0f}: it is not joined to the cell (its pneumatic, the PV-2 needle or XV-7 shut). Set "
                        f"valves.ballast false in cell_conditions.json")
        elif not vv["ballast"] and joined and use > 50:
            lines.append("  it reads like the cube, so it may be open to the cell (cell_conditions.json counts it shut)")

    # film
    f = c["film"]
    out = {"p": use, "tsat": ts, "phase": phase, "condensed_mmol": cond, "valves": vv, "ballast_mbar": p1t}
    if phase == "liquid" and f.get("gauge") == "setra4_true" and src.startswith("Setra #4"):
        mpm = mbar_per_mmol(s)
        lo, hi = f["band_lo"], f["band_hi"]
        k = dpsat_dt(ts) * 0.9                       # mbar per K of bottom setpoint (10-31: 0.1 K -> +5.7 mbar)
        trend = ""
        if slope is not None:
            trend = " and falling: it floods soon" if slope < -0.3 else (
                " and rising: drums last until the band's top if it flooded" if slope > 0.3 else " and steady")
        if use < lo:
            ex = (lo - use) / mpm
            lines.append(f"FILM: flooded side, {lo - use:.1f} mbar under the band {lo:.0f}-{hi:.0f} "
                         f"({ex:.1f} mmol too much liquid): raise the bottom ~{(hi - use) / k:.2f} K, "
                         "or wait for the LN2 cycle's peak")
            out["film"] = "flooded"
        elif use < hi:
            lines.append(f"FILM: inside the band {lo:.0f}-{hi:.0f}{trend}; the history decides "
                         "(falling: mist until ~band bottom; rising after a flood: drums until ~band top)")
            out["film"] = "band"
        else:
            lines.append(f"FILM: mist side, {use - hi:.1f} mbar ({(use - hi) / mpm:.1f} mmol) above the band "
                         f"{lo:.0f}-{hi:.0f}{trend}")
            out["film"] = "mist"
        days = (time.time() - time.mktime(time.strptime(f["date"], "%Y-%m-%d"))) / 86400
        if days > 1:
            warn.append(f"the mist split is from {f['date']}: re-measure it today (nebcheck day) before trusting it")
    if p4_ages:
        n_old = sum(1 for a in p4_ages if a is not None and a > 15)
        lines.append(f"Setra #4 freshness over the sample: median {sorted(p4_ages)[len(p4_ages) // 2]:.1f} s, "
                     f"max {max(a for a in p4_ages if a is not None):.1f} s, >15 s in {n_old}/{len(p4_ages)}")
    # checks
    if st.get("pneumatic_pump"):
        warn.append("the pump pneumatic reads open: only the manual valve behind it keeps the xenon in")
    for z, o in outs.items():
        if o is not None and o >= 95:
            warn.append(f"{z} heater at {o:.0f} %: the pid_saturated interlock drops the arm after 300 s at 99 %")
    if walls["bottom"] is not None and all(walls[z] is not None and walls["bottom"] > walls[z]
                                           for z in ("top", "nozzle")):
        warn.append("the bottom is the warmest wall: liquid will distil off the nebulizer to colder walls")
    if st.get("valve_cryostat"):
        lines.append("XV3 (LN2 fill) is open")
    out.update({"lines": lines, "warnings": warn})
    return out


# ---------------------------------------------------------------- CLI

def _block(name: str, o: dict, extra: str = "") -> str:
    return (f"{name}{extra}\n"
            f"  {o['mbar_per_mmol']:5.1f} mbar/mmol; {o['mmol_per_k']:4.1f} mmol per K of the liquid; "
            f"room drift {o['film_drift_mbar_per_k_room']:+.1f} mbar per K of room\n"
            f"  film: floods below ~{o['p_drum']:.0f} mbar (liquid {o['t_liquid_at_drum']:.2f} K, bottom SP ~"
            f"{o['bottom_sp_at_drum']:.1f}); all gas at {o['p_dry']:.0f} ({o['t_liquid_at_dry']:.2f} K)\n"
            f"  triple point: {o['condensed_at_tp_mmol']:.0f} mmol condensed ({o['tp_buffer_j']:.0f} J to melt); "
            f"warmed to room temperature: {o['p_all_warm']:.0f} mbar"
            + "".join(f"\n  !! {i}" for i in o["issues"]))


def plan_text(c: dict, n: Optional[float] = None, rtd: Optional[float] = None, t_room: Optional[float] = None,
              p_shut: Optional[float] = None, st: Optional[dict] = None) -> str:
    """Three what-ifs: the cell as it is, shutting a bottle now, and a different inventory."""
    f = c["film"]
    n0 = c["inventory_mmol"]["value"]
    nf = flood_mmol_today(c, t_room)
    vv = valves_now(c, st)
    out = [f"inventory {n0:.0f} +/- {c['inventory_mmol']['uncertainty']:.0f} mmol ({n0 * M_XE / 1000:.1f} g, "
           f"{n0 * M_XE / RHO_L / 1000:.1f} mL if all liquid). Today's mist band {f['band_lo']:.0f}-{f['band_hi']:.0f}"
           f" ({f['date']}) means ~{nf:.0f} mmol of liquid floods the nebulizer. Pressures: Setra #4 true, mbar.", ""]
    out.append(_block("1. AS IT IS: " + ("every valve open" if vv["bottle"] and vv["ballast"] else
                                         f"bottle {'open' if vv['bottle'] else 'shut'}, "
                                         f"ballast {'open' if vv['ballast'] else 'shut'}"),
                      operating_points(c, n0, vv["bottle"], vv["ballast"], t_room, rtd, nf)))
    p = p_shut or f["band_hi"]
    out.append(f"\n2. SHUT A BOTTLE AT {p:.0f} mbar (it keeps its gas; the film's band stays where it is, "
               "the sensitivity and the warm-up limit change)")
    if not (vv["bottle"] and vv["ballast"]):
        out.append("  (a bottle is already shut: the inventory is the open side's, so these what-ifs do not apply)")
    for bs, ls, name in ((True, False, "bottle shut"), (False, True, "ballast shut"), (True, True, "both shut")):
        if not (vv["bottle"] and vv["ballast"]):
            break
        keep = stranded_mmol(c, p, bs, ls, t_room)
        try:
            o = operating_points(c, n0 - keep, not bs, not ls, t_room, rtd, nf)
        except ValueError:
            out.append(f"  {name}: {keep:.0f} mmol stays in it, which leaves too little on the cube side for a film")
            continue
        out.append(_block(f"  {name}", o, f": {keep:.0f} mmol stays in it, {n0 - keep:.0f} mmol on the cube side"))
    nn = n if n is not None else n0 - 20.0
    out.append(f"\n3. ANOTHER INVENTORY: {nn:.0f} mmol, every valve open (the flooding amount held at {nf:.0f} mmol)")
    out.append(_block("  every valve open", operating_points(c, nn, True, True, t_room, rtd, nf)))
    out.append("\nWHICH VALVES SUIT WHICH INVENTORY (all of it on the open side; film between the triple-point margin "
               "and the chamber guard; a warm-up stays under the burst disk below the last number)")
    for (bo, lo), name in (((True, True), "every valve open"), ((True, False), "one bottle shut"),
                           ((False, False), "both shut")):
        r = inventory_range(c, bo, lo, nf, t_room)
        out.append(f"  {name:17s} film for {r['n_lo']:.0f}-{r['n_hi']:.0f} mmol; warm-up safe below {r['n_disk']:.0f}")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.xecell", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_now = sub.add_parser("now", help="one look at the live cell (read-only)")
    p_now.add_argument("--secs", type=float, default=0, help="sample this long for the slope and freshness")
    p_now.add_argument("--json", action="store_true")
    p_plan = sub.add_parser("plan", help="the operating points as it is, with a bottle shut, and for another inventory")
    p_plan.add_argument("--n", type=float, help="the other inventory, mmol (default: 20 mmol less than now)")
    p_plan.add_argument("--p-shut", type=float, help="pressure at which a bottle is shut (default: the band's top)")
    p_plan.add_argument("--rtd-offset", type=float, help="bottom RTD minus liquid temperature, K")
    p_plan.add_argument("--room", type=float, help="room temperature, K")
    p_inv = sub.add_parser("inventory", help="inventory from an all-gas reading")
    p_inv.add_argument("--all-gas", type=float, required=True, help="Setra #4 true, mbar, with no liquid left")
    p_inv.add_argument("--walls", type=float, required=True, help="cube wall temperature, K")
    p_inv.add_argument("--bottle", choices=("open", "shut"), default="open")
    p_inv.add_argument("--ballast", choices=("open", "shut"), default="open")
    p_gr = sub.add_parser("growth", help="stall size and superheat from the growth numbers")
    p_gr.add_argument("--gain", type=float, help="d^3 gained per burst, um^3")
    p_gr.add_argument("--k", type=float, help="evaporation, um^2/s (positive)")
    p_gr.add_argument("--cycle", type=float, help="burst + gap, s")
    a = ap.parse_args(argv)
    c = load()

    if a.cmd == "now":
        st = read_state()
        slope, ages = None, None
        if a.secs > 0:
            t0, seen, ages = time.time(), {}, []
            while time.time() - t0 < a.secs:
                s = read_state()
                if s.get("_p4_raw") is not None and s.get("_p4_ts"):
                    seen[s["_p4_ts"]] = s["_p4_raw"] * c["gauges"]["setra4_true_per_raw"]
                ages.append(s.get("_p4_age"))
                time.sleep(2)
            ps = sorted(seen.items())                # one point per gauge message, at its own time
            if len(ps) >= 3:
                tt = [p[0] - ps[0][0] for p in ps]
                pp = [p[1] for p in ps]
                mt, mp = sum(tt) / len(tt), sum(pp) / len(pp)
                den = sum((x - mt) ** 2 for x in tt) or 1.0
                slope = 60.0 * sum((x - mt) * (y - mp) for x, y in zip(tt, pp)) / den
            st = s
        r = assess(c, st, slope, ages)
        if a.json:
            print(json.dumps({k: v for k, v in r.items()}, indent=1, default=str))
        else:
            print(time.strftime("%H:%M:%S"))
            for ln in r["lines"]:
                print(ln)
            for w in r.get("warnings", []):
                print("WARNING:", w)
        return 0

    if a.cmd == "plan":
        try:
            st = read_state()
        except Exception:
            st = None
        print(plan_text(c, a.n, a.rtd_offset, a.room, a.p_shut, st))
        return 0

    if a.cmd == "inventory":
        n = inventory_from_all_gas(c, a.all_gas, a.walls, a.bottle == "open", a.ballast == "open")
        print(f"{n:.1f} mmol ({n * M_XE / 1000:.2f} g) with the bottle {a.bottle} and the ballast {a.ballast}")
        return 0

    if a.cmd == "growth":
        gcfg = c["growth"]
        gain = a.gain or gcfg["gain_d3_um3"]
        k = a.k or gcfg["evap_um2_s"]
        cyc = a.cycle or gcfg["cycle_s"]
        per_k = evap_um2_s_per_k()
        print(f"evaporation {k:.1f} um^2/s = {k / per_k:.2f} K of superheat at the trap "
              f"({per_k:.0f} um^2/s per K, heat conduction through the vapour)")
        print(f"stall d* = 2 x {gain:.0f} / (3 x {k:.1f} x {cyc:.1f}) = {stall_um(gain, k, cyc):.0f} um")
        print("to grow bigger: more gain per cycle (mist, burst), a shorter cycle, or less superheat; "
              "d* goes as gain / (K tau)")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
