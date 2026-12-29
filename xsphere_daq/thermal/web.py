"""The Thermal page on this panel's registers: thermal-suite's page (thermalnet.web) of the cryostat.

It reads, and nothing else. The page's setpoint and XV3 buttons post to the panel's own /slow/api/set
(named in the project's page["control"]), which the Instrument gate keeps for signed-in people.
"""
from typing import Callable

from thermalnet import web

from . import system


def create_app(registers: Callable[[], dict], start_twin: bool = True):
    """registers() returns the register matrix, the one the gas page and the AI read. start_twin=False:
    the live model advances only when the page asks (tests)."""
    sy = system()
    return web.create_app(sy, sy.module("rig").reader(registers), start_twin=start_twin)
