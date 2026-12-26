"""What an AI needs to use the gas model: the netlist as the model sees it, the model's rules, and a
way to score its own predictions against a run (from the live state or from a demo preset).

The intended loop (Lucas, 2026-12-20: "the AI control session should understand it ... use the netlist
to predict what will happen, and test its understanding using the demo"):

1. read the netlist (``netlist_doc``): lines, the parts between them, how each part's state is known;
2. write down what you expect a change to do, as ``expect`` (``check`` knows the keys);
3. run it: on a demo preset to learn the model, or from the live state before touching the rig;
4. read what you got wrong, and why, before acting.

The work is done by ``flowsuite.sim.explain``. This adds how the gas page learns each part's state, and
the keys of the rig's params it shows. The rig's own rules are "rules" in the rig's params file.
"""

from __future__ import annotations

from typing import Optional

from . import GasNet                             # first: it puts flow-suite on the path
from flowsuite.sim import explain
from flowsuite.sim.explain import KEY_HELP, check, finite          # noqa: F401 - used by web

PARAM_KEYS = ("volume", "normally", "register", "register_prefix", "range_mbar", "burst_psig",
              "burst_mbar", "setpoint_mbar", "speed_lps", "ultimate_mbar", "damage_inlet_mbar",
              "flow_sccm_at_1bar", "capacity_l", "ln2_l", "contents", "dead_below_mbar",
              "ceiling_mbar", "floor_mbar", "where", "why")


def _known(sim: GasNet, ref: str) -> str:
    """How the live page learns this part's state."""
    p = lambda k: sim.param(ref, k, None, note=False)          # noqa: E731
    k = sim.kind.get(ref)
    if p("register"):
        return f"read: register {p('register')}"
    if isinstance(p("scale"), dict):
        return (f"read: the dewar scale, {p('scale').get('ln_kg')} (LN2 kg; litres = kg / "
                f"{p('ln2_kg_per_l') or 0.807}); with no current value, set by hand or the params guess")
    if p("register_prefix"):
        return f"read: registers {p('register_prefix')}_*"
    if k in ("valve", "needle", "burst", "regulator", "pump", "mfc"):
        dflt = {"valve": "shut", "needle": "shut", "burst": "intact", "pump": "on with its turbo",
                "regulator": "its params setpoint", "mfc": "closed"}[k]
        return f"nobody reads it: set by hand on the gas page, else assumed {dflt}"
    if k in ("bottle", "chamber"):
        return "its gas comes from a gauge on its zone, else set by hand (gas:<tag>), else empty"
    if k == "vessel":
        return "liquid or dry from its level sensor"
    return ""


def netlist_doc(sim: GasNet, part: Optional[str] = None, hops: int = 2) -> dict:
    """The netlist as the model sees it: lines (merged passive volumes) and the parts on them.
    With `part`, only the lines within `hops` parts of it (and the parts on those lines)."""
    return explain.netlist_doc(sim, part, hops, known=_known, param_keys=PARAM_KEYS)
