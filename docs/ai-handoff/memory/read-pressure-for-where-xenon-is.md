---
name: read-pressure-for-where-xenon-is
description: "Frozen xenon leaves the bottom window for colder spots; a clear top-down view and the wall RTDs mislead, the pressure says where it is and when it melts"
metadata:
  node_type: memory
  type: project
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-11-01T14:08:57.816Z
---

On 2026-10-25 the frozen layer left the bottom window within 10 minutes of freezing (heaters off, the bottom the warmest wall): it sublimed onto colder surfaces. For the rest of the night the top-down camera showed a clear window while the xenon stayed frozen elsewhere. The pressure (Setra #1 on the solid's sublimation curve) put the coldest xenon 5-7 K below the coldest (nozzle) RTD and 6-9 K below top and bottom during the morning warm-up. 10-15 showed the same: about 7 K below the nozzle RTD. Far below the triple point, use ln P linear in 1/T (L/R about 1900 K for the solid, 1516 K for the liquid). A constant dlnP/dT slope would put the xenon 12-28 K too cold at 100-140 K. Below about 3 mbar, Setra #1's zero offset (0.8 mbar) makes it meaningless. Before calling a published number wrong, recompute it: on 10-26 I wrongly told the scribe a correct figure came from the straight-line curve.

**Why:** the top-down camera sees only the bottom window, and the RTDs either miss a cold spot (the Xe tube or tee has cryopumped xenon before) or read high at 100-130 K.

**The tree is not where the xenon is** (owner, 2026-10-26). The LN2 tree has nothing to do with where xenon sits. During a warm-up the xenon sits at cold spots that lag behind the walls. Don't name a location without the layout: the owner and the cryostat session are building netlists and CAD drawings of the system; use them once they exist.

**Inventory, for volume estimates** (owner, 2026-10-26): the main bottle and the ballast are 1 L each. With all the xenon in the main bottle, it reads about 3 bar at room temperature (about 0.12-0.13 mol). With every valve open and all xenon gas, the settled pressure gives the cube-side volume: V/T = nR/P − 2 L/296 K. Measured 10-26: the all-gas (film) point was about 1105 mbar true at walls of about 168.5 K. That gives V/T (cube side) of about 2.8 ± 0.4 mL/K, about 0.6 L as the 2025 figure says, not the inferred 1.3 L. The first "settled" reading that day (897 mbar) still had liquid, so check with a burst before calling it all gas. Before assuming "all gas" at a temperature, check whether the inventory can push the pressure above that temperature's saturation curve. If it can, liquid stays.

**11-01 warm-up** (heaters off, every valve open, no LN2):
- The rise slowed from about 4 to 1.5 mbar/min when the LN2 vessel base passed the dew point. That is a pace, not a location.
- The last condensate went at 06:18 EST and 1252 mbar true. It sat 4.2-5.1 K below the wall RTDs and 2 K below the vessel base.

**How to apply:**
- While frozen, forecast the melt from Setra #1's implied temperature, not from the walls. Setra #4 is useless below about 30 mbar.
- Expect the melt to happen out of the camera's view. A pressure pause near the triple point is the signal.
- A clear window is not liquid: check the pressure before calling it.
- Write the prediction down before the outcome, then check it against the cameras and gauges (the owner's way, 10-26).

Related: [[check-rig-cold-before-nebulizing]], [[rtd-superheat-not-proof-of-no-liquid]], [[observe-live-glance-and-decide]].
