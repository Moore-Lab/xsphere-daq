"""A stepping simulator of the cryostat: the fitted network, the PLC's three PI loops, the LN2
vessel and its fill valve XV3. The Thermal page's Demo runs one; its Read-states view keeps one
beside the rig (live.py) and runs what-ifs from it.

Time steps are backward Euler with a Newton correction (the network's own Jacobian), so a step
may be a minute long and still be stable; the controllers update every CONTROL_DT_S. A 5-hour
run takes about a second.

What is fitted and what is not (REPORT.md in runs/thermal_20261220 has the numbers):
- the network from the tree to the cube and the trap: fitted on the hold logs (fit_steady.json
  -> params.json); heaters 24 V / 36 W = 28.9 W at 21.5 V, linear in PWM %;
- the PI loops: the PLC's gains (Kp 35 / 41 / 14, Ki 311 / 158 / 565) scaled by factors read
  off the hold logs on 12-20 (an output change of about 0.53 % per K of error per unit of Kp, an
  integral time of about 1.7 s per unit of Ki). Approximate;
- the PID process values are the RAW RTDs: a setpoint holds the true wall about 0.51 K (top),
  0.26 K (bottom) and 0.38 K (nozzle) below it (system-model 3.2);
- the LN2 side is NOT fitted on transients. The bath-to-tree resistance is set to the krypton
  regime's 0.79 K/W, the vessel holds 4 L (a guess, as in the gas model's CR-1), a fill
  delivers 0.5 L/min once the transfer line is cold (about a minute: 45 s pulses deliver
  nothing, as seen on 10-29), and LN2 boils off at the heat reaching it (161 kJ per litre).
  The tree's dry warming comes out near the 0.84 K/min of the 12-03 sawtooth.
"""
from __future__ import annotations

import copy
import json
import math
import os
from typing import Callable, Dict, List, Optional

import numpy as np

from . import model as M
from .model import T_LN2

HERE = os.path.dirname(os.path.abspath(__file__))
ZONES = ("top", "bottom", "nozzle")
ZONE_LABEL = {"top": "HTR2 top", "bottom": "HTR1 bottom", "nozzle": "HTR3 nozzle"}
SENSOR_OF_ZONE = {"top": "t_cube_top", "bottom": "t_cube_bottom", "nozzle": "t_cube_nozzle"}
RAW_MINUS_TRUE = {"top": 0.51, "bottom": 0.26, "nozzle": 0.38}
PLC_GAINS = {"top": (35.0, 311.0), "bottom": (41.0, 158.0), "nozzle": (14.0, 565.0)}
KP_PER_UNIT = 0.53          # % of output per K of error, per unit of the PLC's Kp
TI_PER_UNIT = 1.7           # s of integral time per unit of the PLC's Ki
CONTROL_DT_S = 10.0
XE_TRIPLE_K = 161.405

# register-like names -> model nodes (the page and the records use these)
SENSORS = {
    "t_cube_top": "cube.rtd_top",         # LJ RTD3, PID top PV
    "t_cube_bottom": "cube.rtd_bot",      # LJ RTD2, PID bottom PV
    "t_cube_nozzle": "xe_ft",             # LJ RTD1, PID nozzle PV
    "t_lnvessel_base": "root",            # PLC RTD4, the tree
    "t_top_clamp": "cf_top.rtd",          # PLC RTD6
    "t_bottom_clamp": "cf_bot.rtd",       # PLC RTD5 (stuck on the rig)
    "trap_lower": "trap.bottom_poles",    # model only
    "trap_upper": "trap.top_poles",
    "bottom_flange": "trap.flange",       # the trap's CF blank, the cube's floor: where liquid xenon pools
}

# LN2 side (see the docstring)
LN2_L_PER_J = 1.0 / 160.8e3           # L of LN2 boiled per J (0.807 kg/L x 199.3 kJ/kg)
VESSEL_L = 4.0
FILL_LPM = 0.5
LINE_COOL_S = 60.0                    # transfer line cooling time constant while XV3 is open
LINE_WARM_S = 600.0
BATH_TO_TREE_K_PER_W = 0.79           # krypton regime (REPORT.md, LN2 numbers)
PROBE_EMPTY_V, PROBE_FULL_V = 0.93, 2.30


def load_params(path: Optional[str] = None) -> dict:
    """model.PARAMS with the adopted fit (params.json) on top."""
    p = dict(M.PARAMS)
    with open(path or os.path.join(HERE, "params.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    d = d.get("params", d)
    p.update({k: v for k, v in d.items() if k in M.PARAMS or k.startswith(("P_", "C_"))})
    return p


PARAMS = load_params()


def raw_from_true(zone: str, k: float) -> float:
    return k + RAW_MINUS_TRUE[zone]


def true_from_raw(zone: str, k: float) -> float:
    return k - RAW_MINUS_TRUE[zone]


def plc_gains(kp_reg: Optional[float] = None, ki_reg: Optional[float] = None, zone: str = "top"):
    """(%/K, s) from the PLC's Kp and Ki registers, or the zone's usual gains."""
    kp0, ki0 = PLC_GAINS[zone]
    kp = kp_reg if (kp_reg is not None and kp_reg > 0) else kp0
    ki = ki_reg if (ki_reg is not None and ki_reg > 0) else ki0
    return KP_PER_UNIT * kp, TI_PER_UNIT * ki


class Zone:
    """One PID zone as the PLC runs it: PI on the raw RTD, output 0-100 % PWM of a 28.9 W
    heater. mode: auto (PI), manual (out held), off (0 %), external (power given from outside,
    the live model's measured watts)."""

    def __init__(self, name: str, full_w: float, sp_raw: float = 3.0, mode: str = "off"):
        self.name = name
        self.full_w = float(full_w)
        self.sp_raw = float(sp_raw)
        self.mode = mode
        self.out = 0.0
        self.bias = 0.0
        self.kp, self.ti = plc_gains(zone=name)
        self.watts_ext = 0.0
        self.pinned_since: Optional[float] = None

    def watts(self) -> float:
        if self.mode == "external":
            return max(0.0, self.watts_ext)
        return self.full_w * self.out / 100.0

    def bumpless(self, pv_raw: float) -> None:
        """Integrator set so that auto starts at the present output."""
        self.bias = min(100.0, max(0.0, self.out - self.kp * (self.sp_raw - pv_raw)))

    def update(self, pv_raw: float, dt: float) -> None:
        if self.mode == "off":
            self.out = 0.0
            return
        if self.mode in ("manual", "external"):
            return
        e = self.sp_raw - pv_raw
        self.bias = min(100.0, max(0.0, self.bias + self.kp * e * dt / self.ti))
        self.out = min(100.0, max(0.0, self.bias + self.kp * e))


class ThermalSim:
    """tree: "held" (the tree root is a boundary at tree_K, as the model was fitted) or "ln2"
    (the vessel, its LN2 and XV3 are modelled and the tree is free)."""

    def __init__(self, tree: str = "held", tree_K: float = 130.0, params: Optional[dict] = None,
                 room_K: Optional[float] = None):
        self.p = dict(params or PARAMS)
        if room_K is not None:
            self.p["T_room"] = float(room_K)
        self.tree_mode = tree
        self.tree_K = float(tree_K)
        if tree == "ln2":
            # the bath-to-tree resistance of the krypton regime, through the vessel joint
            G = 1.0 / (BATH_TO_TREE_K_PER_W - 1.0 / self.p["G_boil"])
            self.p["h_vessel"] = G / (8996e-6 * (86.0 / 100.0) ** self.p["n_contact"])
            self.net = M.build(self.p, tree_bc=False)
        else:
            self.net = M.build(self.p, tree_bc=True, T_tree=lambda t: self.tree_K)
        net = self.net
        self.full = dict(net.heater_full)
        self.zones = {z: Zone(z, self.full[z]) for z in ZONES}
        self.heater_idx = {z: net.i(net.heater_nodes[z]) for z in ZONES}
        self.sensor_idx = {k: net.i(v) for k, v in SENSORS.items() if v in net.index}
        self.fr = net.free
        self.T = np.full(len(net.nodes), float(self.p["T_room"]))
        self.t = 0.0
        self.next_ctl = 0.0
        # LN2
        self.level_L = 0.0
        self.capacity_L = VESSEL_L
        self.xv3 = False
        self.xv3_since: Optional[float] = None
        self.line_cold = 0.0
        self.autofill: Optional[dict] = None           # {"lo": frac, "hi": frac}
        self.thermostat: Optional[dict] = None         # {"hi": K, "drop": K, "gap_s", "max_s"}
        self._thermo = {"peak": None, "last_close": -1e9}
        self.boiled_L = 0.0
        self.delivered_L = 0.0
        self._wet_links = [L for L in net.links if L.label in ("LN2 boiling", "LN2 wall")]
        self._wet_G0 = [L.G for L in self._wet_links]
        self._wet_state = None
        self.events: List[tuple] = []
        self.schedule: List[dict] = []                # [{"at_s", "ref", "value"}]
        self._flags: Dict[str, bool] = {}
        self._set_fixed()
        self._apply_wet()

    # ----------------------------------------------------------------------- set-up
    def _set_fixed(self) -> None:
        for k, n in enumerate(self.net.nodes):
            if n.fixed is not None:
                self.T[k] = n.fixed(self.t)

    def event(self, kind: str, text: str) -> None:
        self.events.append((round(self.t, 1), kind, text))

    def set_uniform(self, K: float) -> None:
        self.T[:] = K
        self._set_fixed()

    def set_state(self, T: np.ndarray) -> None:
        self.T = np.array(T, float)
        self._set_fixed()

    def steady(self, guess: Optional[np.ndarray] = None) -> np.ndarray:
        """The steady state with the heaters at their present watts (open loop)."""
        self._sources()
        T, _ = self.net.steady(guess[self.fr] if guess is not None else self.T[self.fr], t=self.t)
        self.set_state(T)
        return self.T

    def settle_to(self, walls_true: Dict[str, float]) -> Dict[str, float]:
        """Put the model in the steady state that holds the three PID sensors at these true
        temperatures; returns the heater watts that takes (they may be negative or above full)."""
        T, P = hold_steady(self.net, {SENSOR_OF_ZONE[z]: walls_true[z] for z in ZONES if z in walls_true},
                           {}, t=self.t, guess=self.T)
        self.set_state(T)
        for z in ZONES:
            self.zones[z].out = min(100.0, max(0.0, 100.0 * P.get(z, 0.0) / self.full[z]))
        return P

    # ----------------------------------------------------------------------- LN2
    def _apply_wet(self) -> None:
        if not self._wet_links:
            return
        frac = min(1.0, self.level_L / self.capacity_L)
        state = (self.level_L > 1e-4, round(frac, 1))
        if state == self._wet_state:
            return
        self._wet_state = state
        for L, G0, kind in zip(self._wet_links, self._wet_G0, ("bot", "wall")):
            L.G = G0 * ((1.0 if state[0] else 0.0) if kind == "bot" else frac)
        self.net._ncomp = None                       # the network recompiles its link arrays

    def ln2_power(self) -> float:
        """Heat flowing into the LN2 now [W]."""
        q = 0.0
        for L in self._wet_links:
            q -= L.q(self.T[L.a], self.T[L.b])
        return q

    def set_xv3(self, open_: bool, why: str = "") -> None:
        if open_ == self.xv3:
            return
        self.xv3 = open_
        self.xv3_since = self.t if open_ else None
        if not open_:
            self._thermo["last_close"] = self.t
        self.event("ln2", f"XV3 {'opened' if open_ else 'closed'}{(' (' + why + ')') if why else ''}")

    def _ln2_logic(self, dt: float) -> None:
        if self.tree_mode != "ln2":
            return
        frac = self.level_L / self.capacity_L
        if self.autofill:
            if not self.xv3 and frac < self.autofill["lo"]:
                self.set_xv3(True, f"autofill: level under {self.autofill['lo']:.0%}")
            elif self.xv3 and frac >= self.autofill["hi"]:
                self.set_xv3(False, f"autofill: level at {self.autofill['hi']:.0%}")
        if self.thermostat:
            th = self._thermo
            tree = self.T[self.net.i("root")]
            if not self.xv3:
                if tree > self.thermostat["hi"] and self.t - th["last_close"] >= self.thermostat.get("gap_s", 240):
                    th["peak"] = tree
                    self.set_xv3(True, f"thermostat: tree {tree:.1f} K above {self.thermostat['hi']:.1f}")
            else:
                th["peak"] = max(th["peak"] or tree, tree)
                opened = self.t - (self.xv3_since or self.t)
                if tree < th["peak"] - self.thermostat.get("drop", 0.4):
                    self.set_xv3(False, "thermostat: the tree turned")
                elif opened >= self.thermostat.get("max_s", 360):
                    self.set_xv3(False, "thermostat: longest pulse")
                elif frac > 0.05:
                    self.set_xv3(False, "thermostat: liquid on the probe")
        # the transfer line cools while XV3 is open; LN2 arrives once it is cold
        if self.xv3:
            self.line_cold += (1.0 - self.line_cold) * (1 - math.exp(-dt / LINE_COOL_S))
        else:
            self.line_cold *= math.exp(-dt / LINE_WARM_S)
        if self.xv3:
            flow = FILL_LPM / 60.0 * min(1.0, max(0.0, (self.line_cold - 0.6) / 0.4))
            add = min(flow * dt, self.capacity_L - self.level_L)
            self.level_L += add
            self.delivered_L += add
        boil = max(0.0, self.ln2_power()) * dt * LN2_L_PER_J
        was = self.level_L
        self.level_L = max(0.0, self.level_L - boil)
        self.boiled_L += min(boil, was)
        # standing liquid, not a pulse that boils off on the warm vessel at once
        if self.level_L > 0.05 and not self._flags.get("standing"):
            self._flags["standing"] = True
            self.event("ln2", "LN2 standing in the vessel")
        elif self.level_L <= 1e-4 and self._flags.get("standing"):
            self._flags["standing"] = False
            self.event("ln2", "the LN2 vessel is dry")
        self._apply_wet()

    # ----------------------------------------------------------------------- stepping
    def _sources(self) -> None:
        for z, k in self.heater_idx.items():
            w = self.zones[z].watts()
            self.net.sources[k] = (lambda t, w=w: w)

    def pv_raw(self, z: str) -> float:
        return raw_from_true(z, self.T[self.sensor_idx[SENSOR_OF_ZONE[z]]])

    def _control(self, dt: float) -> None:
        for z, zone in self.zones.items():
            before = zone.out
            zone.update(self.pv_raw(z), dt)
            if zone.mode == "auto":
                if zone.out >= 99.9 and before < 99.9:
                    self.event("warn", f"{ZONE_LABEL[z]} at 100 %: it cannot hold {zone.sp_raw:.2f} K")
                if zone.out <= 0.0 and before > 0.0 and self.pv_raw(z) > zone.sp_raw + 0.3:
                    self.event("info", f"{ZONE_LABEL[z]} off: the wall is above its setpoint")
        walls = [self.T[self.sensor_idx[s]] for s in ("t_cube_top", "t_cube_bottom")]
        cold = min(walls)
        below = cold < XE_TRIPLE_K
        if below != self._flags.get("below_tp", False):
            self._flags["below_tp"] = below
            if below:
                self.event("warn", f"a cube wall is at {cold:.1f} K, below xenon's triple point (161.4 K)")

    def _due(self) -> None:
        while self.schedule and self.schedule[0]["at_s"] <= self.t + 1e-9:
            a = self.schedule.pop(0)
            try:
                txt = act(self, a["ref"], a.get("value"))
                self.event("act", f"scheduled: {txt}")
            except (ValueError, KeyError) as exc:
                self.event("warn", f"scheduled {a['ref']} failed: {exc}")

    def _be_step(self, dt: float) -> None:
        net, fr = self.net, self.fr
        T0 = self.T
        t1 = self.t + dt
        T = T0.copy()
        for k, n in enumerate(net.nodes):
            if n.fixed is not None:
                T[k] = n.fixed(t1)
        self._sources()
        C = net.capacities(T0)[fr]
        for _ in range(3):
            F = net.net_heat(T, t1)[fr]
            R = C * (T[fr] - T0[fr]) / dt - F
            J = net.jacobian(T)[np.ix_(fr, fr)]
            d = np.linalg.solve(np.diag(C / dt) - J, -R)
            T[fr] += d
            if np.max(np.abs(d)) < 1e-4:
                break
        self.T = T
        self.t = t1

    def step(self, dt: float) -> None:
        """Advance by dt seconds (any length): control every CONTROL_DT_S, network steps of at
        most that, schedule and LN2 logic in between."""
        end = self.t + dt
        while self.t < end - 1e-9:
            self._due()
            if self.t >= self.next_ctl - 1e-9:
                self._control(CONTROL_DT_S)
                self._ln2_logic(CONTROL_DT_S)
                self.next_ctl = self.t + CONTROL_DT_S
            h = min(end - self.t, self.next_ctl - self.t)
            if self.schedule:
                h = min(h, max(self.schedule[0]["at_s"] - self.t, 1e-3))
            self._be_step(max(h, 1e-3))

    def run(self, seconds: float, every: float = 60.0, rec: Optional[Callable] = None) -> List[dict]:
        rows = [self.record()]
        end = self.t + seconds
        while self.t < end - 1e-9:
            self.step(min(every, end - self.t))
            rows.append(self.record())
            if rec:
                rec(rows[-1])
        return rows

    # ----------------------------------------------------------------------- reading it
    def sensor(self, key: str) -> Optional[float]:
        k = self.sensor_idx.get(key)
        return None if k is None else float(self.T[k])

    def record(self) -> dict:
        r = {"t_s": round(self.t, 1)}
        for key in SENSORS:
            v = self.sensor(key)
            if v is not None:
                r["T:" + key] = round(v, 3)
        for z, zone in self.zones.items():
            r["W:" + z] = round(zone.watts(), 2)
            r["out:" + z] = round(zone.out, 1)
            r["sp:" + z] = round(true_from_raw(z, zone.sp_raw), 3) \
                if (zone.mode == "auto" and zone.sp_raw >= 50.0) else None      # a parked PID holds 3 K
        if self.tree_mode == "ln2":
            r["LN2:L"] = round(self.level_L, 3)
            r["xv3"] = 1 if self.xv3 else 0
        return r

    def node_temps(self) -> Dict[str, float]:
        """Every node's temperature, plus what the page paints parts with that the model leaves
        out: the vessel (LN2 or the tree) when the tree is held, and the chamber."""
        d = {n.name: round(float(self.T[k]), 3) for k, n in enumerate(self.net.nodes)}
        if self.tree_mode == "held":
            for v in ("vessel_bot", "vessel_wall", "vessel_top"):
                d[v] = round(min(self.tree_K, T_LN2 + 8.0), 3) if self.tree_K < 140 else round(self.tree_K, 3)
        d["ovc"] = round(float(self.p["T_room"]), 3)
        return d

    def budget(self) -> dict:
        """Where the heat goes now: heaters, the chamber's radiation and conduction, the tree,
        the LN2."""
        net, T = self.net, self.T
        q = net.link_flows(T)
        ovc, root = net.i("ovc"), net.i("root")
        room = sum(x for L, x in zip(net.links, q) if L.a == ovc) - \
            sum(x for L, x in zip(net.links, q) if L.b == ovc)
        to_tree = 0.0
        tree_nodes = {net.i(n) for n in ("root", "trunks", "branch", "tj_root", "tj_branch")}
        vessel = {k for k, n in enumerate(net.nodes) if n.name.startswith(("vessel", "ln2"))}
        for L, x in zip(net.links, q):           # what reaches the tree from the cube side
            if L.a in vessel or L.b in vessel:
                continue
            if L.b in tree_nodes and L.a not in tree_nodes:
                to_tree += x
            elif L.a in tree_nodes and L.b not in tree_nodes:
                to_tree -= x
        heaters = sum(z.watts() for z in self.zones.values())
        out = {"heaters_W": heaters, "from_room_W": room, "to_tree_W": to_tree,
               "per_heater_W": {z: self.zones[z].watts() for z in ZONES}}
        if self.tree_mode == "ln2":
            out["into_ln2_W"] = self.ln2_power()
            out["boiloff_L_per_h"] = max(0.0, self.ln2_power()) * LN2_L_PER_J * 3600
        return out

    def zones_view(self) -> Dict[str, dict]:
        out = {}
        for z, zone in self.zones.items():
            out[z] = {"mode": zone.mode, "sp_raw": zone.sp_raw, "sp_true": true_from_raw(z, zone.sp_raw),
                      "out": zone.out, "W": zone.watts(), "full_W": zone.full_w,
                      "kp_pct_per_K": zone.kp, "ti_s": zone.ti, "pv_raw": self.pv_raw(z),
                      "label": ZONE_LABEL[z]}
        return out

    def ln2_view(self) -> Optional[dict]:
        if self.tree_mode != "ln2":
            return None
        frac = self.level_L / self.capacity_L
        return {"level_L": self.level_L, "capacity_L": self.capacity_L, "frac": frac,
                "probe_V": PROBE_EMPTY_V + (PROBE_FULL_V - PROBE_EMPTY_V) * frac,
                "xv3": self.xv3, "open_s": (self.t - self.xv3_since) if self.xv3 else None,
                "line_cold": self.line_cold, "autofill": self.autofill, "thermostat": self.thermostat,
                "into_W": self.ln2_power(), "boiled_L": self.boiled_L, "delivered_L": self.delivered_L}

    def view(self, events_since: int = 0) -> dict:
        return {"t_s": self.t, "tree_mode": self.tree_mode, "tree_K": self.sensor("t_lnvessel_base"),
                "room_K": self.p["T_room"], "nodes": self.node_temps(),
                "sensors": {k: self.sensor(k) for k in SENSORS}, "zones": self.zones_view(),
                "ln2": self.ln2_view(), "budget": self.budget(),
                "events": [{"t_s": t, "kind": k, "text": s} for t, k, s in self.events[events_since:]],
                "events_total": len(self.events),
                "schedule": list(self.schedule)}

    # ----------------------------------------------------------------------- copies
    def clone(self) -> "ThermalSim":
        """An independent copy (its own network and boundaries), for what-ifs."""
        c = ThermalSim(self.tree_mode, self.tree_K, self.p)
        c.T = self.T.copy()
        c.t = self.t
        c.next_ctl = self.next_ctl
        c.zones = copy.deepcopy(self.zones)
        for a in ("level_L", "capacity_L", "xv3", "xv3_since", "line_cold", "boiled_L", "delivered_L"):
            setattr(c, a, getattr(self, a))
        c.autofill = copy.deepcopy(self.autofill)
        c.thermostat = copy.deepcopy(self.thermostat)
        c._thermo = dict(self._thermo)
        c.schedule = copy.deepcopy(self.schedule)
        c._flags = dict(self._flags)
        c._apply_wet()
        return c


# --------------------------------------------------------------------------- steady states

def hold_steady(net, hold: Dict[str, float], fixed_W: Dict[str, float], t: float = 0.0,
                guess: Optional[np.ndarray] = None):
    """Steady state with some sensors held (their zone's heater power unknown) and the other
    heaters at fixed watts. hold: {sensor key: K}; fixed_W: {zone: W}. Returns (T, {zone: W})."""
    from scipy.optimize import root
    zones_h = [z for z in ZONES if SENSOR_OF_ZONE[z] in hold]
    sens = [net.i(SENSORS[SENSOR_OF_ZONE[z]]) for z in zones_h]
    hn = {z: net.i(net.heater_nodes[z]) for z in ZONES}
    for z in ZONES:
        w = float(fixed_W.get(z, 0.0))
        net.sources[hn[z]] = (lambda tt, w=w: w)
    for z in zones_h:
        net.sources.pop(hn[z], None)
    free = list(net.free)
    fr = [k for k in free if k not in sens]
    Tfix = np.array([hold[SENSOR_OF_ZONE[z]] for z in zones_h])

    def full(x):
        T = np.empty(len(net.nodes))
        for k, n in enumerate(net.nodes):
            if n.fixed is not None:
                T[k] = n.fixed(t)
        T[fr] = np.maximum(x[:len(fr)], 5.0)      # iterates may stray; the network needs T > 0
        T[sens] = Tfix
        return T

    hrows = [free.index(hn[z]) for z in zones_h]

    def f(x):
        T = full(x)
        F = net.net_heat(T, t)
        for k, P in zip([hn[z] for z in zones_h], x[len(fr):]):
            F[k] += P
        return F[free]

    def jac(x):
        Jn = net.jacobian(full(x))[np.ix_(free, fr)]
        Jp = np.zeros((len(free), len(zones_h)))
        for c, r in enumerate(hrows):
            Jp[r, c] = 1.0
        return np.c_[Jn, Jp]

    g = np.full(len(fr), float(np.mean(Tfix)) if len(Tfix) else 150.0) if guess is None else \
        np.asarray(guess, float)[fr]
    x0 = np.r_[g, np.full(len(zones_h), 10.0)]
    sol = root(f, x0, jac=jac, method="hybr")
    if not sol.success or not np.all(np.isfinite(sol.x)):
        sol = root(f, x0, jac=jac, method="lm")
    T = full(sol.x)
    P = dict(fixed_W)
    P.update(dict(zip(zones_h, sol.x[len(fr):])))
    for z in zones_h:                     # leave the heaters as sources at the solved watts
        net.sources[hn[z]] = (lambda tt, w=float(P[z]): w)
    return T, P


def settle(sim: ThermalSim, sp_raw: Dict[str, float], modes: Optional[Dict[str, str]] = None,
           manual_W: Optional[Dict[str, float]] = None) -> dict:
    """Where the cryostat settles with the tree where it is now (held there) and these setpoints
    (raw, as the PLC takes them): walls, trap, heater watts. A zone that would need more than its
    heater gives (or less than nothing) is pinned at 100 % (or 0) and its wall falls (or rises)
    instead. Zones in off / manual stay at their watts."""
    modes = modes or {z: "auto" for z in ZONES}
    tree = sim.sensor("t_lnvessel_base") or sim.tree_K
    s = ThermalSim("held", tree, sim.p)
    fixed = {}
    notes = []
    for z in ZONES:
        if modes.get(z) == "off":
            fixed[z] = 0.0
        elif modes.get(z) != "auto":
            fixed[z] = float((manual_W or {}).get(z, sim.zones[z].watts()))
        elif sp_raw[z] < 50.0:
            fixed[z] = 0.0
            notes.append(f"{ZONE_LABEL[z]} parked (setpoint {sp_raw[z]:.0f} K): heater off")
    guess = sim.T if sim.tree_mode == "held" else None
    for _ in range(4):
        hold = {SENSOR_OF_ZONE[z]: true_from_raw(z, sp_raw[z]) for z in ZONES if z not in fixed}
        T, P = hold_steady(s.net, hold, fixed, guess=guess)
        # pin the worst zone only, then solve again: pinning one changes what the others need
        over = {z: max(P[z] - s.full[z], -P[z]) for z in ZONES if z not in fixed}
        over = {z: v for z, v in over.items() if v > 1e-6 or not math.isfinite(P[z])}
        if not over:
            break
        z = max(over, key=lambda k: over[k] if math.isfinite(over[k]) else 1e9)
        fixed[z] = s.full[z] if P[z] > s.full[z] else 0.0
        notes.append(f"{ZONE_LABEL[z]} would need {P[z]:.1f} W: pinned at "
                     f"{'100 %' if P[z] > 0 else '0'}")
    s.set_state(T)
    sens = {k: float(T[s.net.i(v)]) for k, v in SENSORS.items() if v in s.net.index}
    return {"tree_K": tree, "heater_W": {z: float(P[z]) for z in ZONES},
            "heater_pct": {z: 100.0 * float(P[z]) / s.full[z] for z in ZONES},
            "sensors": sens, "nodes": s.node_temps(), "notes": notes,
            "budget": {k: v for k, v in s.budget().items() if k != "per_heater_W"}}


def operating_point(tree: float, walls_true: Dict[str, float]) -> dict:
    """Heater watts for given true walls and tree (the CLI's steady)."""
    s = ThermalSim("held", tree)
    T, P = hold_steady(s.net, {SENSOR_OF_ZONE[z]: walls_true[z] for z in ZONES}, {})
    s.set_state(T)
    for z in ZONES:
        s.zones[z].mode = "external"
        s.zones[z].watts_ext = P[z]
    return {"heater_W": P, "heater_pct": {z: 100 * P[z] / s.full[z] for z in ZONES},
            "budget": s.budget(), "sensors": {k: s.sensor(k) for k in SENSORS}}


# --------------------------------------------------------------------------- actions

def _num(v, what):
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{what}: expected a number, got {v!r}")
    if not math.isfinite(f):
        raise ValueError(f"{what}: not a finite number")
    return f


def act(sim: ThermalSim, ref: str, value=None) -> str:
    """One change to a simulator; returns what was done, in words. Refs:
    sp:<zone> K (raw, as the PLC takes it) | sp_true:<zone> K | mode:<zone> auto|manual|off |
    out:<zone> % (manual) | heaters_off | xv3 true/false | autofill {lo, hi} or null |
    thermostat {hi, drop, gap_s, max_s} or null | ln2_L litres poured in | tree K (held tree) |
    room K."""
    ref = str(ref)
    if ref.startswith(("sp:", "sp_true:")):
        kind, z = ref.split(":", 1)
        if z not in ZONES:
            raise KeyError(f"no zone {z!r}")
        v = _num(value, ref)
        if not 3.0 <= v <= 400.0:
            raise ValueError(f"{ref}: {v} K is outside 3-400 K")
        zone = sim.zones[z]
        zone.sp_raw = v if kind == "sp" else raw_from_true(z, v)
        if zone.mode != "auto":
            zone.out = zone.out if zone.mode == "manual" else 0.0
            zone.mode = "auto"
            zone.bumpless(sim.pv_raw(z))
        return f"{ZONE_LABEL[z]} setpoint {zone.sp_raw:.2f} K raw (wall {true_from_raw(z, zone.sp_raw):.2f} K)"
    if ref.startswith("mode:"):
        z = ref.split(":", 1)[1]
        if z not in ZONES:
            raise KeyError(f"no zone {z!r}")
        m = str(value)
        if m not in ("auto", "manual", "off"):
            raise ValueError("mode is auto, manual or off")
        zone = sim.zones[z]
        if m == "auto" and zone.mode != "auto":
            zone.mode = "auto"
            zone.bumpless(sim.pv_raw(z))
        else:
            zone.mode = m
            if m == "off":
                zone.out = 0.0
        return f"{ZONE_LABEL[z]} {m}"
    if ref.startswith("out:"):
        z = ref.split(":", 1)[1]
        if z not in ZONES:
            raise KeyError(f"no zone {z!r}")
        v = min(100.0, max(0.0, _num(value, ref)))
        zone = sim.zones[z]
        zone.mode = "manual"
        zone.out = v
        return f"{ZONE_LABEL[z]} manual at {v:.0f} % ({zone.watts():.1f} W)"
    if ref == "heaters_off":
        for zone in sim.zones.values():
            zone.mode = "off"
            zone.out = 0.0
        return "all heaters off"
    if ref == "xv3":
        if sim.tree_mode != "ln2":
            raise ValueError("this model holds the tree; there is no LN2 to fill")
        sim.set_xv3(bool(value), "by hand")
        return f"XV3 {'open' if value else 'closed'}"
    if ref == "autofill":
        if sim.tree_mode != "ln2":
            raise ValueError("this model holds the tree; there is no LN2 to fill")
        if not value:
            sim.autofill = None
            return "autofill off"
        lo = _num(value.get("lo", 0.3), "autofill lo")
        hi = _num(value.get("hi", 0.9), "autofill hi")
        if not 0 <= lo < hi <= 1:
            raise ValueError("autofill: need 0 <= lo < hi <= 1")
        sim.autofill = {"lo": lo, "hi": hi}
        sim.thermostat = None
        return f"autofill between {lo:.0%} and {hi:.0%}"
    if ref == "thermostat":
        if sim.tree_mode != "ln2":
            raise ValueError("this model holds the tree; there is no LN2 to fill")
        if not value:
            sim.thermostat = None
            return "LN2 thermostat off"
        hi = _num(value.get("hi", 147.0), "thermostat hi")
        sim.thermostat = {"hi": hi, "drop": _num(value.get("drop", 0.4), "drop"),
                          "gap_s": _num(value.get("gap_s", 240), "gap_s"),
                          "max_s": _num(value.get("max_s", 360), "max_s")}
        sim.autofill = None
        return f"LN2 thermostat: open XV3 above {hi:.1f} K, close when the tree turns"
    if ref == "ln2_L":
        if sim.tree_mode != "ln2":
            raise ValueError("this model holds the tree; there is no LN2")
        v = min(sim.capacity_L - sim.level_L, max(0.0, _num(value, ref)))
        sim.level_L += v
        sim._apply_wet()
        return f"{v:.2f} L of LN2 poured in"
    if ref == "tree":
        if sim.tree_mode != "held":
            raise ValueError("this model has the LN2 vessel: the tree follows it")
        v = _num(value, ref)
        if not 60.0 <= v <= 320.0:
            raise ValueError("tree: 60-320 K")
        sim.tree_K = v
        return f"tree held at {v:.1f} K"
    if ref == "room":
        v = _num(value, ref)
        if not 250.0 <= v <= 320.0:
            raise ValueError("room: 250-320 K")
        sim.p["T_room"] = v
        sim.net.p["T_room"] = v
        return f"chamber at {v:.1f} K"
    raise KeyError(f"unknown action {ref!r}")


# --------------------------------------------------------------------------- demo presets

XENON = {"top": 168.8, "bottom": 167.7, "nozzle": 169.6}       # raw setpoints of the 11-12 holds
KRYPTON = {"top": 121.9, "bottom": 120.9, "nozzle": 121.9}

PRESETS = {
    "xenon_held": {
        "title": "Xenon hold, tree held at 130 K (as fitted)",
        "about": "The model as it was fitted: the tree root is a boundary you set. Setpoints of the "
                 "November xenon holds (raw 168.8 / 167.7 / 169.6 K). Change a setpoint or the tree "
                 "and watch the walls, the heaters and the trap follow.",
        "tree": "held", "tree_K": 130.0, "sp": XENON, "start": "settled"},
    "xenon_sawtooth": {
        "title": "Xenon hold on the LN2 thermostat (tree 143-147 K)",
        "about": "The LN2 vessel modelled: XV3 opens when the tree passes 147 K and closes when the "
                 "tree turns, at least 4 min apart (the 10-30 'A' loop). The walls ride the tree's "
                 "sawtooth. The LN2 side is not fitted on transients: read the shape, not the minutes.",
        "tree": "ln2", "tree_K": 145.0, "sp": XENON, "start": "settled",
        "thermostat": {"hi": 147.0, "drop": 0.4, "gap_s": 240, "max_s": 360}},
    "krypton": {
        "title": "Krypton: LN2 kept in the vessel (autofill)",
        "about": "Walls at ~121 K with LN2 standing in the vessel; autofill keeps it between 30 % "
                 "and 90 %. The tree sits ~18 K above the bath (0.79 K/W, the fitted krypton "
                 "regime).",
        "tree": "ln2", "tree_K": 95.0, "sp": KRYPTON, "start": "settled", "ln2_L": 2.4,
        "autofill": {"lo": 0.3, "hi": 0.9}},
    "step": {
        "title": "Setpoint step: all zones +1 K at 10 min (tree 130 K)",
        "about": "How long the walls, the clamps and the trap take to follow a 1 K step with the "
                 "PLC's own gains. The trap's poles lag the bottom RTD by ~10 (lower) and ~25 min "
                 "(upper) to 63 %.",
        "tree": "held", "tree_K": 130.0, "sp": XENON, "start": "settled",
        "schedule": [{"at_s": 600, "ref": "sp:top", "value": XENON["top"] + 1},
                     {"at_s": 600, "ref": "sp:bottom", "value": XENON["bottom"] + 1},
                     {"at_s": 600, "ref": "sp:nozzle", "value": XENON["nozzle"] + 1}]},
    "cooldown": {
        "title": "Cool-down from room temperature",
        "about": "Everything at 295 K, the vessel being filled (autofill 30-90 %), PIDs at 170 K. "
                 "The heaters stay off until a wall reaches its setpoint. The first fills boil off "
                 "on the warm vessel.",
        "tree": "ln2", "tree_K": 295.0, "sp": {"top": 170.5, "bottom": 170.3, "nozzle": 170.4},
        "start": "warm", "autofill": {"lo": 0.3, "hi": 0.9}},
    "warmup": {
        "title": "Warm-up: LN2 gone, heaters off",
        "about": "From the xenon hold, the vessel dry and no more fills, the heaters parked (as after "
                 "an interlock trip). The walls drift up at a few K per hour; the trap follows "
                 "late.",
        "tree": "ln2", "tree_K": 145.0, "sp": XENON, "start": "settled", "then_off": True},
}


def from_preset(pid: str) -> ThermalSim:
    p = PRESETS.get(pid)
    if p is None:
        raise KeyError(f"no preset {pid!r}")
    sim = ThermalSim(p["tree"], p["tree_K"])
    for z in ZONES:
        sim.zones[z].sp_raw = p["sp"][z]
        sim.zones[z].mode = "auto"
    if p.get("start") == "warm":
        sim.set_uniform(float(sim.p["T_room"]))
        for z in ZONES:
            sim.zones[z].out = 0.0
            sim.zones[z].bias = 0.0
    else:
        if p.get("ln2_L"):
            act(sim, "ln2_L", p["ln2_L"])
        if p["tree"] == "ln2":
            settle_ln2_tree(sim, p["tree_K"])
        else:
            sim.settle_to({z: true_from_raw(z, p["sp"][z]) for z in ZONES})
        for z in ZONES:
            sim.zones[z].bumpless(sim.pv_raw(z))
    if p.get("ln2_L") and p.get("start") == "warm":
        act(sim, "ln2_L", p["ln2_L"])
    if p.get("autofill"):
        act(sim, "autofill", p["autofill"])
    if p.get("thermostat"):
        act(sim, "thermostat", p["thermostat"])
    if p.get("then_off"):
        act(sim, "heaters_off")
    sim.schedule = sorted(copy.deepcopy(p.get("schedule", [])), key=lambda a: a["at_s"])
    sim.events.clear()
    sim.event("start", p["title"])
    return sim


def settle_ln2_tree(sim: ThermalSim, tree_K: float) -> None:
    """For an LN2-side preset: pin the tree root at tree_K for the initial steady state (the
    vessel then sits where that tree puts it)."""
    root = sim.net.nodes[sim.net.i("root")]
    root.fixed = (lambda t, v=float(tree_K): v)
    try:
        sim.T[sim.net.i("root")] = tree_K
        sim.fr = sim.net.free
        hold = {SENSOR_OF_ZONE[z]: true_from_raw(z, sim.zones[z].sp_raw) for z in ZONES}
        T, P = hold_steady(sim.net, hold, {}, t=sim.t)
        sim.set_state(T)
        for z in ZONES:
            sim.zones[z].out = min(100.0, max(0.0, 100.0 * P[z] / sim.full[z]))
    finally:
        root.fixed = None
        sim.fr = sim.net.free
        sim.net._ncomp = None
