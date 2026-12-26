"""What the light does for given settings: powers on every beam, both QPDs, the push on a droplet and its motion.

One state goes in (the knobs of the Optics page), numbers come out. Everything is measured where the rig has been
measured (light against pump current, the waveplate curve, the pick-off's response to the tip-tilt mirror, the push,
the droplet's frequencies and Q); rig/params.json says where each number is from. The way the light runs, and what each
part passes on, is the netlist's (rig/xsphere-optics.osch); optics-suite's opticnet does the walk and the physics.

Axes are the trap's: z along the slot, the way the beams run; y up; x across.
"""
import copy
import json
import math
import os
from functools import lru_cache
from typing import Optional

import numpy as np
from opticnet import physics
from opticnet.doc.files import Project, Schematic
from opticnet.doc.netlist import Library, build
from opticnet.sim import budget
from opticnet.view import scene

RIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rig")
IR, GREEN = 1064.0, 532.0
RIPPLE_UM = 0.273            # the push repeats every 0.273 um of diameter (whispering-gallery ripple, measured)
G_ACC = 9.81
DRIVES = ("none", "laser", "tt_x", "tt_y", "tt_z", "chopper")

DEFAULTS = {
    "laser_a": 1.5, "plate_deg": 75.0, "chopper": "open",
    "tt_x": None, "tt_y": None, "tt_z": None,          # None: the aligned point
    "drop_um": 65.0, "drop_x": 0.0, "drop_y": 0.0,     # 0 um: no droplet. x, y: away from the beams' axis
    "green_w_um": None, "ir_w_um": None,               # None: as measured
    "drive": "none", "drive_hz": 11.0, "drive_amp": 0.5,
}
# key: (lowest, highest, unit, what it is)
LIMITS = {
    "laser_a": (0.0, 2.0, "A", "laser current"),
    "plate_deg": (0.0, 360.0, "deg", "waveplate angle"),
    "tt_x": (0.0, 75.0, "V", "tip-tilt X"), "tt_y": (0.0, 75.0, "V", "tip-tilt Y"),
    "tt_z": (0.0, 75.0, "V", "tip-tilt Z"),
    "drop_um": (0.0, 140.0, "um", "droplet diameter"),
    "drop_x": (-60.0, 60.0, "um", "droplet offset x"), "drop_y": (-60.0, 60.0, "um", "droplet offset y"),
    "green_w_um": (15.0, 300.0, "um", "green beam radius"), "ir_w_um": (15.0, 300.0, "um", "IR beam radius"),
    "drive_hz": (0.1, 1000.0, "Hz", "drive frequency"),
}
AMP_LIMITS = {"laser": (0.0, 1.0, "A"), "tt_x": (0.0, 75.0, "V p-p"), "tt_y": (0.0, 75.0, "V p-p"),
              "tt_z": (0.0, 75.0, "V p-p"), "chopper": (0.0, 1e9, ""), "none": (0.0, 1e9, "")}
SMALLEST_DROP = 20.0


def liquid_xenon_index(lam_um: float = 1.064, rho: float = 2.95) -> float:
    """Liquid xenon from the gas: Bideau-Mehu et al. 1981 (0 C, 1 atm, 5.897 g/L), scaled by Lorentz-Lorenz."""
    s = 1 / lam_um ** 2
    gas = 1 + 1.2055e-2 * (.26783 / (46.301 - s) + .29481 / (50.578 - s) + 5.0333 / (112.74 - s))
    return physics.scale_index(gas, rho / 5.897e-3)


def load_netlist(rig: str = RIG):
    """The rig's one sheet, read and resolved by opticnet."""
    project = Project.read(os.path.join(rig, "xsphere.opro"))
    sheet, = project.sheet_paths()
    return build(Schematic.read(sheet), Library.for_project(project))


@lru_cache(maxsize=64)
def _ray_table(d_um: float, w_um: float, n: float):
    """Offsets (um), push along the beam as a share of the centred one, sideways push per centred push along."""
    off = np.linspace(0, 3 * w_um + d_um, 61)
    f = np.array([physics.push_rays(d_um, w_um, o, 1.0, n) for o in off])
    return off, f[:, 0] / f[0, 0], f[:, 1] / f[0, 0]


class OpticsModel:
    def __init__(self, rig: str = RIG):
        self.net = load_netlist(rig)
        self.at_trap = next(e for e in self.net.edges if e.dst_ref == "TRAP")
        with open(os.path.join(rig, "params.json"), encoding="utf-8") as fh:
            self.p = json.load(fh)
        self.n = liquid_xenon_index(1.064, self.p["droplet"]["density"] / 1000)

    # ---------------------------------------------------------------- the state
    def state(self, given: Optional[dict] = None) -> dict:
        """The full state: ``given`` over the defaults, checked. ValueError says what is wrong in plain words."""
        s = copy.deepcopy(DEFAULTS)
        for k, v in (given or {}).items():
            if k not in s:
                raise ValueError(f"unknown setting {k!r}")
            if v is not None:
                s[k] = v
        al = self.p["pickoff_qpd"]["aligned_v"]
        for a in "xyz":
            if s["tt_" + a] is None:
                s["tt_" + a] = al[a]
        s["green_w_um"] = s["green_w_um"] or self.p["green_at_trap"]["w_um"]
        s["ir_w_um"] = s["ir_w_um"] or self.p["ir_beam"]["w_um"]
        for k, (lo, hi, unit, name) in LIMITS.items():
            try:
                v = float(s[k])
            except (TypeError, ValueError):
                raise ValueError(f"{name}: {s[k]!r} is not a number") from None
            if not math.isfinite(v) or not lo <= v <= hi:
                raise ValueError(f"{name}: {s[k]} is outside {lo:g} to {hi:g} {unit}")
            s[k] = v
        if 0 < s["drop_um"] < SMALLEST_DROP:
            raise ValueError(f"droplet diameter: the frequencies are known from {SMALLEST_DROP:g} to 140 um (0 = none)")
        if s["chopper"] not in ("open", "closed"):
            raise ValueError("chopper: open or closed")
        if s["drive"] not in DRIVES:
            raise ValueError(f"drive: one of {', '.join(DRIVES)}")
        lo, hi, unit = AMP_LIMITS[s["drive"]]
        try:
            amp = float(s["drive_amp"])
        except (TypeError, ValueError):
            raise ValueError(f"drive amplitude: {s['drive_amp']!r} is not a number") from None
        if not math.isfinite(amp) or not lo <= amp <= hi:
            raise ValueError(f"drive amplitude: {amp:g} is outside {lo:g} to {hi:g} {unit}")
        s["drive_amp"] = amp
        if s["drive"] == "laser" and not (0 <= s["laser_a"] - amp and s["laser_a"] + amp <= 2.0 + 1e-9):
            raise ValueError(f"laser drive: {s['laser_a']:g} +- {amp:g} A leaves 0 to 2 A")
        if s["drive"].startswith("tt_"):
            v = s[s["drive"]]
            if v - amp / 2 < 0 or v + amp / 2 > 75:
                raise ValueError(f"tip-tilt drive: {v:g} V +- {amp / 2:g} V leaves 0 to 75 V")
        return s

    # ---------------------------------------------------------------- the measured curves
    def ir_rel(self, amps):
        """IR power as a share of that at 2 A."""
        return np.interp(amps, self.p["laser"]["current_a"], self.p["laser"]["ir_rel"])

    def green_rel(self, amps):
        return np.interp(amps, self.p["laser"]["current_a"], self.p["laser"]["green_rel"])

    def plate(self, deg):
        """Share of the IR that the waveplate and the cube send to the trap (1 at the best angle)."""
        w = self.p["waveplate"]
        return w["floor"] + (1 - w["floor"]) * np.sin(2 * np.radians(np.asarray(deg, float) - w["min_deg"])) ** 2

    def pickoff_sum(self, amps, deg):
        return self.p["waveplate"]["pickoff_max_v"] * self.plate(deg) * self.ir_rel(amps)

    def ir_mw(self, amps, deg):
        """IR at the droplet, mW."""
        r = self.p["ir_at_trap"]
        return r["ref_mw"] * self.ir_rel(amps) / self.ir_rel(r["ref_a"]) * self.plate(deg) / self.plate(r["ref_deg"])

    def green_mw(self, amps):
        r = self.p["green_at_trap"]
        return r["ref_mw"] * self.green_rel(amps) / self.green_rel(r["ref_a"])

    def beam_offset(self, vx, vy, vz):
        """Where the IR spot sits at the trap (x, y in um) against the aligned point.

        Piezo X moves it in x and Y in y (what the pick-off QPD showed on 12-05); Z moves it along both."""
        um, al = self.p["ir_beam"]["um_per_v"], self.p["pickoff_qpd"]["aligned_v"]
        z = (np.asarray(vz, float) - al["z"]) * um["z"] / math.sqrt(2)
        return (np.asarray(vx, float) - al["x"]) * um["x"] + z, (np.asarray(vy, float) - al["y"]) * um["y"] + z

    def pickoff_place(self, vx, vy, vz):
        """(B/A, C/A) on the pick-off QPD."""
        q = self.p["pickoff_qpd"]
        d = [np.asarray(v, float) - q["aligned_v"][a] for v, a in ((vx, "x"), (vy, "y"), (vz, "z"))]
        return tuple(q["rest"][i] + sum(d[j] * q[k][i] for j, k in enumerate(("x_per_v", "y_per_v", "z_per_v")))
                     for i in (0, 1))

    # ---------------------------------------------------------------- the droplet
    def droplet(self, d_um: float) -> Optional[dict]:
        if d_um <= 0:
            return None
        p = self.p["droplet"]
        at = lambda k: float(np.interp(d_um, p["d_um"], p[k]))                            # noqa: E731
        mass = p["density"] * math.pi / 6 * (d_um * 1e-6) ** 3
        q = {a: p["q65"][a] * (d_um / 65) ** p["q_power"][a] for a in "xyz"}
        return {"d_um": d_um, "mass_ng": mass * 1e12, "weight_pn": mass * G_ACC * 1e12, "rest_z_um": at("z_um"),
                "f_hz": {a: at(f"f{a}_hz") for a in "xyz"}, "q": q,
                "k_un_per_m": {a: mass * (2 * math.pi * at(f"f{a}_hz")) ** 2 * 1e6 for a in "xyz"}}

    def push(self, d_um: float, w_um: float, mw, dx, dy):
        """Force on the droplet (pN) as arrays Fx, Fy, Fz; dx, dy: the droplet's place against the IR axis."""
        mw, dx, dy = np.broadcast_arrays(np.asarray(mw, float), np.asarray(dx, float), np.asarray(dy, float))
        if d_um <= 0:
            return np.zeros(mw.shape), np.zeros(mw.shape), np.zeros(mw.shape)
        k = self.p["ir_beam"]["push_factor"] * physics.push_along(d_um, w_um, 1e-3, self.n, 1.064, RIPPLE_UM) * 1e12     # pN/mW
        off, along, side = _ray_table(round(d_um, 1), round(w_um, 1), self.n)
        r = np.hypot(dx, dy)
        s = np.interp(r, off, side)
        ux, uy = np.where(r > 0, dx / np.where(r > 0, r, 1), 0), np.where(r > 0, dy / np.where(r > 0, r, 1), 0)
        return -k * mw * s * ux, -k * mw * s * uy, k * mw * np.interp(r, off, along)

    def readout(self, d_um: float, w_um: float, x, y):
        """(sum, X, Y) on the readout QPD as shares of the empty-trap sum, for a droplet at x, y (um) in the green."""
        q = self.p["readout_qpd"]
        return physics.quadrant(d_um, w_um, x, y, q["diameter_mm"] * 500 / q["magnification"])

    # ---------------------------------------------------------------- the light through the netlist
    def light(self, plate: float, chopper: float, drop_ir: float, drop_green: float):
        """opticnet's power budget with 1 W from each laser, and the droplet stopping these shares of each colour."""
        return budget(self.net, {
            "LAS1064": {"sim.power": 1.0}, "LAS532": {"sim.power": 1.0}, "PBS1": {"sim.split": plate},
            "CHOP": {"sim.T_in_out": chopper}, "TRAP": {"sim.T_in_out": {IR: 1 - drop_ir, GREEN: 1 - drop_green}}})

    def solve(self, given: Optional[dict] = None) -> dict:
        """Everything at rest, at the drive's mean."""
        s = self.state(given)
        amps, deg = s["laser_a"], s["plate_deg"]
        chop = 1.0 if s["chopper"] == "open" else 0.0
        bx, by = (float(v) for v in self.beam_offset(s["tt_x"], s["tt_y"], s["tt_z"]))
        d = s["drop_um"]
        drop = self.droplet(d)
        ir, green = float(self.ir_mw(amps, deg)) * chop, float(self.green_mw(amps))
        fx, fy, fz = (float(v) for v in self.push(d, s["ir_w_um"], ir, s["drop_x"] - bx, s["drop_y"] - by))
        move = {a: (f / drop["k_un_per_m"][a] if drop else 0.0) for a, f in (("x", fx), ("y", fy), ("z", fz))}
        px, py = s["drop_x"] + move["x"], s["drop_y"] + move["y"]
        total, qx, qy = (float(v[0]) for v in self.readout(d, s["green_w_um"], px, py))
        f0 = self.p["readout_qpd"]["sum_v_at_2a"] * float(self.green_rel(amps))
        a_v = float(self.pickoff_sum(amps, deg)) * chop
        ba, ca = (float(v) for v in self.pickoff_place(s["tt_x"], s["tt_y"], s["tt_z"]))
        rail = self.p["waveplate"]["rail_v"]

        plate = float(self.plate(deg))
        cut_ir = physics.blocked(d, s["ir_w_um"], math.hypot(px - bx, py - by))
        cut_g = physics.blocked(d, s["green_w_um"], math.hypot(px, py))
        now, full = self.light(plate, chop, cut_ir, cut_g), self.light(plate, 1.0, cut_ir, cut_g)
        # The powers at the droplet are the measured ones; the netlist shares them out along the beams.
        scale = {IR: float(self.ir_mw(amps, deg)) / full.power(self.at_trap, IR), GREEN: green / full.power(self.at_trap, GREEN)}
        beams = {str(e): {f"{c:g}": now.power(e, c) * scale[c] for c in e.colours} for e in self.net.edges}
        return {
            "state": s,
            "laser": {"ir_rel": float(self.ir_rel(amps)), "green_rel": float(self.green_rel(amps)), "plate": plate},
            "ir_mw": ir, "green_mw": green, "beams": beams,
            "ir_offset_um": [bx, by],
            "pickoff": {"A_v": min(a_v, rail), "railed": a_v > rail, "x": ba, "y": ca, "B_v": ba * a_v, "C_v": ca * a_v},
            "readout": {"F_v": f0 * total, "empty_v": f0, "passed": total, "x": qx, "y": qy,
                        "G_v": f0 * qx, "H_v": f0 * qy,
                        "field_um": self.p["readout_qpd"]["diameter_mm"] * 1000 / self.p["readout_qpd"]["magnification"]},
            "droplet": drop,
            "push": None if drop is None else {"along_pn": fz, "x_pn": fx, "y_pn": fy, "move_um": move,
                                               "of_weight": fz / drop["weight_pn"]},
        }

    # ---------------------------------------------------------------- in time
    def _period(self, s: dict, n: int):
        """The drive over one period: laser current, waveplate-and-chopper share, tip-tilt volts."""
        ph = np.arange(n) / n
        amps, chop = np.full(n, s["laser_a"]), np.full(n, 1.0 if s["chopper"] == "open" else 0.0)
        tt = {a: np.full(n, s["tt_" + a]) for a in "xyz"}
        wave = np.sin(2 * np.pi * ph)
        if s["drive"] == "laser":
            amps = amps + s["drive_amp"] * wave
        elif s["drive"] == "chopper":
            chop = (ph < .5).astype(float)
        elif s["drive"] != "none":
            tt[s["drive"][-1]] = tt[s["drive"][-1]] + s["drive_amp"] / 2 * wave
        return amps, chop, tt

    def traces(self, given: Optional[dict] = None, n: int = 128, periods: int = 2) -> dict:
        """The scope channels and the droplet's motion in the steady state, over ``periods`` drive periods."""
        s = self.state(given)
        amps, chop, tt = self._period(s, n)
        bx, by = self.beam_offset(tt["x"], tt["y"], tt["z"])
        ir = self.ir_mw(amps, s["plate_deg"]) * chop
        d, drop = s["drop_um"], self.droplet(s["drop_um"])
        force = dict(zip("xyz", self.push(d, s["ir_w_um"], ir, s["drop_x"] - bx, s["drop_y"] - by)))
        move = {}
        for a in "xyz":
            if drop is None:
                move[a] = np.zeros(n)
                continue
            move[a] = physics.steady_state(force[a] / drop["k_un_per_m"][a], s["drive_hz"], drop["f_hz"][a], drop["q"][a])
        tot, qx, qy = self.readout(d, s["green_w_um"], s["drop_x"] + move["x"], s["drop_y"] + move["y"])
        f0 = self.p["readout_qpd"]["sum_v_at_2a"] * self.green_rel(amps)
        a_v = np.minimum(self.pickoff_sum(amps, s["plate_deg"]) * chop, self.p["waveplate"]["rail_v"])
        ba, ca = self.pickoff_place(tt["x"], tt["y"], tt["z"])
        one = {"current_a": amps, "ir_mw": ir, "A": a_v, "B": ba * a_v, "C": ca * a_v,
               "F": f0 * tot, "G": f0 * qx, "H": f0 * qy, **move}
        rows = {k: np.tile(np.broadcast_to(v, (n,)), periods).tolist() for k, v in one.items()}
        rows["t_s"] = (np.arange(n * periods) / n / s["drive_hz"]).tolist()
        return {"state": s, "traces": rows}

    def sweep(self, given: Optional[dict] = None, points: int = 161) -> dict:
        """The droplet's motion at the drive frequency (um, half the full swing) against frequency."""
        s = self.state(given)
        drop = self.droplet(s["drop_um"])
        if drop is None:
            raise ValueError("a frequency sweep needs a droplet")
        if s["drive"] == "none":
            raise ValueError("a frequency sweep needs a drive")
        n = 128
        amps, chop, tt = self._period(s, n)
        bx, by = self.beam_offset(tt["x"], tt["y"], tt["z"])
        ir = self.ir_mw(amps, s["plate_deg"]) * chop
        force = dict(zip("xyz", self.push(s["drop_um"], s["ir_w_um"], ir, s["drop_x"] - bx, s["drop_y"] - by)))
        first = {a: 2 * abs(np.fft.rfft(force[a])[1]) / n / drop["k_un_per_m"][a] for a in "xyz"}
        lo, hi = drop["f_hz"]["z"] / 5, drop["f_hz"]["y"] * 1.6
        f = np.unique(np.r_[np.geomspace(lo, hi, points), [drop["f_hz"][a] for a in "xyz"]])
        amp = {a: (first[a] * np.abs(physics.response(f, drop["f_hz"][a], drop["q"][a]))).tolist() for a in "xyz"}
        return {"state": s, "f_hz": f.tolist(), "um": amp, "droplet": drop}

    # ---------------------------------------------------------------- for the page
    def layout(self) -> dict:
        """The drawing (opticnet's scene) and what the page needs to know about the rig."""
        return {
            **scene(self.net), "wired": self.p["electronics"],
            "other_views": self.p["other_views"],
            "curves": {
                "laser": {"current_a": self.p["laser"]["current_a"], "ir": self.p["laser"]["ir_rel"],
                          "green": self.p["laser"]["green_rel"]},
                "plate": {"deg": list(range(0, 181, 2)), "ir": self.plate(np.arange(0, 181, 2)).tolist()}},
            "limits": {k: {"min": v[0], "max": v[1], "unit": v[2], "name": v[3]} for k, v in LIMITS.items()},
            "amp_limits": {k: {"min": v[0], "max": v[1], "unit": v[2]} for k, v in AMP_LIMITS.items()},
            "defaults": self.state(), "um_per_v": self.p["ir_beam"]["um_per_v"],
            "sources": self.sources(),
        }

    def sources(self) -> list:
        """Every number the page shows and where it comes from."""
        p, rows = self.p, []
        for key, name in (("laser", "Light against laser current"), ("waveplate", "Waveplate curve"),
                          ("ir_at_trap", "IR at the droplet"), ("ir_beam", "IR beam radius and push"),
                          ("pickoff_qpd", "Pick-off QPD against the tip-tilt mirror"),
                          ("green_at_trap", "Green at the droplet"), ("readout_qpd", "Readout QPD"),
                          ("droplet", "Droplet")):
            rows.append({"what": name, "known": p[key]["known"], "source": p[key]["source"]})
        rows.append({"what": "IR spot's motion per piezo volt", "known": "measured",
                     "source": p["ir_beam"]["um_per_v_source"]})
        rows.append({"what": "Light each part passes on", "known": "assumed", "source": "sim.* in the netlist, else the typical "
                     "value of the part's type in optics-suite. It only shares the light out between the parts: the powers at "
                     "the droplet and on both QPDs do not depend on it."})
        return rows
