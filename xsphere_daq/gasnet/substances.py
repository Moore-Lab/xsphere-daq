"""Phase data for the gases the network moves: where they condense, and how far from ideal they are.

Each condensable gas has two saturation curves that meet at the triple point:

    liquid   triple point .. critical point
    solid    below the triple point: ln P linear in 1/T (constant sublimation enthalpy),
             anchored on the liquid curve at the triple point so the two curves meet

Above the critical temperature nothing condenses, at any pressure.

Xenon's liquid curve is the NIST Antoine fit used by ``saturation.py`` and ``xecell.py``
(fitted over 161.7-184.7 K). Above 184.7 K it continues as ln P linear in 1/T, through the
critical point. The solid uses L/R = 1900 K and the 161.405 K triple point, the values the
cell model fitted to this rig's frozen-cell pressures (docs/cell-model.md). That gives
2.0e-3 mbar at 77.3 K (the CRC tables give 1 Pa at 83 K; this curve gives 0.9 Pa there).

Krypton uses the krypton-sphere skill's curve, ln(P/1013) = -1124 (1/T - 1/119.73) K. Its
solid uses L/R = 1330 K, which gives ~2.3 mbar at 77.3 K: the krypton BET p0 of 1.6-1.8 Torr
(2.1-2.4 mbar). Argon is here for the collaborators' trap: Clausius-Clapeyron through the
triple point and the normal boiling point, which gives ~260 mbar at 77 K (the tables give
~270).

Non-ideal gas: a second virial coefficient from the Pitzer/Tsonopoulos corresponding-states
correlation, B(T) = (R Tc / Pc)(B0 + w B1). It matters for the backup bottle (Z ~0.72 for
xenon at 51 bar and 296 K) and a little near saturation (Z ~0.97 at 165 K and 1 bar).
Air is treated as an ideal gas that never condenses. (At 77 K nitrogen would condense near
1 atm; the model ignores that.)
"""

from __future__ import annotations

import math
from typing import Callable, Dict

R = 83.1446                  # mbar L / (mol K)
P_ATM = 1013.25              # mbar
T_LN2 = 77.3                 # K, liquid nitrogen at about 1 atm
# 1 sccm = 1 cm3/min of gas at 0 C and 1 atm, in mol/s
SCCM = 101325e-6 / (8.314462618 * 273.15) / 60.0


class Substance:
    """One gas: its saturation curve (liquid and solid) and second virial coefficient."""

    def __init__(self, name: str, symbol: str, tc: float, pc_mbar: float, tt: float,
                 omega: float, liquid: Callable[[float], float], l_sub_r: float,
                 molar_mass: float, liquid_density: float, source: str):
        self.name = name
        self.symbol = symbol
        self.tc = tc                    # K
        self.pc = pc_mbar               # mbar
        self.tt = tt                    # K
        self.omega = omega
        self._liquid = liquid           # mbar at T (tt <= T < tc)
        self.l_sub_r = l_sub_r          # K, solid: ln P = ln Pt - (L/R)(1/T - 1/Tt)
        self.molar_mass = molar_mass    # g/mol
        self.liquid_density = liquid_density  # g/cm3, for "how much liquid is that"
        self.source = source
        self.condensable = True
        self.pt = liquid(tt)            # triple-point pressure on the liquid curve, mbar

    def psat(self, t_k: float) -> float:
        """Pressure (mbar) of the vapour over condensed gas at t_k; inf above the critical point."""
        if t_k >= self.tc:
            return math.inf
        if t_k <= 0:
            return 0.0
        if t_k >= self.tt:
            return self._liquid(t_k)
        return self.pt * math.exp(-self.l_sub_r * (1.0 / t_k - 1.0 / self.tt))

    def tsat(self, p_mbar: float) -> float:
        """Temperature (K) at which condensed gas holds p_mbar of vapour."""
        if p_mbar <= 0:
            return 0.0
        if p_mbar < self.pt:
            return 1.0 / (1.0 / self.tt - math.log(p_mbar / self.pt) / self.l_sub_r)
        if p_mbar >= self.psat(self.tc - 1e-9):
            return self.tc
        lo, hi = self.tt, self.tc - 1e-9
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if self._liquid(mid) < p_mbar:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    def phase(self, t_k: float) -> str:
        """What condensed gas is at t_k: 'solid', 'liquid', or 'none' above the critical point."""
        if t_k >= self.tc:
            return "none"
        return "solid" if t_k < self.tt else "liquid"

    def b_virial(self, t_k: float) -> float:
        """Second virial coefficient (L/mol); negative, so the gas is denser than ideal."""
        tr = max(t_k, 1.0) / self.tc
        b0 = 0.083 - 0.422 / tr ** 1.6
        b1 = 0.139 - 0.172 / tr ** 4.2
        return R * self.tc / self.pc * (b0 + self.omega * b1)

    def liquid_ml(self, mol: float) -> float:
        """Volume (mL) that `mol` would take as liquid near its boiling point."""
        return mol * self.molar_mass / self.liquid_density

    def __repr__(self) -> str:
        return f"Substance({self.name})"


def _xenon_liquid(t: float) -> float:
    if t <= 184.7:
        return 1000.0 * 10.0 ** (3.80675 - 577.661 / (t - 13.0))
    p0 = 1000.0 * 10.0 ** (3.80675 - 577.661 / (184.7 - 13.0))
    b = math.log(58420.0 / p0) / (1.0 / 184.7 - 1.0 / 289.733)
    return p0 * math.exp(-b * (1.0 / t - 1.0 / 184.7))


def _cc(p_ref: float, t_ref: float, l_r: float) -> Callable[[float], float]:
    return lambda t: p_ref * math.exp(-l_r * (1.0 / t - 1.0 / t_ref))


XENON = Substance(
    "xenon", "Xe", tc=289.733, pc_mbar=58420.0, tt=161.405, omega=0.0, liquid=_xenon_liquid,
    l_sub_r=1900.0, molar_mass=131.293, liquid_density=2.94,
    source="liquid: NIST Antoine (Michels & Wassenaar 1950) to 184.7 K, then ln P vs 1/T to the "
           "critical point; solid: L/R 1900 K from the triple point (docs/cell-model.md)")

KRYPTON = Substance(
    "krypton", "Kr", tc=209.48, pc_mbar=55250.0, tt=115.775, omega=0.0,
    liquid=_cc(1013.0, 119.73, 1124.0), l_sub_r=1330.0, molar_mass=83.798, liquid_density=2.41,
    source="liquid: ln(P/1013) = -1124 (1/T - 1/119.73) (krypton-sphere skill); solid: L/R 1330 K")

ARGON = Substance(
    "argon", "Ar", tc=150.687, pc_mbar=48630.0, tt=83.806, omega=0.0,
    liquid=_cc(1013.25, 87.30, 808.6), l_sub_r=926.0, molar_mass=39.948, liquid_density=1.40,
    source="Clausius-Clapeyron through the triple point and the normal boiling point; solid L/R 926 K")

SUBSTANCES: Dict[str, Substance] = {s.name: s for s in (XENON, KRYPTON, ARGON)}
SUBSTANCES.update({s.symbol.lower(): s for s in (XENON, KRYPTON, ARGON)})


def get_substance(name: str) -> Substance:
    try:
        return SUBSTANCES[name.strip().lower()]
    except KeyError:
        raise ValueError(f"no phase data for {name!r}; have xenon, krypton, argon") from None
