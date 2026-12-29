"""The trap's dipole model: field of 1,940 point dipoles, a xenon drop of finite size, its rest place and frequencies.

The field sums and the drop come from magnetism-suite (package ``magsuite``, the submodule <repo>/magnetism-suite). Here is
what is only this trap's: the fitted dipoles, the fitted K and lean, the size and place corrections against the cameras, the
depth table of the field simulation (data/), and finding a size from measured frequencies. Lengths um, field T, frequency Hz."""
from __future__ import annotations

import json
import os
import sys
import threading

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")

_SUITE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "magnetism-suite")
if _SUITE not in sys.path:
    sys.path.insert(0, _SUITE)
try:
    import magsuite as ms                         # its sums run on one thread and let the panel's other threads run on
except ImportError as exc:
    raise ImportError(f"the trap model needs the magnetism-suite submodule, and it did not import ({exc}). "
                      "Run: git submodule update --init --checkout magnetism-suite") from exc


_SHARED = None
_SHARED_LOCK = threading.Lock()


def shared() -> "TrapModel":
    """one model per process: every panel (and every test panel) shares its field map, built once"""
    global _SHARED
    with _SHARED_LOCK:
        if _SHARED is None:
            _SHARED = TrapModel()
        return _SHARED


class TrapModel:
    def __init__(self, data=DATA):
        self.info = json.load(open(os.path.join(data, "model.json"), encoding="utf-8"))
        self.dipoles = ms.Dipoles.load(os.path.join(data, "dipoles_xenon.npz"))
        self.K = float(self.info["K_fit"]); self.lean = float(self.info["lean_deg"])
        self.depth = np.genfromtxt(os.path.join(data, "depth_xenon.csv"), delimiter=",", names=True)
        self._map = None; self._lock = threading.Lock()

    def field_map(self):
        """a local map of the dipole field around the drops (x -100..60, y -96..120, z -150..450 um, 4-5 um), built once"""
        with self._lock:
            if self._map is None:
                self._map = ms.FieldMap.from_source(self.dipoles, np.arange(-100, 61, 4.), np.arange(-96, 121, 4.), np.arange(-150, 451, 5.))
            return self._map

    # ---------------------------------------------------------------- one drop
    def rest(self, D, z=None, lean=None, start=(-13., -18., 50.)):
        """model diameter D (um); z None: free along the slot, else held at z by a push constant along z (the laser).
        Returns dict(x, y, z, fx, fy, fz, B) or None when nothing is stable."""
        M = self.field_map(); trap = ms.Trap(M, self.K, D, gravity=ms.gravity(self.lean if lean is None else lean))
        r = trap.rest((start[0], start[1], start[2] if z is None else z), hold="" if z is None else "z", h=(3., 3., 10.), maxstep=(8., 8., 25.),
                      tol=1e-4, itmax=80)              # a drop too large to be held wanders: give up on it soon
        if r is None or not r.stable: return None
        (x0, x1), (y0, y1), (z0, z1) = M.box()
        if not (x0 + D / 2 <= r.x <= x1 - D / 2 and y0 + D / 2 <= r.y <= y1 - D / 2 and z0 <= r.z <= z1): return None
        return dict(x=r.x, y=r.y, z=r.z, fx=r.fx, fy=r.fy, fz=r.fz, B=r.B)

    def depth_um(self, D, lean=None):
        """least rise (um of height) that takes a free drop out (field simulation, table in lean 2.3/2.49/3.0)"""
        lean = self.lean if lean is None else lean; t = self.depth; out = []
        for L in sorted(set(t["lean"])):
            m = np.abs(t["lean"] - L) < 1e-6; out.append((L, float(np.interp(D, t["D"][m], t["depth_um"][m], right=0.0))))
        Ls, ds = zip(*out); return float(np.interp(lean, Ls, ds))

    def predict(self, d_um, z_um=None, lean=None, measured=True):
        """a drop of diameter d (camera size when measured=True: the fit's size and place corrections are applied)"""
        sc = self.info["size_correction"]
        D = d_um * (1 + sc["Dsc"]) + sc["dD"] if measured else d_um
        z = None if z_um is None else (z_um * (1 + sc["zsc"]) + sc["dz"] if measured else z_um)
        r = self.rest(max(D, 0.0), z, lean)
        out = dict(d_um=d_um, model_D_um=D, held_at_z=z, lean_deg=self.lean if lean is None else lean, rest=r)
        if z is None: out["depth_um_of_height"] = self.depth_um(D, lean)
        return out

    def size_from_freqs(self, fx=None, fy=None, fz=None, z_um=None, measured=True, lean=None):
        """the diameter that fits measured frequencies best (any of fx, fy, fz), as a free drop or held at the measured
        place z. The model's mean offset against the data is taken out first (data_offset in model.json: +0.7 / +0.8 / +2.6 %)
        and the errors are its scatter against the data (size_sigma: 0.5 / 0.5 / 2.5 %). Below ~80 um f_x and f_y hardly change
        with size, so there they fix it only loosely: read d_range_um. Coarse 5 um steps, then 1 um round the best.
        measured=True: z is a strip place and the answer a camera size (the fit's corrections undone)."""
        off = self.info.get("data_offset", {})
        meas = {k: float(v) / (1 + float(off.get(k, 0.0))) for k, v in (("fx", fx), ("fy", fy), ("fz", fz)) if v}
        if not meas: raise ValueError("give at least one of fx, fy, fz")
        sc = self.info["size_correction"]; sig = {k: float(self.info.get("size_sigma", {}).get(k, .005)) for k in ("fx", "fy", "fz")}
        z = None if z_um is None else (z_um * (1 + sc["zsc"]) + sc["dz"] if measured else z_um)
        seen = {}

        def at(D, start):
            if D not in seen:
                r = self.rest(D, z, lean, start=start)
                seen[D] = (np.inf if r is None else sum(((r[k] - v) / (sig[k] * v)) ** 2 for k, v in meas.items()), r)
            return seen[D]
        start = (-13., -18., 50.)
        for D in np.arange(0., 171., 5.):
            chi, r = at(float(D), start)
            if r is not None: start = (r["x"], r["y"], r["z"])
        best = min(seen, key=lambda D: seen[D][0])
        if not np.isfinite(seen[best][0]): return None
        for D in np.arange(max(best - 5, 0), best + 5.1, 1.0):
            r0 = seen[best][1]; at(float(D), (r0["x"], r0["y"], r0["z"]))
        best = min(seen, key=lambda D: seen[D][0]); chi0, r0 = seen[best]
        ok = [D for D, (c, _) in seen.items() if c <= chi0 + 1]
        back = (lambda D: (D - sc["dD"]) / (1 + sc["Dsc"])) if measured else (lambda D: D)
        return dict(d_um=back(best), d_range_um=[back(min(ok)), back(max(ok))], model_D_um=best, chi2=chi0, rest=r0,
                    used=sorted(meas), held_at_z=z, measured=measured)
