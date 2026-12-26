"""The xsphere cryostat as a thermal network, built from geometry.json and a parameter set.

    from model import build, PARAMS
    net = build(PARAMS)                      # LN2 side included
    net = build(PARAMS, tree_bc=True)        # the tree root held at the measured RTD4

Sensors (register -> node):
    t_cube_top  (LJ RTD3, PID 'top' PV)      cube.rtd_top     pill on the cube, near the top edge
    t_cube_bottom (LJ RTD2, PID 'bottom' PV) cube.rtd_bot     pill on the cube, near the bottom edge
    t_cube_nozzle (LJ RTD1, PID 'nozzle' PV) xe_ft            the Xe feedthrough flange, in front of the nozzle clamp
    t_lnvessel_base (PLC RTD4)               root             the tree's top plate, under the vessel
    t_top_clamp (PLC RTD6)                   cf_top.rtd       side edge of the top cold finger
    t_bottom_clamp (PLC RTD5, stuck)         cf_bot.rtd
Heaters: HTR2 (zone top) cf_top.heater, HTR1 (zone bottom) cf_bot.heater, HTR3 (zone nozzle)
noz_clamp.heater: the copper nozzle clamp behind the Xe feedthrough flange (nozzle_clamp.step),
tied to the tree's root (its top plate, under the vessel) by four 6 AWG braids, two pairs hanging
from screws in the root's underside beside the clamp (Lucas's photos, 12-21). RTD1 is in that flange.
The cold fingers are screwed to the cube, four brass screws each, and meet only through it: there are
no threaded rods between them (Lucas 12-21; the CAD as-built's change cube-screwed-plates).

Parameters marked (fit) are calibrated against the hold logs (calibrate.py); the rest are
handbook values or CAD numbers.
"""
from __future__ import annotations

import json
import os

import numpy as np

from . import materials as M
from .network import Cond, Contact, Network, Rad, Rod, Scaled

HERE = os.path.dirname(os.path.abspath(__file__))
GEO = json.load(open(os.path.join(HERE, "geometry.json")))

T_LN2 = 77.35

PARAMS = dict(
    # heaters
    P_full=25.0,          # W at 100 % output, all three (fit); 21.5 V, 1.5 A limit, R 8-15 ohm
    P_ratio_bot=1.0,      # HTR1 full power / P_full
    P_ratio_noz=1.0,      # HTR3 full power / P_full
    P_top_W=21.5 ** 2 / 16.0,  # full power of each heater: 24 V / 36 W cartridges (Lucas 12-20) = 16 ohm,
    P_bot_W=21.5 ** 2 / 16.0,  # so 28.9 W at the NGE's 21.5 V (1.34 A, under the 1.5 A limit), linear in PWM %
    P_noz_W=21.5 ** 2 / 16.0,
    # braids and straps
    s_top=1.0,            # top-finger braids / the CAD's 7 straps (fit)
    s_bot=1.0,            # bottom-finger braids / CAD (fit)
    s_noz=1.0,            # nozzle braids / four 6 AWG Cu wires of L_noz_braid_mm (fit)
    L_noz_braid_mm=125.0, # braid length between lugs (Lucas 12-20; the CAD draws them 125 mm since 12-21)
    h_strap=3000.0,       # W/m2/K at 100 K, strap clamps (Cu on Al, screwed); also the plate screws' seats
    n_contact=1.0,        # every joint conductance goes as (T/100 K)^n (fit)
    # joints
    h_clamp=600.0,        # W/m2/K at 100 K, cold finger on the cube-face corners, held by its four screws (fit)
    h_cf=3000.0,          # W/m2/K at 100 K, CF flange to cube (bolted, Cu gasket)
    h_tree=3000.0,        # W/m2/K at 100 K, tree trunks to root / branch (grease)
    h_vessel=1500.0,      # W/m2/K at 100 K, tree root to the vessel's bottom flange (fit, LN2 side)
    G_rim=0.02,           # W/K, cold-finger hole rim to the viewport flange rim (0.12 mm gap)
    h_noz_ft=3000.0,      # W/m2/K at 100 K, copper clamp on the SS feedthrough flange, 2409 mm2 (fit)
    G_noz_root=0.0,       # W/K, clamp touching the tree's top plate (root); CAD clearance 0.05 mm (test)
    G_fingers=0.0,        # W/K, a direct link between the two cold fingers (test only: none on the rig since 12-21)
    G_glass_seal=0.30,    # W/K, viewport glass edge to its metal sleeve
    h_trap_foot=1500.0,   # W/m2/K, trap post on its CF blank (screwed)
    h_trap_mount=1000.0,  # W/m2/K, mounts on the post, poles in the mounts
    A_top_mount_mm2=15.0, # effective contact of the top mount on the post (set screws, edges)
    A_trap_foot_mm2=118.0,  # post on its blank: washers (CAD flat seat would be 517)
    # radiation
    eps_metal=0.06,       # outer metal surfaces seen by the 295 K chamber (fit; mylar lowers it)
    eps_glass=0.85,       # viewport glass
    F_glass=0.8,          # view factor window -> warm chamber window/jacket
    eps_trap=0.25,        # trap metal inside the cube
    T_room=295.0,
    C_scale=1.0,          # multiplies the CAD heat capacities on the cube side (fit on swings)
    C_noz=1.0,            # further factor on the nozzle zone's heat capacity (fit on the nozzle's swings)
    # LN2 side
    G_boil=30.0,          # W/K, LN2 to the vessel's bottom flange when wetted
    wet=1.0,              # wetted fraction (0 = dry vessel)
    # trap materials and mounting face
    trap_face="bot",      # the cube's bottom flange: its CF blank replaces the bottom viewport (Lucas 12-21)
    trap_body="al6061",
)

GLASS_R = 0.0235          # m, viewport glass radius
GLASS_T = 0.0033          # m
GLASS_CLEAR = np.pi * 0.019 ** 2


def _add_superelement(net, prefix, se, mat, mass_kg, Tref=150.0):
    """Nodes <prefix>.<port>; pairwise links from the k=1 port matrix, scaled by k(T)."""
    G = np.array(se["G"])
    names = se["names"]
    kref = float(M.k(mat, Tref))
    for n, sh in zip(names, se["share"]):
        net.node(f"{prefix}.{n}", masses=[(mat, mass_kg * sh)])
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            g = -G[i, j]
            if g > 1e-6:
                net.add(Scaled(net.i(f"{prefix}.{names[i]}"), net.i(f"{prefix}.{names[j]}"),
                               g * kref, mat, Tref, label=f"{prefix}"))


def build(p=None, tree_bc=False, T_tree=None, include_trap=True):
    p = {**PARAMS, **(p or {})}
    g = GEO
    ms = {int(k): v for k, v in g["masses"].items()}

    def kg(*ids):
        return sum(ms[i]["kg"] for i in ids)

    net = Network()
    net.p = p
    ovc = net.node("ovc", fixed=lambda t: p["T_room"])

    # ------------------------------------------------------------ LN2 side
    if not tree_bc:
        net.node("ln2", fixed=lambda t: T_LN2)
        net.node("vessel_bot", masses=[("ss304", kg(63, 54, 55))])
        net.node("vessel_wall", masses=[("ss304", kg(52))])
        net.node("vessel_top", masses=[("ss304", kg(53, 56, 57, 58, 59, 60, 61, 62))])
        net.add(Cond(net.i("ln2"), net.i("vessel_bot"), p["G_boil"] * p["wet"], "LN2 boiling"))
        net.add(Cond(net.i("ln2"), net.i("vessel_wall"), 0.5 * p["G_boil"] * p["wet"], "LN2 wall"))
        A_tube = ms[52]["vol_cm3"] * 1e-6 / 0.247
        net.add(Rod(net.i("vessel_bot"), net.i("vessel_wall"), "ss304", A_tube / 0.12))
        net.add(Rod(net.i("vessel_wall"), net.i("vessel_top"), "ss304", A_tube / 0.13))
        net.add(Rod(ovc, net.i("vessel_top"), "g10", g["simple"]["g10_AoL"], "G10 hangers"))
        net.add(Rad(ovc, net.i("vessel_bot"), p["eps_metal"] * 0.045))
        net.add(Rad(ovc, net.i("vessel_wall"), p["eps_metal"] * 0.08))
        net.add(Rad(ovc, net.i("vessel_top"), p["eps_metal"] * 0.10))

    # ------------------------------------------------------------ tree
    root = net.node("root", masses=[("al6061", kg(130, 138)), ("brass", 7 * 0.0035)],
                    fixed=(T_tree if tree_bc else None))
    net.node("trunks", masses=[("al6061", kg(128, 161))])
    net.node("branch", masses=[("al6061", kg(129, 153)), ("brass", 7 * 0.0035)])
    AoL_tr = g["simple"]["trunk_AoL"]
    # two plates, root -> mid and mid -> branch, plus the greased bolted joints at both ends
    net.add(Rod(net.i("root"), net.i("trunks"), "al6061", 2 * AoL_tr * 2, "trunks upper"))
    net.add(Rod(net.i("trunks"), net.i("branch"), "al6061", 2 * AoL_tr * 2, "trunks lower"))
    tj_root = net.node("tj_root")
    tj_branch = net.node("tj_branch")
    # joint nodes carry no mass: place them in series by splitting the rods
    net.links = [L for L in net.links if L.label not in ("trunks upper", "trunks lower")]
    net.add(Contact(net.i("root"), tj_root, p["h_tree"], 2 * 859e-6, p["n_contact"], "trunk-root joints"))
    net.add(Rod(tj_root, net.i("trunks"), "al6061", 2 * AoL_tr * 2, "trunks upper"))
    net.add(Rod(net.i("trunks"), tj_branch, "al6061", 2 * AoL_tr * 2, "trunks lower"))
    net.add(Contact(tj_branch, net.i("branch"), p["h_tree"], 2 * 975e-6, p["n_contact"], "trunk-branch joints"))
    nodes_light = [tj_root, tj_branch]
    if not tree_bc:
        net.add(Contact(net.i("vessel_bot"), root, p["h_vessel"], 8996e-6, p["n_contact"], "root on vessel"))
    net.add(Rad(ovc, root, p["eps_metal"] * 0.030))
    net.add(Rad(ovc, net.i("trunks"), p["eps_metal"] * 0.050))
    net.add(Rad(ovc, net.i("branch"), p["eps_metal"] * 0.025))

    # ------------------------------------------------------------ cold fingers
    for side, pid, src, s in (("top", 71, "root", p["s_top"]), ("bot", 70, "branch", p["s_bot"])):
        cf = f"cf_{side}"
        _add_superelement(net, cf, g[cf], "al6061", kg(pid) + kg(127 if side == "top" else 162))
        # braids: straps (Cu) in series with the strap-clamp joints at both ends
        a = net.node(f"strapA_{side}")
        b = net.node(f"strapB_{side}")
        nodes_light += [a, b]
        A_clamp = 7 * 194e-6            # CAD: 7 straps x 194 mm2 at each clamp
        net.add(Contact(net.i(src), a, p["h_strap"], A_clamp * s, 1.0, f"strap clamp tree {side}"))
        net.add(Rod(a, b, "cu", g["simple"]["straps7_AoL"] * s, f"braids {side}"))
        net.add(Contact(b, net.i(f"{cf}.strap"), p["h_strap"], A_clamp * s, 1.0, f"strap clamp finger {side}"))
        net.node(f"braids_{side}", masses=[("cu", 7 * 1.2e-6 * 8960 * s)])
        net.add(Cond(net.i(f"braids_{side}"), a, 1e3))   # braid mass rides on the clamp node
        net.add(Rad(ovc, net.i(f"{cf}.rtd"), p["eps_metal"] * g[cf]["bare_m2"]))

    # (until 12-21 the model had four brass threaded rods between the fingers here; they are gone,
    # and the fingers are screwed to the cube instead: see the cube below)
    if p.get("G_fingers", 0.0) > 0:         # test only: what the logs make of a path between the fingers
        net.add(Cond(net.i("cf_top.screws"), net.i("cf_bot.screws"), p["G_fingers"], "test link between the fingers"))

    # ------------------------------------------------------------ cube
    _add_superelement(net, "cube", g["cube"], "ss304", kg(65))
    net.add(Rad(ovc, net.i("cube.rtd_top"), p["eps_metal"] * g["cube"]["bare_m2"] / 2))
    net.add(Rad(ovc, net.i("cube.rtd_bot"), p["eps_metal"] * g["cube"]["bare_m2"] / 2))
    # CAD contact, finger on the cube-face corners: 1021 mm2 less the four 6.6 mm clearance holes
    A_corner = 884e-6
    net.add(Contact(net.i("cf_top.cube"), net.i("cube.top_corners"), p["h_clamp"], A_corner, p["n_contact"], "finger on cube top"))
    net.add(Contact(net.i("cf_bot.cube"), net.i("cube.bot_corners"), p["h_clamp"], A_corner, p["n_contact"], "finger on cube bottom"))
    # four brass 1/4-20 screws press each plate on its face (Lucas 12-21: the cube is tapped, the plates
    # have through holes): seat under the heads, shank, thread in the cube, in parallel with the face
    # contact. Places from his photos; size and length guessed (CAD as-built, cube-screwed-plates).
    sc = g["simple"]["screws"]
    for side in ("top", "bot"):
        for k, pid in enumerate(sc[side]["ids"]):      # each screw in its own tapped hole
            hd = net.node(f"screw_{side}{k}", masses=[("brass", kg(pid))])
            th = net.node(f"thread_{side}{k}")
            nodes_light += [th]
            net.add(Contact(net.i(f"cf_{side}.screws"), hd, p["h_strap"], sc[side]["head_m2"], p["n_contact"], f"screw head {side}"))
            net.add(Rod(hd, th, "brass", sc["AoL"], f"plate screw {side}"))
            net.add(Contact(th, net.i(f"cube.{side}_thread{k}"), p["h_strap"], sc["thread_m2"], p["n_contact"], f"screw thread {side}"))

    # viewports: metal superelement + glass disk
    A_face = 1583e-6                    # CAD contact, CF flange face on the cube
    vp_mass = kg(69)
    G_disk = 8 * np.pi * float(M.k("glass", 150)) * GLASS_T
    faces = {"top": ("top_flange", "top_flange"), "bot": ("bot_flange", "bot_flange"),
             "py": ("py_up", "py_dn"), "my": ("my_up", "my_dn"), "mx": ("mx_up", "mx_dn")}
    viewports = [f for f in faces if not (include_trap and f == p["trap_face"])]
    for f in viewports:
        pre = f"vp_{f}"
        _add_superelement(net, pre, g["viewport"], "ss304", vp_mass)
        up, dn = faces[f]
        net.add(Contact(net.i(f"{pre}.face_a"), net.i(f"cube.{up}"), p["h_cf"], A_face / 2, 1.0, f"{pre} on cube"))
        net.add(Contact(net.i(f"{pre}.face_b"), net.i(f"cube.{dn}"), p["h_cf"], A_face / 2, 1.0, f"{pre} on cube"))
        glass = net.node(f"glass_{f}", masses=[("glass", np.pi * GLASS_R ** 2 * GLASS_T * 2200)])
        net.add(Cond(net.i(f"{pre}.bore"), glass, 1.0 / (1.0 / p["G_glass_seal"] + 1.0 / G_disk), f"{pre} glass"))
        net.add(Rad(ovc, glass, p["eps_glass"] * p["F_glass"] * GLASS_CLEAR, f"{pre} window"))
        net.add(Rad(ovc, net.i(f"{pre}.rim_a"), p["eps_metal"] * 0.004))
        net.add(Rad(ovc, net.i(f"{pre}.rim_b"), p["eps_metal"] * 0.004))
        if f in ("top", "bot"):
            cf = "cf_top" if f == "top" else "cf_bot"
            net.add(Cond(net.i(f"{cf}.rim"), net.i(f"{pre}.rim_a"), p["G_rim"] / 2, "rim gap"))
            net.add(Cond(net.i(f"{cf}.rim"), net.i(f"{pre}.rim_b"), p["G_rim"] / 2, "rim gap"))
        if f in ("py", "my"):
            # the resin face clamps sit on the two side windows (CAD as-built: 73 on +y, 72 on -y);
            # their mass rides on the flange rim
            fc = net.node(f"face_clamp_{f}", masses=[("resin", kg(73 if f == "py" else 72))])
            net.add(Cond(fc, net.i(f"{pre}.rim_a"), 500.0))
            net.add(Cond(fc, net.i(f"{pre}.rim_b"), 500.0))

    # ------------------------------------------------------------ Xe tee, feedthrough, nozzle zone
    net.node("tee_flange", masses=[("ss304", kg(110))])
    net.node("tee_tube", masses=[("ss304", kg(109, 113, 114, 104))])
    net.node("xe_ft", masses=[("ss304", kg(111, 112, 163, 164))])
    net.add(Contact(net.i("tee_flange"), net.i("cube.px_up"), p["h_cf"], 1457e-6 / 2, p["n_contact"], "tee on cube"))
    net.add(Contact(net.i("tee_flange"), net.i("cube.px_dn"), p["h_cf"], 1457e-6 / 2, p["n_contact"], "tee on cube"))
    A_tee = ms[109]["vol_cm3"] * 1e-6 / 0.114
    net.add(Rod(net.i("tee_flange"), net.i("tee_tube"), "ss304", A_tee / 0.05, "tee tube"))
    net.add(Rod(net.i("tee_tube"), net.i("xe_ft"), "ss304", A_tee / 0.05, "tee tube"))
    # nozzle clamp (Desktop\nozzle_clamp.step, Lucas 12-20): copper, bolted behind the feedthrough
    # flange with the flange bolts; HTR3 in its 1" bore; RTD1 is in the flange (xe_ft).
    noz = g["noz_clamp"]
    _add_superelement(net, "noz_clamp", noz, "cu", noz["vol_m3"] * M.rho("cu"))
    net.add(Contact(net.i("noz_clamp.flange"), net.i("xe_ft"), p["h_noz_ft"], noz["flange_contact_m2"],
                    p["n_contact"], "nozzle clamp on flange"))
    # four braids, McMaster 2196K51 (6 AWG = 13.3 mm2 Cu), lugs 6926K346 crimped at both ends, from
    # the clamp's back face up to two screws in the underside of the tree's root, one pair each side of
    # the tube axis (Lucas's photos 12-21; until then the model had them on the bottom plate, the branch)
    la = net.node("noz_lugs_clamp")
    lb = net.node("noz_lugs_tree")
    nodes_light += [la, lb]
    A_lug = 4 * 12.2e-3 * 12.2e-3                 # four 0.48" lug tongues
    AoL_braid = 4 * 13.3e-6 / (p["L_noz_braid_mm"] * 1e-3) * p["s_noz"]
    net.add(Contact(net.i("noz_clamp.lugs"), la, p["h_strap"], A_lug, p["n_contact"], "nozzle lugs on clamp"))
    net.add(Rod(la, lb, "cu", AoL_braid, "nozzle braids"))
    net.add(Contact(lb, net.i("root"), p["h_strap"], A_lug, p["n_contact"], "nozzle lugs on root"))
    net.node("noz_braid_mass", masses=[("cu", 4 * 13.3e-6 * p["L_noz_braid_mm"] * 1e-3 * 8960 + 8 * 0.008)])
    net.add(Cond(net.i("noz_braid_mass"), la, 1e3))
    if p.get("G_noz_root", 0.0) > 0:          # optional: the clamp's top edge on the root plate
        net.add(Cond(net.i("noz_clamp.heater"), net.i("root"), p["G_noz_root"], "nozzle clamp on root"))
    net.add(Rod(ovc, net.i("xe_ft"), "ss304", g["simple"]["xe_tube_AoL"], "Xe tube to the lid"))
    net.add(Rad(ovc, net.i("xe_ft"), p["eps_metal"] * 0.012))
    net.add(Rad(ovc, net.i("tee_tube"), p["eps_metal"] * 0.008))
    net.add(Rad(ovc, net.i("tee_flange"), p["eps_metal"] * 0.006))
    net.add(Rad(ovc, net.i("noz_clamp.flange"), p["eps_metal"] * noz["bare_m2"]))

    # ------------------------------------------------------------ the trap (on the bottom flange since 12-21)
    if include_trap:
        tg = g["trap"]
        tp = {q["path"]: q for q in tg["parts"]}
        f = p["trap_face"]
        up, dn = faces[f]
        flange = net.node("trap.flange", masses=[("ss304", tp["CF275_Blank_V3"]["kg"]), ("cu", tp["ga-0275"]["kg"])])
        net.add(Contact(flange, net.i(f"cube.{up}"), p["h_cf"], A_face / 2, p["n_contact"], "trap flange on cube"))
        net.add(Contact(flange, net.i(f"cube.{dn}"), p["h_cf"], A_face / 2, p["n_contact"], "trap flange on cube"))
        if f in ("top", "bot"):
            # the blank's outer face and rim see the chamber, and the cold finger's hole rim sits on it
            net.add(Rad(ovc, flange, p["eps_metal"] * 0.008))
            cf = "cf_top" if f == "top" else "cf_bot"
            net.add(Cond(net.i(f"{cf}.rim"), flange, p["G_rim"], "rim gap"))
        else:
            net.add(Rad(ovc, flange, p["eps_metal"] * 0.004))
        body = p["trap_body"]
        base_kg = tg["base"]["vol_m3"] * M.rho(body)
        _add_superelement(net, "trap.base", tg["base"], body, base_kg)
        # Lucas 10-29: the trap stands on washers, a stand-off from its flange. Default: 4 washers
        # (~59 mm2 each), two joints in series -> 118 mm2 equivalent; the CAD's flat seat is 517 mm2.
        net.add(Contact(flange, net.i("trap.base.foot"), p["h_trap_foot"], p["A_trap_foot_mm2"] * 1e-6, p["n_contact"], "trap post on blank (washers)"))
        mk = lambda name: sum(q["kg"] for q in tg["parts"] if name in q["path"])  # noqa: E731
        bm = net.node("trap.bottom_mount", masses=[(body, tp["bottom_mount_V3"]["vol_cm3"] * 1e-6 * M.rho(body))])
        tm = net.node("trap.top_mount", masses=[(body, tp["top_mount_V3"]["vol_cm3"] * 1e-6 * M.rho(body))])
        bp = net.node("trap.bottom_poles", masses=[("hiperco", mk("durso_pole_bottom")), ("ndfeb", mk("Bottom_pole+magnet/durso_magnet")),
                                                    (body, tp["Pole_Clamp_v2"]["vol_cm3"] * 1e-6 * M.rho(body))])
        tq = net.node("trap.top_poles", masses=[("hiperco", mk("durso_pole_top")), ("ndfeb", mk("Top_pole+magnet/durso_magnet")),
                                                 (body, tp["Pole_Clamp_v2"]["vol_cm3"] * 1e-6 * M.rho(body))])
        net.add(Contact(net.i("trap.base.bottom_mount"), bm, p["h_trap_mount"], 197e-6, p["n_contact"], "bottom mount on post"))
        net.add(Contact(net.i("trap.base.top_mount"), tm, p["h_trap_mount"], p["A_top_mount_mm2"] * 1e-6, p["n_contact"], "top mount on post"))
        net.add(Contact(bm, bp, p["h_trap_mount"], 128e-6, p["n_contact"], "bottom poles in mount"))
        net.add(Contact(tm, tq, p["h_trap_mount"], 96e-6, p["n_contact"], "top poles in mount"))
        # inside the cube the trap sees the walls and the (warmer) window glass
        A_trap = 4.0e-3
        for n_, frac in ((bp, 0.25), (tq, 0.25), (net.i("trap.base.foot"), 0.3), (bm, 0.1), (tm, 0.1)):
            net.add(Rad(n_, net.i("cube.rtd_bot"), p["eps_trap"] * A_trap * frac * 0.5))
            for gl in viewports:
                net.add(Rad(n_, net.i(f"glass_{gl}"), p["eps_trap"] * A_trap * frac * 0.5 / len(viewports)))

    # ------------------------------------------------------------ heaters
    net.heater_nodes = {"top": "cf_top.heater", "bottom": "cf_bot.heater", "nozzle": "noz_clamp.heater"}
    net.heater_full = {"top": p.get("P_top_W") or p["P_full"],
                       "bottom": p.get("P_bot_W") or p["P_full"] * p["P_ratio_bot"],
                       "nozzle": p.get("P_noz_W") or p["P_full"] * p["P_ratio_noz"]}
    net.sensor_nodes = {"top": "cube.rtd_top", "bottom": "cube.rtd_bot", "nozzle": "xe_ft",
                        "tree": "root", "top_clamp": "cf_top.rtd", "bottom_clamp": "cf_bot.rtd"}
    # C_scale: heat capacity the CAD does not hold (liquid xenon's latent buffer, wiring, MLI, the
    # sintered nozzle); fitted on the size of the logged temperature swings (calibrate.py)
    cs = p.get("C_scale", 1.0)
    if cs != 1.0:
        for n in net.nodes:
            if n.name.startswith(("vessel", "root", "trunks", "branch")):
                continue
            n.masses = [(m, kg * cs) for m, kg in n.masses]
    # C_noz: extra factor on the nozzle zone (clamp, braids, feedthrough flanges), fitted on the
    # nozzle's logged response (calibrate)
    cn = p.get("C_noz", 1.0)
    if cn != 1.0:
        for n in net.nodes:
            if n.name.startswith(("noz_", "xe_ft")):
                n.masses = [(m, kg * cn) for m, kg in n.masses]
    # mass-less series nodes get a token capacity so the ODE stays well posed
    for k in nodes_light:
        net.nodes[k].C_extra += 0.05
    return net


def set_heaters(net, out_pct):
    """out_pct: dict zone -> % (number or function of time)."""
    for z, node in net.heater_nodes.items():
        v = out_pct.get(z, 0.0)
        full = net.heater_full[z]
        if callable(v):
            net.heat(node, lambda t, v=v, full=full: full * v(t) / 100.0)
        else:
            net.heat(node, full * v / 100.0)


def steady_for_setpoints(net, sp, guess_T=None, guess_P=None):
    """Heater powers that hold the three PID sensors at sp = {'top':K,'bottom':K,'nozzle':K}.
    Returns (T, P dict [W], solution)."""
    from scipy.optimize import root as _root
    zones = list(net.heater_nodes)
    sens = [net.i(net.sensor_nodes[z]) for z in zones]
    hn = [net.i(net.heater_nodes[z]) for z in zones]
    fr = [k for k in net.free if k not in sens]
    Tfix = np.array([sp[z] for z in zones])
    for k in hn:
        net.sources.pop(k, None)

    def full(x):
        T = np.empty(len(net.nodes))
        for k, n in enumerate(net.nodes):
            if n.fixed is not None:
                T[k] = n.fixed(0.0)
        T[fr] = x[:len(fr)]
        T[sens] = Tfix
        return T

    def f(x):
        T = full(x)
        F = net.net_heat(T)
        for k, P in zip(hn, x[len(fr):]):
            F[k] += P
        return F[list(net.free)]

    x0 = np.r_[np.full(len(fr), np.mean(Tfix)) if guess_T is None else guess_T,
               np.full(3, 5.0) if guess_P is None else guess_P]
    sol = _root(f, x0, method="hybr")
    T = full(sol.x)
    P = dict(zip(zones, sol.x[len(fr):]))
    return T, P, sol
