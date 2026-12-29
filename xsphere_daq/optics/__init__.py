"""optics: the laser table of the xsphere rig as a netlist and a model (the Optics page, /optics).

    from xsphere_daq import optics
    m = optics.OpticsModel()                          # rig/xsphere-optics.osch + rig/params.json
    m.solve({"laser_a": 1.5, "plate_deg": 65})        # powers on every beam, both QPDs, the push on a droplet
    m.traces({"drive": "tt_y", "drive_hz": 130})      # the scope's A B C F G H and the droplet's motion

The core is optics-suite (package ``opticnet``, the submodule <repo>/optics-suite): it reads the netlist, walks the
light through it, has the physics of a sphere in a beam, and draws the table. Here is what is only this rig's: its
netlist, its measured curves, the live readings and the page around the drawing. Something another experiment could
use belongs in optics-suite. docs/optics.md says what is measured, what is assumed and what to check on the bench.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RIG = os.path.join(HERE, "rig")
PAGE = os.path.join(HERE, "page")

_SUITE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "optics-suite", "src")
if _SUITE not in sys.path:
    sys.path.insert(0, _SUITE)
try:
    import opticnet  # noqa: F401
except ImportError as exc:
    raise ImportError("the optics-suite submodule is not here: git submodule update --init --checkout optics-suite") from exc

from .model import OpticsModel  # noqa: E402,F401
