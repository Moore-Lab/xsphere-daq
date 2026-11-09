"""Put the repo root on sys.path so `xsphere_daq` imports when pytest runs.

pytest adds the *test* directory to sys.path, not the project root, so without
this `import xsphere_daq` fails when the suite is run from anywhere.
`xsphere_daq.panel` then wires the submodule paths (camera dock, generator,
scope) itself, so nothing else needs to be arranged here.
"""
import atexit
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# Panels built by tests make an Experiment-tab operator key (experiment.py).
# Keep it out of the real one in ~/.xsphere, which the running rig's panel uses.
os.environ.setdefault("XSPHERE_OPERATOR_KEY_FILE",
                      os.path.join(tempfile.gettempdir(), "xsphere-test", "operator.key"))

# A panel whose lifespan runs starts the camera archive. Point it at a temp
# root, never the real D:\xsphere-data (camera_dock/archive.py).
os.environ["XSPHERE_DATA_ROOT"] = _DATA = tempfile.mkdtemp(prefix="xsphere-data-test-")
atexit.register(shutil.rmtree, _DATA, ignore_errors=True)
