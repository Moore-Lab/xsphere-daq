"""Vapour saturation of the trap gas: the number a droplet lives or dies by.

A liquid droplet in the cube keeps its mass only while the vapour around it is
saturated at the droplet's own temperature, P >= P_sat(T). Below that it
evaporates, which is the "mist falls and disappears" seen on the wide camera.
Equivalently, every place the droplet can be must sit at or below the dew point
T_sat(P) of the gas it is in.

The catch is that a closed cell cannot be supersaturated anywhere for long: the
coldest wall condenses vapour until the pressure falls to P_sat(T_coldest). So
"saturated everywhere" means *isothermal at T_sat(P)*: any wall warmer than
that leaves the gas near it undersaturated, and any colder one pulls the
pressure down. That is why the wall-temperature spread matters as much as the
absolute temperature, and why the panel reports, per wall:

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
0.6 %. Below the triple point xenon is solid, so T_sat is clamped there and
flagged.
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
    """Dew point (K): the temperature at which ``p_mbar`` of vapour is saturated."""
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
    """
    g = _gas(gas)
    out: dict = {"gas": gas, "p_mbar": p_mbar, "ok": False, "walls": {}}
    if p_mbar is None or not (p_mbar > 0):
        out["reason"] = "no pressure reading"
        return out
    ts = tsat_k(p_mbar, gas)
    out.update({
        "ok": True,
        "tsat_k": round(ts, 3),
        "dpsat_dt_mbar_per_k": round(dpsat_dt(ts, gas), 1),
        "below_triple": p_mbar < g["triple_mbar"],
        "in_fit_range": g["valid_k"][0] <= ts <= g["valid_k"][1],
    })
    temps = {k: v for k, v in walls.items() if v is not None}
    for name, t in walls.items():
        if t is None:
            out["walls"][name] = {"t_k": None}
            continue
        ps = psat_mbar(t, gas)
        out["walls"][name] = {
            "t_k": round(t, 3),
            "psat_mbar": round(ps, 1),
            "ratio": round(p_mbar / ps, 4),
            "superheat_k": round(t - ts, 3),
        }
    if temps:
        cold = min(temps, key=temps.get)
        warm = max(temps, key=temps.get)
        out.update({
            "coldest": cold, "warmest": warm,
            "spread_k": round(temps[warm] - temps[cold], 3),
            # The worst place for a droplet is the warmest wall's neighbourhood.
            "min_ratio": out["walls"][warm]["ratio"],
            "max_superheat_k": out["walls"][warm]["superheat_k"],
            "min_superheat_k": out["walls"][cold]["superheat_k"],
        })
        out["summary"] = _summary(out)
    return out


def _summary(a: dict) -> str:
    lo, hi = a["min_superheat_k"], a["max_superheat_k"]
    if lo > 0.5:
        return (f"undersaturated everywhere: every wall is {lo:.2f}-{hi:.2f} K above "
                f"the {a['tsat_k']:.2f} K dew point, so droplets evaporate")
    if hi < -0.5:
        return ("every wall is below the dew point: vapour condenses on the walls "
                "and the pressure should fall toward P_sat of the coldest wall")
    if lo < -0.5:
        return (f"the {a['coldest']} wall is below the dew point (condensing there) "
                f"while the {a['warmest']} wall is {hi:+.2f} K from it: the cell "
                f"cannot be saturated everywhere with a {a['spread_k']:.2f} K spread")
    if hi > 0.5:
        return (f"saturated only at the {a['coldest']} wall ({lo:+.2f} K from the "
                f"{a['tsat_k']:.2f} K dew point); the {a['warmest']} wall is {hi:.2f} K "
                f"above it, so droplets evaporate on that side")
    return (f"near saturation: walls within {lo:+.2f}..{hi:+.2f} K of the "
            f"{a['tsat_k']:.2f} K dew point (inside the gauge/RTD uncertainty)")
