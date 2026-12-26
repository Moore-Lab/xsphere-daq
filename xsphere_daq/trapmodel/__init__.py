"""trapmodel: the dipole model of the xsphere magnetic trap, light enough to run in the DAQ panel.

    from xsphere_daq import trapmodel
    m = trapmodel.TrapModel()                    # builds a small field map from the 1,940 dipoles (~2-15 s, once)
    m.predict(65)                                # free xenon drop: rest place, f_x/f_y/f_z, depth, room
    m.predict(65, z_um=40)                       # held at a measured place along the slot (laser on)
    m.size_from_freqs(fx=119.6, fy=128.5)        # diameter that fits measured frequencies

Data and where they come from: data/model.json. Built 21 Dec 2026 by the trap-simulation session
(runs/trapfield_20261217, NOTES.md). Not yet mounted in the panel nor given to the bench agent:
the plan is a /trap app (like /gasnet) and agent tools trap_predict / trap_size.
"""
from .model import TrapModel  # noqa: F401
