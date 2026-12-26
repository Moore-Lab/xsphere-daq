"""The cryostat's thermal model, and the Thermal page that shows it (2026-12-20).

The model is the lumped network built on 2026-12-20 from the CAD (Desktop\\000Assembly.step, the
magnetic trap's STEP and nozzle_clamp.step), with no FEA: 87 nodes, conduction through NIST
k(T) integrals, bolted joints, radiation to the 295 K chamber, and voxel superelements reduced to
ports for the parts whose shape matters (Harpole et al. 2024, sec. V.C). It was fitted on the
hold logs of 10-29 to 12-05 and checked open loop against three 5-hour stretches (0.5-1.7 K rms).
The analysis, its figures and REPORT.md are in runs/thermal_20261220 (not in git); this package
is the maintained copy the panel runs.

    model.py      build(params) -> Network; PARAMS; the heater and sensor nodes
    network.py    the network: steady, linearize, transfer, modes, simulate
    materials.py  k(T), cp(T), density, 60-320 K
    params.json   the adopted fit (heaters 24 V / 36 W = 28.9 W at 21.5 V; see its "note")
    sim.py        a stepping simulator with the PLC's three PI loops and the LN2 vessel
    live.py       the model kept beside the rig: driven by the measured heater power and tree,
                  compared with the RTDs, and what-ifs from it
    web.py        the Thermal page's server (mounted by the panel at /thermal)
    cadmesh.py    the CAD as a mesh for the page, tied to the model's nodes (needs OCP)
    geometry.py, cad.py   CAD -> geometry.json (needs OCP and the BREPs)

    python -m xsphere_daq.thermal serve --port 8021     # the page beside a panel that lacks it
    python -m xsphere_daq.thermal steady --tree 130 --top 168.3 --bottom 167.4 --nozzle 169.2
    python -m xsphere_daq.thermal mesh                  # rebuild cad/mesh.* from the BREPs
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "static")
CAD = os.path.join(HERE, "cad")
