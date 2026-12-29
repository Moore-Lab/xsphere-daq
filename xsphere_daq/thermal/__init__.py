"""thermal: the cryostat's thermal model beside the rig, and its page (/thermal).

    from xsphere_daq import thermal
    sy = thermal.system()                        # the cryostat as thermal-suite describes it
    sim = thermalnet.from_preset(sy, "xenon_held")

Command line: ``python -m xsphere_daq.thermal steady | gains | step | ff | run | serve | do`` (docs/thermal.md).

The model and the page are thermal-suite's (the submodule <repo>/thermal-suite): its package
``thermalnet`` knows no apparatus, and its project ``projects/xsphere_cryostat`` is ours, with the CAD,
the network, the adopted fit and the report. Here is only what ties them to this panel: its register
matrix (``web``) and the command line's defaults.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE = os.path.join(os.path.dirname(os.path.dirname(HERE)), "thermal-suite")
PROJECT = os.path.join(SUITE, "projects", "xsphere_cryostat")

_SRC = os.path.join(SUITE, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
try:
    import thermalnet
except ImportError as exc:
    raise ImportError(f"the thermal model is in the thermal-suite submodule, and it did not import ({exc}). "
                      "Run: git submodule update --init --checkout thermal-suite") from exc


def system() -> "thermalnet.System":
    """The cryostat: sensors, heaters, network, parameters, presets."""
    return thermalnet.load(PROJECT)
