"""gasnet: where the gas goes in a gas-handling system drawn as a P&ID netlist.

    from xsphere_daq.gasnet import load_rig
    sim = load_rig()                          # the R3 xenon system, with its parameter file
    sim.set_valves({"XV-1": "open", "XV-2": "open"}, others="closed")
    sim.add_gas("XB-1", mmol=143)
    sim.set("SV-1", "open"); sim.run(600)     # LN2 onto the main bottle: it cryopumps
    print(sim.report())

Command line: ``python -m xsphere_daq.gasnet --help``. The model: docs/gasnet.md.
Pure standard library, so it can move to the Pi or the flow-suite repository as it is.
"""

from __future__ import annotations

import json
import os
from typing import Optional

from .model import GasNet, fmt_p
from .netlist import Netlist
from .substances import ARGON, KRYPTON, P_ATM, SCCM, T_LN2, XENON, get_substance

HERE = os.path.dirname(os.path.abspath(__file__))
RIGS = os.path.join(HERE, "rigs")


def rig_paths(name: str = "R3-xenon"):
    """(netlist, params) paths of a rig shipped under gasnet/rigs/<name>/."""
    d = os.path.join(RIGS, name)
    net = os.path.join(d, f"{name}.psch")
    if not os.path.exists(net):
        raise FileNotFoundError(f"no rig {name!r} under {RIGS}")
    params = os.path.join(d, f"{name}.params.json")
    return net, (params if os.path.exists(params) else None)


def load(netlist: str, params: Optional[str] = None, gas: Optional[str] = None,
         room_k: Optional[float] = None) -> GasNet:
    """A simulator from a netlist file (.psch or .json) and an optional params JSON."""
    p = None
    if params:
        with open(params, encoding="utf-8") as f:
            p = json.load(f)
    return GasNet(Netlist.load(netlist), p, gas=gas, room_k=room_k)


def load_rig(name: str = "R3-xenon", gas: Optional[str] = None,
             room_k: Optional[float] = None) -> GasNet:
    net, params = rig_paths(name)
    return load(net, params, gas=gas, room_k=room_k)


__all__ = ["GasNet", "Netlist", "load", "load_rig", "rig_paths", "fmt_p", "get_substance",
           "XENON", "KRYPTON", "ARGON", "P_ATM", "SCCM", "T_LN2"]
