---
name: triple-point-signatures
description: "Only a flat plateau at ~817.7 mbar true marks the xenon triple point; supercooled freezes peak 5-14 mbar below it, stalls below it are not surface melts, and Setra #1/#4 trues agree only near it"
metadata:
  node_type: memory
  type: project
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-11-01T14:08:53.088Z
---

Reading xenon phase changes from the pressure. Checked on 2026-11-01 by three independent agents against the 10-25, 10-31 and 11-01 records.

- **The triple point is 817.7 mbar true,** the 10-25 calibration value (816 appears in other tables). Only a flat plateau there marks a melt at an exposed surface or three phases: ±0.5 mbar for a minute or more.
  - 10-25 hold 8: 50 min.
  - 10-31, 11:38-11:40 EDT on Setra #4: 818.09 ± 0.30 for 85 s, then a runaway.
- **Cooling through it, the liquid supercools: there is no plateau.** It then freezes with a +10-12 mbar jump in about 20 s that peaks below the triple point.
  - 10-31: peak 813.2.
  - 11-01, 02:37 EST: peak 804.0, after supercooling to 792.
  - The peak tracks how deep the liquid supercooled. It is not the triple point and not a gauge error.
- **Warming through it, a stall below the triple point is not a surface melt.** On 11-01, 03:59-04:04, at 804-812 mbar it took about 20 J. The exposed surface stayed solid: either a crust over a melting base, or a second, colder deposit. A fast catch-up follows.
- **Setra #1 true and #4 true agree only near the triple point,** because each has a one-point calibration.
  - #1 − #4 is about +5 at 720 mbar, +2.5-2.8 at 817.7, 0 near 930 and −6.7 at 1252.
  - The relation wanders 1-2 mbar over hours.
  - Quote thresholds in one gauge's units.
  - Which gauge is right away from the triple point needs a second fixed point (krypton is planned) or a zero check.

**Why:** on 11-01 both features were first read as "the gauge reads 5-10 mbar low there". Both gauges and the 10-31 record showed dynamics instead; at most ~3 mbar was gauge.

**How to apply:** before calling a feature "the triple point" or "a gauge offset", look for a flat plateau and check both gauges.

Related: [[setra4-is-the-chamber-gauge]], [[read-pressure-for-where-xenon-is]], [[rtd-superheat-not-proof-of-no-liquid]].
