"""The trap's dipole model: field of 1,940 point dipoles, a xenon drop of finite size, its rest place and frequencies.
numpy + scipy only (numba used if present). Lengths um, field T, frequency Hz. Physics as runs/trapfield_20261217/drop.py:
per unit mass U = K <B^2>_ball + g (y cos(lean) - z sin(lean)); the drop's energy is averaged over its whole volume."""
from __future__ import annotations

import json
import os
import threading
import time

import numpy as np
from scipy.ndimage import map_coordinates, spline_filter
from scipy.special import roots_jacobi

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
G = 9.80665


def ball_rule(nr=6, nang=14):
    """points and weights for the mean over the unit ball"""
    t, wt = roots_jacobi(nr, 0, 2); r = (t + 1) / 2; wr = wt / wt.sum()
    c, wc = np.polynomial.legendre.leggauss(nang); ph = (np.arange(2 * nang) + .5) * np.pi / nang
    C, P = np.meshgrid(c, ph, indexing="ij"); s = np.sqrt(1 - C ** 2)
    d = np.stack([s * np.cos(P), C, s * np.sin(P)], -1).reshape(-1, 3); wa = np.repeat(wc / 2 / len(ph), len(ph))
    return (r[:, None, None] * d[None]).reshape(-1, 3), (wr[:, None] * wa[None]).ravel()


try:                                              # one thread, never numba's parallel pool: this runs inside the DAQ panel
    import numba as _nb

    @_nb.njit(cache=True, fastmath=True, nogil=True)        # nogil: the panel's other threads run on meanwhile
    def _kernel(P, S, W, out):
        for i in range(P.shape[0]):
            bx = by = bz = 0.0
            for k in range(S.shape[0]):
                rx = P[i, 0] - S[k, 0]; ry = P[i, 1] - S[k, 1]; rz = P[i, 2] - S[k, 2]
                q = 1.0 / (rx * rx + ry * ry + rz * rz); r3 = q * np.sqrt(q)
                mr = 3.0 * q * (W[k, 0] * rx + W[k, 1] * ry + W[k, 2] * rz)
                bx += r3 * (mr * rx - W[k, 0]); by += r3 * (mr * ry - W[k, 1]); bz += r3 * (mr * rz - W[k, 2])
            out[i, 0] = bx; out[i, 1] = by; out[i, 2] = bz
except Exception:                                 # no numba: plain numpy, about 30 times slower
    _kernel = None


def dipole_field(S, W, P, chunk=400):
    """B (T) at points P (n,3) um from dipoles at S with w = mu0 m / 4 pi (T um^3)"""
    P = np.ascontiguousarray(np.asarray(P, float).reshape(-1, 3)); out = np.empty_like(P)
    if _kernel is not None:
        _kernel(P, np.ascontiguousarray(S, float), np.ascontiguousarray(W, float), out); return out
    for i in range(0, len(P), chunk):
        d = P[i:i + chunk, None, :] - S[None]; q = 1.0 / (d ** 2).sum(-1); r3 = q * np.sqrt(q)
        mr = 3.0 * q * (d * W[None]).sum(-1)
        out[i:i + chunk] = (r3[..., None] * (mr[..., None] * d - W[None])).sum(1)
    return out


class _Map:
    """|B|^2 on a grid, cubic spline"""
    def __init__(self, x, y, z, b2):
        self.x, self.y, self.z = x, y, z; self.c = spline_filter(b2, order=3)
        self.o = np.array([x[0], y[0], z[0]]); self.h = np.array([x[1] - x[0], y[1] - y[0], z[1] - z[0]])

    def __call__(self, p):
        q = (np.asarray(p, float) - self.o) / self.h
        return map_coordinates(self.c, np.moveaxis(q, -1, 0), order=3, prefilter=False, mode="nearest")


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
        z = np.load(os.path.join(data, "dipoles_xenon.npz")); self.S, self.W = z["S"], z["W"]
        self.K = float(self.info["K_fit"]); self.lean = float(self.info["lean_deg"])
        self.depth = np.genfromtxt(os.path.join(data, "depth_xenon.csv"), delimiter=",", names=True)
        self.pts, self.wts = ball_rule(); self._map = None; self._lock = threading.Lock()

    # ---------------------------------------------------------------- map
    def field_map(self):
        """a local map of the dipole field around the drops (x -100..60, y -96..120, z -150..450 um, 4-5 um), built once"""
        with self._lock:
            if self._map is None:
                gx, gy, gz = np.arange(-100, 61, 4.), np.arange(-96, 121, 4.), np.arange(-150, 451, 5.)
                X = np.stack(np.meshgrid(gx, gy, gz, indexing="ij"), -1)
                P = X.reshape(-1, 3); B = np.empty_like(P)
                for i in range(0, len(P), 20000):                     # in pieces, so no thread waits long on this one
                    B[i:i + 20000] = dipole_field(self.S, self.W, P[i:i + 20000]); time.sleep(0)
                B = B.reshape(X.shape)
                b2 = np.minimum((B ** 2).sum(-1), 3.5 ** 2)
                self._map = _Map(gx, gy, gz, b2)
            return self._map

    def mean_b2(self, c, D):
        M = self.field_map(); c = np.asarray(c, float)
        return M(c) if D == 0 else (M(c[..., None, :] + self.pts * D / 2) * self.wts).sum(-1)

    # ---------------------------------------------------------------- one drop
    def _quad(self, U, c, h):
        P = [np.zeros(3)]
        for i in range(3):
            e = np.eye(3)[i]; P += [e, -e]
        prs = ((0, 1), (0, 2), (1, 2))
        for i, j in prs:
            a, b = np.eye(3)[i], np.eye(3)[j]; P += [a + b, a - b, -a + b, -a - b]
        u = U(c + np.array(P) * h); g = np.array([(u[1 + 2 * i] - u[2 + 2 * i]) / (2 * h[i]) for i in range(3)]); H = np.zeros((3, 3))
        for i in range(3): H[i, i] = (u[1 + 2 * i] + u[2 + 2 * i] - 2 * u[0]) / h[i] ** 2
        for n, (i, j) in enumerate(prs):
            k = 7 + 4 * n; H[i, j] = H[j, i] = (u[k] - u[k + 1] - u[k + 2] + u[k + 3]) / (4 * h[i] * h[j])
        return u[0], g, H

    def rest(self, D, z=None, lean=None, start=(-13., -18., 50.)):
        """model diameter D (um); z None: free along the slot, else held at z by a push constant along z (the laser).
        Returns dict(x, y, z, fx, fy, fz, B) or None when nothing is stable."""
        lean = self.lean if lean is None else lean; g = G * 1e-6; tilt = np.sin(np.radians(lean))
        U = lambda p: self.K * self.mean_b2(p, D) + g * p[..., 1]
        c = np.array([start[0], start[1], start[2] if z is None else z], float); h = np.array([3., 3., 10.]); n = 3 if z is None else 2
        for _ in range(80):
            u, gr, H = self._quad(U, c, h); gr = gr.copy(); gr[2] -= g * tilt
            w, V = np.linalg.eigh(H[:n, :n]); st = -V @ (V.T @ gr[:n] / np.maximum(np.abs(w), 1e-12))
            st = np.clip(st, -np.array([8., 8., 25.])[:n], np.array([8., 8., 25.])[:n]); c[:n] += st
            if not np.all(np.isfinite(c)): return None
            if np.abs(st).max() < 1e-4: break
        M = self.field_map()
        if not (M.x[0] + D / 2 <= c[0] <= M.x[-1] - D / 2 and M.y[0] + D / 2 <= c[1] <= M.y[-1] - D / 2 and M.z[0] <= c[2] <= M.z[-1]): return None
        u, gr, H = self._quad(U, c, h); w, V = np.linalg.eigh(H)
        if w[1] <= 0: return None
        f = np.sign(w) * np.sqrt(np.abs(w) * 1e12) / (2 * np.pi)
        i = int(np.argmax(np.abs(V[0]))); j = int(np.argmax(np.abs(V[1]))); k = ({0, 1, 2} - {i, j}).pop() if i != j else 0
        if i == j: i, j = 1, 2
        return dict(x=c[0], y=c[1], z=c[2], fx=f[i], fy=f[j], fz=f[k], B=float(np.sqrt(self.mean_b2(c[None], D)[0])))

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
