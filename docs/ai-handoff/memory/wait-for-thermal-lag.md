---
name: wait-for-thermal-lag
description: "When changing setpoints, wait for the system to respond (RTDs lag the real temperatures, with hysteresis); judge and step on the settled pressure, not on the clock"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-25T14:46:59.632Z
---

The operator (2026-10-25, first AI setpoint control, triple-point run): there is a delay between the RTD temperatures and the actual temperatures, and hysteresis, so after a change you may have to wait to see what you expect.

**Why:** the RTDs sit on clamps and walls, not in the xenon, and heat takes minutes to reach the puddle or a cold spot. Phase changes are hysteretic: liquid supercools and freezes late, as on 10-25 at 02:54:40, while solid melts at the triple point.

**How to apply:**
- After every setpoint change, wait until the zone PVs and the chamber pressure (Setra #4; see [[setra4-is-the-chamber-gauge]]) have settled (about 0.5 mbar/min or less for 5 min) before judging or stepping again.
- Use small steps (0.2-0.3 K near the triple point), never stacked on a response still under way.
- Expect overshoot on cooling (supercooling). Make the final approach to a phase boundary from the melting side.

Related: [[read-pressure-for-where-xenon-is]], [[observe-live-glance-and-decide]], [[ai-runs-human-approval]].
