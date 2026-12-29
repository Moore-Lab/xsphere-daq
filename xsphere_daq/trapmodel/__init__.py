"""trapmodel: the dipole model of the xsphere magnetic trap, light enough to run in the DAQ panel.

    from xsphere_daq import trapmodel
    m = trapmodel.TrapModel()                    # builds a small field map from the 1,940 dipoles (~2 s, once)
    m.predict(65)                                # free xenon drop: rest place, f_x/f_y/f_z, depth, room
    m.predict(65, z_um=40)                       # held at a measured place along the slot (laser on)
    m.size_from_freqs(fx=119.6, fy=128.5)        # diameter that fits measured frequencies

The calculation is magnetism-suite's (the submodule <repo>/magnetism-suite, package ``magsuite``), which knows nothing about
this trap. Here is what does: the fitted dipoles and corrections (data/, where they come from: data/model.json), the size from
measured frequencies (``model``), the /trap page and API (``web``), and our trap in the suite's 3D page (``builder``).
The panel mounts it at /trap, and the bench agent asks it through trap_predict and trap_size. docs/trapmodel.md.
"""
from .model import TrapModel  # noqa: F401
