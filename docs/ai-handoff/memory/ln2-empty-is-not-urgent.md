---
name: ln2-empty-is-not-urgent
description: "An empty LN2 vessel is not an emergency: per the operator the cube stays stable enough for another 30-60 min"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-11-04T03:31:33.918Z
---

On 2026-10-25 I flagged the LN2 vessel as empty (probe 0.78 V / count 784, tree base warming about 40 K/h). The operator answered that this is fine: the temperature stays stable enough for another 30 minutes to an hour.

**Why:** the cube, clamps and tree have enough thermal mass, and the PIDs back their heaters off as the sink weakens, so the walls hold for a while. The operator manages fills by hand; XV3 auto-fill does not work on this probe anyway.

**How to apply:** mention an empty vessel once, as context with the time window, not as an alarm. Weigh it when judging how long a measurement window has left.

Measured 2026-10-30 (twice: an aicontrol restart, then the supply dewar running dry): after the last pulse that
cooled, Setra #4 starts to climb within ~15-20 min, every heater is at 0 % by ~50 min, and the pressure climbs with
the bottom wall at ~3 mbar/min. The liquid is gone 70-80 min after cooling stops: the pressure goes flat
(~1270 mbar) while the walls keep warming. A dry supply dewar shows as A pulses running to the 6 min cap while the tree keeps rising; the
operator changes it by hand. After a refill, about 80 min of cool-down before the cube is settled again.

**The 70-80 min is not a clock** (2026-11-02, after the 11-01 night hold, heaters live).
- The pressure began to climb 16-19 min after the last close, as before.
- It rose at most 2.2-2.3 mbar/min (10-30: 3.1).
- The last condensate went about 130 min after the last close (10-30: 73 min). The plateau was 1256 mbar (10-30: 1269).
- That was about 16 mmol of liquid, with every valve open at 0.115 mmol/mbar.
- Repeated 11-02 evening (the arms expired after a day hold, setpoints 170.0/168.3/170.75): climb from 16 min after
  the last close, peak 2.5 mbar/min, end about 134 min after, plateau 1259.0 mbar, about 15 mmol. So ~130 min is
  the figure for the current fill and setpoints.

**The end can fake a flat.** The rise stopped at 09:53 and paused 5 min. Then it climbed again at 0.5 mbar/min, 6-10× the gas-only creep, to the real end at 10:08. I called the pause the end, and the hold restarted during the re-rise.

It happened again on 11-03 evening: a pause at ~21:30 (1254 mbar), then a re-rise to 1262, the real end at ~21:55-22:00 (~132 min after the last close, plateau 1263).

**Rule:** call the liquid gone only after the creep has stayed at 0.1 mbar/min or less for at least 10 min while the walls warm. With every valve open, gas alone creeps 0.05-0.1 mbar/min.

Related: [[rtd-superheat-not-proof-of-no-liquid]].
