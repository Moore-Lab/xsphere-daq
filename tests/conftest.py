"""Put the repo root on sys.path so `xsphere_daq` imports when pytest runs.

pytest adds the *test* directory to sys.path, not the project root, so without
this `import xsphere_daq` fails when the suite is run from anywhere.
`xsphere_daq.panel` then wires the submodule paths (camera dock, generator,
scope) itself, so nothing else needs to be arranged here.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Panels built by tests make an Experiment-tab operator key (experiment.py).
# Keep it out of the real one in ~/.xsphere, which the running rig's panel uses.
os.environ.setdefault("XSPHERE_OPERATOR_KEY_FILE",
                      os.path.join(tempfile.gettempdir(), "xsphere-test", "operator.key"))
