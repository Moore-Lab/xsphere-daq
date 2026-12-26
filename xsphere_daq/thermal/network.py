"""A lumped thermal network with temperature-dependent elements.

Nodes carry a heat capacity C(T) [J/K] or are boundaries with a prescribed T(t).
Links carry heat between two nodes:
    Cond(G)                 constant conductance [W/K]
    Rod(mat, A/L)           1D conductor, Q = A/L * (K(T1) - K(T2)) with K = int k dT (exact
                            for any temperature drop, no capacity of its own)
    Contact(h100, area, n)  bolted/clamped joint, G = h100 * area * (Tm/100 K)^n
    Rad(epsA)               grey-body radiation, Q = sigma * epsA * (T1^4 - T2^4)
    Scaled(G0, mat, Tref)   a conductance from a CAD superelement, scaled by k(Tm)/k(Tref)
Sources are heater powers P(t) [W] on nodes.

Three ways to use it (Harpole et al. 2024, J. Thermophys. Heat Transf. 39(2):326):
    steady(...)      the nonlinear DC solution (Newton)
    linearize(...)   G = -dF/dT and C at a DC point: the N x N system matrix S(s) = sC + G
    transfer(...)    phasor transfer functions T_out/Q_in or T_out/T_boundary at any frequency
    simulate(...)    nonlinear time stepping (stiff, implicit), for large excursions
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

from . import materials as M

SIGMA = 5.670374e-8


# ------------------------------------------------------------------ links --
class Link:
    a: int
    b: int

    def q(self, T1, T2):          # heat from a to b [W]
        raise NotImplementedError

    def dq(self, T1, T2):         # (dq/dT1, dq/dT2)
        e = 1e-3
        return ((self.q(T1 + e, T2) - self.q(T1 - e, T2)) / (2 * e),
                (self.q(T1, T2 + e) - self.q(T1, T2 - e)) / (2 * e))


@dataclass
class Cond(Link):
    a: int
    b: int
    G: float
    label: str = ""

    def q(self, T1, T2):
        return self.G * (T1 - T2)

    def dq(self, T1, T2):
        return self.G, -self.G


@dataclass
class Rod(Link):
    a: int
    b: int
    mat: str
    AoL: float          # area / length [m]
    label: str = ""

    def q(self, T1, T2):
        return self.AoL * (M.kint(self.mat, T1) - M.kint(self.mat, T2))

    def dq(self, T1, T2):
        return self.AoL * M.k(self.mat, T1), -self.AoL * M.k(self.mat, T2)


@dataclass
class Contact(Link):
    a: int
    b: int
    h100: float         # W/m^2/K at 100 K
    area: float         # m^2
    n: float = 1.0      # h ~ T^n (metal joints: n ~ 1-1.5)
    label: str = ""

    def G(self, T1, T2):
        return self.h100 * self.area * (0.5 * (T1 + T2) / 100.0) ** self.n

    def q(self, T1, T2):
        return self.G(T1, T2) * (T1 - T2)


@dataclass
class Rad(Link):
    a: int
    b: int
    epsA: float         # effective emissivity x area [m^2]
    label: str = ""

    def q(self, T1, T2):
        return SIGMA * self.epsA * (T1 ** 4 - T2 ** 4)

    def dq(self, T1, T2):
        return 4 * SIGMA * self.epsA * T1 ** 3, -4 * SIGMA * self.epsA * T2 ** 3


@dataclass
class Scaled(Link):
    a: int
    b: int
    G0: float           # conductance at Tref [W/K]
    mat: str
    Tref: float = 150.0
    label: str = ""

    def q(self, T1, T2):
        # exact for a single-material body: Q = G0/k(Tref) * (K(T1) - K(T2))
        return self.G0 / float(M.k(self.mat, self.Tref)) * (M.kint(self.mat, T1) - M.kint(self.mat, T2))

    def dq(self, T1, T2):
        f = self.G0 / float(M.k(self.mat, self.Tref))
        return f * M.k(self.mat, T1), -f * M.k(self.mat, T2)


# ------------------------------------------------------------------ nodes --
@dataclass
class Node:
    name: str
    masses: list = field(default_factory=list)   # [(material, kg), ...]
    C_extra: float = 0.0                           # J/K, temperature-independent
    fixed: Optional[Callable[[float], float]] = None   # boundary: T(t)

    def C(self, T):
        return self.C_extra + sum(m * float(M.cp(mat, T)) for mat, m in self.masses)


class Network:
    def __init__(self):
        self.nodes: list[Node] = []
        self.links: list[Link] = []
        self.index: dict[str, int] = {}
        self.sources: dict[int, Callable[[float], float]] = {}

    # -- building
    def node(self, name, masses=(), C_extra=0.0, fixed=None):
        if name in self.index:
            n = self.nodes[self.index[name]]
            n.masses += list(masses)
            n.C_extra += C_extra
            return self.index[name]
        self.index[name] = len(self.nodes)
        self.nodes.append(Node(name, list(masses), C_extra, fixed))
        return self.index[name]

    def i(self, name):
        return self.index[name]

    def add(self, link):
        self.links.append(link)
        return link

    def heat(self, name, P):
        """P: watts (number) or a function of time."""
        self.sources[self.i(name)] = P if callable(P) else (lambda t, P=P: P)

    def fix(self, name, T):
        self.nodes[self.i(name)].fixed = T if callable(T) else (lambda t, T=T: T)

    # -- evaluation
    @property
    def free(self):
        return np.array([k for k, n in enumerate(self.nodes) if n.fixed is None])

    def full_T(self, Tfree, t=0.0):
        T = np.empty(len(self.nodes))
        for k, n in enumerate(self.nodes):
            if n.fixed is not None:
                T[k] = n.fixed(t)
        T[self.free] = Tfree
        return T

    # -- vectorized evaluation: links grouped by kind (built on first use, reset by add())
    def _compile(self):
        groups = {}
        for L in self.links:
            if isinstance(L, Cond):
                key = ("cond",)
                par = (L.G,)
            elif isinstance(L, Rad):
                key = ("rad",)
                par = (L.epsA,)
            elif isinstance(L, Contact):
                key = ("contact", L.n)
                par = (L.h100 * L.area,)
            elif isinstance(L, Rod):
                key = ("kint", L.mat)
                par = (L.AoL,)
            elif isinstance(L, Scaled):
                key = ("kint", L.mat)
                par = (L.G0 / float(M.k(L.mat, L.Tref)),)
            else:
                key = ("generic", id(L))
                par = (L,)
            groups.setdefault(key, []).append((L.a, L.b) + par)
        comp = []
        for key, rows in groups.items():
            a = np.array([r[0] for r in rows])
            b = np.array([r[1] for r in rows])
            if key[0] == "generic":
                comp.append((key, a, b, rows[0][2]))
            else:
                comp.append((key, a, b, np.array([r[2] for r in rows], float)))
        self._comp = comp
        # node capacities: per material mass vectors
        mats = sorted({m for n in self.nodes for m, _ in n.masses})
        self._cmats = [(m, np.array([sum(kg for mm, kg in n.masses if mm == m) for n in self.nodes])) for m in mats]
        self._cextra = np.array([n.C_extra for n in self.nodes])
        self._ncomp = (len(self.links), len(self.nodes))

    def _ready(self):
        if getattr(self, "_ncomp", None) != (len(self.links), len(self.nodes)):
            self._compile()

    def _flows(self, T):
        """[(a, b, q, dq1, dq2)] per link group."""
        self._ready()
        out = []
        for key, a, b, par in self._comp:
            T1, T2 = T[a], T[b]
            kind = key[0]
            if kind == "cond":
                q = par * (T1 - T2); d1 = par; d2 = -par
            elif kind == "rad":
                q = SIGMA * par * (T1 ** 4 - T2 ** 4); d1 = 4 * SIGMA * par * T1 ** 3; d2 = -4 * SIGMA * par * T2 ** 3
            elif kind == "contact":
                n = key[1]; Tm = 0.5 * (T1 + T2) / 100.0
                G = par * Tm ** n
                q = G * (T1 - T2)
                dG = par * n * Tm ** (n - 1) / 200.0
                d1 = G + dG * (T1 - T2); d2 = -G + dG * (T1 - T2)
            elif kind == "kint":
                mat = key[1]
                q = par * (M.kint(mat, T1) - M.kint(mat, T2)); d1 = par * M.k(mat, T1); d2 = -par * M.k(mat, T2)
            else:
                L = par
                q = np.array([L.q(T1[0], T2[0])]); dd = L.dq(T1[0], T2[0]); d1 = np.array([dd[0]]); d2 = np.array([dd[1]])
            out.append((a, b, q, d1, d2))
        return out

    def net_heat(self, T, t=0.0):
        """Heat into every node [W] (links + sources)."""
        F = np.zeros(len(self.nodes))
        for a, b, q, _, _ in self._flows(T):
            np.add.at(F, a, -q)
            np.add.at(F, b, q)
        for k, P in self.sources.items():
            F[k] += P(t)
        return F

    def jacobian(self, T):
        """dF/dT for all nodes (N x N)."""
        N = len(self.nodes)
        J = np.zeros((N, N))
        for a, b, _, d1, d2 in self._flows(T):
            np.add.at(J, (a, a), -d1)
            np.add.at(J, (a, b), -d2)
            np.add.at(J, (b, a), d1)
            np.add.at(J, (b, b), d2)
        return J

    def link_flows(self, T):
        """Heat [W] through every link, in self.links order (for reports)."""
        return np.array([L.q(T[L.a], T[L.b]) for L in self.links])

    def capacities(self, T):
        self._ready()
        C = self._cextra.copy()
        for m, kgs in self._cmats:
            C += kgs * M.cp(m, T)
        return C

    # -- DC solution
    def steady(self, T0=None, t=0.0, tol=1e-9):
        fr = self.free
        if T0 is None:
            T0 = np.full(len(fr), 150.0)
        T0 = np.asarray(T0, float)

        def f(x):
            return self.net_heat(self.full_T(x, t), t)[fr]

        def j(x):
            return self.jacobian(self.full_T(x, t))[np.ix_(fr, fr)]

        sol = root(f, T0, jac=j, method="hybr", tol=tol)
        if not sol.success:
            sol = root(f, T0, jac=j, method="lm", tol=tol)
        T = self.full_T(sol.x, t)
        return T, sol

    # -- small-signal (AC) model about a DC point
    def linearize(self, T):
        """System matrices about T: G = -dF/dT, C = diag(C(T))."""
        G = -self.jacobian(T)
        C = np.diag(self.capacities(T))
        return G, C

    def transfer(self, T, freqs, inputs, outputs):
        """Phasor transfer functions about the DC point T.

        inputs: list of ('Q', node) for a heat phasor of 1 W on a node, or ('T', node) for a
        temperature phasor of 1 K on a boundary node. outputs: list of node names.
        Returns H[f, out, in] (K/W or K/K). The system matrix is S(s) = sC + G (paper eq. 31,
        35); boundary nodes move to the right-hand side.
        """
        G, C = self.linearize(T)
        fr = self.free
        out_idx = [list(fr).index(self.i(o)) for o in outputs]
        H = np.zeros((len(freqs), len(outputs), len(inputs)), complex)
        for a, f in enumerate(freqs):
            s = 2j * np.pi * f
            S = s * C + G
            A = S[np.ix_(fr, fr)]
            B = np.zeros((len(fr), len(inputs)), complex)
            for b, (kind, name) in enumerate(inputs):
                k = self.i(name)
                if kind == "Q":
                    B[list(fr).index(k), b] = 1.0
                else:  # boundary temperature: move -S[:, k] * 1 K to the right-hand side
                    B[:, b] = -S[fr, k]
            X = np.linalg.solve(A, B)
            H[a] = X[out_idx]
        return H

    def modes(self, T):
        """Time constants [s] of the linearized free system (boundaries held)."""
        G, C = self.linearize(T)
        fr = self.free
        A = -np.linalg.solve(C[np.ix_(fr, fr)], G[np.ix_(fr, fr)])
        w, V = np.linalg.eig(A)
        order = np.argsort(-w.real)
        return -1.0 / w.real[order], V[:, order]

    # -- nonlinear time domain
    def simulate(self, t_span, T0, t_eval=None, max_step=60.0, rtol=1e-5, atol=1e-4):
        fr = self.free

        def rhs(t, x):
            T = self.full_T(x, t)
            return self.net_heat(T, t)[fr] / self.capacities(T)[fr]

        def jac(t, x):
            T = self.full_T(x, t)
            Cf = self.capacities(T)[fr]
            return self.jacobian(T)[np.ix_(fr, fr)] / Cf[:, None]

        T0 = np.asarray(T0, float)
        x0 = T0[fr] if len(T0) == len(self.nodes) else T0
        return solve_ivp(rhs, t_span, x0, method="BDF", jac=jac, t_eval=t_eval,
                         max_step=max_step, rtol=rtol, atol=atol)
