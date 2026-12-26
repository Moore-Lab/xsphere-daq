"""The CAD for the Thermal page: every cold part tessellated, placed, and tied to the thermal
network's nodes, so the page can paint each part with the model's temperatures.

    python -m xsphere_daq.thermal mesh          # needs OCP (anaconda3 has it) and the BREPs

Inputs: the per-part BREPs in geometry.PARTS (taken out of Desktop\\000Assembly.step, the trap's
STEP and nozzle_clamp.step on 2026-12-20; the analysis folder runs/thermal_20261220).
Outputs: cad/mesh.json (parts, nodes, markers, how to read the binary) and the binary it names,
cad/mesh-<sha1[:10]>.bin.

How a vertex gets its temperature. Each part names the network nodes it spans and, when it
spans more than one, a weight per vertex and node (they sum to 1):
- the superelement parts (the cube, both cold fingers, the nozzle clamp, the trap post, the
  viewport flanges) take the harmonic fields of their voxel models: with port j at 1 K and the
  other ports at 0, the steady temperature of the cell nearest the vertex. Painting
  sum_j w_j T_j is then the part's own steady conduction field for the ports' temperatures;
- slender parts (tree trunks, straps, the nozzle braids, the Xe tube, the G10 hangers) run
  linearly between the nodes at their two ends;
- everything else is one node.

The trap's STEP has its own frame (flange at z = -11.5..1.2, post along +z). It stands on the
cube's BOTTOM flange (Lucas 12-21), its CF blank in place of the bottom viewport: the CAD session's
as-built (Desktop\\CAD\\asbuilt, docs/cad.md) gives the placement, (x, y, z)_trap ->
(y - 110.0914, -x - 12.3366, z + 384.4533), a -90 deg turn about z; it is read from that folder's
placements.json when it is there. The slot along y is inferred from the bolt patterns. The trap's
front (not the holder) faces the viewport and its back, the post with the holder, faces the tree
(Lucas 12-21 ~14:10; the first as-built, a +90 deg turn, had it backwards). The nozzle clamp and braids are the as-built's when available.
The braids hang in two pairs from screws in the underside of the tree's root, beside and behind the
clamp, and loop down to the clamp's back face (Lucas's photos 12-21, ~17:50); they are shaded along
their own length from the clamp end.
The cube and the cold fingers are the as-built's too (change cube-screwed-plates, 12-21 22:05): the
plates end flush with the cube's front face and are held by four brass screws each, drawn and shaded
as their own nodes; the brass threaded rods are gone.
"""
from __future__ import annotations

import json
import os
import time

import numpy as np

from . import cad
from . import geometry as G

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cad")

CUBE_C = G.CUBE_C
ASBUILT = os.environ.get("XSPHERE_CAD_ASBUILT") or os.path.join(os.path.expanduser("~"), "Desktop", "CAD", "asbuilt")
# trap frame -> assembly (the as-built's "trap-bottom-flange" matrix, 12-21 14:14: post toward the tree)
TRAP_M = np.array([[0.0, 1.0, 0.0, -110.091391], [-1.0, 0.0, 0.0, -12.336609], [0.0, 0.0, 1.0, 384.453291]])


def _load_trap_matrix():
    global TRAP_M
    path = os.path.join(ASBUILT, "placements.json")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            m = json.load(fh).get("changes", {}).get("trap-bottom-flange", {}).get("matrix")
        if m:
            TRAP_M = np.array(m, float)[:3]
    return TRAP_M
TOL = 0.25            # mm, linear deflection of the tessellation
TOL_FINE_PARTS = {}   # per-file overrides
TOL_COARSE = {"cryostat_0059.brep": 0.6, "cryostat_0104.brep": 0.6}
ANG = 0.45            # rad

# --------------------------------------------------------------------------- what is drawn

# part id -> (label, group, mapping); mapping is a node name or a ("kind", ...) rule
VESSEL_TOP = (53, 56, 57, 58, 59, 60, 61, 62)
VESSEL_BOT = (54, 55, 63)


def cryostat_map():
    m = {52: ("LN2 vessel wall", "vessel", "vessel_wall")}
    for i in VESSEL_TOP:
        m[i] = ("LN2 vessel top", "vessel", "vessel_top")
    for i in VESSEL_BOT:
        m[i] = ("LN2 vessel bottom flange", "vessel", "vessel_bot")
    m[59] = ("LN2 vessel feedthrough", "vessel", "vessel_top")
    m[61] = m[62] = ("vessel spacer", "vessel", "vessel_top")
    m[64] = ("viewport +y", "viewports", ("viewport", "py"))
    m[66] = ("viewport -y", "viewports", ("viewport", "my"))
    m[67] = ("viewport -x (front)", "viewports", ("viewport", "mx"))
    m[69] = ("top viewport", "viewports", ("viewport", "top"))
    # 68, the bottom viewport, is not there: the trap's CF blank takes its place (12-21)
    m[65] = ("6-way cube", "cube", ("se", "cube"))
    m[70] = ("bottom cold finger", "fingers", ("se", "cf_bot"))
    m[71] = ("top cold finger", "fingers", ("se", "cf_top"))
    # the resin face clamps sit on the side windows (as-built: 72 on -y, 73 on +y)
    m[72] = ("face clamp (resin)", "viewports", "face_clamp_my")
    m[73] = ("face clamp (resin)", "viewports", "face_clamp_py")
    for side, name in (("top", "top"), ("bot", "bottom")):
        for k, i in enumerate(G.SCREW_IDS[side]):
            m[i] = (f"plate screw (brass), {name}", "fingers", f"screw_{side}{k}")
    m[104] = ("Xe tee feedthrough", "xe", "tee_tube")
    for i in (109, 113, 114):
        m[i] = ("Xe tee", "xe", "tee_tube")
    m[110] = ("Xe tee flange", "xe", "tee_flange")
    m[111] = m[112] = ("Xe tee far flange", "xe", "xe_ft")
    m[163] = ("Xe feedthrough flange (RTD1)", "xe", "xe_ft")
    m[164] = ("Xe feedthrough nozzle tube", "xe", "xe_ft")
    m[165] = ("Xe tube to the lid", "xe", ("line", ["xe_ft", "ovc"], "xz", (108 + 414, 223 + 898)))
    m[117] = m[120] = ("G10 hanger", "supports", ("line", ["vessel_top", "ovc"], "z", (815, 929)))
    m[118] = m[119] = m[121] = ("chamber spacer", "supports", "ovc")
    m[127] = ("strap clamp, top finger", "straps", "strapB_top")
    m[162] = ("strap clamp, bottom finger", "straps", "strapB_bot")
    m[138] = ("strap clamp on the root", "tree", "root")
    m[153] = ("strap clamp on the branch", "tree", "branch")
    m[128] = m[161] = ("tree trunk", "tree", ("line", ["branch", "trunks", "root"], "z", (380, 470)))
    m[129] = ("tree branch (bottom plate)", "tree", "branch")
    m[130] = ("tree root (top plate, RTD4)", "tree", "root")
    for i in range(131, 138):
        m[i] = ("braid, top finger", "straps", ("line", ["strapB_top", "strapA_top"], "x", (11, 77)))
    for i in range(146, 153):
        m[i] = ("braid, bottom finger", "straps", ("line", ["strapB_bot", "strapA_bot"], "x", (11, 77)))
    return m


EXTRA = {   # parts added on 12-20 (add_nozzle_clamp.py): file -> (id, label, group, mapping)
    "cryostat_nozzle_clamp.brep": (900, "nozzle clamp (Cu, HTR3)", "xe", ("se", "noz_clamp")),
}
for _k in range(4):
    EXTRA[f"cryostat_nozzle_braid_{_k}.brep"] = (
        901 + _k, "nozzle braid", "straps",
        ("path", ["noz_lugs_clamp", "noz_lugs_tree"]))


def trap_map(path: str):
    if "Blank" in path or "ga-0275" in path:
        return "trap flange (CF blank)", "trap.flange"
    if path.startswith("base"):
        return "trap post", ("se", "trap.base")
    if path.startswith("bottom_mount"):
        return "trap lower mount", "trap.bottom_mount"
    if path.startswith("top_mount") or "Screw" in path:
        return "trap upper mount", "trap.top_mount"
    if path.startswith("Bottom_pole"):
        return "lower pole piece" if "pole" in path.split("/")[-1] else "lower magnet", "trap.bottom_poles"
    if path.startswith("Top_pole"):
        return "upper pole piece" if "pole" in path.split("/")[-1] else "upper magnet", "trap.top_poles"
    return "trap", "trap.flange"


def trap_xf(P):
    """Trap frame -> assembly frame (mm), see the module docstring."""
    P = np.asarray(P, float)
    return P @ TRAP_M[:, :3].T + TRAP_M[:, 3]


def trap_rot(N):
    return np.asarray(N, float) @ TRAP_M[:, :3].T


# --------------------------------------------------------------------------- tessellation

def tessellate(shape, tol=TOL, ang=ANG):
    """Indexed triangles of an OCP shape: vertices (n, 3) mm, normals (n, 3), triangles (m, 3).
    Vertices are not shared between faces, so edges stay sharp."""
    from OCP.BRep import BRep_Tool
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    BRepMesh_IncrementalMesh(shape, tol, False, ang, True)
    V, Nn, T = [], [], []
    base = 0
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
        K = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
        if f.Orientation() == TopAbs_REVERSED:
            K = K[:, ::-1]
        fn = np.cross(P[K[:, 1]] - P[K[:, 0]], P[K[:, 2]] - P[K[:, 0]])
        n = np.zeros_like(P)
        for c in range(3):
            np.add.at(n, K[:, c], fn)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        V.append(P)
        Nn.append(n)
        T.append(K + base)
        base += len(P)
    if not V:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3), int)
    return np.concatenate(V), np.concatenate(Nn), np.concatenate(T)


def disk(center, axis, r, t, n=48):
    """A closed cylinder (the viewport glass, which the CAD leaves out)."""
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    u = np.cross(a, [1, 0, 0] if abs(a[0]) < 0.9 else [0, 1, 0])
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    c = np.asarray(center, float)
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * v
    V, N, T = [], [], []
    for s in (+1, -1):                          # the two faces
        o = len(V)
        V.append(c + s * a * t / 2)
        N.append(s * a)
        for k in range(n):
            V.append(c + s * a * t / 2 + r * ring[k])
            N.append(s * a)
        for k in range(n):
            i, j = o + 1 + k, o + 1 + (k + 1) % n
            T.append((o, i, j) if s > 0 else (o, j, i))
    o = len(V)                                  # the rim
    for k in range(n):
        V.append(c + a * t / 2 + r * ring[k])
        N.append(ring[k])
        V.append(c - a * t / 2 + r * ring[k])
        N.append(ring[k])
    for k in range(n):
        p0, p1 = o + 2 * k, o + 2 * ((k + 1) % n)
        T.append((p0, p0 + 1, p1 + 1))
        T.append((p0, p1 + 1, p1))
    return np.array(V), np.array(N), np.array(T)


# --------------------------------------------------------------------------- weights

def harmonic_fields(vp):
    """W (cells x ports): steady temperature of each cell with port j at 1 and the rest at 0."""
    import scipy.sparse.linalg as spla
    names = list(vp.ports)
    n = len(vp.ijk)
    owner = -np.ones(n, int)
    for k, nm in enumerate(names):
        owner[vp.ports[nm]] = k
    L = vp.laplacian()
    inner = np.where(owner < 0)[0]
    lu = spla.splu(L[inner][:, inner].tocsc())
    Lib = L[inner][:, owner >= 0]
    W = np.zeros((n, len(names)))
    for j in range(len(names)):
        Tb = (owner == j).astype(float)
        W[owner >= 0, j] = Tb[owner >= 0]
        W[inner, j] = lu.solve(-(Lib @ Tb[owner >= 0]))
    W = np.clip(W, 0, None)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-12)
    return names, W


def nearest_weights(vp, W, P):
    from scipy.spatial import cKDTree
    _, k = cKDTree(vp.xyz).query(P)
    return W[k]


def viewport_voxels(fn, face):
    """A viewport flange's voxel model with the model's ports (geometry.viewport_superelement,
    generalised to any face): face halves a/b, rim halves a/b, the bore."""
    vp = G.voxel_part(fn, h=1.0)
    axis = {"top": (2, +1), "bot": (2, -1), "py": (1, +1), "my": (1, -1), "mx": (0, -1)}[face]
    ax, sg = axis
    X = vp.xyz
    surf = vp.surface()
    h = vp.h
    o = [k for k in range(3) if k != ax]
    r = np.hypot(X[:, o[0]] - CUBE_C[o[0]], X[:, o[1]] - CUBE_C[o[1]])
    out = sg * X[:, ax]                         # outward coordinate
    of = out.min()
    split = X[:, 0] >= CUBE_C[0] if ax == 2 else X[:, 2] >= CUBE_C[2]   # a = +x (top/bottom) or up
    fc = surf & (out < of + h) & (r > 24.0)
    vp.add_port("face_a", fc & split)
    vp.add_port("face_b", fc & ~split)
    rim = surf & (r > G.R_FLANGE - h)
    vp.add_port("rim_a", rim & split)
    vp.add_port("rim_b", rim & ~split)
    vp.add_port("bore", surf & (r < G.R_BORE + h) & (out > of + 2 * h))
    mid = 0.5 * (out.min() + out.max())
    gc = CUBE_C.copy()
    gc[ax] = sg * mid
    gaxis = np.zeros(3)
    gaxis[ax] = 1.0
    return vp, gc, gaxis


def path_weights(V, T, nodes):
    """Linear in the distance along the part's own surface from its clamp end (the vertices with the
    smallest x, at the clamp's back face) to its far end: for a braid routed around corners."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    key = np.round(V / 1e-3).astype(np.int64)                 # faces do not share vertices: merge by place
    _, uid = np.unique(key, axis=0, return_inverse=True)
    uid = uid.ravel()
    n = int(uid.max()) + 1
    e = np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]
    a, b = uid[e[:, 0]], uid[e[:, 1]]
    w = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) + 1e-9
    g = coo_matrix((np.r_[w, w], (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()
    start = np.unique(uid[V[:, 0] < V[:, 0].min() + 2.0])
    d = dijkstra(g, indices=start, min_only=True)
    d = d[uid]
    d[~np.isfinite(d)] = 0.0
    u = d / max(d.max(), 1e-9)
    W = np.zeros((len(V), 2))
    W[:, 0], W[:, 1] = 1 - u, u
    return W


def line_weights(P, nodes, coord, span):
    """Linear in one coordinate (or x + z) between the nodes, evenly spaced over span."""
    if coord == "xz":
        s = P[:, 0] + P[:, 2]
    else:
        s = P[:, "xyz".index(coord)]
    u = np.clip((s - span[0]) / (span[1] - span[0]), 0, 1) * (len(nodes) - 1)
    W = np.zeros((len(P), len(nodes)))
    i = np.minimum(np.floor(u).astype(int), len(nodes) - 2)
    f = u - i
    W[np.arange(len(P)), i] = 1 - f
    W[np.arange(len(P)), i + 1] = f
    return W


# --------------------------------------------------------------------------- build

def build(out_dir: str = OUT, log=print):
    t0 = time.time()
    _load_trap_matrix()
    P = {p["id"]: p for p in json.load(open(os.path.join(G.PARTS, "cryostat_parts.json")))}
    P.update({q["id"]: q for q in G.asbuilt_parts() if q.get("change") in G.ASBUILT_CHANGES and not q.get("removed")})
    cmap = cryostat_map()
    parts = []        # dicts with V, N, T, nodes, W

    def add(pid, label, group, mat, V, N, T, nodes, W=None, src=""):
        parts.append(dict(id=pid, label=label, group=group, mat=mat, V=V, N=N, T=T,
                          nodes=list(nodes), W=W, src=src))

    # superelement voxel fields, built by the same code that made geometry.json
    log("voxel fields: cube, cold fingers, nozzle clamp, trap post ...")
    G.cube_superelement({"rtd_top": ((-150.2, -42.0, 450.0), 4.0),
                         "rtd_bot": ((-150.2, -42.0, 391.0), 4.0)})
    G.cold_finger_superelement(G.brep_file(71), top=True)
    G.cold_finger_superelement(G.brep_file(70), top=False)
    G.nozzle_clamp_superelement()
    G.trap_geometry()
    fields = {}
    for key, vp in G.KEEP.items():
        if key == "viewport":
            continue
        names, W = harmonic_fields(vp)
        fields[key] = (vp, names, W)
    markers = {}

    def centroid(key, port):
        vp = G.KEEP[key]
        return vp.xyz[vp.ports[port]].mean(0)

    log(f"  {time.time() - t0:.0f} s")
    # cryostat parts
    for pid, (label, group, rule) in sorted(cmap.items()):
        fn = G.brep_file(pid)             # the as-built's for the parts it changed or added
        if not os.path.exists(fn):
            continue
        sh = cad.load_brep(fn)
        V, N, T = tessellate(sh, TOL_COARSE.get(os.path.basename(fn), TOL))
        mat = G.material(P[pid]["path"])
        if isinstance(rule, str):
            add(pid, label, group, mat, V, N, T, [rule], src=P[pid]["path"])
        elif rule[0] == "se":
            vp, names, W = fields[rule[1]]
            add(pid, label, group, mat, V, N, T, [f"{rule[1]}.{n}" for n in names],
                nearest_weights(vp, W, V), src=P[pid]["path"])
        elif rule[0] == "line":
            add(pid, label, group, mat, V, N, T, rule[1], line_weights(V, rule[1], rule[2], rule[3]),
                src=P[pid]["path"])
        elif rule[0] == "viewport":
            face = rule[1]
            vp, gc, gaxis = viewport_voxels(os.path.basename(fn), face)
            names, W = harmonic_fields(vp)
            add(pid, label, group, mat, V, N, T, [f"vp_{face}.{n}" for n in names],
                nearest_weights(vp, W, V), src=P[pid]["path"])
            gv, gn, gt = disk(gc, gaxis, G.R_BORE, 3.3)
            add(f"glass_{face}", f"{label} glass", "viewports", "glass", gv, gn, gt, [f"glass_{face}"])
        log(f"  part {pid} {label}: {len(T)} triangles ({time.time() - t0:.0f} s)")
    for fname, (pid, label, group, rule) in EXTRA.items():
        ab = os.path.join(ASBUILT, "parts", f"{pid:04d}.brep")
        src = ab if os.path.exists(ab) else os.path.join(G.PARTS, fname)
        sh = cad.load_brep(src)
        V, N, T = tessellate(sh)
        fname = os.path.relpath(src, ASBUILT) if src == ab else fname
        if rule[0] == "se":
            vp, names, W = fields[rule[1]]
            add(pid, label, group, "cu", V, N, T, [f"{rule[1]}.{n}" for n in names],
                nearest_weights(vp, W, V), src=fname)
        elif rule[0] == "path":
            add(pid, label, group, "cu", V, N, T, rule[1], path_weights(V, T, rule[1]), src=fname)
        else:
            add(pid, label, group, "cu", V, N, T, rule[1], line_weights(V, rule[1], rule[2], rule[3]),
                src=fname)
    # the trap, moved onto the bottom flange
    TP = json.load(open(os.path.join(G.PARTS, "trap_parts.json")))
    for q in TP:
        sh = cad.load_brep(os.path.join(G.PARTS, q["file"]))
        V, N, T = tessellate(sh)
        label, rule = trap_map(q["path"])
        if isinstance(rule, tuple):
            vp, names, W = fields[rule[1]]
            W = nearest_weights(vp, W, V)              # the post's voxels are in the trap frame
            nodes = [f"{rule[1]}.{n}" for n in names]
        else:
            nodes, W = [rule], None
        mat = "hiperco" if "pole" in q["path"].split("/")[-1] else \
            "ndfeb" if "magnet" in q["path"] else "ss304" if ("Blank" in q["path"] or "Screw" in q["path"]) \
            else "cu" if "ga-0275" in q["path"] else "al6061"
        add(f"trap{q['id']}", label, "trap", mat, trap_xf(V), trap_rot(N), T, nodes, W, src=q["path"])
    log(f"  trap done ({time.time() - t0:.0f} s)")

    # markers: where the sensors and heaters are (port centroids where the model has ports)
    tx = lambda p: trap_xf(np.asarray(p)[None])[0]          # noqa: E731
    markers = {
        "t_cube_top": dict(label="RTD3 top wall", kind="rtd", node="cube.rtd_top",
                           at=centroid("cube", "rtd_top")),
        "t_cube_bottom": dict(label="RTD2 bottom wall", kind="rtd", node="cube.rtd_bot",
                              at=centroid("cube", "rtd_bot")),
        "t_cube_nozzle": dict(label="RTD1 nozzle flange", kind="rtd", node="xe_ft",
                              at=np.array([51.0, -12.3, 452.0]), note="in the feedthrough flange; spot assumed"),
        "t_lnvessel_base": dict(label="RTD4 tree root", kind="rtd", node="root",
                                at=np.array([150.0, -12.3, 496.0]), note="on the root plate under the vessel; spot assumed"),
        "t_top_clamp": dict(label="RTD6 top clamp", kind="rtd", node="cf_top.rtd", at=centroid("cf_top", "rtd")),
        "t_bottom_clamp": dict(label="RTD5 bottom clamp (stuck)", kind="rtd", node="cf_bot.rtd",
                               at=centroid("cf_bot", "rtd")),
        "htr_top": dict(label="HTR2 top", kind="heater", zone="top", node="cf_top.heater",
                        at=centroid("cf_top", "heater")),
        "htr_bottom": dict(label="HTR1 bottom", kind="heater", zone="bottom", node="cf_bot.heater",
                           at=centroid("cf_bot", "heater")),
        "htr_nozzle": dict(label="HTR3 nozzle", kind="heater", zone="nozzle", node="noz_clamp.heater",
                           at=centroid("noz_clamp", "heater")),
        "trap_lower": dict(label="trap lower poles", kind="model", node="trap.bottom_poles",
                           at=tx([0.0, -5.5, 26.0])),
        "trap_upper": dict(label="trap upper poles", kind="model", node="trap.top_poles",
                           at=tx([0.0, -5.5, 42.0])),
        "bottom_flange": dict(label="bottom flange (trap blank)", kind="model", node="trap.flange",
                              at=tx([20.0, -5.08, -5.0])),
        "ln2": dict(label="LN2 vessel", kind="ln2", node="vessel_bot", at=np.array([124.0, -9.0, 650.0])),
    }

    # pack
    allV = np.concatenate([p["V"] for p in parts])
    lo, hi = allV.min(0), allV.max(0)
    scale = (hi - lo) / 65534.0
    blobs = []
    offset = 0

    def put(arr):
        nonlocal offset
        b = np.ascontiguousarray(arr).tobytes()
        pad = (-len(b)) % 4
        blobs.append(b + b"\0" * pad)
        o = offset
        offset += len(b) + pad
        return o

    meta_parts = []
    vbase = 0
    for p in parts:
        V, N, T = p["V"], p["N"], p["T"]
        if len(V) >= 65536:
            raise ValueError(f"part {p['id']} has {len(V)} vertices; coarsen it")
        q = np.round((V - lo) / scale).astype(np.int32) - 32767
        n8 = np.c_[np.round(N * 127).astype(np.int8), np.zeros(len(N), np.int8)]
        e = dict(id=p["id"], label=p["label"], group=p["group"], mat=p["mat"], nodes=p["nodes"],
                 src=p["src"], nv=int(len(V)), nt=int(len(T)),
                 bbox=[V.min(0).round(2).tolist(), V.max(0).round(2).tolist()],
                 pos=put(q.astype(np.int16)), nrm=put(n8.astype(np.int8)),
                 idx=put(T.astype(np.uint16)))
        if p["W"] is not None and len(p["nodes"]) > 1:
            w = np.round(np.asarray(p["W"]) * 255).astype(np.uint8)
            e["w"] = put(w)
        meta_parts.append(e)
        vbase += len(V)
    os.makedirs(out_dir, exist_ok=True)
    import hashlib
    data = b"".join(blobs)
    bin_name = f"mesh-{hashlib.sha1(data).hexdigest()[:10]}.bin"   # a page never pairs old offsets with new bytes
    with open(os.path.join(out_dir, bin_name), "wb") as fh:
        fh.write(data)
    meta = dict(
        made=time.strftime("%Y-%m-%d %H:%M"), units="mm", up="z",
        source="Desktop\\000Assembly.step (cold parts), Magnetic Trap Assembly V3.step, nozzle_clamp.step",
        quant=dict(lo=lo.tolist(), scale=scale.tolist(), note="mm = lo + (int16 + 32767) * scale"),
        layout="per part: pos int16 x3, nrm int8 x4, idx uint16 x3 (local), w uint8 x len(nodes) when "
               "more than one node; offsets in bytes",
        bin=bin_name, bytes=offset, triangles=int(sum(len(p["T"]) for p in parts)),
        cube_center=CUBE_C.tolist(),
        trap_placement="on the cube's bottom flange, front toward the viewport, post toward the tree (Lucas 12-21); matrix from the CAD as-built",
        trap_matrix=TRAP_M.tolist(),
        parts=meta_parts,
        markers={k: {**{kk: vv for kk, vv in v.items() if kk != "at"}, "at": np.round(v["at"], 2).tolist()}
                 for k, v in markers.items()},
        groups={"vessel": "LN2 vessel", "tree": "Al tree", "straps": "braids and straps",
                "fingers": "cold fingers", "cube": "cube", "viewports": "viewports",
                "xe": "Xe tee, feedthrough, nozzle clamp", "trap": "magnetic trap", "supports": "hangers"},
    )
    with open(os.path.join(out_dir, "mesh.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=0)
    log(f"wrote {out_dir} ({bin_name}): {len(parts)} parts, {meta['triangles']} triangles, {offset / 1e6:.2f} MB "
        f"({time.time() - t0:.0f} s)")
    return meta
