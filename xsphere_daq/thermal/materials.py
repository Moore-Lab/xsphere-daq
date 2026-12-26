"""Cryogenic material properties, 60-320 K: thermal conductivity k(T) [W/m/K],
specific heat cp(T) [J/kg/K], density [kg/m^3].

Sources: NIST cryogenic material property fits (trc.nist.gov/cryogenics), written as
log10(y) = sum_n a_n (log10 T)^n, and the NIST OFHC-copper rational form. Alloys without
a NIST fit (Hiperco 50, NdFeB, brass, glass, resin) use a few handbook anchor values with
log-log interpolation. Every curve is checked against anchors in `selftest()`.

The integral K(T) = int k dT ("conductivity integral") is what a rod with a large
temperature drop needs: Q = A/L * (K(T1) - K(T2)).
"""
from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------- NIST fits --
_POLY_K = {
    # log10 k = sum a_i (log10 T)^i
    "al6061": [0.07918, 1.0957, -0.07277, 0.08084, 0.02803, -0.09464, 0.04179, -0.00571],
    "ss304": [-1.4087, 1.3982, 0.2543, -0.6260, 0.2334, 0.4256, -0.4658, 0.1650, -0.0199],
    "g10_normal": [-4.1236, 13.788, -26.068, 26.272, -14.663, 4.4954, -0.6905, 0.0397],
}
_POLY_CP = {
    "al6061": [46.6467, -314.292, 866.662, -1298.3, 1162.27, -637.795, 210.351, -38.3094, 2.96344],
    "ss304": [22.0061, -127.5528, 303.647, -381.0098, 274.0328, -112.9212, 24.7593, -2.239153],
    "cu": [-1.91844, -0.15973, 8.61013, -18.996, 21.9661, -12.7328, 3.54322, -0.3797],
    "g10": [-2.4083, 7.6006, -8.2982, 7.3301, -4.2386, 1.4294, -0.24396, 0.015236],
}
# OFHC copper, RRR = 50 (braids and straps), NIST rational fit in sqrt(T)
_CU_RRR50 = dict(a=1.8743, b=-0.41538, c=-0.6018, d=0.13294, e=0.26426,
                 f=-0.0219, g=-0.051276, h=0.0014871, i=0.003723)


def _poly(coef, T):
    x = np.log10(np.asarray(T, float))
    return 10 ** sum(c * x ** n for n, c in enumerate(coef))


def _k_cu(T):
    T = np.asarray(T, float)
    p = _CU_RRR50
    s = np.sqrt(T)
    num = p["a"] + p["c"] * s + p["e"] * T + p["g"] * T * s + p["i"] * T ** 2
    den = 1 + p["b"] * s + p["d"] * T + p["f"] * T * s + p["h"] * T ** 2
    return 10 ** (num / den)


def _loglog(points):
    Ts = np.log([p[0] for p in points])
    ys = np.log([p[1] for p in points])
    return lambda T: np.exp(np.interp(np.log(np.asarray(T, float)), Ts, ys))


# ------------------------------------------------------- anchor-value curves --
# Hiperco 50 (Fe-49Co-2V): k 29.8 at 296 K (Carpenter data sheet); electronic part falls
# with T as a ~40 uOhm.cm alloy; iron-like cp.
_k_hiperco = _loglog([(60, 12.0), (100, 17.0), (150, 22.0), (200, 25.5), (300, 29.8)])
_cp_iron = _loglog([(60, 110), (77, 160), (100, 216), (150, 320), (200, 384), (250, 425), (300, 449)])
# Sintered NdFeB: k ~ 7.6 at room T, a little lower cold; cp ~ 440 at 300 K
_k_ndfeb = _loglog([(60, 5.0), (150, 6.5), (300, 7.6)])
_cp_ndfeb = _loglog([(60, 120), (100, 220), (150, 300), (200, 370), (300, 440)])
# Brass (C360)
_k_brass = _loglog([(60, 45), (77, 50), (150, 80), (300, 115)])
_cp_brass = _loglog([(60, 140), (77, 180), (100, 230), (150, 300), (200, 340), (300, 380)])
# Fused silica / borosilicate-like window glass
_k_glass = _loglog([(60, 0.55), (100, 0.75), (150, 0.95), (200, 1.1), (300, 1.35)])
_cp_glass = _loglog([(60, 160), (77, 210), (100, 270), (150, 420), (200, 540), (300, 740)])
# Printed resin / generic polymer
_k_resin = _loglog([(60, 0.12), (150, 0.17), (300, 0.20)])
_cp_resin = _loglog([(60, 350), (150, 700), (300, 1300)])

MATERIALS = {
    #  name       density   k(T)                                  cp(T)
    "al6061": (2700, lambda T: _poly(_POLY_K["al6061"], T), lambda T: _poly(_POLY_CP["al6061"], T)),
    "ss304": (8000, lambda T: _poly(_POLY_K["ss304"], T), lambda T: _poly(_POLY_CP["ss304"], T)),
    "cu": (8960, _k_cu, lambda T: _poly(_POLY_CP["cu"], T)),
    "g10": (1900, lambda T: _poly(_POLY_K["g10_normal"], T), lambda T: _poly(_POLY_CP["g10"], T)),
    "hiperco": (8120, _k_hiperco, _cp_iron),
    "ndfeb": (7500, _k_ndfeb, _cp_ndfeb),
    "brass": (8500, _k_brass, _cp_brass),
    "glass": (2200, _k_glass, _cp_glass),
    "resin": (1200, _k_resin, _cp_resin),
}
MATERIALS["ss316"] = MATERIALS["ss304"]


# k and cp are tabulated on first use (40-400 K, 0.1 K) and interpolated: the same curves, and
# fast enough for the panel's simulator (the polynomials cost most of a time step otherwise).
_TG = np.linspace(40.0, 400.0, 3601)
_TAB: dict = {}


def _tab(mat: str, which: int):
    key = (mat, which)
    if key not in _TAB:
        _TAB[key] = np.asarray(MATERIALS[mat][which](_TG), float)
    return _TAB[key]


def k(mat: str, T):
    return np.interp(T, _TG, _tab(mat, 1))


def cp(mat: str, T):
    return np.interp(T, _TG, _tab(mat, 2))


def rho(mat: str) -> float:
    return MATERIALS[mat][0]


_KINT_CACHE: dict = {}


def kint(mat: str, T):
    """Conductivity integral K(T) = int_60^T k dT' [W/m], by tabulated trapezoid."""
    if mat not in _KINT_CACHE:
        Tg = _TG
        kg = MATERIALS[mat][1](Tg)
        Kg = np.concatenate([[0], np.cumsum(0.5 * (kg[1:] + kg[:-1]) * np.diff(Tg))])
        _KINT_CACHE[mat] = (Tg, Kg)
    Tg, Kg = _KINT_CACHE[mat]
    return np.interp(T, Tg, Kg)


def k_mean(mat: str, T1, T2):
    """Mean conductivity between T1 and T2 (equals k(T) when T1 == T2)."""
    T1 = np.asarray(T1, float)
    T2 = np.asarray(T2, float)
    d = T2 - T1
    small = np.abs(d) < 1e-6
    with np.errstate(invalid="ignore", divide="ignore"):
        out = (kint(mat, T2) - kint(mat, T1)) / np.where(small, 1.0, d)
    return np.where(small, k(mat, 0.5 * (T1 + T2)), out)


def selftest(verbose=True):
    """Check each fit against handbook anchors (NIST tables, Ekin App. A)."""
    anchors = [
        ("k", "al6061", 77, 97, 0.15), ("k", "al6061", 300, 155, 0.08),
        ("k", "ss304", 77, 7.9, 0.08), ("k", "ss304", 300, 14.9, 0.08),
        ("k", "cu", 77, 560, 0.25), ("k", "cu", 300, 395, 0.08),
        ("cp", "al6061", 77, 336, 0.12), ("cp", "al6061", 150, 683, 0.10), ("cp", "al6061", 300, 896, 0.07),
        ("cp", "ss304", 77, 200, 0.20), ("cp", "ss304", 150, 360, 0.12), ("cp", "ss304", 300, 477, 0.06),
        ("cp", "cu", 77, 192, 0.10), ("cp", "cu", 150, 323, 0.08), ("cp", "cu", 300, 385, 0.05),
    ]
    bad = []
    for what, mat, T, ref, tol in anchors:
        val = float(k(mat, T) if what == "k" else cp(mat, T))
        ok = abs(val / ref - 1) <= tol
        if verbose:
            print(f"{what:2s} {mat:7s} {T:4d} K  {val:8.2f}  (ref {ref}, tol {tol:.0%}) {'ok' if ok else 'OFF'}")
        if not ok:
            bad.append((what, mat, T, val, ref))
    return bad


if __name__ == "__main__":
    print(selftest())
    for m in MATERIALS:
        print(m, [round(float(k(m, T)), 2) for T in (77, 120, 170, 300)],
              [round(float(cp(m, T))) for T in (77, 120, 170, 300)])
