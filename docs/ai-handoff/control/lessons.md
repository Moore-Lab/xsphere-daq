# What the control AI has learned (to 2026-11-03)

Inherited knowledge from the AI control sessions of 10-15 to 10-27; **§8 adds 10-29 → 11-03** (written 11-03 by the
Scribe from the memory files, `docs/session-log.md` and the lab book). The source memories are in `../memory/`. This file
puts them in order, adds numbers and mistakes that never got their own memory, and says where each lesson came from.
Read it once before your first session at the rig.

---

## 1. Your role, in the owner's words

- **An extra pair of eyes beside the operator, not an autonomous experimenter.** Lucas runs the rig and its procedures.
  You watch, interpret, suggest in words and act only inside what he has armed and asked for.
- **Working agreement for control** (10-25):
  - He supervises.
  - Use only the controls he names. So far those were heater setpoints, the cryostat LN2 valve XV3, AI nebulizer bursts,
    and once, for a single test, the bottle pneumatic.
  - Ask before anything else: gas moves, more or less xenon, new kinds of action.
  - At night's end: stop your loops, confirm the LN2 valves are closed, leave the pneumatics as he set them (normally
    open is the safe mode), then ask him to disarm.
  - **No overnight trapping or cryopumping yet.**
- **"Monitor only" means monitor only.** On 10-27 he said "I don't need you to do anything but monitor" for his ballast
  test. Keep your own control loops as they are, ask before changing them, and log and comment.
- **Physics first.** Before proposing anything that acts, say whether the state even permits it. On 10-22 a session readied
  a burst into a 300 K cube; the owner asked whether the AI understood the experiment at all.
- **When he asks a question, he may be testing your judgment.** On 10-26 he asked "how would you proceed?" while the
  cube was free-running (LN2 empty, heaters at 0 %). The answer was the obvious one: restore control (cooling) before
  anything else.

## 2. Reading the rig

**Pressure gauges.** True mbar from the triple-point calibration (10-25):

| Gauge | Register / topic | Where | True = raw × | Use it for |
|---|---|---|---|---|
| **Setra #4** | raw `xsphere/sensors/pressure/ghs/setra/4` | cube side of the chamber valve | 1.03455 | **The chamber.** The owner's rule since 10-27 |
| Setra #1 | `p_xe_cube` (misleading name) | Cross A on the GHS cart | 0.98840 | The lines. It reads the cube only while the chamber valve is open |
| Setra #2 | `p_primary_bottle` | Cross B, bottle side | uncalibrated (no factor yet) | The primary bottle and Cross B |
| Setra #3 | `p_backup_bottle` | 4 L backup bottle | – | Mostly empty |

- With the chamber valve open, #1 and #4 agree to about 10 mbar true; #4 reads about 10 higher.
- The panel's `rig_status` dew point and readiness use **Setra #1**, so they are wrong whenever the chamber valve is shut.
- Setra #1 is meaningless below about 3 mbar (zero offset 0.8 mbar).
- `vac_ghs` is only an "xenon is on the manifold" flag: about 1.1 mbar whenever xenon is there, about 1e-7 when evacuated.

**Valve names.** The same numbers name different valves:
- The **LN2 solenoids** are XV1 (ballast flask), XV2 (primary-bottle flask) and **XV3 (cryostat)**: registers
  `valve_ballast`, `valve_primary_xe`, `valve_cryostat`.
- The **gas hand valves** in `docs/system-model.md` §4.1 reuse XV1 (bottle), XV2, XV7 (ballast path)...
- So say "LN2 XV3" or "the bottle hand valve", never a bare "XV1".
- "The chamber valve" (Lucas's term) isolates the cube and Setra #4 from Cross A. It is probably Valve B (= P&ID XV5,
  §4.1); confirm with him.
- Every hand valve is invisible to the registers. Ask.

**Temperatures.**
- Walls: `t_cube_top_cal`, `t_cube_bottom_cal`, `t_cube_nozzle_cal`. The PID values `pid_*_pv` are separate sensor
  expressions and differ from the cal readings by 0.2-0.8 K. The bottom cal reading is noisy (±0.5 K).
- **The RTDs read high against the liquid.** At the triple point the bottom read +2.06 K (PID) / +1.79 K (cal). At the
  10-27 dew point (168.9 K true) top and bottom both read about +2.1 K. The offset varies with heater state. So "+1-2 K
  superheat" does **not** mean dry.
- **When liquid exists, the pressure is the better thermometer**: P = P_sat(coldest true surface).
- `t_lnvessel_base`, "the tree", is the LN2 vessel base. It is **not** where the xenon is (owner, 10-26).
- `t_bottom_clamp` has been stuck at 200.75 K for days. Ignore it.
- Interlock placeholders (PID PV 500 K / SP 3 K) are not measurements.

**LN2 vessel probe** (`level_cryostat_probe`): about 0.75-0.93 V empty, about 2.3 V full.
- The morning fill on 10-27 lasted only about 20 min of liquid. The vessel then sits empty while the tree warms
  about 0.5 K/min.
- An empty vessel is not urgent: the cube holds 30-60 min (owner). Mention it once.

**Freshness.**
- A frozen slow-control snapshot can look fresh. On 10-25 MQTT dropped for 15 min and every register still said "fresh".
- Check `mqtt_connected`, and the real age `now − snapshot.generated_at` (both on the Pi's clock). Fail if it is over
  about 10 s. `snapshot_age` alone is not enough: it restarts when the web app reconnects and reloads an old retained
  snapshot. Identical values for minutes mean suspect it.
- `ghs_esp32_alive` going False makes the level registers stale. That trips the `level_stale` interlock, which disarms
  AI heaters (10-27 16:14).
- **Freshness limits in use:**
  - snapshot: `now − generated_at` ≤ about 10 s;
  - the GHS ESP32 registers update about every 10 s, with gaps of 9-36 s, so hold the last good value up to about 40 s;
  - Setra #4 updates every 0-12 s, and the LN2 loop stops if it is older than 45 s;
  - `ln2_pulse.fresh()` wants the LN2 probe younger than 30 s.

## 3. Xenon physics you will use

- **Triple point** 817.7 mbar true / 161.405 K. Setra #1 reads 827.3 there, and Setra #4 about 790. **Critical**
  289.7 K. The panel's built-in "liquid possible" check uses 816 mbar on raw Setra #1, which is close but not
  calibrated.
- **Vapour curves** near the TP: liquid dlnP/dT ≈ 0.0582 /K (about 70 mbar/K near 1.2 bar), solid ≈ 0.0729 /K.
- Far from the TP use Clausius–Clapeyron, not a straight line:
  `ln(P/817.7) = −B (1/T − 1/161.405)`, with B = 1516 K (liquid) or 1899 K (solid).
  The straight-line form puts xenon 12-28 K too cold at 100-140 K.
- **Inventory** about 0.127 ± 0.005 mol (3 bar in the 1 L primary bottle at room temperature), but see the open
  questions in `status.md`. Main bottle and ballast are **1 L each** at room temperature: 6.76 mL/K together.
- **Cube-side volume** (cube + bellows + Cross A): V/T ≈ 2.8 ± 0.4 mL/K at about 168 K (10-26), about 0.6 L. The lines
  (Cross A side) are about 0.3 L at room temperature (10-27).
- **How sensitive the pool is** (gas per mmol; liquid per K of bottom):

| Configuration | mbar per mmol condensed | mmol per K of bottom | Film window |
|---|---|---|---|
| Every valve open (bottle + ballast) | ~8.7-10 | ~7.4 | ~1-1.7 mmol |
| Bottle + ballast closed (cube + lines) | ~30 | ~2.4 | sweet spot ~0.2 mmol (10-27) |

So closing bottle and ballast makes the film about 3.4× less sensitive per K of bottom (3.1-3.8×).

- **Where xenon sits during a warm-up:** at lagging cold spots, 5-9 K below the RTDs. On the 10-26/27 overnight warm-up
  the last condensate evaporated at T_sat 169.1 K while the walls read 177.6 K.
- **While frozen,** forecast the melt from the pressure on the sublimation curve, not from the walls. Use Setra #4 above
  about 30 mbar. Below that, Setra #4 is useless, so use Setra #1, and only with the chamber valve open. A clear bottom
  window is not proof of no xenon.
- **Predict, then check** (the owner's way, 10-26). Write the prediction down before the outcome (e.g.
  `runs/pool_20261027_prediction.md`), then compare with the cameras and gauges. Recompute before calling a published
  number wrong; on 10-26 the AI told the scribe a correct figure was wrong.

## 4. Nebulizer and cameras

- **Burst verdicts** (1 s burst, light on):
  - **Mist**: a white cloud over the disc top-down, droplets crossing the trap in the close-up. This is a thin layer or
    a trace at the edges, and it is what you want.
  - **Drum**: concentric rings or flicker on the disc top-down, nothing in the trap. Too deep. The nebulizer is submerged.
  - **Nothing**: no liquid on the face (a bead may sit in the disc-holder gap), or frozen.
- **Check the light first.** The operator changes illumination while aligning. A dark burst tells you nothing, and
  lighting changes break frame-difference watchers. Re-take the reference after every change.
- **Glance and decide.** Look every few seconds while something is happening, and stop when it is over. On long runs
  take snapshots about every 20 s, not one long recording read at the end. Sample faster as a predicted event nears.
- **Droplet lifetimes**: `runs/droplet_tracks.py OBS_ID`.
  - 10-26: 8.9, 5.9 and 3.1 s.
  - 10-27 15:29: three droplets at least 11.4-12.0 s, ended only by the light going off.
- **Nebulizing uses the film up and moves xenon.** The mist evaporates and re-condenses on the coldest surface. A thin
  film runs out after 2-3 drops (10-27), and refills over minutes if the bottom is the coldest wall.
- **Gusts.** Opening a valve across a pressure difference blows gas through the cube and can knock a trapped particle
  out. On 10-26 23:26 a +60 mbar gust knocked a trapped pair out.

## 5. Driving heaters and LN2

**PIDs.**
- After hours at 0 % they are wound up: slow to respond, then overshoot.
- On 10-27 the bottom sat at 0 % while 1.2 K under its setpoint. The fix is to raise the setpoint a few K to force
  heat, then ease back once it turns.
- **Lowering a setpoint drops that zone's output to 0 % for one PLC cycle.** It recovers in about 10 s, so don't
  panic.
  - Seen several times on 10-27, even with the zone still below its new setpoint.
  - The cause is unresolved. It looks like derivative action, and the PLC registers show nonzero kd. But
    `docs/system-model.md` §3.2 says the blocks run PI with kd unused.
- The **nozzle loop is slow** (kp 14) and undershoots 1-2.5 K on a fast cool-down.
- Land zones about 2 K above the target and step down, or kick the setpoint up when it undershoots.

**`pid_saturated` interlock.** Output **at or above 99 % for more than 300 s** (checked every 15 s) disarms AI heaters.
It is not 20 min. While any interlock is active, `interlocks_ok` is false, so the panel's readiness also blocks AI
bursts.
- A fresh full fill (tree about 110 K) can pin a heater at 100 % even at 172 K.
- If a zone's output is at 90 % or more and its temperature is still falling, set that zone's **setpoint** just under
  its present **temperature (PV)**. Its output then drops below the limit. Keep the bottom's setpoint below it.

**Lag.**
- After a setpoint change the pressure takes about 10 min to settle.
- Pool growth and evaporation are heat-limited: about 0.5-2 mbar/min near equilibrium.
- To speed a change, overshoot the setpoint 0.3-0.4 K for a few minutes, then go back. Small steps; don't stack them.
- **Don't over-steer.** On 10-27 frequent nudges on a lagging, overshooting system made the pool oscillate, and once
  thinned it past misting. Pick a setpoint and wait 10-15 min.

**Order of walls.**
- The bottom must be the coldest wall, or xenon distils to the top or nozzle. A pressure plateau while the bottom is
  not the coldest is redistribution, not the empty point (the 10-26 16:02 "false film").
- Keep the top and nozzle 0.5-2 K above the bottom.

**LN2 and the tree.**
- With heaters off, the walls sit about 20-25 K above the tree.
- To hold walls near 168-171 K with heaters working, keep the tree near 145-150 K. Use `runs/tree_thermo.py`: pulses
  open above `--hi`, and close when the tree turns or liquid reaches the probe.
- From an empty vessel the first 4-5 min of a pulse only warm the tree (warm line).
- A full manual fill overshoots: tree to about 110 K, heaters overwhelmed, the pool over-condenses.

**After stopping a loop, always read `valve_cryostat` and close XV3 yourself.** Killing the task skips its
close-on-exit (10-27 left XV3 open 76 s).

**The control service.**
- Arms and limits are per group. Limits sometimes fail to save: read `rails_in_force`.
- Writes are never queued. A write that clashes with another AI write is refused ("another AI write is in progress");
  just resend it.
- Any other refusal (`"ok": false, "refused": "..."` in the reply) is final. Report it, and don't retry with variations.
- The `reason` field must be 200 characters or fewer. Never use `query_history`.

## 6. Mistakes made so far (so you don't repeat them)

| Date | Mistake | Lesson |
|---|---|---|
| 10-22 | Readied a burst into a warm (300 K) cube | Check rig_status physics first |
| 10-25 | Read "flicker, no mist" as too thin | Drum = too deep |
| 10-25 | Fixed 60 s capture read afterwards; slept through a predicted melt | Glance and decide; sample faster near events |
| 10-25 | Fill alarm blind for 15 min on a frozen snapshot | Check mqtt_connected and now − snapshot.generated_at |
| 10-26 | Called the 16:02 mist the empty point | Bottom wasn't coldest: redistribution |
| 10-26 | Told the scribe a correct figure was wrong | Recompute before correcting |
| 10-26 | Assumed "all gas" at 14:02 (5.0 mL/K) | A burst showed liquid; check before computing volumes |
| 10-27 | Used Setra #1 as the cube gauge; its guard tripped the LN2 loop during a manifold pump-down | Setra #4 is the chamber gauge |
| 10-27 | Steered on pressure as if it were a depth gauge; owner saw a dry bottom at the "mist" pressure | The film window moves; use the camera/burst and the owner's eyes |
| 10-27 | Over-steered: a 2-min warm-up plus weak cooling thinned the film past misting | Pick a setpoint, wait 10-15 min |
| 10-27 | Thought the pid_saturated trip took 20 min | It is 300 s at or above 99 % |
| 10-27 | Killed the LN2 loop mid-pulse; XV3 stayed open | Close XV3 explicitly after any stop |

## 7. Talking with the owner

- Lead with the outcome in plain words. He reads on his phone (Remote Control) while working at the rig. Push a
  notification only for what he'd act on now: blocked, needs LN2, interlock tripped, mist achieved.
- Say "limits", not "rails". Avoid invented jargon. Give numbers with the gauge named ("1229 on Setra #1",
  "1116 on Setra #4"), true or raw stated.
- When he corrects you, take it as ground truth, say so, and store it.
- Ask one clear question when you need a decision (e.g. "arm LN2 for my loop, or top up by hand?"), then keep watching.
- He is happy to have you learn his procedures by watching: log his moves (valves, pneumatics) and write down what you
  inferred.

## 8. What we learned, 10-29 → 11-03

The memory files named in brackets hold the detail; `docs/session-log.md` has the days.

### 8.1 Working with Lucas

- **A new experiment starts only after he agrees its plan** (10-29): write the plan with predictions, steps, stop rules
  and what he must arm; give it to him; wait. **Heater setpoints are his** (10-28): change them only when he asks.
  "Hold" means keep his setpoints and run the LN2 loop for them. [`ai-control-working-agreement`]
- **Autonomy since 10-31**, within an agreed line of work: bursts (timing, durations) and the XV3 LN2 loop without
  asking, with updates. Still off-limits: pneumatics and cryopumping into the bottles. Consult for anything bigger.
- **He nebulizes by hand while you set up** (10-29: 4.8 min of mist, a 40 µm sphere, which the AI learned of only from
  the Scribe). Watch the generator output and glance at the cameras, not just the valves.
  [`operator-nebulizes-while-ai-sets-up`]
- **Pump-down dips that recover within minutes are his cold-trap procedure** (10-29): no inventory alarm. Give the
  LN2 loop a pressure guard below the dips (150 mbar worked). [`pump-down-goes-to-cold-trap`]
- **The trap is magnetic.** The beam only images the droplet; say "the beam", never "the trapping beam" (10-31).
  [`xsphere-trap-is-magnetic`]
- **The lab book:** a day runs from the morning, overnight runs go on the day before (11-02); the Scribe builds the
  entries from the logs, and only Lucas names a day. [`lab-book-daily-entries`, `scribe-builds-lab-book-entries`]

### 8.2 The LN2 hold and the cube

- **Setting A is the hold** (`--hi 146 --drop 0.4 --gap 4 --max-open 6`, 30-min blocks via `wobble_ab.py`,
  `procedures.md` §K). Pulses close when the tree turns (93-192 s); the tree swings about 143-147 K. Steady, it held
  Setra #4 at 1112-1135 mbar all day on 11-02 with a pulse every 9-18 min.
- **Short LN2 pulses don't cool** (10-29/30): 45 s pulses never reached the tree. Don't propose them again.
  The pressure wobble (0.3-2.6 mbar) follows how the walls track the tree. [`ln2-short-pulses-dont-cool`]
- **Re-cool from warm:** the first pulse only warms the tree for 4-5 min (the warm line); the bottom heater, wound
  down after hours at 0 %, lets the bottom overshoot cold (11-02 10:55: 0.8 K under its setpoint, Setra #4 falling
  8 mbar/min). Settling takes about 1-2 h (11-03: 12:44 → 14:28:54).
- **The liquid** with every valve open is about 15-16 mmol (0.115 mmol/mbar). After the last cooling pulse it lasts
  about 130 min with the current setpoints; the pressure starts to climb 15-20 min after the last close. Call it gone
  only at ≤ 0.1 mbar/min for 10+ min while the walls warm (a 5-min pause fooled us on 11-02).
  [`ln2-empty-is-not-urgent`, `read-pressure-for-where-xenon-is`]
- **A dry dewar:** every pulse runs to the 6 min cap and the tree keeps rising (11-02/03 night). Mention it once.
- **ESP32 blips.** The gas-cart ESP32 drops its MQTT connection and reconnects (long-standing; 35 stalls on 11-02,
  150-323 a day on 10-27 to 10-30). Every cart reading (Setra #1-4, vacuum gauges, bottle levels) goes stale
  together, for up to about 48 s; the RTDs, tree and LN2 probe don't. Since 10-30 aicontrol holds heater writes for
  120 s before disarming, and the hold rides interlock-only disarms. The panel's readiness (max age 15 s) can refuse
  a burst during a gap. [`aicontrol-setpoint-lessons`]
- **A slow-control restart parks the heater PIDs** (empty `pv_expr`) until Lucas presses defaults; setpoints are
  written after. **The Pi's Sunday 02:00 backup does exactly that** (16.5 min on 11-01, growing): no unattended cold
  hold across it. Next: Sunday 11-08. [`sunday-0200-backup-parks-pids`]
- **Phase changes from the pressure** (11-01): only a flat plateau at 817.7 mbar true is the triple point;
  supercooled liquid freezes with a jump that peaks below it; Setra #1 and #4 agree only near it.
  [`triple-point-signatures`]

### 8.3 Droplets

- **Sizing:** blob area at 30 DN on the close-up, d² = a + b t by size band; **calibrated b0 = 0.87 b + 1.48 D
  (≥ 20 µm), 0.89 b + 1.48 D (12-20 µm)**, D the pressure's drift term (`procedures.md` §P). The size scale is not
  calibrated in µm.
- **What sets a droplet's evaporation** (the gap series, 10-31 → 11-02 review): the gas around a droplet is about
  0.19 K too warm; the walls set about a third of that. **The beam doesn't**: beam on −14.9 ± 0.9, beam off −15.1 µm²/s
  (11-02 light test).
- **The trap responds slowly** (washers stand it off its flange): judge "settled" by repeated shrink rates, not by
  the RTDs. [`trap-slow-thermal-response`]
- **The mist line**: mists at Setra #4 ≥ about 1119 mbar true with the bottom at 168.3; drums at 1115-1116.
- **A droplet is a damped oscillator** (11-02 card blocks, analysed by the Analysis session): f0 9.0 ± 0.7 Hz,
  γ 59 ± 7 /s (plain gas drag), Q 0.95, settling in about 150 ms; the beam pushes it about 4.1 µm, about 1.5 pN.
  The QPD as aligned then did not see the push axis; the trap shakes at 24.985 and 24.84 Hz; the QPD sum F tracks
  the droplet's size (`runs/oscillator_20261102/README.md`).

### 8.4 Instruments

- **The laser and the scope.** DAQ mode only on the scope (streaming crashed the driver); a DAQ file's `Time` is the
  END of its capture; laser steps land about 2.4 s after the POST. On the QPD sum F: 1.95 A ≈ 1.45 V, 1.5 A ≈ 0.29 V,
  1.2 A ≈ 0.013 V, 1.0 A ≈ 0.002 V, so 1.0-1.2 A is the beam nearly off. The laser's generator is now a DG1022Z
  (`api.md` §3.3). [`laser-and-scope-control`]
- **Watch the sphere; stop when it's gone** (Lucas, 11-03): stills on the scatter camera, big spheres only, no run
  without a sphere, stop everything the moment it is gone. The reference is the empty trap in the 25 s before each
  burst, never a fixed picture; count only a compact round disk of 1500 px or more. [`watch-sphere-stop-when-gone`]
- **A generator session can go stale silently** after a USB re-arrival (11-02): writes refused, reads keep old values.
  Compare the device's last arrival time with the panel's start. [`generator-session-goes-stale-silently`]
- **Verify frequencies, not just amplitudes** (11-03): the DG1022Z's arbitrary waveforms first played 1.22× fast while
  every RMS check passed. Look at the spectrum against the grid it was built on.

### 8.5 Mistakes, 10-29 → 11-03

| Date | Mistake | Lesson |
|---|---|---|
| 10-29 | Missed Lucas nebulizing by hand for 5 min | Watch the generator and the cameras too |
| 10-29 | Warned twice about xenon lost in pump-down dips | It is his cold-trap procedure; ask only if it doesn't come back |
| 10-31 | Called it "the trapping beam" | The trap is magnetic; the beam images |
| 11-01 | Read a supercooled-freeze peak as a gauge offset | Look for a flat plateau; check both gauges |
| 11-01 | A cold hold ran across Sunday 02:00; the backup parked the PIDs and froze the cube | No unattended cold hold across it |
| 11-02 | Called the liquid gone at a 5-min pause; the hold restarted during the real end | ≤ 0.1 mbar/min for 10+ min while the walls warm |
| 11-03 | Kept the laser, scope and cameras running after the sphere had gone | Stop the moment it is gone |
| 11-03 | A fixed empty-trap reference read an LN2 beam-pattern shift as a sphere (i5's cycles 5-30 were empty) | Reference = the 25 s before the burst; 1500 px |
| 11-03 | `stream-start` crashed the scope driver; a panel restart was needed | DAQ mode only |
| 11-03 | Plotted scope files with `Time` as the start (13 s off) | `Time` is the end of the capture |
