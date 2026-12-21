"""Gas network simulator for a P&ID netlist: where the gas goes when valves move and things get cold.

The model, in four rules (docs/gasnet.md has the long version):

1. **Open paths are instant.** Pipes, fittings and open on/off valves merge into *zones*. Inside a
   zone the pressure equalises at once: on this rig's time scale a 1 bar bottle opening into
   vacuum through a 1/4" line might as well be instant, so pipe impedance is not modelled.
2. **Flow-limiting parts set the pace.** Needle valves, mass-flow controllers, regulators, pumps,
   relief valves and burst disks move gas *between* zones at a finite rate. Each step's transfer
   is capped so it never overshoots equalisation (or a regulator's setpoint).
3. **Each zone sits on the phase boundary of its coldest spot.** If the gas in a zone could push
   the pressure above P_sat(T_coldest), the excess condenses *at that spot*, and the zone's
   pressure is P_sat(T_coldest). The condensed moles stay with that volume: close a valve and they
   are trapped there; warm it and they come back as gas.
4. **LN2 sets the temperatures.** A solenoid opens -> its flask fills -> the level sensor sees
   liquid -> whatever the flask is thermally coupled to sits at 77 K. A dry flask leaves it at room
   temperature. The science chamber's sensors follow their heater setpoints while the cryostat
   holds LN2; its coldest sensor sets where xenon condenses inside it.

A turbo that has reached speed is damaged if its inlet goes above its limit (1 mbar), as when a
valve opens onto it with gas behind (Lucas, 2026-12-20): it stops, gas passes through it, and it
stays broken until replaced. One switched on against more than that is only starting: it pumps
throttled and reaches speed once its inlet is below the limit.

The state lives in *volume elements* (every part with a volume, every pipe), each holding gas
moles, air moles and condensed moles. Zones are recomputed whenever a valve moves, and their
contents re-equilibrated.
"""

from __future__ import annotations

import copy
import math
from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Tuple

from .netlist import Link, Netlist
from .substances import P_ATM, R, SCCM, T_LN2, Substance, get_substance

# --------------------------------------------------------------------------- component kinds

KIND_BY_TYPE = {
    # on/off valves: an instant connection while open
    "manual_valve": "valve", "pneumatic_valve": "valve", "solenoid_valve": "valve",
    "ball_valve": "valve", "gate_valve": "valve", "angle_valve": "valve", "valve": "valve",
    # parts that set a finite flow rate
    "needle_valve": "needle", "metering_valve": "needle", "orifice": "needle",
    "flow_restrictor": "needle",
    "mass_flow_controller": "mfc", "mfc": "mfc",
    "regulator": "regulator", "burst_disk": "burst", "relief_valve": "relief",
    "check_valve": "check",
    "turbo_pump": "pump", "diaphragm_pump": "pump", "scroll_pump": "pump",
    "rotary_pump": "pump", "pump": "pump",
    # volumes with their own temperature
    "gas_bottle": "bottle", "cylinder": "bottle", "chamber": "chamber",
    # fixed-pressure reservoirs
    "atmosphere": "reservoir", "vent": "reservoir",
    # liquid nitrogen
    "dewar": "dewar", "cryo_vessel": "vessel",
    # instruments and heaters
    "pressure_indicator": "gauge", "analyser_indicator": "analyser",
    "temperature_indicator": "thermometer", "level_indicator": "level", "heater": "heater",
}
TWO_PORT = {"valve", "needle", "mfc", "regulator", "burst", "relief", "check", "pump"}
MERGING = {"junction", "bottle", "chamber", "gauge", "analyser", "reservoir"}
VALVE_LIKE = TWO_PORT - {"pump"}

# Volumes (L) when nothing better is given. Guesses for 1/4" VCR parts, then for 2.75" CF.
VOLUME_L = {
    "vcr_fitting": 0.0003, "tee": 0.0008, "cross": 0.001, "vcr_cf_adapter": 0.005,
    "cf_flange": 0.002, "tube": 0.002, "welded_tube": 0.002, "mnpt_thread": 0.0001,
    "gas_purifier": 0.03, "pressure_indicator": 0.002, "analyser_indicator": 0.05,
    "manual_valve": 0.001, "pneumatic_valve": 0.001, "needle_valve": 0.0003,
    "solenoid_valve": 0.001, "regulator": 0.005, "burst_disk": 0.0003, "relief_valve": 0.001,
    "check_valve": 0.0005, "mass_flow_controller": 0.005, "turbo_pump": 0.0,
    "diaphragm_pump": 0.0, "gas_bottle": 1.0, "chamber": 0.5,
}
VOLUME_CF_L = {
    "tee": 0.08, "cross": 0.1, "vcr_fitting": 0.02, "cf_flange": 0.02, "vcr_cf_adapter": 0.01,
    "manual_valve": 0.05, "pneumatic_valve": 0.05, "pressure_indicator": 0.02,
    "analyser_indicator": 0.1,
}
PIPE_L = {"VCR-4": 0.0015, "CF2.75": 0.02, "1/4-npt": 0.0002}
PIPE_DEFAULT_L = 0.002
MIN_NODE_L = 1e-6

DEFAULTS = {
    "needle": {"flow_sccm_at_1bar": 100.0, "opening": 1.0},
    "mfc": {"setpoint_sccm": 0.0, "full_scale_sccm": 100.0},
    "regulator": {"setpoint_mbar": 2000.0, "max_sccm": 20000.0},
    "burst": {"burst_psig": 50.0, "vent_sccm_at_1bar": 1.0e5},
    "relief": {"set_psig": 10.0, "reseat_psig": 8.0, "flow_sccm_at_1bar": 1.0e4},
    "check": {"crack_mbar": 10.0, "flow_sccm_at_1bar": 1.0e4},
    "valve": {"vent_sccm_at_1bar": 1.0e5},
    "turbo_pump": {"speed_lps": 60.0, "max_inlet_mbar": 1.0, "max_foreline_mbar": 10.0,
                   "ultimate_mbar": 1e-8, "open_when_off": True, "damage_inlet_mbar": 1.0},
    "pump": {"speed_lps": 0.5, "ultimate_mbar": 1.0, "max_inlet_mbar": math.inf,
             "max_foreline_mbar": math.inf, "open_when_off": False,
             "damage_inlet_mbar": math.inf},
    "vessel": {"capacity_l": 2.0, "level_l": 0.0, "fill_lpm": 1.0, "boiloff_lph": 0.5,
               "cooldown_l": 0.3, "rewarm_s": 1800.0},
    "dewar": {"ln2_l": 100.0},
    "chamber": {"base_k": T_LN2, "cold_offset_k": 0.0, "tau_s": 0.0},
    "bottle": {"tau_s": 0.0},
}
PSI = 68.9476  # mbar per psi


def fmt_p(mbar: float) -> str:
    """A pressure for people: mbar, with bar alongside above 1.5 bar."""
    if mbar is None or (isinstance(mbar, float) and math.isnan(mbar)):
        return "?"
    if mbar == math.inf:
        return "inf"
    if mbar < 0.1:
        return f"{mbar:.1e} mbar"
    if mbar < 1500:
        return f"{mbar:.1f} mbar"
    return f"{mbar:.0f} mbar ({mbar / 1000:.2f} bar)"


class _UF:
    def __init__(self):
        self.p: Dict[object, object] = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[rb] = ra


# --------------------------------------------------------------------------- thermal bodies

class Body:
    """What sets the temperature of the volumes attached to it. The default: room temperature."""

    kind = "room"

    def __init__(self, sim: "GasNet", ref: str = "room"):
        self.sim = sim
        self.ref = ref

    def t_gas(self) -> float:
        return self.sim.room_k

    def t_cond(self) -> float:
        return self.t_gas()

    def step(self, dt: float) -> None:
        pass

    def reading(self, port: str = "") -> float:
        return self.t_gas()

    def describe(self) -> str:
        return f"{self.t_gas():.1f} K"


class FixedBody(Body):
    kind = "fixed"

    def __init__(self, sim, ref, t_k):
        super().__init__(sim, ref)
        self.T = float(t_k)

    def t_gas(self):
        return self.T


class CooledBody(Body):
    """A volume in an LN2 flask: 77 K while its flask holds liquid, room temperature when dry."""

    kind = "cooled"

    def __init__(self, sim, ref, vessel: "Vessel", tau_s: float):
        super().__init__(sim, ref)
        self.vessel = vessel
        self.tau = float(tau_s)
        self.override: Optional[float] = None
        self.T = self.target()

    def target(self) -> float:
        return T_LN2 if self.vessel.liquid else self.sim.room_k

    def step(self, dt):
        tgt = self.target()
        self.T = tgt if self.tau <= 0 else tgt + (self.T - tgt) * math.exp(-dt / self.tau)

    def t_gas(self):
        return self.override if self.override is not None else self.T

    def describe(self):
        src = "pinned" if self.override is not None else (
            f"{self.vessel.ref} {'has LN2' if self.vessel.liquid else 'dry'}")
        return f"{self.t_gas():.1f} K ({src})"


class ChamberBody(Body):
    """A heated chamber on an LN2 cryostat, read by several temperature sensors.

    While the cryostat holds LN2, each sensor sits at its paired heater's setpoint (or `base_k`
    with the heater off). With the cryostat dry it sits at room temperature (or a heater setpoint
    above it). `set_temperature` pins a sensor to a value, e.g. a live reading. The gas is at the
    mean sensor temperature; xenon condenses at the coldest sensor minus `cold_offset_k`."""

    kind = "chamber"

    def __init__(self, sim, ref, vessel: Optional["Vessel"], sensors: Dict[str, str],
                 heaters: Dict[str, str], base_k: float, cold_offset_k: float, tau_s: float):
        super().__init__(sim, ref)
        self.vessel = vessel
        self.sensors = sensors or {"body": ref}
        self.heaters = heaters
        self.base_k = float(base_k)
        self.cold_offset = float(cold_offset_k)
        self.tau = float(tau_s)
        self.override: Dict[str, float] = {}
        self.T = {p: self.target(p) for p in self.sensors}

    def _heater_for(self, port: str) -> Optional["Heater"]:
        digits = "".join(ch for ch in port if ch.isdigit())
        for hport, href in self.heaters.items():
            if "".join(ch for ch in hport if ch.isdigit()) == digits:
                return self.sim.heaters.get(href)
        return None

    def target(self, port: str) -> float:
        h = self._heater_for(port)
        sp = h.setpoint if (h is not None and h.setpoint is not None) else None
        if self.vessel is not None and self.vessel.liquid:
            return sp if sp is not None else self.base_k
        return max(self.sim.room_k, sp) if sp is not None else self.sim.room_k

    def step(self, dt):
        for p in self.sensors:
            tgt = self.target(p)
            if self.tau <= 0:
                self.T[p] = tgt
            else:
                self.T[p] = tgt + (self.T[p] - tgt) * math.exp(-dt / self.tau)

    def reading(self, port: str) -> float:
        return self.override.get(port, self.T[port])

    def t_gas(self):
        return sum(self.reading(p) for p in self.sensors) / len(self.sensors)

    def t_cond(self):
        return min(self.reading(p) for p in self.sensors) - self.cold_offset

    def describe(self):
        parts = []
        for p, ti in self.sensors.items():
            pin = "*" if p in self.override else ""
            parts.append(f"{ti} {self.reading(p):.1f}{pin}")
        return f"coldest {self.t_cond():.1f} K [{', '.join(parts)}]"


class Heater:
    def __init__(self, ref: str, setpoint: Optional[float]):
        self.ref = ref
        self.setpoint = setpoint


# --------------------------------------------------------------------------- liquid nitrogen

class Vessel:
    """An LN2 flask or cryostat vessel. LN2 fed in first cools it (`cooldown_l` from warm), then
    collects as liquid up to `capacity_l`, and boils off at `boiloff_lph`. Dry, it re-warms over
    `rewarm_s` and needs cooling again."""

    def __init__(self, ref, capacity_l, level_l, fill_lpm, boiloff_lph, cooldown_l, rewarm_s):
        self.ref = ref
        self.capacity = float(capacity_l)
        self.level = float(level_l)
        self.fill_lpm = float(fill_lpm)
        self.boiloff_lph = float(boiloff_lph)
        self.cooldown_l = float(cooldown_l)
        self.rewarm_s = float(rewarm_s)
        self.coldness = 1.0 if self.level > 0 else 0.0
        self.feeding = False

    @property
    def liquid(self) -> bool:
        return self.level > 1e-9

    def step(self, dt: float, feed_l: float) -> float:
        """Advance; returns the LN2 that overflowed."""
        overflow = 0.0
        if feed_l > 0:
            if self.coldness < 1.0:
                if self.cooldown_l <= 0:
                    self.coldness = 1.0
                else:
                    use = min(feed_l, (1.0 - self.coldness) * self.cooldown_l)
                    self.coldness = min(1.0, self.coldness + use / self.cooldown_l)
                    feed_l -= use
            self.level += feed_l
            if self.level > self.capacity:
                overflow = self.level - self.capacity
                self.level = self.capacity
        if self.level > 0:
            self.coldness = 1.0
            self.level = max(0.0, self.level - self.boiloff_lph / 3600.0 * dt)
        elif self.rewarm_s > 0:
            self.coldness = max(0.0, self.coldness - dt / self.rewarm_s)
        else:
            self.coldness = 0.0
        return overflow

    def minutes_left(self) -> Optional[float]:
        if not self.liquid or self.boiloff_lph <= 0:
            return None
        return self.level / self.boiloff_lph * 60.0


# --------------------------------------------------------------------------- volumes, nodes, zones

class Elem:
    """A volume: a part, half a valve, or a pipe. Holds gas, air and condensed moles."""

    __slots__ = ("name", "owner", "node", "V", "body", "gas", "air", "cond", "tg", "tc")

    def __init__(self, name: str, owner: str, node: int, V: float, body: Body):
        self.name, self.owner, self.node, self.V, self.body = name, owner, node, V, body
        self.gas = self.air = self.cond = 0.0
        self.tg = self.tc = 0.0


class Node:
    def __init__(self, nid: int):
        self.id = nid
        self.ports: List[str] = []
        self.elems: List[Elem] = []
        self.reservoir: Optional[dict] = None     # {"ref", "P", "y"} for an atmosphere


class Zone:
    """Nodes joined by open paths: one pressure, one gas composition."""

    def __init__(self, sim: "GasNet", zid: int, nodes: List[Node]):
        self.sim = sim
        self.id = zid
        self.nodes = nodes
        self.res = nodes[0].reservoir if len(nodes) == 1 and nodes[0].reservoir else None
        self.elems = [e for n in nodes for e in n.elems]
        self.N = {"gas": sum(e.gas + e.cond for e in self.elems),
                  "air": sum(e.air for e in self.elems)}
        self.P = self.pg = self.pa = self.cond = 0.0
        self.ng = 0.0
        self.label = ""
        if self.res:
            self.P = self.res["P"]
            self.pa = self.P * self.res["y"].get("air", 0.0)
            self.pg = self.P * self.res["y"].get("gas", 0.0)

    @property
    def reservoir(self) -> bool:
        return self.res is not None

    @property
    def pinned(self) -> bool:
        return self.cond > 1e-15

    # -- temperatures and the gas-capacity terms they set
    def refresh(self) -> None:
        if self.res:
            return
        gas: Substance = self.sim.gas
        self.terms = []
        svrt = svt = 0.0
        tmin = math.inf
        for e in self.elems:
            e.tg = e.body.t_gas()
            e.tc = e.body.t_cond()
            rt = R * e.tg
            b = gas.b_virial(e.tg)
            self.terms.append((e.V, rt, b))
            svrt += e.V / rt
            svt += e.V / e.tg
            tmin = min(tmin, e.tc)
        self.sum_v_rt = max(svrt, 1e-30)     # mol per mbar, ideal: the zone's gas capacitance
        self.sum_v_t = max(svt, 1e-30)
        self.tmin = tmin
        self.p_cap = gas.psat(tmin) if self.elems else math.inf
        pmax = math.inf
        for _, rt, b in self.terms:
            if b < 0:
                pmax = min(pmax, 0.8 * rt / -b)
        self.p_eos_max = pmax
        self.g_cap = self._G(min(self.p_cap, pmax)) if self.p_cap < math.inf else math.inf

    def _G(self, p: float) -> float:
        """Gas-phase moles of the working gas at partial pressure p."""
        return sum(v * p / max(rt + b * p, 0.2 * rt) for v, rt, b in self.terms)

    def _invert(self, n: float) -> float:
        if n <= 0:
            return 0.0
        hi = min(self.p_cap, self.p_eos_max)
        p = min(n / self.sum_v_rt, 0.999 * hi) if hi < math.inf else n / self.sum_v_rt
        for _ in range(60):
            g = self._G(p) - n
            dg = sum(v * rt / max(rt + b * p, 0.2 * rt) ** 2 for v, rt, b in self.terms)
            new = p - g / dg
            if new <= 0:
                new = 0.5 * p
            if new >= hi:
                new = 0.5 * (p + hi)
            if abs(new - p) <= 1e-12 * max(p, 1e-30):
                p = new
                break
            p = new
        return p

    def equilibrium(self, ng_total: float, na: float) -> Tuple[float, float, float]:
        """(p_gas, p_air, condensed moles) for this zone's volumes and temperatures."""
        ng_total = max(ng_total, 0.0)
        if self.p_cap < math.inf and ng_total > self.g_cap:
            pg, cond = self.p_cap, ng_total - self.g_cap
        else:
            pg, cond = self._invert(ng_total), 0.0
        pa = max(na, 0.0) / self.sum_v_rt
        return pg, pa, cond

    def trial_P(self, dgas: float, dair: float) -> float:
        if self.res:
            return self.res["P"]
        pg, pa, _ = self.equilibrium(self.N["gas"] + dgas, self.N["air"] + dair)
        return pg + pa

    def solve(self) -> None:
        """Equilibrate and write the result back into the volume elements."""
        if self.res:
            return
        pg, pa, cond = self.equilibrium(self.N["gas"], self.N["air"])
        self.pg, self.pa, self.cond, self.P = pg, pa, cond, pg + pa
        self.ng = self.N["gas"] - cond
        cold = [e for e in self.elems if e.tc <= self.tmin + 1e-6]
        prev = sum(e.cond for e in cold)
        vcold = sum(e.V for e in cold) or 1.0
        weights = {id(e): (e.cond / prev if prev > 0 else e.V / vcold) for e in cold}
        for e, (v, rt, b) in zip(self.elems, self.terms):
            e.gas = v * pg / max(rt + b * pg, 0.2 * rt)
            e.air = v * pa / rt
            e.cond = cond * weights.get(id(e), 0.0)

    def composition(self) -> Dict[str, float]:
        if self.res:
            return dict(self.res["y"])
        if self.P <= 0:
            return {}
        return {"gas": self.pg / self.P, "air": self.pa / self.P}

    def take(self, amounts: Dict[str, float]) -> Dict[str, float]:
        if self.res:
            return dict(amounts)
        got = {}
        for s, a in amounts.items():
            a = min(max(a, 0.0), self.N[s])
            self.N[s] -= a
            got[s] = a
        return got

    def give(self, amounts: Dict[str, float]) -> None:
        if self.res:
            lost = self.sim.lost.setdefault(self.res["ref"], {"gas": 0.0, "air": 0.0})
            for s, a in amounts.items():
                lost[s] += a
            return
        for s, a in amounts.items():
            self.N[s] += a

    def owners(self) -> List[str]:
        seen = []
        for e in self.elems:
            if e.owner not in seen:
                seen.append(e.owner)
        return seen


# --------------------------------------------------------------------------- devices

class Device:
    """A two-port part between two nodes: a valve, a flow controller, a pump, a burst disk."""

    def __init__(self, sim: "GasNet", ref: str, ctype: str, kind: str, na: int, nb: int,
                 ports: Tuple[str, str]):
        self.sim, self.ref, self.type, self.kind = sim, ref, ctype, kind
        self.na, self.nb, self.ports = na, nb, ports

    def p(self, key, default=None):
        return self.sim.param(self.ref, key, DEFAULTS.get(self.kind, {}).get(key, default))

    @property
    def touches_reservoir(self) -> bool:
        return bool(self.sim.nodes[self.na].reservoir or self.sim.nodes[self.nb].reservoir)

    def is_instant(self) -> bool:
        return False

    def check(self) -> None:
        pass

    def transfers(self, dt: float):
        return None

    def state(self) -> str:
        return ""

    def set(self, value) -> None:
        raise ValueError(f"{self.ref} ({self.type}) has nothing to set")


def _truthy(v) -> bool:
    if isinstance(v, str):
        s = v.strip().lower()
        if s in ("open", "on", "true", "1", "yes", "opened", "energised", "energized"):
            return True
        if s in ("closed", "close", "off", "false", "0", "no", "shut"):
            return False
        raise ValueError(f"cannot read {v!r} as open/closed or on/off")
    return bool(v)


class Valve(Device):
    def __init__(self, *a, circuit="gas", **k):
        super().__init__(*a, **k)
        self.circuit = circuit
        st = self.sim.param(self.ref, "state", "closed", note=False)
        self.open = _truthy(st)
        self.vent_k = float(self.p("vent_sccm_at_1bar")) * SCCM / 1000.0

    def is_instant(self):
        return self.circuit == "gas" and self.open and not self.touches_reservoir

    def transfers(self, dt):
        if self.circuit == "gas" and self.open and self.touches_reservoir:
            return self.sim.conductance(self.na, self.nb, self.vent_k, dt)
        return None

    def set(self, value):
        self.open = _truthy(value)

    def state(self):
        return "open" if self.open else "closed"


class Needle(Device):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.opening = float(self.p("opening"))
        self.k_full = float(self.p("flow_sccm_at_1bar")) * SCCM / 1000.0   # mol/s per mbar

    def transfers(self, dt):
        if self.opening <= 0:
            return None
        return self.sim.conductance(self.na, self.nb, self.k_full * self.opening, dt)

    def set(self, value):
        if isinstance(value, str) and not value.replace(".", "", 1).isdigit():
            value = 1.0 if _truthy(value) else 0.0
        self.opening = min(max(float(value), 0.0), 1.0)

    def state(self):
        if self.opening <= 0:
            return "closed"
        q = self.k_full * self.opening * 1000.0 / SCCM
        return f"open {self.opening:.0%} (~{q:.0f} sccm per bar of difference)"


class MFC(Device):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.setpoint = float(self.p("setpoint_sccm"))
        self.full_scale = float(self.p("full_scale_sccm"))
        self.flowing = 0.0

    def transfers(self, dt):
        self.flowing = 0.0
        if self.setpoint <= 0:
            return None
        mv = self.sim.driven(self.na, self.nb, self.setpoint * SCCM, dt)
        if mv:
            self.flowing = sum(mv[2].values()) / dt / SCCM
        elif self.sim.zone_of[self.na].P <= self.sim.zone_of[self.nb].P:
            self.sim.warn(f"mfc-noflow-{self.ref}",
                          f"{self.ref}: set to {self.setpoint:g} sccm but its inlet is not above its "
                          f"outlet, so nothing flows")
        return mv

    def set(self, value):
        v = float(value)
        if v > self.full_scale:
            raise ValueError(f"{self.ref}: {v:g} sccm is above its {self.full_scale:g} sccm full scale")
        self.setpoint = max(v, 0.0)

    def state(self):
        if self.setpoint <= 0:
            return "closed (0 sccm)"
        return f"set {self.setpoint:g} sccm, flowing {self.flowing:.3g}"


class Regulator(Device):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.setpoint = float(self.p("setpoint_mbar"))
        self.max_rate = float(self.p("max_sccm")) * SCCM

    def transfers(self, dt):
        return self.sim.driven(self.na, self.nb, self.max_rate, dt, target=self.setpoint)

    def set(self, value):
        self.setpoint = float(value)

    def state(self):
        return f"delivers up to {fmt_p(self.setpoint)} (abs)"


class BurstDisk(Device):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        if self.sim.has_param(self.ref, "burst_mbar"):
            self.rating = float(self.sim.param(self.ref, "burst_mbar", 0.0))
        else:
            self.rating = float(self.p("burst_psig")) * PSI
        self.ruptured = self.sim.param(self.ref, "state", "intact", note=False) == "ruptured"
        self.vent_k = float(self.p("vent_sccm_at_1bar")) * SCCM / 1000.0

    def check(self):
        if self.ruptured:
            return
        dp = self.sim.zone_of[self.na].P - self.sim.zone_of[self.nb].P
        if dp > self.rating:
            self.ruptured = True
            self.sim.event("burst", f"{self.ref} RUPTURED at {fmt_p(self.sim.zone_of[self.na].P)} "
                                    f"({dp / PSI:.1f} psi across it, rated {self.rating / PSI:.1f} psi)")

    def transfers(self, dt):
        if not self.ruptured:
            return None
        return self.sim.conductance(self.na, self.nb, self.vent_k, dt)

    def set(self, value):
        self.ruptured = str(value).lower() in ("ruptured", "burst", "broken", "open")

    def state(self):
        return "RUPTURED" if self.ruptured else f"intact (rated {self.rating / PSI:.1f} psi)"


class Relief(Device):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.set_dp = float(self.p("set_psig")) * PSI
        self.reseat_dp = float(self.p("reseat_psig")) * PSI
        self.k = float(self.p("flow_sccm_at_1bar")) * SCCM / 1000.0
        self.lifted = False

    def check(self):
        dp = self.sim.zone_of[self.na].P - self.sim.zone_of[self.nb].P
        if not self.lifted and dp > self.set_dp:
            self.lifted = True
            self.sim.event("relief", f"{self.ref} lifted at {dp / PSI:.1f} psi")
        elif self.lifted and dp < self.reseat_dp:
            self.lifted = False
            self.sim.event("relief", f"{self.ref} reseated")

    def transfers(self, dt):
        if not self.lifted:
            return None
        return self.sim.conductance(self.na, self.nb, self.k, dt, one_way=True)

    def state(self):
        return "lifted" if self.lifted else f"shut (lifts at {self.set_dp / PSI:.1f} psi)"


class Check(Device):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.crack = float(self.p("crack_mbar"))
        self.k = float(self.p("flow_sccm_at_1bar")) * SCCM / 1000.0

    def transfers(self, dt):
        return self.sim.conductance(self.na, self.nb, self.k, dt, one_way=True, crack=self.crack)

    def state(self):
        return f"one-way, cracks at {self.crack:g} mbar"


class Pump(Device):
    # What a pump's state can be set to besides on/off.
    REPAIRED = ("replaced", "repaired", "new", "ok", "intact")
    DAMAGED = ("damaged", "broken")

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        d = DEFAULTS["turbo_pump" if self.type == "turbo_pump" else "pump"]
        g = lambda key: self.sim.param(self.ref, key, d[key])
        self.speed = float(g("speed_lps"))
        self.ultimate = float(g("ultimate_mbar"))
        self.max_inlet = float(g("max_inlet_mbar"))
        self.max_foreline = float(g("max_foreline_mbar"))
        self.open_when_off = bool(g("open_when_off"))
        # A turbo at speed is damaged by more than this at its inlet (inf: never).
        self.damage_at = float(g("damage_inlet_mbar"))
        st = self.sim.param(self.ref, "state", "off", note=False)
        self.damaged = str(st).strip().lower() in self.DAMAGED
        self.on = False if self.damaged else _truthy(st)
        # At speed: True once it has run with its inlet at or below damage_at; False when off or
        # starting against more than that; None (on before the zones exist) is settled at the next
        # step, or by GasNet.settle_pumps().
        self.at_speed: Optional[bool] = None if self.on else False
        self.damage: Optional[dict] = None   # when and how it was damaged
        self.moved = 0.0          # mol of the working gas this pump has moved

    def is_instant(self):
        return (not self.on) and self.open_when_off and not self.touches_reservoir

    def check(self):
        if not self.on or not math.isfinite(self.damage_at):
            return
        p_in = self.sim.zone_of[self.na].P
        if p_in <= self.damage_at:
            self.at_speed = True
            return
        if not self.at_speed:
            self.at_speed = False       # starting against pressure: pump() throttles it
            return
        self.damaged, self.on, self.at_speed = True, False, False
        t0, what = self.sim.last_change
        recent = what if what and self.sim.t - t0 <= 60.0 else ""
        self.damage = {"t_s": self.sim.t, "inlet_mbar": p_in, "limit_mbar": self.damage_at,
                       "after": recent}
        why = f" after {recent}" if recent else ""
        self.sim.event("damage", f"{self.ref} DAMAGED: {fmt_p(p_in)} reached its inlet while it ran "
                                 f"at speed{why} (limit {fmt_p(self.damage_at)}). It has stopped; "
                                 f"replace it before running it again")
        self.sim._dirty = True          # stopped, it is an open path: the zones change

    def transfers(self, dt):
        if not self.on:
            return None
        return self.sim.pump(self, dt)

    def set(self, value):
        s = value.strip().lower() if isinstance(value, str) else None
        if s in self.REPAIRED:
            self.damaged, self.damage = False, None
            return
        if s in self.DAMAGED:
            self.damaged, self.on, self.at_speed = True, False, False
            return
        on = _truthy(value)
        if on and self.damaged:
            raise ValueError(f"{self.ref} is damaged: replace it before switching it on")
        if on and not self.on:
            self.at_speed = self.inlet_ok()   # at speed at once if its inlet is low enough
        elif not on:
            self.at_speed = False
        self.on = on

    def inlet_ok(self) -> Optional[bool]:
        """Its inlet at or below the damage limit now (None before the zones exist)."""
        zone_of = getattr(self.sim, "zone_of", None)
        if not zone_of or self.na not in zone_of:
            return None
        return zone_of[self.na].P <= self.damage_at

    def running_at_speed(self) -> bool:
        """On and at speed, or just switched on with its inlet already below its limit."""
        if not self.on:
            return False
        if self.at_speed is None:
            return self.sim.zone_of[self.na].P <= self.damage_at
        return self.at_speed

    def state(self):
        if self.damaged:
            return ("DAMAGED, stopped" + (" (gas passes through it)" if self.open_when_off else "")
                    + ": replace it")
        if self.on:
            if self.at_speed is False and math.isfinite(self.damage_at):
                return f"on, starting: its inlet is above {fmt_p(self.damage_at)}"
            return "on"
        return "off (gas passes through it)" if self.open_when_off else "off"


DEVICE_CLASS = {"valve": Valve, "needle": Needle, "mfc": MFC, "regulator": Regulator,
                "burst": BurstDisk, "relief": Relief, "check": Check, "pump": Pump}


# --------------------------------------------------------------------------- the simulator

class GasNet:
    """A gas-handling system built from a netlist, stepped in time.

    >>> sim = GasNet(Netlist.load("R3-xenon.psch"), params)
    >>> sim.add_gas("XB-1", mmol=143); sim.open("XV-1", "XV-2"); sim.run(60)
    >>> print(sim.report())
    """

    def __init__(self, netlist: Netlist, params: Optional[dict] = None, gas: Optional[str] = None,
                 room_k: Optional[float] = None):
        self.net = netlist
        self.params = params or {}
        self.gas = get_substance(gas or self.params.get("gas") or "xenon")
        self.room_k = float(room_k if room_k is not None else self.params.get("room_k", 296.0))
        self.t = 0.0
        self.events: List[Tuple[float, str, str]] = []
        self.warnings: Dict[str, Tuple[float, str]] = {}
        self.assumed: Dict[Tuple[str, str], object] = {}
        self.lost: Dict[str, Dict[str, float]] = {}
        self.added = {"gas": 0.0, "air": 0.0}
        self.notes: List[str] = []
        self.last_change = (0.0, "")   # (t, the last valve or pump moved): a damage event names it
        self._dirty = False       # a device changed the zones during a step
        self._build()
        self._rebuild()

    # ------------------------------------------------------------------ parameters
    def has_param(self, ref: str, key: str) -> bool:
        if key in self.params.get("components", {}).get(ref, {}):
            return True
        c = self.net.components.get(ref)
        return bool(c and ("sim." + key) in c.props)

    def param(self, ref: str, key: str, default=None, note: bool = True):
        """A part's parameter: the params file, then the netlist's sim.* key, then the default."""
        cp = self.params.get("components", {}).get(ref, {})
        if key in cp:
            return cp[key]
        c = self.net.components.get(ref)
        if c is not None and ("sim." + key) in c.props:
            return c.props["sim." + key]
        if note:
            self.assumed[(ref, key)] = default
        return default

    def pipe_param(self, link: Link, key: str, default=None):
        pp = self.params.get("pipes", {})
        for name in (link.name, f"{link.b[0]}.{link.b[1]}->{link.a[0]}.{link.a[1]}"):
            if name in pp and key in pp[name]:
                return pp[name][key]
        if ("sim." + key) in link.props:
            return link.props["sim." + key]
        return default

    # ------------------------------------------------------------------ building
    def _build(self) -> None:
        net = self.net
        comps = net.components
        self.kind = {ref: KIND_BY_TYPE.get(c.type, "junction") for ref, c in comps.items()}
        unknown = sorted({c.type for c in comps.values() if c.type not in KIND_BY_TYPE
                          and c.type not in VOLUME_L})
        if unknown:
            self.notes.append("types treated as plain junctions: " + ", ".join(unknown))

        # The LN2 circuit: everything reachable through pipes from a dewar.
        adj = defaultdict(set)
        for L in net.pipes:
            adj[L.a[0]].add(L.b[0])
            adj[L.b[0]].add(L.a[0])
        ln2 = set()
        stack = [r for r, k in self.kind.items() if k == "dewar"]
        while stack:
            r = stack.pop()
            if r not in ln2:
                ln2.add(r)
                stack.extend(adj[r] - ln2)
        self.ln2_refs = ln2
        gas_pipes = [L for L in net.pipes if L.a[0] not in ln2 and L.b[0] not in ln2]
        self.gas_pipes = gas_pipes

        # Ports -> nodes.
        uf = _UF()
        ports_of: Dict[str, List[str]] = defaultdict(list)
        for L in gas_pipes:
            uf.union(L.a, L.b)
            for r, p in (L.a, L.b):
                if p not in ports_of[r]:
                    ports_of[r].append(p)
        for ref, ps in ports_of.items():
            if self.kind[ref] in MERGING or self.kind[ref] not in TWO_PORT:
                for p in ps[1:]:
                    uf.union((ref, ps[0]), (ref, p))
        # Two-port parts with a dangling side get a capped stub of their own.
        for ref, ps in ports_of.items():
            if self.kind[ref] in TWO_PORT and len(ps) == 1:
                stub = "in" if ps[0] == "out" else ("out" if ps[0] == "in" else
                                                    ("b" if ps[0] == "a" else "a"))
                ports_of[ref].append(stub)
                uf.find((ref, stub))
                self.notes.append(f"{ref}.{stub} is not connected: treated as capped")
        roots: Dict[object, int] = {}
        self.nodes: List[Node] = []
        self.node_of: Dict[Tuple[str, str], int] = {}
        for ref, ps in ports_of.items():
            for p in ps:
                root = uf.find((ref, p))
                if root not in roots:
                    roots[root] = len(self.nodes)
                    self.nodes.append(Node(len(self.nodes)))
                nid = roots[root]
                self.node_of[(ref, p)] = nid
                self.nodes[nid].ports.append(f"{ref}.{p}")
        self.ports_of = ports_of

        # Reservoirs (the atmosphere).
        for ref, ps in ports_of.items():
            if self.kind[ref] == "reservoir":
                n = self.nodes[self.node_of[(ref, ps[0])]]
                frac = float(self.param(ref, "gas_fraction", 0.0, note=False))
                n.reservoir = {"ref": ref, "P": float(self.param(ref, "pressure_mbar", P_ATM,
                                                                 note=False)),
                               "y": {"gas": frac, "air": 1.0 - frac}}

        # LN2: dewars, vessels and the valves between them.
        self.dewars: Dict[str, float] = {}
        self.vessels: Dict[str, Vessel] = {}
        self.ln2_valves: Dict[str, Valve] = {}
        for ref in sorted(ln2):
            k = self.kind[ref]
            if k == "dewar":
                v = self.param(ref, "ln2_l", DEFAULTS["dewar"]["ln2_l"])
                self.dewars[ref] = math.inf if v in (None, "inf") else float(v)
            elif k == "vessel":
                d = DEFAULTS["vessel"]
                g = lambda key: self.param(ref, key, d[key])
                self.vessels[ref] = Vessel(ref, g("capacity_l"), g("level_l"), g("fill_lpm"),
                                           g("boiloff_lph"), g("cooldown_l"), g("rewarm_s"))
            elif k == "valve":
                self.ln2_valves[ref] = Valve(self, ref, comps[ref].type, "valve", -1, -1,
                                             ("a", "b"), circuit="ln2")
        self.ln2_adj = {r: adj[r] & ln2 for r in ln2}
        for ref, c in comps.items():
            if self.kind[ref] == "vessel" and ref not in ln2:
                self.vessels[ref] = Vessel(ref, *(self.param(ref, key, DEFAULTS["vessel"][key])
                                                  for key in ("capacity_l", "level_l", "fill_lpm",
                                                              "boiloff_lph", "cooldown_l",
                                                              "rewarm_s")))

        # Heaters, thermal couplings and signals.
        self.heaters: Dict[str, Heater] = {}
        for ref in comps:
            if self.kind[ref] == "heater":
                sp = self.param(ref, "setpoint_k", None, note=False)
                self.heaters[ref] = Heater(ref, None if sp in (None, "off") else float(sp))
        cooled_by: Dict[str, str] = {}
        heaters_on: Dict[str, Dict[str, str]] = defaultdict(dict)
        for L in net.thermal:
            (ra, pa), (rb, pb) = L.a, L.b
            ka, kb = self.kind[ra], self.kind[rb]
            if kb == "vessel" and ka != "vessel":
                cooled_by[ra] = rb
            elif ka == "vessel" and kb != "vessel":
                cooled_by[rb] = ra
            elif ka == "heater":
                heaters_on[rb][pb] = ra
            elif kb == "heater":
                heaters_on[ra][pa] = rb
            else:
                self.notes.append(f"thermal link {L.name} not modelled")
        self.sensors: Dict[str, Tuple[str, object]] = {}
        chamber_sensors: Dict[str, Dict[str, str]] = defaultdict(dict)
        for L in net.signals:
            (ra, pa), (rb, pb) = L.a, L.b
            if self.kind[rb] in ("thermometer", "level", "gauge", "analyser"):
                inst, (mref, mport) = rb, (ra, pa)
            elif self.kind[ra] in ("thermometer", "level", "gauge", "analyser"):
                inst, (mref, mport) = ra, (rb, pb)
            else:
                continue
            ik = self.kind[inst]
            if ik == "thermometer":
                chamber_sensors[mref][mport] = inst
                self.sensors[inst] = ("temperature", (mref, mport))
            elif ik == "level":
                self.sensors[inst] = ("level", mref)
            elif ik in ("gauge", "analyser"):
                self.sensors[inst] = ("pressure" if ik == "gauge" else "analyser",
                                      ("component", mref))

        # Thermal bodies.
        room = Body(self)
        self.bodies: Dict[str, Body] = {}
        for ref, c in comps.items():
            k = self.kind[ref]
            if ref in ln2:
                continue
            t_fixed = self.param(ref, "temperature", None, note=False)
            if t_fixed is not None:
                self.bodies[ref] = FixedBody(self, ref, t_fixed)
            elif k == "chamber":
                d = DEFAULTS["chamber"]
                self.bodies[ref] = ChamberBody(
                    self, ref, self.vessels.get(cooled_by.get(ref)), chamber_sensors.get(ref, {}),
                    heaters_on.get(ref, {}), self.param(ref, "base_k", d["base_k"]),
                    self.param(ref, "cold_offset_k", d["cold_offset_k"]),
                    self.param(ref, "tau_s", d["tau_s"]))
            elif ref in cooled_by and cooled_by[ref] in self.vessels:
                self.bodies[ref] = CooledBody(self, ref, self.vessels[cooled_by[ref]],
                                              self.param(ref, "tau_s", DEFAULTS["bottle"]["tau_s"]))
        for ref in comps:                                   # "thermal": "SC-1" shares a body
            share = self.param(ref, "thermal", None, note=False)
            if share and share in self.bodies:
                self.bodies[ref] = self.bodies[share]
        self.room_body = room

        # Volume elements.
        def cf(ref):
            return any(str(L.props.get("spec", "")).upper().startswith("CF")
                       for L in gas_pipes if ref in (L.a[0], L.b[0]))

        self.elems: List[Elem] = []
        for ref, ps in ports_of.items():
            k = self.kind[ref]
            if k == "reservoir":
                continue
            ctype = comps[ref].type
            dflt = (VOLUME_CF_L.get(ctype) if cf(ref) else None)
            if dflt is None:
                dflt = VOLUME_L.get(ctype, 0.001)
            V = float(self.param(ref, "volume", dflt, note=k in ("bottle", "chamber")))
            body = self.bodies.get(ref, room)
            if k in TWO_PORT:
                a, b = self._sides(ref)
                for side in (a, b):
                    self._add_elem(f"{ref}.{side}", ref, self.node_of[(ref, side)], V / 2, room)
            else:
                self._add_elem(ref, ref, self.node_of[(ref, ps[0])], V, body)
        for L in gas_pipes:
            spec = str(L.props.get("spec", ""))
            V = float(self.pipe_param(L, "volume", PIPE_L.get(spec, PIPE_DEFAULT_L)))
            share = self.pipe_param(L, "thermal", None)
            body = self.bodies.get(share, room) if share else room
            t_fixed = self.pipe_param(L, "temperature", None)
            if t_fixed is not None:
                body = FixedBody(self, L.name, t_fixed)
            self._add_elem(f"pipe {L.name}", L.name, self.node_of[L.a], V, body)
        for n in self.nodes:
            if not n.reservoir and not n.elems:
                self._add_elem(f"node{n.id}", n.ports[0], n.id, MIN_NODE_L, room)

        # Devices.
        self.devices: Dict[str, Device] = {}
        for ref, ps in ports_of.items():
            k = self.kind[ref]
            if k in TWO_PORT:
                a, b = self._sides(ref)
                self.devices[ref] = DEVICE_CLASS[k](self, ref, comps[ref].type, k,
                                                    self.node_of[(ref, a)], self.node_of[(ref, b)],
                                                    (a, b))
        # Pressure gauges on a pipe read their node.
        for ref, ps in ports_of.items():
            if self.kind[ref] in ("gauge", "analyser"):
                self.sensors[ref] = ("pressure" if self.kind[ref] == "gauge" else "analyser",
                                     ("node", self.node_of[(ref, ps[0])]))
        for ref in comps:
            if self.kind[ref] == "level" and ref not in self.sensors:
                self.notes.append(f"{ref}: level indicator with no signal lead")

    def _sides(self, ref: str) -> Tuple[str, str]:
        ps = self.ports_of[ref]
        if "in" in ps and "out" in ps:
            return "in", "out"
        s = sorted(ps)
        return s[0], s[1]

    def _add_elem(self, name, owner, nid, V, body):
        e = Elem(name, owner, nid, max(float(V), 0.0), body)
        if e.V <= 0:
            e.V = MIN_NODE_L
        self.elems.append(e)
        self.nodes[nid].elems.append(e)

    # ------------------------------------------------------------------ zones
    def settle(self) -> None:
        """Bring everything joined by open needle valves (and check valves) to equilibrium now,
        as if a long time had passed: for setting up a starting state, not for stepping time."""
        extra = [d for d in self.devices.values()
                 if (isinstance(d, Needle) and d.opening > 0) or isinstance(d, Check)]
        self._rebuild(extra)
        self._rebuild()
        self.event("settle", "settled across open needle valves")

    def _rebuild(self, extra: Iterable["Device"] = ()) -> None:
        uf = _UF()
        for n in self.nodes:
            uf.find(n.id)
        for d in list(self.devices.values()) + list(extra):
            if d.is_instant() or (d in extra and not d.touches_reservoir):
                uf.union(d.na, d.nb)
        groups: Dict[int, List[Node]] = defaultdict(list)
        for n in self.nodes:
            groups[uf.find(n.id)].append(n)
        self.zones: List[Zone] = []
        self.zone_of: Dict[int, Zone] = {}
        for i, nodes in enumerate(groups.values()):
            z = Zone(self, i, nodes)
            self.zones.append(z)
            for n in nodes:
                self.zone_of[n.id] = z
        used: Dict[str, int] = {}
        for z in self.zones:
            lab = self._label(z)
            used[lab] = used.get(lab, 0) + 1
            z.label = lab if used[lab] == 1 else f"{lab} #{used[lab]}"
            z.refresh()
            z.solve()

    def _label(self, z: Zone) -> str:
        """A name for a zone: its bottles/chamber, else a landmark, gauge or junction in it."""
        if z.res:
            return z.res["ref"]
        owners = z.owners()
        big = [o for o in owners if self.kind.get(o) in ("bottle", "chamber")]
        if big:
            return "+".join(sorted(big, key=_natkey))
        marks = self.params.get("landmarks", {})
        for o in sorted(owners, key=_natkey):
            if o in marks:
                return marks[o]
        gauges = [o for o in owners if self.kind.get(o) in ("gauge",)]
        if gauges:
            return "+".join(sorted(gauges, key=_natkey)) + " line"
        junctions = [o for o in owners if o in self.net.components
                     and self.net.components[o].type in ("cross", "tee")]
        if junctions:
            return f"{sorted(junctions, key=_natkey)[0]} line"
        named = [o for o in owners if o in self.net.components]
        return f"{(named or owners)[0]} line"

    def _refresh(self) -> None:
        self._rebuild()

    # ------------------------------------------------------------------ transfer helpers
    def _inv_cap(self, za: Zone, zb: Zone, amount: float) -> float:
        """mbar per mol by which the gap between za and zb closes as gas moves from za to zb,
        treating each zone as a linear capacitor (0 for a reservoir or a condensing zone)."""
        inv = 0.0
        if not za.reservoir and not (za.pinned and za.cond >= amount):
            inv += 1.0 / za.sum_v_rt
        if not zb.reservoir and not zb.pinned:
            inv += 1.0 / zb.sum_v_rt
        return inv

    def _equalize(self, za: Zone, zb: Zone, y: Dict[str, float], target=None) -> float:
        """The most that can move from za to zb before the pressures meet (or zb reaches
        `target`), by bisection on the zones' real equations of state."""
        yg, ya = y.get("gas", 0.0), y.get("air", 0.0)

        def f(x):
            pa = za.trial_P(-x * yg, -x * ya)
            pb = zb.trial_P(x * yg, x * ya)
            top = pa if target is None else min(pa, target)
            return top - pb

        if za.reservoir:
            xmax = math.inf
        else:
            xmax = min((za.N[s] / frac for s, frac in y.items() if frac > 1e-15), default=0.0)
        if xmax <= 0 or f(0.0) <= 0:
            return 0.0
        hi = max(1e-12, min(xmax, (za.P - zb.P) * zb.sum_v_rt if not zb.reservoir else 1e-6))
        while f(hi) > 0:
            if hi >= xmax:
                return xmax
            hi = min(xmax, hi * 4.0)
        lo = 0.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0:
                lo = mid
            else:
                hi = mid
            if hi - lo <= 1e-7 * hi:
                break
        return lo

    def _fits(self, za: Zone, zb: Zone, y: Dict[str, float], x: float, target=None) -> bool:
        """True if moving x leaves za at or above zb (and zb at or below `target`)."""
        yg, ya = y.get("gas", 0.0), y.get("air", 0.0)
        if not za.reservoir and any(za.N[s] < x * f for s, f in y.items() if f > 0):
            return False
        pa = za.trial_P(-x * yg, -x * ya)
        pb = zb.trial_P(x * yg, x * ya)
        tol = 1e-6 * (abs(pa) + abs(pb)) + 1e-12
        if target is not None and pb > target + tol:
            return False
        return pa >= pb - tol

    def _capped(self, za: Zone, zb: Zone, amount: float, target=None, k=None, dt=None):
        """Move `amount` from za to zb unless that would overshoot equalisation (or a target).

        Small moves go as asked. A large one is first estimated in closed form (two linear
        capacitors joined by conductance k relax as 1 - exp(-k dt / C)), checked once against
        the real equations of state, and found by bisection only if the estimate overshoots."""
        y = za.composition()
        if not y or amount <= 0:
            return None
        dp = za.P - zb.P
        inv = self._inv_cap(za, zb, amount)
        safe = math.inf if inv == 0 else dp / inv
        if target is None and amount <= 0.5 * safe:
            x = amount
        else:
            x = amount
            if k is not None and inv > 0:
                ceq = 1.0 / inv
                x = min(x, dp * ceq * -math.expm1(-k * dt / ceq))
            if target is not None and not zb.reservoir and not zb.pinned:
                x = min(x, max(0.0, (target - zb.P) * zb.sum_v_rt))
            if not self._fits(za, zb, y, x, target):
                x = min(amount, self._equalize(za, zb, y, target))
        if x <= 0:
            return None
        return (za, zb, {s: x * frac for s, frac in y.items() if frac > 0})

    def conductance(self, na: int, nb: int, k: float, dt: float, one_way=False, crack=0.0):
        """Flow k (mol/s per mbar) times the pressure difference, high side to low side."""
        za, zb = self.zone_of[na], self.zone_of[nb]
        if za is zb or k <= 0:
            return None
        dp = za.P - zb.P
        if one_way and dp <= crack:
            return None
        if abs(dp) <= crack or dp == 0:
            return None
        if dp < 0:
            za, zb, dp = zb, za, -dp
        return self._capped(za, zb, k * dp * dt, k=k, dt=dt)

    def driven(self, na: int, nb: int, rate: float, dt: float, target=None):
        """A set rate (mol/s) from na to nb while the pressure allows it (MFC, regulator)."""
        za, zb = self.zone_of[na], self.zone_of[nb]
        if za is zb or za.P <= zb.P:
            return None
        if target is not None and zb.P >= target:
            return None
        return self._capped(za, zb, rate * dt, target)

    def pump(self, dev: Pump, dt: float):
        zi, zo = self.zone_of[dev.na], self.zone_of[dev.nb]
        if zi is zo or zi.P <= 0:
            return None
        S = dev.speed
        if dev.ultimate > 0:
            S *= max(0.0, 1.0 - dev.ultimate / zi.P)
        if zi.P > dev.max_inlet:
            S *= dev.max_inlet / zi.P
            self.warn(f"inlet-{dev.ref}", f"{dev.ref} is starting against {fmt_p(zi.P)} at its "
                                          f"inlet: it pumps throttled until that is below "
                                          f"{fmt_p(dev.max_inlet)}")
        if zo.P > dev.max_foreline:
            self.warn(f"fore-{dev.ref}", f"{dev.ref}'s outlet is at {fmt_p(zo.P)}, above "
                                         f"{fmt_p(dev.max_foreline)}: it cannot pump against that")
            return None
        if S <= 0:
            return None
        if zi.reservoir:
            amt = S * dt * zi.P / (R * self.room_k)
            return (zi, zo, {s: amt * f for s, f in zi.res["y"].items() if f > 0})
        tin = self.room_k
        veff = tin * zi.sum_v_t
        frac = 1.0 - math.exp(-S * dt / veff)
        if dev.ultimate > 0:
            frac = min(frac, max(0.0, 1.0 - dev.ultimate / zi.P))   # never below its ultimate
        out = {}
        if zi.pg > 0:
            if zi.pinned:
                out["gas"] = min(zi.N["gas"], S * dt * zi.pg / (R * tin))
            else:
                out["gas"] = zi.ng * frac
        if zi.pa > 0:
            out["air"] = zi.N["air"] * frac
        # Never past the foreline limit in one step: a long step would otherwise pack a step's
        # throughput into the small foreline (13 bar behind a turbo starting at 1 mbar).
        if math.isfinite(dev.max_foreline) and not zo.reservoir and not zo.pinned:
            room = max(0.0, (dev.max_foreline - zo.P) * zo.sum_v_rt)
            total = sum(out.values())
            if total > room:
                f = room / total if total > 0 else 0.0
                out = {s: a * f for s, a in out.items() if a * f > 0}
        if not out:
            return None
        dev.moved += out.get("gas", 0.0)
        return (zi, zo, out)

    # ------------------------------------------------------------------ events
    def event(self, kind: str, text: str) -> None:
        self.events.append((self.t, kind, text))

    def warn(self, key: str, text: str) -> None:
        if key not in self.warnings:
            self.warnings[key] = (self.t, text)
            self.event("warning", text)

    # ------------------------------------------------------------------ time
    def step(self, dt: float = 1.0) -> None:
        self._ln2_step(dt)
        seen = set()
        for b in list(self.bodies.values()):
            if id(b) not in seen:
                seen.add(id(b))
                b.step(dt)
        for z in self.zones:
            z.refresh()
            z.solve()
        for d in self.devices.values():
            d.check()
        if self._dirty:
            self._dirty = False
            self._rebuild()
        moves = []
        for d in self.devices.values():
            mv = d.transfers(dt)
            if mv:
                moves.append(mv)
        touched = set()
        for za, zb, amounts in moves:
            got = za.take(amounts)
            zb.give(got)
            touched.add(id(za))
            touched.add(id(zb))
        for z in self.zones:
            if id(z) in touched:
                z.solve()
        self.t += dt

    def run(self, seconds: float, dt: float = 1.0, every: Optional[float] = None,
            callback=None) -> None:
        """Advance `seconds`; call `callback(self)` every `every` seconds (and at the end)."""
        end = self.t + seconds
        next_cb = self.t + (every or math.inf)
        while self.t < end - 1e-9:
            self.step(min(dt, end - self.t))
            if callback and self.t >= next_cb - 1e-9:
                callback(self)
                next_cb += every
        if callback and every is None:
            callback(self)

    def _ln2_step(self, dt: float) -> None:
        for vref, v in self.vessels.items():
            feed = 0.0
            src = self._ln2_source(vref)
            v.feeding = src is not None
            if src is not None:
                want = v.fill_lpm / 60.0 * dt
                avail = self.dewars[src]
                feed = min(want, avail)
                self.dewars[src] = avail - feed
                if self.dewars[src] <= 0:
                    self.warn(f"dewar-{src}", f"{src} is out of LN2")
            was = v.liquid
            v.step(dt, feed)
            if was != v.liquid:
                self.event("ln2", f"{vref} {'has LN2' if v.liquid else 'is dry'}")

    def _ln2_source(self, vref: str) -> Optional[str]:
        """The dewar feeding vessel `vref` through open valves, if any."""
        if vref not in self.ln2_refs:
            return None
        seen = {vref}
        stack = [vref]
        while stack:
            r = stack.pop()
            if self.kind[r] == "dewar":
                return r if self.dewars.get(r, 0) > 0 else None
            for n in self.ln2_adj.get(r, ()):
                if n in seen:
                    continue
                if n in self.ln2_valves and not self.ln2_valves[n].open:
                    continue
                if self.kind[n] == "vessel":
                    continue
                seen.add(n)
                stack.append(n)
        return None

    # ------------------------------------------------------------------ actions
    def _device(self, ref: str):
        if ref in self.devices:
            return self.devices[ref]
        if ref in self.ln2_valves:
            return self.ln2_valves[ref]
        raise KeyError(f"{ref} is not a valve, pump or flow device in this netlist")

    def open(self, *refs: str) -> None:
        for ref in refs:
            self._set_valve(ref, True)
        self._refresh()

    def close(self, *refs: str) -> None:
        for ref in refs:
            self._set_valve(ref, False)
        self._refresh()

    def _set_valve(self, ref: str, is_open: bool) -> None:
        d = self._device(ref)
        if is_open and isinstance(d, Valve) and d.circuit == "gas" and not d.open:
            za, zb = self.zone_of[d.na], self.zone_of[d.nb]
            if za is not zb and abs(za.P - zb.P) > 1.0 and not d.touches_reservoir:
                self.event("valve", f"{ref} opened across {fmt_p(za.P)} | {fmt_p(zb.P)}: "
                                    f"the two sides equalise at once")
            else:
                self.event("valve", f"{ref} opened")
        elif isinstance(d, Valve) and d.open != is_open:
            self.event("valve", f"{ref} {'opened' if is_open else 'closed'}")
        if isinstance(d, Valve) and is_open and not d.open:
            self.last_change = (self.t, f"{ref} opened")
        elif isinstance(d, Pump) and is_open != d.on:
            self.last_change = (self.t, f"{ref} switched {'on' if is_open else 'off'}")
        if isinstance(d, (Valve, Pump)):
            d.set(is_open)
        elif isinstance(d, Needle):
            d.set(1.0 if is_open else 0.0)
        else:
            raise ValueError(f"{ref} ({d.type}) is not opened or closed; use set()")

    def set_valves(self, states: Dict[str, object], others: Optional[str] = None) -> None:
        """Set many valves at once; `others` ("open"/"closed") sets every valve not named."""
        names = set(states)
        if others is not None:
            for ref in self.valve_refs():
                if ref not in names:
                    self._set_valve(ref, _truthy(others))
        for ref, st in states.items():
            d = self._device(ref)
            if isinstance(d, Needle) and not isinstance(st, str):
                d.set(st)
            else:
                self._set_valve(ref, _truthy(st))
        self._refresh()

    def valve_refs(self) -> List[str]:
        out = [r for r, d in self.devices.items() if d.kind in ("valve", "needle")]
        return sorted(out + list(self.ln2_valves), key=_natkey)

    def set(self, ref: str, value) -> None:
        """Set whatever `ref` has to set: a valve, needle opening (0-1), MFC sccm, regulator mbar,
        pump on/off (or "damaged" / "replaced"), heater setpoint K (None = off), a thermometer's pinned K, an LN2 level (L),
        or a burst disk ("intact"/"ruptured")."""
        k = self.kind.get(ref)
        if k is None:
            raise KeyError(f"{ref} is not in the netlist")
        if ref in self.devices or ref in self.ln2_valves:
            d = self._device(ref)
            if (isinstance(d, Pump) and isinstance(value, str)
                    and value.strip().lower() in Pump.REPAIRED + Pump.DAMAGED):
                d.set(value)
                self.event("set", f"{ref} {'replaced' if not d.damaged else 'marked damaged'}")
            elif isinstance(d, (Valve, Pump)):
                self._set_valve(ref, _truthy(value))
            else:
                d.set(value)
                self.event("set", f"{ref} -> {d.state().split(', flowing')[0]}")
        elif k == "heater":
            sp = None if value in (None, "off") else float(value)
            self.heaters[ref].setpoint = sp
            self.event("set", f"{ref} setpoint {'off' if sp is None else f'{sp:g} K'}")
            self._settle_bodies()
        elif k == "thermometer":
            self.set_temperature(ref, value)
            return
        elif k in ("vessel", "dewar"):
            self.set_ln2(ref, value)
            return
        elif ref in self.bodies:
            self.set_temperature(ref, value)
            return
        else:
            raise ValueError(f"{ref} ({self.net.components[ref].type}) has nothing to set")
        self._refresh()

    def set_temperature(self, ref: str, kelvin: Optional[float]) -> None:
        """Pin a temperature: a thermometer (TI), a bottle, or every sensor of a chamber.
        None releases the pin."""
        if ref in self.sensors and self.sensors[ref][0] == "temperature":
            cref, port = self.sensors[ref][1]
            body = self.bodies[cref]
            if kelvin is None:
                body.override.pop(port, None)
            else:
                body.override[port] = float(kelvin)
        elif ref in self.bodies:
            body = self.bodies[ref]
            if isinstance(body, ChamberBody):
                for p in body.sensors:
                    if kelvin is None:
                        body.override.pop(p, None)
                    else:
                        body.override[p] = float(kelvin)
            elif isinstance(body, CooledBody):
                body.override = None if kelvin is None else float(kelvin)
            elif isinstance(body, FixedBody):
                body.T = float(kelvin)
        else:
            self.bodies[ref] = FixedBody(self, ref, kelvin)
            for e in self.elems:
                if e.owner == ref:
                    e.body = self.bodies[ref]
        self.event("set", f"{ref} temperature {'released' if kelvin is None else f'{float(kelvin):g} K'}")
        self._refresh()

    def set_ln2(self, ref: str, liters) -> None:
        liters = math.inf if liters in ("inf", None) else float(liters)
        if ref in self.dewars:
            self.dewars[ref] = liters
        elif ref in self.vessels:
            v = self.vessels[ref]
            v.level = min(liters, v.capacity)
            if v.level > 0:
                v.coldness = 1.0
        else:
            raise KeyError(f"{ref} is not a dewar or LN2 vessel")
        self._settle_bodies()
        self._refresh()

    def _settle_bodies(self) -> None:
        """Bring bodies straight to their targets (for setting a state, not for stepping time)."""
        for b in self.bodies.values():
            if isinstance(b, CooledBody):
                b.T = b.target()
            elif isinstance(b, ChamberBody):
                for p in b.sensors:
                    b.T[p] = b.target(p)

    def _node_for(self, ref: str) -> int:
        if ref in self.devices:
            return self.devices[ref].na
        if "." in ref:
            r, p = ref.rsplit(".", 1)
            if (r, p) in self.node_of:
                return self.node_of[(r, p)]
        ps = self.ports_of.get(ref)
        if not ps:
            raise KeyError(f"{ref} is not on the gas side of the netlist")
        return self.node_of[(ref, ps[0])]

    def add_gas(self, ref: str, mmol: float, species: str = "gas") -> None:
        """Put `mmol` of the working gas (or species="air") into `ref`'s volume. It spreads
        through whatever `ref` is open to."""
        nid = self._node_for(ref)
        node = self.nodes[nid]
        if node.reservoir:
            raise ValueError(f"{ref} is a reservoir")
        target = next((e for e in node.elems if e.owner == ref), node.elems[0])
        mol = float(mmol) / 1000.0
        if species == "gas":
            target.gas += mol
        else:
            target.air += mol
        self.added[species] += mol
        self.event("gas", f"{mmol:g} mmol of {self.gas.name if species == 'gas' else 'air'} "
                          f"added at {ref}")
        self._refresh()

    def set_pressure(self, ref: str, mbar: float, species: str = "gas") -> float:
        """Fill `ref`'s zone with the working gas until it reads `mbar` at today's temperatures.
        Returns the mmol added (or removed: negative)."""
        z = self.zone_of[self._node_for(ref)]
        if z.reservoir:
            raise ValueError(f"{ref} is a reservoir")
        cur = z.N[species]
        lo, hi = 0.0, 1.0
        f = (lambda n: z.trial_P(n - z.N["gas"], 0.0)) if species == "gas" else \
            (lambda n: z.trial_P(0.0, n - z.N["air"]))
        while f(hi) < mbar:
            hi *= 4.0
            if hi > 1e6:
                raise ValueError(f"cannot reach {mbar} mbar in {z.label}")
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if f(mid) < mbar:
                lo = mid
            else:
                hi = mid
        n = 0.5 * (lo + hi)
        delta = n - cur
        if delta >= 0:
            self.add_gas(ref, delta * 1000.0, species)
        else:
            z.N[species] = n
            self.added[species] += delta
            z.solve()
        return delta * 1000.0

    def power_fail(self) -> None:
        """Mains lost: pneumatics go to their `normally` state, LN2 solenoids shut, pumps stop,
        heaters go off, MFCs close. A regulator, being mechanical, keeps regulating."""
        unknown = []
        for ref, d in self.devices.items():
            if d.type == "pneumatic_valve":
                norm = self.param(ref, "normally", None, note=False)
                if norm is None:
                    unknown.append(ref)
                else:
                    d.set(_truthy(norm))
            elif isinstance(d, Pump):
                d.set(False)
            elif isinstance(d, MFC):
                d.setpoint = 0.0
        for ref, v in self.ln2_valves.items():
            v.set(_truthy(self.param(ref, "normally", "closed", note=False)))
        for h in self.heaters.values():
            h.setpoint = None
        self.event("power", "power failure: pneumatics to their normal state, LN2 solenoids "
                            "shut, pumps and heaters off" +
                   (f"; fail state unknown for {', '.join(unknown)} (left as they were)"
                    if unknown else ""))
        self._refresh()

    # ------------------------------------------------------------------ reading the state
    def read(self, ref: str):
        """A sensor reading as the instrument would show it."""
        kind, tgt = self.sensors[ref]
        if kind in ("pressure", "analyser"):
            nid = tgt[1] if tgt[0] == "node" else self._node_for(tgt[1])
            z = self.zone_of[nid]
            if kind == "analyser":
                return {self.gas.symbol: z.pg, "air": z.pa}
            rng = self.param(ref, "range_mbar", None, note=False)
            return min(z.P, float(rng)) if rng else z.P
        if kind == "temperature":
            cref, port = tgt
            return self.bodies[cref].reading(port)
        if kind == "level":
            return self.vessels[tgt].level
        raise KeyError(ref)

    def readings(self) -> Dict[str, object]:
        return {ref: self.read(ref) for ref in sorted(self.sensors, key=_natkey)}

    def pressure(self, ref: str) -> float:
        return self.zone_of[self._node_for(ref)].P

    def zone(self, ref: str) -> Zone:
        return self.zone_of[self._node_for(ref)]

    def condensed(self) -> Dict[str, float]:
        """mol of condensed working gas by owning part."""
        out: Dict[str, float] = defaultdict(float)
        for e in self.elems:
            if e.cond > 1e-15:
                out[e.owner] += e.cond
        return dict(out)

    def inventory(self) -> Dict[str, float]:
        """Where the working gas is, in mmol: in the system, condensed, lost to each reservoir."""
        in_sys = sum(z.N["gas"] for z in self.zones if not z.reservoir)
        cond = sum(z.cond for z in self.zones if not z.reservoir)
        out = {"added_mmol": self.added["gas"] * 1e3, "in_system_mmol": in_sys * 1e3,
               "condensed_mmol": cond * 1e3,
               "lost_mmol": sum(v["gas"] for v in self.lost.values()) * 1e3,
               "air_in_system_mmol": sum(z.N["air"] for z in self.zones if not z.reservoir) * 1e3}
        out["unaccounted_mmol"] = out["added_mmol"] - out["in_system_mmol"] - out["lost_mmol"]
        return out

    def valve_states(self) -> List[dict]:
        """Every valve, needle, flow device, pump and burst disk: its state and what it separates."""
        out = []
        for ref in sorted(list(self.devices) + list(self.ln2_valves), key=_natkey):
            d = self._device(ref)
            row = {"tag": ref, "type": d.type, "state": d.state(),
                   "circuit": "ln2" if ref in self.ln2_valves else "gas"}
            if ref in self.ln2_valves:
                row["feeds"] = ", ".join(sorted(v for v in self.vessels
                                                if ref in self._ln2_path_valves(v)))
            else:
                za, zb = self.zone_of[d.na], self.zone_of[d.nb]
                row["sides"] = (f"{d.ports[0]}: {za.label} ({fmt_p(za.P)}) | "
                                f"{d.ports[1]}: {zb.label} ({fmt_p(zb.P)})")
                if za is zb:
                    row["sides"] = f"both sides in {za.label}"
            for key in ("register", "normally"):
                v = self.param(ref, key, None, note=False)
                if v is not None:
                    row[key] = v
            out.append(row)
        return out

    def _ln2_reaches_dewar(self, vref: str, shut: set) -> bool:
        seen, stack = {vref}, [vref]
        while stack:
            r = stack.pop()
            if self.kind[r] == "dewar":
                return True
            for n in self.ln2_adj.get(r, ()):
                if n in seen or n in shut or self.kind[n] == "vessel":
                    continue
                seen.add(n)
                stack.append(n)
        return False

    def _ln2_path_valves(self, vref: str) -> set:
        """The LN2 valves that stand between vessel `vref` and every dewar."""
        if not self._ln2_reaches_dewar(vref, set()):
            return set()
        return {v for v in self.ln2_valves if not self._ln2_reaches_dewar(vref, {v})}

    def settle_pumps(self) -> None:
        """Decide afresh which running pumps are at speed, from their inlets now: for a state
        built by setting pressures after the pumps (the live page), so a contradiction there is
        a check rather than damage at the first step."""
        for d in self.devices.values():
            if isinstance(d, Pump) and d.on:
                d.at_speed = d.inlet_ok()

    def turbo_guards(self) -> List[dict]:
        """The closed valves whose opening would damage a turbo running at speed: for each, the
        pressure its inlet would see. Each is tried on a copy of the model, so it is the model's
        own answer (cold spots and all); nothing here changes. A valve onto the room is a guard
        whenever the room is above the limit."""
        out = []
        for p in self.devices.values():
            if not isinstance(p, Pump) or not math.isfinite(p.damage_at) or not p.running_at_speed():
                continue
            zi = self.zone_of[p.na]
            for v in self.devices.values():
                if not isinstance(v, Valve) or v.circuit != "gas" or v.open:
                    continue
                za, zb = self.zone_of[v.na], self.zone_of[v.nb]
                if (za is zi) == (zb is zi):
                    continue
                other = zb if za is zi else za
                if other.P <= p.damage_at:
                    continue
                if v.touches_reservoir:
                    after, how = other.P, "lets the room in"
                else:
                    c = copy.deepcopy(self, {id(self.net): self.net})
                    c.devices[v.ref].set(True)
                    c._rebuild()
                    after, how = c.zone_of[c.devices[p.ref].na].P, f"joins {other.label}"
                    if after <= p.damage_at:
                        continue
                out.append({"valve": v.ref, "pump": p.ref, "inlet_mbar": after,
                            "other_side": other.label, "other_mbar": other.P,
                            "limit_mbar": p.damage_at,
                            "text": f"Opening {v.ref} {how} ({fmt_p(other.P)}): {p.ref}'s inlet "
                                    f"would see {fmt_p(after)} while it runs (limit "
                                    f"{fmt_p(p.damage_at)}), which damages it"})
        return sorted(out, key=lambda g: _natkey(g["valve"]))

    def warm_check(self) -> List[dict]:
        """For each closed-off region holding gas: its pressure if everything in it warmed to room
        temperature and every condensed mole evaporated, against the reliefs it can reach."""
        out = []
        for z in self.zones:
            if z.reservoir or z.N["gas"] + z.N["air"] < 1e-9:
                continue
            terms = [(e.V, R * self.room_k, self.gas.b_virial(self.room_k)) for e in z.elems]
            saved = (z.terms, z.p_cap, z.g_cap, z.sum_v_rt, z.p_eos_max)
            z.terms = terms
            z.sum_v_rt = sum(v / rt for v, rt, _ in terms)
            z.p_cap = self.gas.psat(self.room_k)
            z.p_eos_max = min((0.8 * rt / -b for _, rt, b in terms if b < 0), default=math.inf)
            z.g_cap = z._G(min(z.p_cap, z.p_eos_max)) if z.p_cap < math.inf else math.inf
            pg, pa, cond = z.equilibrium(z.N["gas"], z.N["air"])
            z.terms, z.p_cap, z.g_cap, z.sum_v_rt, z.p_eos_max = saved
            p_warm = pg + pa
            reliefs = []
            for d in self.devices.values():
                if isinstance(d, (BurstDisk, Relief)) and self.zone_of[d.na] is z:
                    if isinstance(d, BurstDisk) and d.ruptured:
                        continue
                    rating = d.rating if isinstance(d, BurstDisk) else d.set_dp
                    reliefs.append((rating, d.ref))
            reliefs.sort()
            row = {"zone": z.label, "now_mbar": z.P, "warm_mbar": p_warm,
                   "condensed_mmol": z.cond * 1e3, "gas_mmol": z.N["gas"] * 1e3,
                   "reliefs": [f"{r} {dp / PSI:.0f} psi" for dp, r in reliefs]}
            gauge = p_warm - P_ATM
            if reliefs:
                dp, r = reliefs[0]
                row["verdict"] = (f"would burst {r}" if gauge > dp else
                                  f"OK: {gauge / PSI:.1f} psig against {r}'s {dp / PSI:.0f} psi")
                row["ok"] = gauge <= dp
            else:
                row["verdict"] = ("no relief drawn on this region" if gauge > 0 else
                                  "below atmospheric when warm")
                row["ok"] = gauge <= 0
            out.append(row)
        return out

    def snapshot(self) -> dict:
        """The whole state as plain data (for a log, a UI or an AI tool)."""
        zones = []
        for z in self.zones:
            if z.reservoir:
                continue
            where = {}
            for e in z.elems:
                if e.cond > 1e-15:
                    where[e.owner] = where.get(e.owner, 0.0) + e.cond * 1e3
            zones.append({"zone": z.label, "P_mbar": z.P, "p_gas_mbar": z.pg, "p_air_mbar": z.pa,
                          "gas_mmol": z.N["gas"] * 1e3, "air_mmol": z.N["air"] * 1e3,
                          "condensed_mmol": z.cond * 1e3, "condensed_at": where,
                          "coldest_K": z.tmin,
                          "phase": self.gas.phase(z.tmin) if z.cond > 0 else None,
                          "parts": [o for o in z.owners() if o in self.net.components]})
        return {"t_s": self.t, "gas": self.gas.name, "room_K": self.room_k,
                "valves": self.valve_states(), "zones": zones, "readings": self.readings(),
                "ln2": {"dewars": dict(self.dewars),
                        "vessels": {r: {"level_l": v.level, "liquid": v.liquid,
                                        "feeding": self._ln2_source(r) is not None,
                                        "minutes_left": v.minutes_left()}
                                    for r, v in self.vessels.items()}},
                "inventory": self.inventory(), "warm_check": self.warm_check(),
                "events": [{"t_s": t, "kind": k, "text": s} for t, k, s in self.events]}

    def report(self, events: bool = True) -> str:
        """The state in words: valves, zones, condensate, LN2, sensors, warm-up check."""
        g = self.gas
        L = [f"t = {_hms(self.t)}   working gas: {g.name}   room {self.room_k:g} K"]
        L.append("\nVALVES")
        for row in self.valve_states():
            extra = f"  [{row['register']}]" if "register" in row else ""
            where = row.get("sides") or (f"feeds {row['feeds']}" if row.get("feeds") else "")
            L.append(f"  {row['tag']:<7} {row['state']:<34} {where}{extra}")
        L.append("\nZONES (connected by open paths; one pressure each)")
        for z in sorted(self.zones, key=lambda z: -z.N["gas"]):
            if z.reservoir:
                continue
            parts = [o for o in z.owners() if self.kind.get(o) in ("bottle", "chamber", "gauge")]
            if z.N["gas"] < 1e-12 and z.N["air"] < 1e-12:
                continue
            line = (f"  {z.label:<22} {fmt_p(z.P):>24}  {z.N['gas'] * 1e3:8.2f} mmol {g.symbol}")
            if z.N["air"] > 1e-9:
                line += f" + {z.N['air'] * 1e3:.2f} mmol air"
            L.append(line)
            if z.cond > 1e-12:
                where = defaultdict(float)
                for e in z.elems:
                    if e.cond > 1e-15:
                        where[e.owner] += e.cond
                at = ", ".join(f"{k} {v * 1e3:.2f} mmol" for k, v in where.items())
                L.append(f"      condensed ({g.phase(z.tmin)}) at {z.tmin:.1f} K: {at}; "
                         f"pressure = P_sat({z.tmin:.1f} K)")
            if parts:
                L.append(f"      contains {', '.join(sorted(parts, key=_natkey))}")
        if self.vessels or self.dewars:
            L.append("\nLN2")
            for r, lv in self.dewars.items():
                L.append(f"  {r:<7} {'unlimited' if lv == math.inf else f'{lv:.1f} L'}")
            for r, v in self.vessels.items():
                left = v.minutes_left()
                s = (f"{v.level:.2f} L LN2" + (f", dry in ~{left:.0f} min" if left else "")
                     if v.liquid else f"dry ({v.coldness:.0%} cooled)")
                feeding = self._ln2_source(r) is not None
                L.append(f"  {r:<7} {s}{'  <- filling' if feeding else ''}")
        L.append("\nTEMPERATURES")
        seen = set()
        for ref, b in self.bodies.items():
            if id(b) in seen:
                continue
            seen.add(id(b))
            L.append(f"  {b.ref:<7} {b.describe()}")
        L.append("\nSENSORS")
        for ref, v in self.readings().items():
            kind = self.sensors[ref][0]
            if kind == "pressure":
                rng = self.param(ref, "range_mbar", None, note=False)
                flag = "  (at full scale)" if rng and v >= float(rng) - 1e-9 else ""
                L.append(f"  {ref:<7} {fmt_p(v)}{flag}")
            elif kind == "analyser":
                L.append(f"  {ref:<7} " + ", ".join(f"{k} {fmt_p(p)}" for k, p in v.items()))
            elif kind == "temperature":
                L.append(f"  {ref:<7} {v:.1f} K")
            else:
                L.append(f"  {ref:<7} {v:.2f} L ({'liquid' if v > 0 else 'empty'})")
        inv = self.inventory()
        L.append(f"\nINVENTORY  {inv['in_system_mmol']:.2f} mmol {g.symbol} in the system "
                 f"({inv['condensed_mmol']:.2f} condensed), {inv['lost_mmol']:.2f} lost"
                 + (f", {inv['air_in_system_mmol']:.2f} mmol air inside"
                    if inv["air_in_system_mmol"] > 1e-6 else ""))
        checks = self.warm_check()
        if checks:
            L.append("\nIF IT ALL WARMED TO ROOM TEMPERATURE NOW (valves as they are)")
            for c in checks:
                L.append(f"  {c['zone']:<22} {fmt_p(c['warm_mbar']):>24}  {c['verdict']}")
        if events and self.events:
            L.append("\nEVENTS")
            for t, kind, text in self.events[-25:]:
                L.append(f"  {_hms(t):>8}  {text}")
        return "\n".join(L)

    def volumes(self) -> str:
        """Every volume, grouped by zone, with S = sum V/T (the cell model's mL/K)."""
        L = []
        for z in self.zones:
            if z.reservoir:
                continue
            tot = sum(e.V for e in z.elems)
            L.append(f"{z.label}: {tot * 1000:.1f} mL, S = {z.sum_v_t * 1000:.3f} mL/K")
            agg = defaultdict(float)
            for e in z.elems:
                agg[e.owner] += e.V
            for o, v in sorted(agg.items(), key=lambda kv: -kv[1]):
                if v >= 0.0005:
                    src = "" if (o, "volume") not in self.assumed else "  (default)"
                    L.append(f"    {o:<28} {v * 1000:8.1f} mL{src}")
        return "\n".join(L)


def _natkey(s: str):
    import re
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def _hms(t: float) -> str:
    t = int(round(t))
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
