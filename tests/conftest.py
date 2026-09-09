"""Put the repo root on sys.path so `xsphere_daq` imports when pytest runs.

pytest adds the *test* directory to sys.path, not the project root, so without
this `import xsphere_daq` fails when the suite is run from anywhere.
`xsphere_daq.panel` then wires the submodule paths (camera dock, generator,
scope) itself, so nothing else needs to be arranged here.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
