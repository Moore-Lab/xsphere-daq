"""Geometry for the thermal network, from the CAD (000Assembly.step, Magnetic Trap Assembly V3.step).

Run once:  python -m xsphere_daq.thermal geometry   ->  geometry.json (needs OCP and the BREPs)

What it extracts
- mass of every cold part (CAD volume x density of its material);
- superelements (port conductance matrices, k = 1 W/m/K) of the parts whose shape matters:
  the cube, the two cold fingers, a viewport flange, and the trap's base;
- 1D conduction factors (A/L) of the simple parts: tree trunks, the plates' brass screws, straps, Xe tube.

Parts the CAD session changed or added (Desktop\CAD\asbuilt, docs/cad.md) are read from its as-built;
since 12-21 22:05 that is change `cube-screwed-plates`: the cube (65) with eight tapped holes, the cold
fingers (70, 71) without their front ears and with four clearance holes each, eight brass screws
(910-917), and no brass threaded rods (105-108 removed).

Coordinates are the assembly's, in mm. z is up. The cube centre is (-115.2, -12.3, 420.5):
x -150..-80, y -47..23, z 386..455. Faces: +z top viewport, -z bottom viewport, +y, -y and
-x viewports, +x the Xe tee. The cold fingers are screwed to the top and bottom faces; the tree sits
under the LN2 vessel at x 59..186.
"""
from __future__ import annotations

import json
import os

import numpy as np

from . import cad  # noqa: E402
from . import materials as M  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
# The per-part BREPs taken out of Desktop\000Assembly.step, the trap STEP and nozzle_clamp.step
# (85 MB, not in git): the analysis folder of 2026-12-20, or XSPHERE_THERMAL_PARTS.
PARTS = os.environ.get("XSPHERE_THERMAL_PARTS") or os.path.join(
    os.path.dirname(os.path.dirname(HERE)), "runs", "thermal_20261220", "cad_parts")
# The CAD session's as-built: the parts of these changes come from it, removed parts are left out.
ASBUILT = os.environ.get("XSPHERE_CAD_ASBUILT") or os.path.join(
    os.path.expanduser("~"), "Desktop", "CAD", "asbuilt")
ASBUILT_CHANGES = ("cube-screwed-plates",)
# Each superelement's voxel model, kept for cadmesh.py (it shades the CAD from the port temperatures).
KEEP = {}
H = 1.5   # voxel pitch, mm
CUBE_C = np.array([-115.2, -12.3, 420.5])
CUBE_LO = np.array([-150.2, -47.3, 385.5])
CUBE_HI = np.array([-80.2, 22.7, 455.5])
R_FLANGE = 34.93          # 2.75" CF flange radius
R_BORE = 19.7             # viewport/cube bore radius
# the brass 1/4-20 screws that hold each cold finger on the cube (as-built, cube-screwed-plates):
# a 2.25" square on the cube's axis; button heads on the top plate, socket heads under the bottom one
SCREW_XY = [(-115.17 + sx * 28.575, -12.34 + sy * 28.575) for sx in (-1, 1) for sy in (-1, 1)]
SCREW_IDS = {"top": (910, 911, 912, 913), "bot": (914, 915, 916, 917)}
SCREW_HEAD_D = {"top": 11.11, "bot": 9.53}     # mm, button / socket head (as-built bounding boxes)
SCREW_HOLE_D = 6.6        # mm, clearance hole in the plate
SCREW_TAP_D = 6.35        # mm, tapped hole in the cube
SCREW_TAP_DEPTH = 9.53    # mm
SCREW_IN_CUBE = 6.35      # mm of thread in the cube (a guess, as the screws' length)

# --------------------------------------------------------------- materials --
def material(path: str) -> str:
    p = path
    if "nozzle_clamp" in p or "nozzle_braid" in p:
        return "cu"
    if "Cu_Strap" in p:
        return "cu"
    if "Brass" in p:
        return "brass"
    if "face_clamp" in p:
        return "resin"
    if "g10_rod" in p:
        return "g10"
    if "CF_Tree" in p or "Cold_Finger" in p:
        return "al6061"
    return "ss304"


def asbuilt_parts():
    fn = os.path.join(ASBUILT, "parts.json")
    if not os.path.exists(fn):
        return []
    return json.load(open(fn))["parts"]


def load_parts():
    """The export's parts, with the as-built's changes (ASBUILT_CHANGES) and removals applied."""
    P = {p["id"]: p for p in json.load(open(os.path.join(PARTS, "cryostat_parts.json")))}
    for q in asbuilt_parts():
        if q.get("removed"):
            P.pop(q["id"], None)
        elif q.get("change") in ASBUILT_CHANGES:
            P[q["id"]] = {**P.get(q["id"], {}), **{k: q[k] for k in ("id", "path", "vol", "area", "bbmin", "bbmax")},
                          "warm": q.get("warm", False), "file": os.path.join(ASBUILT, q["file"])}
    return {i: p for i, p in P.items() if not p.get("warm")}


def brep_file(pid: int) -> str:
    """A cryostat part's BREP: the as-built's if one of ASBUILT_CHANGES touched it, else the export's."""
    for q in asbuilt_parts():
        if q["id"] == pid and not q.get("removed") and q.get("change") in ASBUILT_CHANGES:
            return os.path.join(ASBUILT, q["file"])
    return os.path.join(PARTS, f"cryostat_{pid:04d}.brep")


def masses(parts):
    out = {}
    for i, p in parts.items():
        mat = material(p["path"])
        out[i] = dict(path=p["path"], mat=mat, kg=p["vol"] * 1e-9 * M.rho(mat), vol_cm3=p["vol"] / 1e3)
    return out


def voxel_part(fn, h=H):
    sh = cad.load_brep(os.path.join(PARTS, fn))
    occ, lo = cad.voxelize(cad.triangles(sh), h)
    return cad.VoxelPart(occ, lo, h)


# ------------------------------------------------------------ superelements --
def cube_superelement(rtd_spots):
    """The 6-way cube. Side-face flange contacts are split into upper and lower halves so that
    an isothermal port does not short the cube from top to bottom."""
    vp = voxel_part(brep_file(65))
    x, y, z = vp.xyz.T
    surf = vp.surface()
    h = vp.h

    def face(axis, sign):
        v = [x, y, z][axis]
        return surf & ((v > CUBE_HI[axis] - h) if sign > 0 else (v < CUBE_LO[axis] + h))

    def rad(axis):
        o = [k for k in range(3) if k != axis]
        return np.hypot(*[[x, y, z][k] - CUBE_C[k] for k in o])

    # thermometer pills first (they win over the face they sit on)
    for name, (pos, r) in rtd_spots.items():
        vp.add_port(name, surf & (np.linalg.norm(vp.xyz - np.asarray(pos), axis=1) < r))
    vp.add_port("top_flange", face(2, +1) & (rad(2) < R_FLANGE))
    vp.add_port("top_corners", face(2, +1) & (rad(2) >= R_FLANGE))
    vp.add_port("bot_flange", face(2, -1) & (rad(2) < R_FLANGE))
    vp.add_port("bot_corners", face(2, -1) & (rad(2) >= R_FLANGE))
    # the tapped holes the plates' screws go into (cube-screwed-plates): each hole's wall is a port of
    # its own, where that screw's thread is (one port for all four would tie the corners together
    # through the cube, and the RTD pills sit 6.5 mm from a hole's axis)
    for i, (cx, cy) in enumerate(SCREW_XY):
        tap = np.hypot(x - cx, y - cy) < SCREW_TAP_D / 2 + h
        vp.add_port(f"top_thread{i}", surf & tap & (z > CUBE_HI[2] - SCREW_TAP_DEPTH - h))
        vp.add_port(f"bot_thread{i}", surf & tap & (z < CUBE_LO[2] + SCREW_TAP_DEPTH + h))
    for nm, axis, sign in [("py", 1, +1), ("my", 1, -1), ("mx", 0, -1), ("px", 0, +1)]:
        f = face(axis, sign) & (rad(axis) < R_FLANGE)
        vp.add_port(f"{nm}_up", f & (z >= CUBE_C[2]))
        vp.add_port(f"{nm}_dn", f & (z < CUBE_C[2]))
    names, G, share = vp.reduce()
    KEEP["cube"] = vp
    exposed = {}
    # bare outer surface (corners of the four side faces and the edges): radiates
    bare = surf.copy()
    for m in vp.ports.values():
        bare &= ~m
    exposed["bare_m2"] = float((vp.exposed * bare).sum() * (h * 1e-3) ** 2)
    return dict(names=names, G=G.tolist(), share=share.tolist(), vol_m3=vp.volume_m3, mat="ss304", **exposed)


def cold_finger_superelement(fn, top: bool, heater_x=-40.0, rtd_x=(-32.0, -20.0)):
    """A cold-finger plate. Ports: strap end, contact with the cube face corners, the rim of the
    hole around the viewport flange, the four screws that hold it on the cube (clearance holes and
    the seat under the heads), the heater bore, the RTD pill."""
    vp = voxel_part(fn)
    x, y, z = vp.xyz.T
    surf = vp.surface()
    h = vp.h
    z0, z1 = vp.xyz[:, 2].min() - h / 2, vp.xyz[:, 2].max() + h / 2
    zmid = 0.5 * (z0 + z1)
    y0, y1 = vp.xyz[:, 1].min() - h / 2, vp.xyz[:, 1].max() + h / 2
    # pill on the long side edge (the y = +38.5 edge on the top finger, -63.1 on the bottom one)
    edge_y = y1 if top else y0
    vp.add_port("rtd", surf & (np.abs(y - edge_y) < h) & (x > rtd_x[0]) & (x < rtd_x[1]))
    # cartridge heater, 1/4" x 1", drilled in from the same side edge at heater_x, mid-thickness
    hb = (np.hypot(x - heater_x, z - zmid) < 3.2) & (np.abs(y - edge_y) < 26.0)
    vp.add_port("heater", hb)
    vp.add_port("strap", surf & (x > 8.0))
    face_z = z0 if top else z1                     # the face that sits on the cube
    in_sq = (x > CUBE_LO[0]) & (x < CUBE_HI[0]) & (y > CUBE_LO[1]) & (y < CUBE_HI[1])
    r_axis = np.hypot(x - CUBE_C[0], y - CUBE_C[1])
    vp.add_port("cube", surf & (np.abs(z - face_z) < h) & in_sq & (r_axis > 35.05))
    vp.add_port("rim", surf & (np.abs(r_axis - 35.05) < h) & (np.abs(z - face_z) >= h))
    # screws (cube-screwed-plates): the clearance holes' walls and the outer face under the heads
    r_s = np.min([np.hypot(x - cx, y - cy) for cx, cy in SCREW_XY], axis=0)
    out_z = z1 if top else z0
    head_r = SCREW_HEAD_D["top" if top else "bot"] / 2
    vp.add_port("screws", surf & (r_s < head_r + h / 2) & ((np.abs(z - out_z) < h) | (r_s < SCREW_HOLE_D / 2 + h)))
    names, G, share = vp.reduce()
    KEEP["cf_top" if top else "cf_bot"] = vp
    bare = surf.copy()
    for m in vp.ports.values():
        bare &= ~m
    return dict(names=names, G=G.tolist(), share=share.tolist(), vol_m3=vp.volume_m3, mat="al6061",
                bare_m2=float((vp.exposed * bare).sum() * (h * 1e-3) ** 2), heater_x=heater_x)


def viewport_superelement():
    """A 2.75" zero-length viewport's metal (the top one, axis z). Ports: the face on the cube
    split in two halves (+x / -x of the axis, standing in for up / down on a side face),
    the outer rim split the same way, and the bore where the glass is sealed."""
    vp = voxel_part("cryostat_0069.brep", h=1.0)
    x, y, z = vp.xyz.T
    surf = vp.surface()
    h = vp.h
    r = np.hypot(x - CUBE_C[0], y - CUBE_C[1])
    zf = vp.xyz[:, 2].min()
    face = surf & (z < zf + h) & (r > 24.0)
    vp.add_port("face_a", face & (x >= CUBE_C[0]))
    vp.add_port("face_b", face & (x < CUBE_C[0]))
    rim = surf & (r > R_FLANGE - h)
    vp.add_port("rim_a", rim & (x >= CUBE_C[0]))
    vp.add_port("rim_b", rim & (x < CUBE_C[0]))
    vp.add_port("bore", surf & (r < R_BORE + h) & (z > zf + 2 * h))
    names, G, share = vp.reduce()
    KEEP["viewport"] = vp
    return dict(names=names, G=G.tolist(), share=share.tolist(), vol_m3=vp.volume_m3, mat="ss304")


def nozzle_clamp_superelement():
    """The copper nozzle clamp (add_nozzle_clamp.py placed it behind the feedthrough flange).
    Ports: the face bolted to the flange, the heater bore (1" cartridge above the tube bore),
    the four lug pads on the back face."""
    vp = voxel_part("cryostat_nozzle_clamp.brep", h=1.0)
    x, y, z = vp.xyz.T
    surf = vp.surface()
    h = vp.h
    x0 = vp.xyz[:, 0].min() - h / 2
    x1 = vp.xyz[:, 0].max() + h / 2
    r = np.hypot(y - (-12.3), z - 420.5)
    vp.add_port("heater", (np.hypot(x - (x0 + 6.35), y - (-12.3)) < 3.2) & (z > 429.5))
    vp.add_port("flange", surf & (x < x0 + h) & (r > 9.6))
    lug = np.zeros(len(x), bool)
    for dy in (-25.4, 25.4):
        for dz in (-14.7, 14.7):
            lug |= np.hypot(y - (-12.3 + dy), z - (420.5 + dz)) < 7.0
    vp.add_port("lugs", surf & (x > x1 - h) & lug)
    names, G, share = vp.reduce()
    KEEP["noz_clamp"] = vp
    bare = surf.copy()
    for m in vp.ports.values():
        bare &= ~m
    return dict(names=names, G=G.tolist(), share=share.tolist(), vol_m3=vp.volume_m3, mat="cu",
                bare_m2=float((vp.exposed * bare).sum() * (h * 1e-3) ** 2), flange_contact_m2=2409e-6)


# ---------------------------------------------------------------- the trap --
def trap_geometry():
    """Masses and contacts of the trap (its own STEP: flange at z = 0..-11.5, post along +z).
    Materials: CF blank SS; base and mounts assumed Al 6061 (ask); poles Hiperco 50; magnets
    NdFeB; pole clamps assumed Al; set screws SS."""
    T = json.load(open(os.path.join(PARTS, "trap_parts.json")))

    def mat(p):
        if "pole" in p and "Clamp" not in p:
            return "hiperco"
        if "magnet" in p:
            return "ndfeb"
        if "Blank" in p or "Screw" in p:
            return "ss304"
        if "ga-0275" in p:
            return "cu"
        return "al6061"
    parts = [dict(id=p["id"], path=p["path"], mat=mat(p["path"]), vol_cm3=p["vol"] / 1e3,
                  kg=p["vol"] * 1e-9 * M.rho(mat(p["path"])), bbmin=p["bbmin"], bbmax=p["bbmax"],
                  area_mm2=p["area"]) for p in T]
    # base post superelement: ports at the flange foot, the bottom-mount seat, the top-mount seat
    vp = voxel_part("trap_0000.brep", h=1.0)
    x, y, z = vp.xyz.T
    surf = vp.surface()
    vp.add_port("foot", surf & (z < 1.5))
    vp.add_port("bottom_mount", surf & (z > 7.0) & (z < 24.5) & (y > -10.5) & (y < 3.3) & (np.abs(x) < 10.6))
    vp.add_port("top_mount", surf & (z > 42.5) & (z < 54.0) & (np.abs(x) < 16.8))
    names, G, share = vp.reduce()
    KEEP["trap.base"] = vp
    base = dict(names=names, G=G.tolist(), share=share.tolist(), vol_m3=vp.volume_m3)
    return dict(parts=parts, base=base)


def simple_conductors(parts):
    """A/L [m] of the slender parts."""
    out = {}
    tr = np.load(os.path.join(PARTS, "prof_trunk.npy")) if os.path.exists(
        os.path.join(PARTS, "prof_trunk.npy")) else None
    # tree trunk (side plate 89 x 13 mm, between the root at z ~462 and the branch at z ~380)
    A_trunk = 1157e-6
    out["trunk_AoL"] = A_trunk / 0.082           # root-to-branch path length ~82 mm, each plate
    # the brass screws holding each plate on the cube, four per plate (cube-screwed-plates; the four
    # brass threaded rods between the plates are gone, Lucas 12-21). Per screw: the shank, the 1/4-20
    # tensile-stress area (20.5 mm2) from under the head through the 12.7 mm plate to mid-thread; the
    # seat under the head (head minus clearance hole); the thread flanks in the cube (1.5 x the
    # cylinder of the engaged length). ids in the order of SCREW_XY.
    L_shank = (12.7 + SCREW_IN_CUBE / 2) * 1e-3
    out["screws"] = dict(
        AoL=20.5e-6 / L_shank,
        thread_m2=1.5 * np.pi * SCREW_TAP_D * SCREW_IN_CUBE * 1e-6,
        top=dict(ids=list(SCREW_IDS["top"]),
                 head_m2=np.pi / 4 * (SCREW_HEAD_D["top"] ** 2 - SCREW_HOLE_D ** 2) * 1e-6),
        bot=dict(ids=list(SCREW_IDS["bot"]),
                 head_m2=np.pi / 4 * (SCREW_HEAD_D["bot"] ** 2 - SCREW_HOLE_D ** 2) * 1e-6))
    # Cu strap placeholders: 1.2 cm3 over 66 mm each, 7 per finger (the CAD; the real braids differ)
    A_strap = 1.2e-6 / 0.066
    out["straps7_AoL"] = 7 * A_strap / 0.066
    # Xe tube from the feedthrough to the lid: 1/2" OD x 0.04" wall, ~0.6 m (CAD routes it as a rod)
    A_tube = np.pi / 4 * (12.7 ** 2 - 10.67 ** 2) * 1e-6
    out["xe_tube_AoL"] = A_tube / 0.60
    # G10 rods hanging the vessel: 2 x 12.7 mm, 114 mm long
    out["g10_AoL"] = 2 * (np.pi / 4 * 12.7e-3 ** 2) / 0.114
    if tr is not None:
        out["trunk_profile"] = tr.tolist()
    return out


def main():
    parts = load_parts()
    ms = masses(parts)
    rtd = {"rtd_top": ((-150.2, -42.0, 450.0), 4.0), "rtd_bot": ((-150.2, -42.0, 391.0), 4.0)}
    print("cube ...", flush=True)
    cube = cube_superelement(rtd)
    print("cold fingers ...", flush=True)
    cf_top = cold_finger_superelement(brep_file(71), top=True)
    cf_bot = cold_finger_superelement(brep_file(70), top=False)
    print("viewport ...", flush=True)
    vpse = viewport_superelement()
    print("nozzle clamp ...", flush=True)
    noz = nozzle_clamp_superelement()
    print("trap ...", flush=True)
    trap = trap_geometry()
    geo = dict(masses=ms, cube=cube, cf_top=cf_top, cf_bot=cf_bot, viewport=vpse, trap=trap, noz_clamp=noz,
               simple=simple_conductors(parts), rtd_spots={k: v[0] for k, v in rtd.items()},
               asbuilt=dict(changes=list(ASBUILT_CHANGES),
                            built=(json.load(open(os.path.join(ASBUILT, "parts.json")))["meta"].get("built")
                                   if os.path.exists(os.path.join(ASBUILT, "parts.json")) else None)),
               note="G matrices are for k = 1 W/m/K; multiply by k(T) of the part's material.")
    json.dump(geo, open(os.path.join(HERE, "geometry.json"), "w"), indent=1, default=float)
    np.set_printoptions(precision=3, suppress=True, linewidth=200)
    for nm in ("cube", "cf_top", "cf_bot", "viewport", "noz_clamp"):
        d = geo[nm]
        print(nm, d["names"])
        print(np.array(d["G"]) * float(M.k(d["mat"], 160)))
    print("trap base", trap["base"]["names"], np.array(trap["base"]["G"]) * float(M.k("al6061", 160)))


if __name__ == "__main__":
    main()
