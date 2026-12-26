"""cad: the cryostat's CAD as built, kept beside the Fusion design (docs/cad.md).

The Fusion assembly is exported as Desktop\\000Assembly.step. It lags the rig: the trap, the
nozzle clamp and its braids are not in it. asbuilt.json lists every difference, with who said so
and when; `python -m xsphere_daq.cad build` applies them and writes the as-built parts and STEP
that the simulations read (Desktop\\CAD\\asbuilt). `check` lists gaps and overlaps between the
cold parts; `diff` compares a new Fusion export with the last.
"""
