---
name: thin-film-by-warming
description: "How to get a misting thin film with every valve open: control first, bottom coldest, warm until the pressure stops following the walls, confirm by burst; pitfalls from 10/26"
metadata:
  node_type: memory
  type: project
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-26T20:56:53.856Z
---

On 2026-10-26 the AI made a thin film on the nebulizer with every valve open, using only heaters and LN2, no gas moves. It misted, and a 1 s burst trapped droplets for up to 8.9 s. That was at about 1105 mbar true, with setpoints bottom 168.7-168.85, top 169.35 and nozzle 169.65 K.

Recipe:
1. Control first. LN2 must be in the vessel and the heaters between 0 and 100 %. A free-running cube (LN2 empty, heaters at 0 %) controls nothing. This was the owner's "obvious thing" when he asked how I'd proceed.
2. Keep the bottom the coldest wall, with top and nozzle about 0.5 K above it.
3. Warm until the pressure stops following the walls: the inventory is then down to a film.
4. Confirm with a 1 s burst: mist means a film, drumming without mist means too deep, nothing means empty.

**Why:** with every valve open the bottom temperature sets how much liquid sits on the window. The bottles take up the rest as gas (about 8 mbar per mmol).

**How to apply / pitfalls:**
- A pressure plateau while the bottom is not the coldest wall is liquid distilling to colder walls, not the empty point. The 16:02 mist was such a false film.
- The film window is narrow with every valve open: about 1 mmol between mist and drumming, against about 7.4 mmol per K. Closing bottle and ballast makes it about 3.4× less sensitive per K (3.1-3.8×; seen on 10-27) (the owner chose to keep them open).
- After a setpoint change the pressure lags about 10 min. Don't judge the film before it settles (see [[wait-for-thermal-lag]]).
- LN2 from an empty vessel: the first 4-5 min of a pulse warm the tree, and the probe guard closes pulses at first liquid. With the walls near 168 K a tree target of about 145 K is enough.
- PIDs wind up after hours at 0 % and then overshoot.
- Check that the illumination is on before bursting; a dark burst tells nothing.

Related: [[nebulizer-liquid-depth]], [[aicontrol-setpoint-lessons]], [[read-pressure-for-where-xenon-is]].
