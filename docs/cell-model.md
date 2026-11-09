# The xenon cell: one model for the film, the triple point and growing spheres

Written 2026-11-05, after three skills were learned at the bench: holding a misting film, holding three phases,
and growing spheres to ~100 um. This page explains the physics they share, which numbers depend on the rig, and how
to carry the skills over when the rig changes.

The model is `xsphere_daq/xecell.py`. Its rig-dependent numbers are in `xsphere_daq/cell_conditions.json`, each
with its source and when it expires. The skills are `.claude/skills/xenon-film`, `triple-point-hold` and
`grow-sphere`.

## 1. The cell is a closed box of xenon with warm bottles attached

While any xenon is condensed, the pressure is the saturation pressure of the **coldest condensed xenon**. The gas
fills the cube side, which is cold, plus whatever warm volume is open:

    n_gas = P * S / R          S = V_cold / T_walls + V_warm / T_room  (+ 1 L / T_room per open bottle)
    n_condensed = n_total - n_gas

| volume | value | source |
|---|---|---|
| cube side, cold | 0.44 L at the wall temperature | cube 0.172 + viewports 0.046 + nipple 0.125 + tube 0.09 (system model 2.1) |
| cube side, warm | 0.05 L at room temperature | fitted: the cube side gives 2.78 mL/K at 168.5 K |
| primary bottle (XB1) | 1 L, warm | owner, 10-26 |
| ballast (XB2) | 1 L, warm | owner, 10-26 |

With every valve open, S = 9.54 mL/K, which is 0.115 mmol/mbar, as measured over the 11-01 and 11-02 warm-ups. So:

- **1 mmol of liquid = 8.7 mbar** on the chamber gauge (every valve open), 13.5 with one bottle shut, 29.8 with both.
- **1 K on the liquid = ~7 mmol** moving between gas and liquid (every valve open), 4.7 with one bottle shut, 2.1
  with both.
- **The pressure is the liquid's thermometer.** The wall RTDs read 1.2-2.3 K above it, and the offset moves with
  the LN2 tree and the heater powers.

**Inventory.** 143 +/- 6 mmol (18.8 g, 6.4 mL if all liquid). It comes from the all-gas plateaus: every valve open,
the last liquid gone at Setra #4 true 1252-1273 mbar from 10-29 to 11-03, with the walls at 171-174 K. The Scribe's
check after the 11-04 refill gave 139-144 mmol. `xecell inventory --all-gas P --walls T` recomputes it from any new
plateau.

**Vapour curves.** Liquid: the NIST Antoine fit (`saturation.py`). Solid: ln P linear in 1/T through the triple
point, with L/R = 1900 K. Triple point 817.7 mbar true, 161.405 K (the 10-25 calibration).

## 2. The three skills are three points on this curve

### A misting film (skill `xenon-film`)

The nebulizer floods (drum modes, no mist) once the cell holds more than ~14-16 mmol of liquid. That amount
belongs to the nebulizer and the cell, not to the inventory. Above it, the nebulizer mists up to nearly all gas. So
the film's pressure is

    P_film = (n_total - n_flood) * R / S

That is why the film is a *pressure*, and why it moves with the inventory and the valves but not with the
setpoints. Measured on 11-05 with 889 scored bursts, Setra #4 true:
- falling, it misted down to 1118 and then flooded;
- rising after a flood, it drummed up to 1126, and mist was back by 1128-1130.

The band has hysteresis about 1.4 mmol wide. The flood comes as liquid condenses onto the nebulizer during a fast
fall, and it clears only when enough has evaporated again.

The split on the chamber gauge, day by day (every valve open unless noted):

| day | split on Setra #4 true | notes |
|---|---|---|
| 10-26 | mist at 1123.5; drums at 1066-1103 | first all-valves-open film |
| 10-28 | mist 1120; drums 1100-1105 | |
| 10-29 | mist 1123-1130; drums 1092 | bottle shut 15:35-18:41 (shut at equilibrium: the split stays) |
| 10-31 | ~1115 (mists to 1114.3, drums to 1115.2) | Setra #1 raw 1119/1120 |
| 11-01 | ~1105-1109 | the possible ~11-13 mbar common gauge shift since 11-01 02:00 |
| 11-02 | ~1117-1120 | |
| 11-05 | band 1118-1130 | Setra #1 raw: floods after 1112-1128, recovered at 1124 |

The two Setra gauges drifted ~10 mbar apart between 10-31 and 11-05 (Setra #1 raw - #4 true went from about +5 to
about -6). That wander, about +/-1 mmol, is as large as the band, so **the band is re-measured each day** from the
first bursts (`nebcheck day`).

### Three phases (skill `triple-point-hold`)

At 817.7 mbar the gas holds P_TP * S / R:
- 95 mmol with every valve open;
- 62 with one bottle shut;
- 29 with both shut.

The rest is condensed, and its melting enthalpy (2.27 kJ/mol) is the hold's buffer. Today that is 48 mmol, about
110 J: a 0.1 W heat imbalance uses it up in ~20 min. With less than ~95 mmol and every valve open, nothing is
condensed at 817.7, and a hold is impossible.

### Growing a sphere (skill `grow-sphere`)

- **Evaporation.** In its own vapour, a droplet's evaporation is limited by the heat that reaches it:
  d(d^2)/dt = -8 k dT / (rho L), where dT is the trap gas's superheat over the liquid. With k = 3.4 mW/m/K,
  rho = 2.94 g/cm^3 and L = 96 kJ/kg, that is **95 um^2/s per K**. Measured on 10-29: ~100 (-1.5 um^2/s per mbar at
  65 mbar/K).
- **Gain.** Each burst adds a fixed volume, about 20,000 um^3 of d^3 at 35-110 um, for both 3 s and 5 s bursts.
  The mist the trap collects does not scale with the sphere's cross-section.
- **Stall.** Gain per cycle is fixed while the loss is 1.5 K d tau, so the stall is d* = 2 gain / (3 K tau). For
  K = 15 um^2/s and tau = 9.6 s that is 93 um. The largest spheres were 85-110 um.

## 3. How well it reproduces what was seen

| check | model | seen |
|---|---|---|
| split, every valve open, 143 mmol, flooding at 15 mmol | 1115 mbar | 10-31: ~1115 |
| liquid in the cell now (08:28, 1134 mbar) | 13 +/- 11 mmol | ~15 mmol at the hold (11-02, 11-03 warm-ups) |
| bottom setpoint at the split | ~168.2-168.3 K | 168.2-168.3 (10-31 to 11-05) |
| evaporation per K | 95 um^2/s | ~100 (10-29) |
| stall size | 93 um | largest spheres 85-110 um |
| shutting the bottle at equilibrium | the split stays | 10-29: mist at 1123-1130 with the bottle shut |

## 4. When the rig changes

Run `python -m xsphere_daq.xecell plan [--n N]`. The headline numbers for today, with 14 mmol flooding:

| configuration | the film works for | a warm-up stays under the burst disk below |
|---|---|---|
| every valve open | 113-174 mmol | 202 mmol |
| one bottle shut (empty) | 78-117 mmol | 121 mmol |
| both shut (empty) | 44-60 mmol | 40 mmol: a working film here is unsafe to warm |

Within those ranges:
- **Less xenon** puts the film lower and colder: 8.7 mbar and ~0.14 K of liquid temperature per mmol, every valve
  open. -20 mmol gives ~945 mbar, the liquid at 163.8 K and the bottom setpoint ~165.3. Under ~113 mmol the film
  sits within 40 mbar of the triple point, and one LN2 over-cool freezes it. Then shutting a bottle (the operator's
  move) lifts it back.
- **Shutting a bottle at the film point** keeps its gas (~46 mmol at 1130). The band stays, but the pressure per
  mmol rises 1.5x (one bottle) or 3.4x (both). A cube side shut off from both bottles holds ~51 mmol: 2.6 bar if it
  warms, **over the 2.0 bar burst disk.**
- **Room temperature** moves the film +2.8 mbar per K of room, because the warm bottles hold less.
- **LN2.** The thermostat target `--hi` sits ~22-25 K under the walls at 168-171 K (146 K), and at 125.5 for the
  triple point (walls ~163.5). Keep the heaters at 10-50 %.
- **Cameras.** `nebcheck` finds the nebulizer and close-up cameras by serial, so update the serials if cameras move.

## 5. Known limits of the model

- **Gauge wander** of a few mbar in hours and ~10 mbar over days limits any fixed pressure rule. Re-measure the
  band daily. A second fixed point (krypton) or a zero check would settle which gauge drifts.
- **Setra #4 freshness**: median 0.4 s at best, 23 s on 11-05 08:30, gaps to 45 s. The bench, the thermostat and
  `xecell now` all have to wait through these gaps.
- **Where the liquid sits** is not in the model: cold spots, distillation and the 10-27 outlier (a film at
  1205-1229 with the nozzle at 177 K, ~16 mmol "not in play"). The flooding amount is constant only while the
  thermal layout is.
- **No "dry" example** exists yet with the current cameras, so nebcheck's "nothing" is provisional.
- **The close-up sizer** can flip between two readings of one sphere (e.g. 99 / 87 um), so a 60 s evaporation test
  pins K only to about +/-10 um^2/s.
- **Room temperature is not measured**, and neither is any manual valve. Write manual-valve states into
  cell_conditions.json "valves" when they are known.
- **The RTD offset** (bottom RTD - liquid, 1.2-2.3 K) moves with heat flow, so setpoints don't transfer between
  days. The pressure does.
