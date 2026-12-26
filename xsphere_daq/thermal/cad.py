"""CAD to thermal data: load BREP/STEP solids, voxelize them, and reduce a part to a
superelement (port-to-port conductance matrix plus heat capacity per port).

The superelement is the paper's idea (Harpole et al. 2024, sec. V.C): solve the detailed
conduction problem once, keep only the M interface nodes. Here the detailed problem is a
finite-volume voxel model of one CAD part (cubic cells of pitch h, 6-neighbour conduction),
and the interfaces are "ports": isothermal patches where the part touches another part, holds a
heater or carries a thermometer. For a single-material part the matrix scales with k(T), so it
is stored for k = 1 W/m/K.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


# ------------------------------------------------------------------ CAD I/O --
def load_brep(fn):
    from OCP.BRep import BRep_Builder
    from OCP.BRepTools import BRepTools
    from OCP.TopoDS import TopoDS_Shape
    s = TopoDS_Shape()
    BRepTools.Read_s(s, fn, BRep_Builder())
    return s


def triangles(shape, tol=0.05):
    """Triangles (n, 3, 3) in mm of an OCP shape; faces that fail to mesh are skipped."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    BRepMesh_IncrementalMesh(shape, tol, False, 0.3, True)
    out = []
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        ex.Next()
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(f, loc)
        if tri is None:
            continue
        tr = loc.Transformation()
        P = np.array([[*tri.Node(i).Transformed(tr).Coord()] for i in range(1, tri.NbNodes() + 1)])
        T = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
        if f.Orientation() == TopAbs_REVERSED:
            T = T[:, ::-1]
        out.append(P[T])
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def voxelize(tris, h, lo=None, hi=None):
    """Cells centred at lo + h*(i + 0.5) whose centre is inside the closed mesh (ray parity
    along z). Returns occ[nx, ny, nz] (bool) and lo (mm)."""
    if lo is None:
        lo = tris.reshape(-1, 3).min(0) - h
    if hi is None:
        hi = tris.reshape(-1, 3).max(0) + h
    lo = np.asarray(lo, float)
    n = np.ceil((np.asarray(hi) - lo) / h).astype(int)
    xs = lo[0] + h * (np.arange(n[0]) + 0.5)
    ys = lo[1] + h * (np.arange(n[1]) + 0.5)
    hits = [[[] for _ in range(n[1])] for _ in range(n[0])]
    ex, ey = 1.234e-4 * h, 2.345e-4 * h      # jitter: keeps rays off edges and vertices
    for a, b, c in tris:
        x0, x1 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0])
        y0, y1 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        i0 = max(0, int(np.ceil((x0 - lo[0] - ex) / h - 0.5)))
        i1 = min(n[0] - 1, int(np.floor((x1 - lo[0] - ex) / h - 0.5)))
        j0 = max(0, int(np.ceil((y0 - lo[1] - ey) / h - 0.5)))
        j1 = min(n[1] - 1, int(np.floor((y1 - lo[1] - ey) / h - 0.5)))
        if i1 < i0 or j1 < j0:
            continue
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-14:
            continue
        I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        px = xs[I] + ex
        py = ys[J] + ey
        l1 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / det
        l2 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / det
        l3 = 1 - l1 - l2
        m = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if not m.any():
            continue
        z = l1 * a[2] + l2 * b[2] + l3 * c[2]
        for ii, jj, zz in zip(I[m], J[m], z[m]):
            hits[ii][jj].append(zz)
    occ = np.zeros(n, bool)
    for i in range(n[0]):
        for j in range(n[1]):
            zz = np.sort(hits[i][j])
            for q in range(0, len(zz) - 1, 2):
                k0 = int(np.ceil((zz[q] - lo[2]) / h - 0.5))
                k1 = int(np.floor((zz[q + 1] - lo[2]) / h - 0.5))
                if k1 >= k0:
                    occ[i, j, max(k0, 0):min(k1, n[2] - 1) + 1] = True
    return occ, lo


class VoxelPart:
    """A voxelized part: cell centres (mm), the 6-neighbour conduction graph, ports."""

    def __init__(self, occ, lo, h):
        self.occ, self.lo, self.h = occ, np.asarray(lo, float), float(h)
        self.idx = -np.ones(occ.shape, int)
        self.ijk = np.argwhere(occ)
        self.idx[tuple(self.ijk.T)] = np.arange(len(self.ijk))
        self.xyz = self.lo + self.h * (self.ijk + 0.5)
        pairs = []
        for d in range(3):
            sl_a = [slice(None)] * 3
            sl_b = [slice(None)] * 3
            sl_a[d] = slice(0, -1)
            sl_b[d] = slice(1, None)
            a = self.idx[tuple(sl_a)]
            b = self.idx[tuple(sl_b)]
            m = (a >= 0) & (b >= 0)
            pairs.append(np.c_[a[m], b[m]])
        self.pairs = np.concatenate(pairs)
        # exposed faces per cell (for radiation areas)
        pad = np.pad(occ, 1)
        nb = sum(pad[1 + dx:pad.shape[0] - 1 + dx, 1 + dy:pad.shape[1] - 1 + dy, 1 + dz:pad.shape[2] - 1 + dz]
                 for dx, dy, dz in [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)])
        self.exposed = (6 - nb[tuple(self.ijk.T)]).astype(int)
        self.ports: dict[str, np.ndarray] = {}

    @property
    def volume_m3(self):
        return len(self.ijk) * (self.h * 1e-3) ** 3

    def surface(self):
        return self.exposed > 0

    def add_port(self, name, mask):
        """Cells already in an earlier port stay there (edges belong to the first face)."""
        mask = np.asarray(mask, bool).copy()
        for other in self.ports.values():
            mask &= ~other
        if not mask.any():
            raise ValueError(f"port {name} is empty")
        self.ports[name] = mask

    def laplacian(self):
        """Conductance matrix of the voxel graph for k = 1 W/m/K: each shared face h^2/h = h."""
        g = self.h * 1e-3
        a, b = self.pairs.T
        n = len(self.ijk)
        L = sp.coo_matrix((np.r_[np.full(len(a), g), np.full(len(a), g), np.full(len(a), -g), np.full(len(a), -g)],
                           (np.r_[a, b, a, b], np.r_[a, b, b, a])), shape=(n, n)).tocsc()
        return L

    def reduce(self):
        """Port conductance matrix G (k = 1 W/m/K) and the volume share of each port.

        Each port is an isothermal patch. G[i, j] = heat into port i per kelvin on port j with
        the other ports at 0 (the paper's superelement column procedure). Volume shares come
        from the same solutions: cell c belongs to port j with weight T_c (port j at 1, others
        at 0), which splits the heat capacity so that a uniform warming is exact.
        """
        names = list(self.ports)
        n = len(self.ijk)
        owner = -np.ones(n, int)
        for k, nm in enumerate(names):
            clash = (owner >= 0) & self.ports[nm]
            if clash.any():
                raise ValueError(f"port {nm} overlaps port {names[owner[clash][0]]}")
            owner[self.ports[nm]] = k
        L = self.laplacian()
        inner = np.where(owner < 0)[0]
        Lii = L[inner][:, inner]
        lu = spla.splu(Lii.tocsc())
        M = len(names)
        G = np.zeros((M, M))
        share = np.zeros(M)
        for j in range(M):
            Tb = (owner == j).astype(float)
            rhs = -(L[inner][:, owner >= 0] @ Tb[owner >= 0])
            Ti = lu.solve(rhs)
            T = Tb.copy()
            T[inner] = Ti
            q = L @ T            # net outflow from each cell
            for i in range(M):
                G[i, j] = q[owner == i].sum()
            share[j] = T.sum() / n
        return names, G, share
