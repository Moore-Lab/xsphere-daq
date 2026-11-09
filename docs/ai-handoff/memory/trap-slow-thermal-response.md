---
name: trap-slow-thermal-response
description: "The trap stands off its flange on washers, so it follows the bottom RTD's temperature changes slowly; the vapour at the sphere lags the walls"
metadata:
  node_type: memory
  type: project
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-10-29T05:11:18.764Z
---

Lucas (2026-10-29): the trap has washers between it and the flange. They act as a standoff, which makes the trap slow to respond to temperature changes read by the bottom RTD. The time constant is unmeasured as of 10-29.

**Why it matters:** a droplet's evaporation depends on the gas and surfaces near the trap, not on the wall RTDs. So after a setpoint change, the trap region keeps its old temperature for a while.
- After cooling the bottom, the trap stays warmer than the pool, and the vapour at the sphere is more undersaturated.
- After warming the bottom, the trap stays colder than the pool, and the vapour at the sphere is closer to saturation.

**How to apply:**
- Judge "settled" by the droplets, not the RTDs. Trap spheres repeatedly after a change, until the shrink rate b = d(d²)/dt stops changing.
- The b-vs-time series after a step measures the trap's time constant.
- Don't compare shrink rates taken right after a change with steady ones.

Related: [[wait-for-thermal-lag]], [[rtd-superheat-not-proof-of-no-liquid]], [[read-pressure-for-where-xenon-is]].
