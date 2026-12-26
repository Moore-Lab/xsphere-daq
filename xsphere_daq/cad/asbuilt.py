"""Build the as-built cryostat: the Fusion export plus the changes in asbuilt.json.

    python -m xsphere_daq.cad build [--out DIR]

Writes to DIR (asbuilt.json "out", Desktop\\CAD\\asbuilt):
  parts/<id>.brep      every solid in the assembly frame (mm, z up)
  parts.json           id, name, path (the thermal package's spelling), source, change, warm,
                       material (a guess by name), vol, area, centroid, tight box, file
  placements.json      the frames the changes used (cube centre, bottom face, the trap's 4x4 ...)
  000Assembly_asbuilt.step   the same solids, named, grouped by top-level assembly (flat)

Part ids: the Fusion export's solids keep their index (0..165 for the 12-20 export), as the
thermal package's cad_parts did. Removed solids are listed with removed=true and no file. Added
solids: the trap 200+, the nozzle clamp 900, its braids 901-904, the cold fingers' screws into the
cube 910-917. A changed solid keeps its id and gets the change's id in `change` (the cube and both
cold fingers since cube-screwed-plates).
"""
from __future__ import annotations

import json
import os
import time

import numpy as np

from . import step as S

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "asbuilt.json")
WARM = ("frame Copy", "MB1824", "Outer Vacuum", "KF Parts", "SS-8-VCR", "Window covers")
BRAID_OD = 0.22 * 25.4
AWG6_MM2 = 13.30


def config():
    return json.load(open(CONFIG))


def material(name: str) -> str:
    """A guess from the name; the thermal package has its own table."""
    if any(w in name for w in WARM):
        return "resin" if "Window covers" in name else "al6061" if any(k in name for k in WARM[:2]) else "ss304"
    n = name.split("/")[-1]                  # the part itself ('Top pole+magnet:1/durso_pole_top:1')
    if "nozzle_clamp" in n or "nozzle_braid" in n or "Cu Strap" in n or "ga-0275" in n:
        return "cu"
    if "Brass" in n:
        return "brass"
    if "face clamp" in n:
        return "resin"
    if "g10_rod" in n:
        return "g10"
    if "CF Tree" in n or "Cold Finger" in n:
        return "al6061"
    if "magnet" in n:
        return "ndfeb"
    if "pole" in n and "Clamp" not in n:
        return "hiperco"
    if any(k in n for k in ("base_V3", "mount_V3", "Pole Clamp")):
        return "al6061"          # assumed (REPORT.md open question 1)
    return "ss304"


def rot_z(deg):
    a = np.radians(deg)
    M = np.eye(4)
    M[:2, :2] = [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    return M


def trans(v):
    M = np.eye(4)
    M[:3, 3] = v
    return M


# ------------------------------------------------------------------ frames --
def cube_frame(parts):
    """Centre and face planes of the 6-way cube (cu6-0275), from its planar faces."""
    cube = next(p for p in parts if p["name"].endswith("cu6-0275:1"))
    F = S.planar_faces(cube["shape"])
    out = {}
    for ax, nm in enumerate("xyz"):
        e = np.eye(3)[ax]
        hi = max(d for n, d, a in F if n @ e > 0.999)
        lo = -max(d for n, d, a in F if n @ -e > 0.999)
        out[f"{nm}_lo"], out[f"{nm}_hi"] = lo, hi
    out["centre"] = [(out[f"{k}_lo"] + out[f"{k}_hi"]) / 2 for k in "xyz"]
    out["bottom_bolts"] = S.holes(cube["shape"], axis=2, rmin=2.0, rmax=3.5)
    return out


def feedthrough_back_x(parts):
    """x of the back (+x) face of the Xe feedthrough's CF flange (the largest +x plane)."""
    ft = [p for p in parts if p["name"].startswith("Xe feedthrough") and p["props"]["vol"] > 10e3][0]
    F = [(a, d) for n, d, a in S.planar_faces(ft["shape"]) if n[0] > 0.999]
    return max(F)[1]


# ------------------------------------------------------------------ the trap --
def trap_matrix(trap_parts, cube, deg):
    """Trap frame -> assembly: the blank's centre to the cube's axis, its top face on the cube's
    bottom face, rotated deg about z. Checks the blank's bolt holes against the cube's."""
    blank = next(p for p in trap_parts if "Blank" in p["name"])
    H = S.holes(blank["shape"], axis=2, rmin=3.0, rmax=3.6)
    if len(H) != 6:
        raise ValueError(f"expected 6 bolt holes in the trap's blank, found {len(H)}")
    cxy = np.mean([[h[0], h[1]] for h in H], axis=0)
    top = max(d for n, d, a in S.planar_faces(blank["shape"]) if n[2] > 0.999)
    c = cube["centre"]
    M = trans([c[0], c[1], cube["z_lo"]]) @ rot_z(deg) @ trans([-cxy[0], -cxy[1], -top])
    got = sorted((M @ np.array([h[0], h[1], 0.0, 1.0]))[:2].round(2).tolist() for h in H)
    want = sorted([b[0], b[1]] for b in cube["bottom_bolts"])
    miss = max(min(np.hypot(g[0] - w[0], g[1] - w[1]) for w in want) for g in got)
    if miss > 0.3:
        raise ValueError(f"the trap's bolt holes miss the cube's by {miss:.2f} mm at {deg} deg "
                         "(allowed: 30 + 60k deg)")
    return M, dict(blank_centre_trap_frame=cxy.tolist(), blank_top_z_trap_frame=top, bolt_miss_mm=miss)


# ------------------------------------------------------------ nozzle braids --
CLAMP_T = 12.7          # the nozzle clamp's thickness (its back face is x_face + CLAMP_T)
CLAMP_HOLE = (25.43, -14.68)   # its lower 1/4-20 tapped holes, across and up from the tube axis
ROOT_SCREW = (9.0, 25.4)       # the braids' screw in the root: behind the clamp's back face, across


def braid_solids(x_face, axis_y, axis_z, root_z, floor_z, length=125.0):
    """The four nozzle braids as two pairs, one each side of the tube axis (Lucas's photos 12-21):
    both lugs of a pair share one screw in the underside of the tree's root (the top of the tree),
    just behind the clamp, and one screw in the clamp's lower tapped hole on that side. The root's
    lugs hang their barrels straight down; the clamp's point theirs out along +x. Each braid drops
    from the root, loops back behind the clamp and returns, along +x's opposite, into its clamp
    lug. Drawn about `length` mm from lug face to lug face, like the real ones."""
    from build123d import Circle, FilletPolyline, Plane, Vector, sweep
    r = BRAID_OD / 2
    x0 = x_face + CLAMP_T                                # the clamp's back face
    xr = x0 + ROOT_SCREW[0]
    z_bot = floor_z + r + 4.0                            # clear of the bottom plate
    zc = axis_z + CLAMP_HOLE[1]

    def route(s, dr, dc, x_out):
        yr = axis_y + s * (ROOT_SCREW[1] + dr)
        ycl = axis_y + s * (CLAMP_HOLE[0] + dc)
        pts = [(xr, yr, root_z - 0.5), (xr, yr, z_bot), (x_out, ycl, z_bot), (x_out, ycl, zc),
               (x0 + 0.5, ycl, zc)]
        return FilletPolyline(*[Vector(*map(float, p)) for p in pts], radius=4.0)

    out = []
    for s in (-1.0, 1.0):
        for dr, dc in ((-8.0, -6.0), (8.0, 6.0)):     # the two lugs of a pair fan out on their screw
            x_out = x0 + 34.0
            for _ in range(3):                           # set the loop's depth for the length
                x_out += (length - route(s, dr, dc, x_out).length) / 2
            path = route(s, dr, dc, x_out)
            prof = Circle(r).located(Plane(origin=path @ 0, z_dir=path % 0).location)
            out.append((sweep(prof, path=path).wrapped, path.length))
    return out


# ---------------------------------------------------- cold fingers on the cube --
def _solid(shape):
    """The one solid in a boolean's result."""
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    ex = TopExp_Explorer(shape, TopAbs_SOLID)
    out = []
    while ex.More():
        out.append(TopoDS.Solid(ex.Current()))
        ex.Next()
    if len(out) != 1:
        raise ValueError(f"expected one solid, got {len(out)}")
    return out[0]


def _zcyl(x, y, z0, z1, r, r_top=None):
    """A cylinder (or, with r_top, a cone frustum) along z from z0 to z1."""
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeCone, BRepPrimAPI_MakeCylinder
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    up = z1 > z0
    ax = gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1 if up else -1))
    if r_top is None:
        return BRepPrimAPI_MakeCylinder(ax, r, abs(z1 - z0)).Shape()
    return BRepPrimAPI_MakeCone(ax, r, r_top, abs(z1 - z0)).Shape()


def screwed_plates(asm, cube, prm):
    """The cold fingers screwed to the cube (Lucas 12-21: no threaded rods; the cube is tapped, the
    plates have through holes). Returns ({id: new shape} for the cube and both plates, [screws]).

    The plates lose their front ears (the export's 101.6 mm wide head in front of the cube, which
    held the front rods): they end `front_proud_mm` in front of the cube's front face. Each gets
    four clearance holes, the cube four tapped holes in its top and bottom faces (drawn at the
    thread's major diameter, so a screw fits without overlap), on a square of side `square_mm`
    centred on the cube's axis. Screws: button heads on the top plate, socket heads under the
    bottom one, `length_mm` under the head."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
    from OCP.gp import gp_Pnt
    cx, cy, _ = cube["centre"]
    a = prm["square_mm"] / 2
    r_t, r_c = prm["thread_d_mm"] / 2, prm["clear_d_mm"] / 2
    xy = [(cx + sx * a, cy + sy * a) for sx in (-1, 1) for sy in (-1, 1)]
    new = {}
    cu = next(p for p in asm if p["name"].endswith("cu6-0275:1"))
    sh = cu["shape"]
    for x, y in xy:
        for face, s in ((cube["z_hi"], -1), (cube["z_lo"], 1)):
            sh = BRepAlgoAPI_Cut(sh, _zcyl(x, y, face - s, face + s * prm["tap_depth_mm"], r_t)).Shape()
    new[cu["id"]] = _solid(sh)
    screws = []
    for nm, s, head in (("Cold Finger V1:2", 1, "button"), ("Cold Finger V1:1", -1, "socket")):
        p = next(q for q in asm if q["name"].endswith(nm))
        lo, hi = p["props"]["bbmin"], p["props"]["bbmax"]
        keep = BRepPrimAPI_MakeBox(gp_Pnt(cube["x_lo"] - prm["front_proud_mm"], lo[1] - 1, lo[2] - 1),
                                   gp_Pnt(hi[0] + 1, hi[1] + 1, hi[2] + 1)).Shape()
        sh = BRepAlgoAPI_Common(p["shape"], keep).Shape()
        for x, y in xy:
            sh = BRepAlgoAPI_Cut(sh, _zcyl(x, y, lo[2] - 1, hi[2] + 1, r_c)).Shape()
        new[p["id"]] = _solid(sh)
        face = hi[2] if s > 0 else lo[2]                     # the plate's outer face, under the head
        d, h = prm[head + "_head_mm"]
        for x, y in xy:
            shank = _zcyl(x, y, face, face - s * prm["length_mm"], r_t)
            hd = _zcyl(x, y, face, face + s * h, d / 2, r_top=d / 4 if head == "button" else None)
            screws.append((head, _solid(BRepAlgoAPI_Fuse(shank, hd).Shape())))
    return new, screws


# ------------------------------------------------------------------- build --
def build(out=None, step_file=True, log=print):
    cfg = config()
    out = out or cfg["out"]
    src = cfg["sources"]
    t0 = time.time()
    log(f"reading {src['assembly']} ...")
    asm = S.read_step(src["assembly"])
    for i, p in enumerate(asm):
        p["id"] = i
        p["source"] = os.path.basename(src["assembly"])
        p["props"] = S.props(p["shape"])
    log(f"  {len(asm)} solids ({time.time() - t0:.0f} s)")
    cube = cube_frame(asm)
    fx = feedthrough_back_x(asm)
    branch_p = next(p for p in asm if "CF Tree Branch" in p["name"])["props"]
    root_p = next(p for p in asm if "CF Tree Root" in p["name"])["props"]
    trunk_x0 = min(p["props"]["bbmin"][0] for p in asm if "CF Tree Trunk" in p["name"])
    place = dict(cube=cube, feedthrough_back_x=fx, branch_box=[branch_p["bbmin"], branch_p["bbmax"]],
                 root_box=[root_p["bbmin"], root_p["bbmax"]], trunk_x0=trunk_x0, changes={})

    removed = set()
    added = []
    for ch in cfg["changes"]:
        if ch.get("in_fusion"):
            log(f"  {ch['id']}: in the Fusion export already, skipped")
            continue
        for nm in ch.get("remove", []):
            hit = [p for p in asm if p["name"] == nm]
            if len(hit) != 1:
                raise ValueError(f"{ch['id']}: '{nm}' matches {len(hit)} solids")
            removed.add(hit[0]["id"])
        kind = ch.get("add")
        if kind == "trap":
            tp = S.read_step(src["trap"])
            M, info = trap_matrix(tp, cube, ch["rotate_deg"])
            for k, q in enumerate(tp):
                sh = S.transform(q["shape"], M)
                added.append(dict(id=200 + k, name="Magnetic Trap:1/" + q["name"], k=q["k"], shape=sh,
                                  source=os.path.basename(src["trap"]), change=ch["id"]))
            place["changes"][ch["id"]] = dict(matrix=M.round(6).tolist(), **info)
        elif kind == "nozzle_clamp":
            sh = S.read_step(src["nozzle_clamp"])[0]["shape"]
            M = trans([fx, cube["centre"][1], cube["centre"][2]]) @ rot_z(-90)
            added.append(dict(id=900, name="Nozzle Clamp:1/nozzle_clamp:1", k=0, shape=S.transform(sh, M),
                              source=os.path.basename(src["nozzle_clamp"]), change=ch["id"]))
            place["changes"][ch["id"]] = dict(matrix=M.round(6).tolist())
        elif kind == "nozzle_braids":
            L = []
            for k, (sh, length) in enumerate(braid_solids(fx, cube["centre"][1], cube["centre"][2],
                                                          root_p["bbmin"][2], branch_p["bbmax"][2])):
                added.append(dict(id=901 + k, name=f"Nozzle Clamp:1/nozzle_braid:{k + 1}", k=0, shape=sh,
                                  source="drawn", change=ch["id"], length_mm=length))
                L.append(length)
            place["changes"][ch["id"]] = dict(drawn_lengths_mm=L, real_length_mm=125.0)
        elif kind == "plate_screws":
            new, screws = screwed_plates(asm, cube, ch["params"])
            for p in asm:
                if p["id"] in new:
                    p["shape"], p["props"], p["change"] = new[p["id"]], S.props(new[p["id"]]), ch["id"]
            n = {"button": 0, "socket": 0}
            for k, (head, sh) in enumerate(screws):
                n[head] += 1
                added.append(dict(id=910 + k, name=f"Cube_SubAssembly:1/Brass {head.title()} Head Plate Screw:{n[head]}",
                                  k=0, shape=sh, source="drawn", change=ch["id"]))
            c = cube["centre"]
            place["changes"][ch["id"]] = dict(changed_ids=sorted(new), screw_xy=[
                [c[0] + sx * ch["params"]["square_mm"] / 2, c[1] + sy * ch["params"]["square_mm"] / 2]
                for sx in (-1, 1) for sy in (-1, 1)], plate_front_x=cube["x_lo"] - ch["params"]["front_proud_mm"])
        log(f"  {ch['id']}: done")

    os.makedirs(os.path.join(out, "parts"), exist_ok=True)
    rows = []
    for p in asm + added:
        r = dict(id=p["id"], name=p["name"], path=S.thermal_path(p["name"]), source=p["source"],
                 change=p.get("change"), warm=any(w in p["name"] for w in WARM),
                 material=material(p["name"]))
        if p["id"] in removed:
            r["removed"] = True
            rows.append(r)
            continue
        r.update(p.get("props") or S.props(p["shape"]))
        if "length_mm" in p:
            r["length_mm"] = p["length_mm"]
        r["file"] = f"parts/{p['id']:04d}.brep"
        S.write_brep(p["shape"], os.path.join(out, r["file"]))
        rows.append(r)
    meta = dict(built=time.strftime("%Y-%m-%d %H:%M:%S"), config=CONFIG, sources=src,
                source_mtime={k: time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(v)))
                              for k, v in src.items()},
                changes=[c["id"] for c in cfg["changes"] if not c.get("in_fusion")])
    json.dump(dict(meta=meta, parts=rows), open(os.path.join(out, "parts.json"), "w"), indent=0)
    json.dump(place, open(os.path.join(out, "placements.json"), "w"), indent=1, default=float)
    log(f"wrote {len(rows) - len(removed)} solids ({len(removed)} removed, {len(added)} added) to {out} "
        f"({time.time() - t0:.0f} s)")
    if step_file:
        write_step([p for p in asm + added if p["id"] not in removed], os.path.join(out, "000Assembly_asbuilt.step"))
        log(f"wrote 000Assembly_asbuilt.step ({time.time() - t0:.0f} s)")
    return rows, place


def write_step(parts, fn):
    """The solids, named, under one compound per top-level assembly."""
    from build123d import Compound, Solid, export_step
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopoDS import TopoDS
    groups = {}
    for p in parts:
        top = p["name"].split("/")[0]
        sh = p["shape"]
        s = Solid(TopoDS.Solid(sh) if sh.ShapeType() == TopAbs_SOLID else sh)
        s.label = p["name"].split("/")[-1]
        groups.setdefault(top, []).append(s)
    kids = [Compound(label=g, children=v) for g, v in groups.items()]
    export_step(Compound(label="000Assembly_asbuilt", children=kids), fn)
