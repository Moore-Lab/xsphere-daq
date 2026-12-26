"""The as-built CAD package (xsphere_daq/cad): its change list and the pieces that need no OCP."""
import numpy as np

from xsphere_daq.cad import asbuilt as A
from xsphere_daq.cad import step as S


def test_change_list_is_complete():
    cfg = A.config()
    ids = [c["id"] for c in cfg["changes"]]
    assert len(ids) == len(set(ids))
    for c in cfg["changes"]:
        assert c["what"] and c["status"], c["id"]
        assert c.get("add") in (None, "trap", "nozzle_clamp", "nozzle_braids", "plate_screws"), c["id"]
    assert {"assembly", "trap", "nozzle_clamp"} <= set(cfg["sources"])


def test_trap_turn_fits_the_bolt_patterns():
    """The blank's bolt holes sit at 0, 60, ... deg from the slot, the cube's bottom bolts at
    30, 90, ... deg from x: only a turn of 30 + 60k deg lets the screws through."""
    ch = next(c for c in A.config()["changes"] if c["id"] == "trap-bottom-flange")
    assert (ch["rotate_deg"] - 30) % 60 == 0
    blank = [np.radians(a) for a in range(0, 360, 60)]
    cube = {round(a) % 360 for a in range(30, 390, 60)}
    turned = {round(np.degrees(b) + ch["rotate_deg"]) % 360 for b in blank}
    assert turned == cube


def test_trap_front_faces_the_window_holder_the_tree():
    # Lucas 12-21: the trap's front (the pole pieces' open face, the pole clamps; the trap frame's -y)
    # faces the front window (-x), the back with the holder (the post, +y) faces the tree (+x)
    ch = next(c for c in A.config()["changes"] if c["id"] == "trap-bottom-flange")
    R = A.rot_z(ch["rotate_deg"])
    assert np.allclose((R @ np.array([0.0, -1.0, 0.0, 0.0]))[:3], [-1.0, 0.0, 0.0])
    assert np.allclose((R @ np.array([0.0, 1.0, 0.0, 0.0]))[:3], [1.0, 0.0, 0.0])
    M = A.trans([1, 2, 3]) @ A.rot_z(90)
    assert np.allclose(M @ np.array([1.0, 0.0, 0.0, 1.0]), [1.0, 3.0, 3.0, 1.0])


def test_names_and_thermal_spelling():
    assert S.norm_name("Outer Vacuum:1/qf200-tk.f3d :1") == "Outer Vacuum:1/qf200-tk:1"
    assert S.thermal_path("CF Tree Assembly:1/CF Tree Trunk:2") == "CF_Tree_Assembly/CF_Tree_Trunk"
    assert S.thermal_path("Outer Vacuum:1/qf200-bk_lid:1/=>[0:1:1:15]") == "Outer_Vacuum/qf200-bk_lid/SOLID"


def test_materials_by_the_part_not_its_parent():
    assert A.material("Magnetic Trap:1/Top pole+magnet:1/durso_pole_top:1") == "hiperco"
    assert A.material("Magnetic Trap:1/Top pole+magnet:1/durso_magnet:1") == "ndfeb"
    assert A.material("Magnetic Trap:1/Pole Clamp v2:1") == "al6061"
    assert A.material("CF Tree Assembly:1/Cu Strap Placeholder:3") == "cu"
    assert A.material("CF Tree Assembly:1/CF Tree Strap Clamp:1") == "al6061"
    assert A.material("Cube_SubAssembly:1/v3 face clamp:1") == "resin"
    assert A.material("Cube_SubAssembly:1/cu6-0275:1") == "ss304"
    assert A.material("Outer Vacuum:1/qf200-tk:1") == "ss304"


def test_plate_screws_fit_the_cube():
    # Lucas 12-21: no threaded rods; the cube is tapped and the plates have through holes. The screw
    # square (read off his photos) must sit on the cube's face, clear its flange bolts and bores,
    # and its button heads must clear the top flange
    ch = next(c for c in A.config()["changes"] if c["id"] == "cube-screwed-plates")
    assert all(any(r.endswith(f"Brass Threaded Rod:{k}") for r in ch["remove"]) for k in (1, 2, 3, 4))
    p = ch["params"]
    a, r = p["square_mm"] / 2, p["thread_d_mm"] / 2
    half = 2.75 * 25.4 / 2                  # the cube's half-width, the CF flange's radius
    assert a + r < half - 3
    assert np.hypot(a, a) - p["button_head_mm"][0] / 2 > half - 0.1
    assert np.hypot(a, a) - r > 24.13 + 3   # the cube's bores (r 24.13 at the faces)
    bolts = [(25.43, 14.68), (14.68, 25.43), (0.0, 29.36), (29.36, 0.0)]
    assert min(np.hypot(a - bx, a - by) for bx, by in bolts) > r + 2.684 + 1
    assert half - p["tap_depth_mm"] > 14.68 + 2.684        # clear of the side faces' bolt holes
    assert p["length_mm"] - 12.7 <= p["tap_depth_mm"]       # the screw ends inside its hole
