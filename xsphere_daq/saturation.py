"""Vapour saturation of the trap gas: the number a droplet lives or dies by.

First question: can there be liquid at all? Xenon is liquid only between its
triple point (161.4 K, 816 mbar) and its critical point (289.7 K, 58.4 bar).
A cube below 816 mbar holds only vapour (or frost on a wall under 161.4 K),
and a cube whose coldest wall is above 289.7 K holds no liquid at any
pressure. Either way there is nothing to nebulize and no droplet to keep, and
"superheat" is meaningless, so ``assess`` says so instead of reporting one
(regime ``no_liquid``).

When liquid is possible, the question becomes saturation. A liquid droplet
keeps its mass only while the vapour around it is saturated at the droplet's
own temperature, P >= P_sat(T). Below that it evaporates, which is the "mist
falls and disappears" seen on the cameras. Equivalently, every place the
droplet can be must sit at or below the dew point T_sat(P) of the gas it is in.

The catch is that a closed cell cannot be supersaturated anywhere for long: the
coldest wall condenses vapour until the pressure falls to P_sat(T_coldest). So
"saturated everywhere" means *isothermal at T_sat(P)*: any wall warmer than
that leaves the gas near it undersaturated, and any colder one pulls the
pressure down (and, under 161.4 K, freezes xenon onto itself). That is why the
wall-temperature spread matters as much as the absolute temperature, and why
the panel reports, per wall:

    superheat_k = T_wall - T_sat(P)     (> 0: undersaturated there, droplets shrink)
    ratio       = P / P_sat(T_wall)     (< 1: the same thing as a ratio)

How far to trust it: dP_sat/dT is about 58 mbar/K near 165 K, so a 10 mbar
pressure error moves T_sat by ~0.2 K, and an RTD calibration error of a few
tenths of a kelvin matters as much. A superheat inside about +/-0.5 K is
"close to saturated", not a verdict. The mist's lifetime on the cameras is the
measurement that decides; this is the map for where to look.

Xenon is from the NIST WebBook (Antoine fit to Michels & Wassenaar 1950, valid
161.70-184.70 K): log10(P/bar) = A - B / (T + C). It reproduces the normal
boiling point (165.02 K) and the triple point (161.38 K, 0.816 bar) within
0.6 %. A dew point outside the fit range is reported, flagged as extrapolated.
"""

from __future__ import annotations

import math
from typing import Dict, Optional

# log10(P / bar) = A - B / (T + C); T in K.
GASES = {
    "xenon": {
        "A": 3.80675, "B": 577.661, "C": -13.0,
        "valid_k": (161.70, 184.70),
        "triple_k": 161.38, "triple_mbar": 816.0,
        "critical_k": 289.73, "critical_mbar": 58420.0,
        "source": "NIST WebBook, Antoine fit to Michels & Wassenaar (1950)",
    },
}


def _gas(gas: str) -> dict:
    try:
        return GASES[gas]
    except KeyError:
        raise ValueError(f"no vapour-pressure data for {gas!r} "
                         f"(have: {', '.join(GASES)})") from None


def psat_mbar(t_k: float, gas: str = "xenon") -> float:
    """Saturated vapour pressure (mbar) over the liquid at ``t_k`` kelvin."""
    g = _gas(gas)
    return 1000.0 * 10.0 ** (g["A"] - g["B"] / (t_k + g["C"]))


def tsat_k(p_mbar: float, gas: str = "xenon") -> float:
    """Dew point (K): the temperature at which ``p_mbar`` of vapour is saturated.

    Pure curve arithmetic: below the triple-point pressure the answer is an
    extrapolation with no liquid behind it. ``assess`` is what says so."""
    if not p_mbar or p_mbar <= 0:
        raise ValueError("pressure must be positive")
    g = _gas(gas)
    return g["B"] / (g["A"] - math.log10(p_mbar / 1000.0)) - g["C"]


def dpsat_dt(t_k: float, gas: str = "xenon") -> float:
    """Slope of the vapour-pressure curve (mbar/K) — the pressure-to-kelvin lever."""
    g = _gas(gas)
    return psat_mbar(t_k, gas) * math.log(10) * g["B"] / (t_k + g["C"]) ** 2


def assess(p_mbar: Optional[float], walls: Dict[str, Optional[float]],
           gas: str = "xenon") -> dict:
    """Saturation picture for one pressure and a set of wall temperatures.

    ``walls`` maps a name (top, bottom, nozzle, ...) to kelvin; missing values
    (None) are reported as such rather than guessed. Never raises: a missing
    pressure returns ``ok: False`` with the reason, because this feeds a
    status display and a run's records, neither of which may fall over.

    ``regime`` is ``no_liquid`` (P below the triple point, or the coldest wall
    above the critical temperature: superheat and P/P_sat are then None,
    because they would describe a liquid that cannot exist) or ``liquid``.
    """
    g = _gas(gas)
    out: dict = {"gas": gas, "p_mbar": p_mbar, "ok": False, "walls": {}}
    if p_mbar is None or not (p_mbar > 0):
        out["reason"] = "no pressure reading"
        return out
    ts = tsat_k(p_mbar, gas)
    temps = {k: v for k, v in walls.items() if v is not None}
    below_triple = p_mbar < g["triple_mbar"]
    coldest_t = min(temps.values()) if temps else None
    above_critical = coldest_t is not None and coldest_t >= g["critical_k"]
    liquid = not below_triple and not above_critical
    out.update({
        "ok": True,
        "regime": "liquid" if liquid else "no_liquid",
        "liquid_possible": liquid,
        "below_triple": below_triple,
        "above_critical": above_critical,
        "tsat_k": round(ts, 3) if liquid else None,
        "dpsat_dt_mbar_per_k": round(dpsat_dt(ts, gas), 1) if liquid else None,
        "in_fit_range": g["valid_k"][0] <= ts <= g["valid_k"][1],
        "freezing": sorted(k for k, t in temps.items() if t < g["triple_k"]),
    })
    for name, t in walls.items():
        if t is None:
            out["walls"][name] = {"t_k": None}
        elif not liquid:
            out["walls"][name] = {"t_k": round(t, 3), "psat_mbar": None,
                                  "ratio": None, "superheat_k": None}
        else:
            try:
                ps = psat_mbar(t, gas)
                ratio = round(p_mbar / ps, 4)
            except (OverflowError, ZeroDivisionError):
                # A nonsense wall reading (near -C = 13 K the fit's denominator
                # vanishes). The plausibility flags report the reading itself.
                ps, ratio = None, None
            out["walls"][name] = {
                "t_k": round(t, 3),
                "psat_mbar": None if ps is None else round(ps, 1),
                "ratio": ratio,
                "superheat_k": round(t - ts, 3),
            }
    if temps:
        cold = min(temps, key=temps.get)
        warm = max(temps, key=temps.get)
        out.update({
            "coldest": cold, "warmest": warm,
            "spread_k": round(temps[warm] - temps[cold], 3),
            # The worst place for a droplet is the warmest wall's neighbourhood.
            "min_ratio": out["walls"][warm].get("ratio"),
            "max_superheat_k": out["walls"][warm].get("superheat_k"),
            "min_superheat_k": out["walls"][cold].get("superheat_k"),
        })
    out["summary"] = _summary(out, g, temps)
    return out


def _summary(a: dict, g: dict, temps: dict) -> str:
    p = a["p_mbar"]
    if not a["liquid_possible"]:
        why = []
        if a["above_critical"]:
            why.append(f"the walls ({min(temps.values()):.1f}-{max(temps.values()):.1f} K) "
                       f"are above xenon's critical temperature ({g['critical_k']:.1f} K)")
        if a["below_triple"]:
            why.append(f"{p:.1f} mbar is below xenon's triple-point pressure "
                       f"({g['triple_mbar']:.0f} mbar)")
        head = "no liquid xenon can exist: " + " and ".join(why)
        if a["above_critical"]:
            head += "; the cube is warm"
        elif a["freezing"]:
            head += f"; xenon can only freeze, on the {', '.join(a['freezing'])} wall(s)"
        return head + ". Nothing to nebulize, no droplet to keep."
    if not temps:
        return f"dew point {a['tsat_k']:.2f} K; no wall temperatures"
    lo, hi = a["min_superheat_k"], a["max_superheat_k"]
    note = "" if a["in_fit_range"] else \
        f" (dew point extrapolated beyond the {g['valid_k'][0]:.1f}-{g['valid_k'][1]:.1f} K fit)"
    frost = (f"; the {', '.join(a['freezing'])} wall(s) are below the {g['triple_k']:.1f} K "
             f"triple point, where xenon freezes" if a["freezing"] else "")
    if lo > 0.5:
        s = (f"undersaturated everywhere: every wall is {lo:.2f}-{hi:.2f} K above "
             f"the {a['tsat_k']:.2f} K dew point, so droplets evaporate")
    elif hi < -0.5:
        s = ("every wall is below the dew point: vapour condenses on the walls "
             "and the pressure should fall toward P_sat of the coldest wall")
    elif lo < -0.5:
        s = (f"the {a['coldest']} wall is below the dew point (condensing there) "
             f"while the {a['warmest']} wall is {hi:+.2f} K from it: the cell "
             f"cannot be saturated everywhere with a {a['spread_k']:.2f} K spread")
    elif hi > 0.5:
        s = (f"saturated only at the {a['coldest']} wall ({lo:+.2f} K from the "
             f"{a['tsat_k']:.2f} K dew point); the {a['warmest']} wall is {hi:.2f} K "
             f"above it, so droplets evaporate on that side")
    else:
        s = (f"near saturation: walls within {lo:+.2f}..{hi:+.2f} K of the "
             f"{a['tsat_k']:.2f} K dew point (inside the gauge/RTD uncertainty)")
    return s + frost + note
