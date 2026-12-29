"""gasnet: where the gas goes in a gas-handling system drawn as a P&ID netlist.

    from xsphere_daq.gasnet import load_rig
    sim = load_rig()                          # the R3 xenon system, with its parameter file
    sim.set_valves({"XV-1": "open", "XV-2": "open"}, others="closed")
    sim.add_gas("XB-1", mmol=143)
    sim.set("SV-1", "open"); sim.run(600)     # LN2 onto the main bottle: it cryopumps
    print(sim.report())

Command line: ``python -m xsphere_daq.gasnet --help``. The model: docs/gasnet.md.

The simulator itself is flow-suite's (the submodule at <repo>/flow-suite, ``flowsuite.sim``), which
knows nothing about this rig. Here is what does: the R3 netlist and its numbers (``rigs/``), the
scenarios, the live registers and hand states (``live``), the actuators (``actuate``), the page (``web``).
"""

from __future__ import annotations

import os
import sys
from typing import Optional

HERE = os.path.dirname(os.path.abspath(__file__))
RIGS = os.path.join(HERE, "rigs")

_FLOW = os.path.join(os.path.dirname(os.path.dirname(HERE)), "flow-suite")
if _FLOW not in sys.path:
    sys.path.insert(0, _FLOW)
try:
    from flowsuite.errors import DiagnosticsError
    from flowsuite.sim.load import load_netlist as _load_netlist, read_json
    from flowsuite.sim.model import GasNet, fmt_p
    from flowsuite.sim.substances import (ARGON, KRYPTON, P_ATM, SCCM, T_LN2, XENON,
                                          get_substance)
except ImportError as exc:
    raise ImportError(f"the gas simulator is in the flow-suite submodule, and it did not import "
                      f"({exc}). Run: git submodule update --init --checkout flow-suite") from exc


def rig_paths(name: str = "R3-xenon"):
    """(netlist, params) paths of a rig shipped under gasnet/rigs/<name>/."""
    d = os.path.join(RIGS, name)
    net = os.path.join(d, f"{name}.psch")
    if not os.path.exists(net):
        raise FileNotFoundError(f"no rig {name!r} under {RIGS}")
    params = os.path.join(d, f"{name}.params.json")
    return net, (params if os.path.exists(params) else None)


def load_netlist(path: str):
    """A netlist file (.ppro, .psch or .json). A mistake in it is a ValueError that says where."""
    try:
        return _load_netlist(path)
    except DiagnosticsError as exc:
        raise ValueError(exc.bag.render()) from None


def load(netlist: str, params: Optional[str] = None, gas: Optional[str] = None,
         room_k: Optional[float] = None) -> GasNet:
    """A simulator from a netlist file and an optional params JSON. Xenon unless told otherwise."""
    p = read_json(params) if params else {}
    return GasNet(load_netlist(netlist), p, gas=gas or p.get("gas") or "xenon", room_k=room_k)


def load_rig(name: str = "R3-xenon", gas: Optional[str] = None,
             room_k: Optional[float] = None) -> GasNet:
    net, params = rig_paths(name)
    return load(net, params, gas=gas, room_k=room_k)


__all__ = ["GasNet", "load", "load_netlist", "load_rig", "rig_paths", "fmt_p", "get_substance",
           "XENON", "KRYPTON", "ARGON", "P_ATM", "SCCM", "T_LN2"]
