---
name: setra4-is-the-chamber-gauge
description: "Setra #4 is the chamber (cube) pressure gauge; Setra #1 (p_xe_cube) sits on Cross A on the GHS cart and reads the lines, the cube only while the chamber valve is open"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-27T22:53:57.330Z
---

Read the chamber pressure from **Setra #4** (raw topic `xsphere/sensors/pressure/ghs/setra/4`, true = raw × 1.03455), not from Setra #1 (`p_xe_cube`, true = raw × 0.9884). The owner said so on 2026-10-27. During the ballast test that day, Setra #1 fell from 1220 to 62 while Setra #4 held at 1167, with the chamber hand valve shut.

**Why:** Setra #1 is on Cross A on the GHS cart, on the gas-handling side of the chamber valve. The register name `p_xe_cube` is misleading. Whenever the chamber valve is closed, or gas is flowing in the lines, Setra #1 reads the lines. The panel's dew point and readiness, and the old guard in `runs/tree_thermo.py` (--p-lo/--p-hi), all use Setra #1.

**How to apply:**
- Watch Setra #4 for the cube.
- Don't key safety guards on Setra #1 during gas-handling work. On 10-27 the LN2 loop's guard tripped on a manifold pump-down.
- Fixed 10-27 at the owner's request: `runs/tree_thermo.py` now guards on Setra #4, true mbar, default 1000-1400, age-checked on the Pi's clock. Pass a narrow window for triple-point holds.
- With the chamber valve open the two agree to about 10 mbar true; Setra #4 reads ~10 higher.

Related: [[read-pressure-for-where-xenon-is]], [[aicontrol-setpoint-lessons]].
