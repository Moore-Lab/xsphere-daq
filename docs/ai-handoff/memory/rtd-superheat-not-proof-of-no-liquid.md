---
name: rtd-superheat-not-proof-of-no-liquid
description: "The cube wall RTDs read 1-2 K above the liquid's temperature; a +1-2 K coldest-wall superheat does not mean no liquid. The operator's test is a nebulizer pulse watched on the cameras"
metadata:
  node_type: memory
  type: project
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-25T04:16:20.349Z
---

The operator stated on 2026-10-25 that the wall RTDs are mis-calibrated. Liquid xenon was in the cube (bottom colder than top) while the coldest RTD showed about +1 K above the dew point by Setra #1 and +1.7 K by Setra #4.

The data agrees. The pressure fell 1225 → 937 mbar during the 10-24 23:05 cool-down and never recovered, with the pump and bottle valves closed. So that xenon condensed, at a surface near T_sat(P). In the 24 h before, while liquid was possible, the coldest RTD's median superheat was 1.8 K. The system model had read that gap as a cold spot outside the cube; it is more likely the RTDs reading high. The wall-to-liquid offset is not constant: it shrank from 1.2 to 0.9 K (Setra #1) as the LN2 ran out.

**Why:** "every wall is superheated, so droplets evaporate / no liquid" is wrong by the size of this offset. That is the regime the experiment works in.

**How to apply:**
- Treat the RTD superheat as uncertain by about 2 K.
- When condensate exists, P = Psat(true coldest surface), so the pressure is the better thermometer of the liquid.
- To settle whether liquid is present, the ground truth is a short nebulizer pulse watched on the cameras. Suggest that rather than arguing from RTDs.

Related: [[check-rig-cold-before-nebulizing]], [[ai-runs-human-approval]], [[ln2-empty-is-not-urgent]].
