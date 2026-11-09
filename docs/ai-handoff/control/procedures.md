# Procedures the control AI has used

Step by step, with the commands that worked. Tool and endpoint details are in `api.md`; the reasons behind each step
are in `lessons.md`. Every action below needs the owner's arm for that group and his say-so for that kind of action.

---

## A. Start of every session (read-only, about 5 min)

0. `ListAgents`: is another control session running (AI control)? If so, agree who owns XV3, the heaters and the
   bursts before you start anything (README, "Coordination"). Check for running loops: the newest `hold_a_*.log` and
   `wobble_ab_*.csv`, and `valve_cryostat`.
1. `rig_status` (xsphere MCP).
   - Is there liquid at all? Walls near the dew point and pressure near 1 bar, or a warm cube?
   - Arming and budget.
   - Implausible readings.
2. `registers` (and `system_model` §3, 4, 6, 7 the first time).
   - Check for a frozen snapshot: `mqtt_connected`, and `now − snapshot.generated_at` under about 10 s.
   - Check `ghs_esp32_alive`.
   - **Read Setra #4** for the chamber: raw × 1.03455.
3. `python runs/aic.py control` (set `PYTHONIOENCODING=utf-8`). Check:
   - which groups are armed and until when;
   - `may_now`;
   - `rails_in_force`;
   - the last disarm reason;
   - the last AI setpoints.
4. `journal` (last 30 entries) and the top entry of `docs/session-log.md`, for what happened last time.
5. Ask the owner what the hand valves are doing if it matters. Manual valves are invisible: chamber valve, bottle hand
   valve XV1-gas, XV7/PV2 needle to the ballast.
6. Glance at the cameras (`look`). Is the light on? Is anything trapped?

## Which recipe? Start from the state you find

| You find | Start with |
|---|---|
| Warm cube, all gas (walls above the dew point, pressure flat) | **B**, the gas side |
| Cold cube with a deep pool (a burst drums) | **C**, warm to a film |
| Cold cube, film nearly right (some mist) | **D**, hold it |
| Near or below the triple point (Setra #4 about 790 raw / 817.7 true), xenon possibly solid | **H** first. Warm above the triple point from the melting side, bottom coldest, then C or D. Never nebulize a frozen pool: a burst on solid shows nothing |

## B. Thin pool from the gas side (warm cube to mist; 10-27)

Use this when the cube starts warm and all gas, with every valve open and LN2 present.

1. Find today's condensation onset from the last warm-up. In `history`, the pressure follows the walls until a kink,
   then goes flat as gas; the flat level is the all-gas pressure. Dew point T_sat(P_all-gas); the bottom PID value at
   the dew point is about T_sat + 2.0 K.
2. **Land about 2 K above that, bottom coldest.** On 10-27: bottom 173, top 174, nozzle 175. A fast cool-down
   undershoots, worst on the nozzle; kick an undershooting zone's setpoint up 2-3 K, then ease back once it turns.
3. Make sure LN2 can actually cool the cube there.
   - The walls stall about 20-25 K above the tree with heaters off.
   - If the vessel is empty and the bottom stalls above target, ask: "arm LN2 for my loop, or top up by hand?"
4. Step the bottom down (0.3-0.5 K, wait about 10 min). Condensation shows as the pressure falling faster than the gas
   line (about 70 mbar per K of bottom with liquid present).
5. Burst for 1 s at intervals. Drum: warm the bottom 0.15-0.3 K. Nothing: cool it 0.2-0.3 K. Mist: hold.
6. Write a prediction file first (template: `runs/pool_20261027_prediction.md`).

## C. Thin film by warming (deep pool to mist; 10-26)

Use this when there is too much liquid and every valve is open.

1. Control first: LN2 present (tree loop running), heaters between 0 and 100 %.
2. Bottom the coldest wall, top and nozzle 0.5 K above.
3. Warm the bottom in 0.1-0.15 K steps until the pressure stops following the walls (the inventory is down to a film).
4. Confirm with a 1 s burst. On 10-26 the mist came at about 1105 true (Setra #1), bottom setpoint 168.85.
5. The window is about 1 mmol (about 0.15 K of bottom) with every valve open. Hold it with small trims.

## D. Holding a film for the owner's nebulizing

- Prefer **bottle and ballast closed** if the owner agrees: about 3.4× less sensitive per K. Then read depth on
  **Setra #4**: about 30 mbar per mmol.
- 10-27 scan (cube + lines only), Setra #4 raw:
  - about 1147: low mist;
  - about 1118: mist that runs out;
  - about 1112: liquid disturbed, no mist (too deep).
  The sweet spot was about 1114-1116, roughly 0.2 mmol wide.
- Each burst uses up some film; it refills in a few minutes if the bottom is the coldest wall.
- If the owner says "dry", or "drumming", believe him over the pressure, and move the bottom 0.2-0.4 K.
- Don't over-steer: one change, then wait 10-15 min. Keep a band watch on Setra #4 rather than nudging on every tick.
- Pause your own bursts while he has a particle trapped.

## E. The LN2 thermostat (`runs/tree_thermo.py`)

*Since 10-30 the thermostat normally runs inside the LN2 hold (§K), as 30-min blocks of setting A. Use it bare only
for a one-off.*

**Start** (needs both heaters and ln2 armed):

```bash
cd C:/Users/xbox/Desktop/xsphere-daq
PYTHONIOENCODING=utf-8 python -u runs/tree_thermo.py --hi 147 --drop 0.4 --gap 4 --max-open 6 --pulses 20 --minutes 150 >> runs/tree_thermo_YYYYMMDD.log 2>&1
```

Run it in the background. Watch valve changes with a logger (`runs/pool_watch.py` or `runs/cryopump_log.py --csv ...`).

- `--hi`: 145-150 K holds walls near 168-171 K with heaters working. Go colder (146) if the bottom heater sits at
  0 % above its setpoint (the cube is short of cooling). Go warmer (150) if the heaters are near saturation.
- The guard reads **Setra #4** (default 1000-1400 mbar true; it also stops if Setra #4 is stale for 45 s). For a
  triple-point hold pass `--p-lo 790 --p-hi 860`. Test with `--dry-run`.

**Stop**, in this order:
1. Stop the task. Stopping it kills the process, so its own close-on-exit does not run. It is safest to stop it
   between pulses (`valve_cryostat` false).
2. Read `valve_cryostat`.
3. If it is still open, close it:

```bash
cd runs && PYTHONIOENCODING=utf-8 python -c "import ln2_pulse as lp; print(lp.valve(False, 'reason here'))"
```

4. **If that close is refused** (for example the ln2 arm has just dropped), tell Lucas at once. He can close XV3 on the
   Control page. Failing that, the service closes an AI-opened valve by itself after the LN2 max-open time (20 min).

## F. When things go wrong

| Event | What you see | Do |
|---|---|---|
| Heater arm dropped | `aic.py control`: heaters not armed, last_disarm `pid_saturated/...` or `level_stale/...` | Loops stop by their own guard. Confirm XV3 closed, tell the owner the reason, and wait for his re-arm. Re-arm may fail while the interlock is still active, and AI bursts are blocked too |
| A zone near 100 % | output ≥ 90 % and its temperature still falling | Within a minute or two, set that zone's setpoint just under its present temperature (PV); the trip is at 300 s at or above 99 % |
| PID windup | output 0 % while below setpoint, or high while above | Push the setpoint 1-3 K the other way briefly, then ease back |
| LN2 out, cube stalling | probe at about 0.8 V, tree warming about 0.5 K/min, walls flat above target | Ask the owner: arm LN2 for the loop, or top up by hand |
| Owner fill too strong | tree about 110 K, heaters near 100 % | Raise landing setpoints; unload saturating zones; expect over-condensation, then trim |
| Light off or changed | dark frames, big brightness jump | No bursts; re-take watcher references |
| Setra #1 and #4 disagree a lot | chamber valve shut | Use Setra #4; tell the owner if a guard keyed on #1 |
| Pool thinning while the heater is at 0 % | cooling too weak | Colder `--hi`; lower the nozzle and top setpoints |
| XV3 opened by hand during a hold | the thermostat stops: "XV3 open but not by this loop: leaving it to the operator" | Stay off the valve; that is Lucas cooling by hand (11-02 22:56, 11-03 23:06). Wait for XV3 to stay closed 5 min (`wait_xv3_closed.py`), then resume the hold from that close (`--last-close`), teed into a new file, if he armed it for the night |
| A close call to aicontrol times out (network) | hold output "closing on exit: stopped: TimeoutError", then "STOP after block N" | Read XV3 in the 2 s log and the Pi's `desired`/`state` for the cryostat valve. If closed (11-03 16:49:56: the close landed, or the PLC closed it on a full vessel), check aicontrol answers, then restart the hold with `--block-start N+1 --last-close <the close time>`, teed into a new file. If open, close it (§E "Stop") or ask Lucas |

## G. The ballast cryopump test (as run 10-27 by Siddhant at the bench; for learning)

Siddhant runs the pump-on-the-sphere procedures in person (10-27 and 10-28). Their sequence, and what the gauges showed:

1. LN2 into the ballast flask (XV1 open). Chamber hand valve and bottle hand valve shut. Setra #1 (Cross A) fell from
   1220 to about 62 in 4 min while Setra #4 (cube) held at 1167. Setra #2 (bottle) held.
2. Pneumatic gate enabled; **ballast pneumatic closed** at about 78 mbar on Setra #1. XV1 closed.
3. Bottle hand valve opened to refill the manifold (Setra #2 1158 → 895; Setra #1 up to 951), then closed.
4. Chamber valve opened. The cube gave about 2 mmol to the lines, then the pool evaporated about 3 mmol to bring the
   pressure back to P_sat (about 1188 true). That left a film too thin to mist.
5. The plan was to trap a sphere, then open the ballast pneumatic to pump on it. Not reached: the test was stopped to
   rebuild the film, then ended for the day.

Things to point out to him:
- The cold ballast holds about 60 mmol (its own litre plus about 0.3 L of manifold).
- Keep the bottle shut while pumping on the sphere, or the ballast pumps the bottle instead.
- Below 817.7 mbar true the pool and sphere freeze.
- Expect a gust when valves open across a difference.
- The ballast comes back up to gas (up to about 3 bar if it holds everything) when its LN2 runs out.

## H. Triple-point hold (10-25)

The calibration run: three phases on the bottom window at Setra #1 about 827.3, bottom RTD about 163.5 K. The details
and the calibration it produced are in `docs/session-log.md` (2026-10-25) and the lab book. Use a narrow LN2 guard
window and 0.2-0.3 K steps, and approach from the melting side.

## I. End of day (release)

1. Stop every loop and watcher you started (tasks, Monitors, background scripts).
2. Read `valve_cryostat`; close XV3 explicitly if needed.
3. Leave the pneumatics as Lucas set them. Normally open (all three True) is the safe mode. Only touch one he asked
   you to.
4. If asked, drop the setpoints: 150 K is the floor of the AI limits, effectively heaters off.
5. Write the day into the journal (`note`) and `docs/session-log.md` (newest first).
6. Tell the owner it is safe to disarm, and list what is still armed. Don't leave anything running overnight that moves
   xenon or cools the cube (cooling it cryopumps xenon into it) unless he asks.

## J. Feeding the scribe (lab book)

**Since 10/29 the Scribe builds the entries and the pictures itself, from the logs** (memory
`scribe-builds-lab-book-entries`). Don't build lab-book packages, and don't offer to. Your part:
1. When something happens that belongs in the book, send the Scribe a short `SendMessage`: what happened, the times,
   the numbers with the gauge named (true or raw), Lucas's words **verbatim** when he said something, and where the
   files are (`docs/session-log.md` entry, `runs/...`, `runs/obs/<id>`). Corrections to anything you sent before go
   the same way.
2. The Scribe checks your numbers against the files and writes back when they differ. Recompute before agreeing or
   disagreeing; it has caught real errors (11-02: a stale tree value, a pulse count; 11-03: the DG1022Z rate bug).
3. The day rule (Lucas, 11-02): a lab-book day runs from the morning; overnight runs go on the day before. The
   Scribe opens a new day; only Lucas names one.

## K. The LN2 hold (setting A in 30-min blocks; 10-30 on)

The standard way to hold the cube cold under Lucas's setpoints: `runs/wobble_ab.py` runs `thermo_keeper.py` →
`tree_thermo.py` in blocks, so a block boundary never cuts a pulse, ESP32 heater blips are ridden through, and the
last close carries over to the next block. Needs heaters and LN2 armed.

```bash
cd C:/Users/xbox/Desktop/xsphere-daq/runs
PYTHONIOENCODING=utf-8 python -u wobble_ab.py --blocks A,A,A,A,A,A,A,A,A,A,A,A,A,A --block-min 30 \
    --log tree_thermo_YYYYMMDD.log --marks wobble_ab_YYYYMMDD.csv --block-start N --last-close HH:MM:SS \
    --p-lo 1050 2>&1 | tee hold_a_YYYYMMDD_HHMM.log
```

- **Tee each launch into a NEW file** (`hold_a_YYYYMMDD_HHMM.log`): the settle watcher (§L) reads it, and a day's
  shared file carries an earlier run's "refused"/STOP lines (11-03: `tee -a hold_a_20261103.log` appended the day's
  run after the night's).

- Run it in the background. `--blocks` is a comma list, one letter per block. Setting A is `--hi 146 --drop 0.4
  --gap 4 --max-open 6`; the common guards add `--p-hi 1400 --p-max-age 90 --ride-interlock-disarms`.
- `--block-start` continues a marks file's numbering; `--last-close` (the last confirmed XV3 close) sets the first
  gap, so pass it.
- **Restart only right after a confirmed close** (read `valve_cryostat`, or the 2 s log).
- **Keep the last block ending at least 30 min before the arms expire.** Blocks run about 6-9 min late in total over a
  day: a block that times out mid-pulse ends at that pulse's close (11-02: 9 min over 14 blocks).
- From warm, the first pulse warms the tree for 4-5 min (the warm line) before it turns; that is normal.
- Log alongside with the 2 s logger (`runs/hold_watch.py`, §L). Read the hold's state from its own output file and
  `wobble_ab_YYYYMMDD.csv` (one row per finished block).
- Stop: see §E "Stop" and §I. A disarm stops it by itself ("ln2 disarmed"); if a pulse is open then, the thermostat's
  close can be refused ("not armed"): check XV3 at once (11-03 02:09: the Pi closed it anyway, at 02:09:26).

## L. Watchers (read-only)

- **The 2 s logger**: `python -u hold_watch.py --minutes 600 --every 2 --p-lo 0 --p-hi 1400 --sat 101 --csv
  hold_YYYYMMDD.csv --ignore-xv3 --ignore-arms`. Keep `--sat 101`: without it the logger stops on a heater held at
  95 % for 60 s.
- **The settle watcher**: `python -u recondense_watch.py <2 s csv> <the hold's OWN output file> <deadline>`. Give it
  the file this hold launch was tee'd into (§K), which holds only this run's thermostat lines. Pointed at the day's shared `tree_thermo` or `hold_a` log, it
  trips on old "refused"/"STOP" lines (it did on 11-03 at 12:44). Settled = every wall's 60 s mean within 0.3 K of its
  setpoint, the bottom coldest, Setra #4's 10-min slope under 0.3 mbar/min and range under 3 mbar. Expect about
  1-2 h from warm (11-03: 12:44 → 14:28).
- **The end of the liquid**: `python -u flat_watch.py <2 s csv> <deadline>` gives a first call; confirm it by the rule
  in §N.
- **A burst window**: `wait_mist_window.py` waits for a fresh Setra #4 above the mist line soon after a pulse opens.
  Set `HOLD_CSV` (its default is an old file).

## M. The mist line (11-02 numbers)

With the bottom at 168.3 K (setpoints 170.0 / 168.3 / 170.75), bursts **mist at Setra #4 ≥ about 1119 mbar true**
and **drum at 1115-1116**; 11-02 misted at 1121-1127. With the bottom at 168.2 on 10-31 the split was about 1115. The
pressure wobbles with each LN2 pulse, so time bursts a few minutes after a pulse opens, when the pressure is high
(`wait_mist_window.py`). A drum is too deep: wait, or ask Lucas.

## N. When is the liquid gone? When is the LN2 dry?

- **Liquid gone:** after the last cooling pulse Setra #4 climbs from about 15-20 min on, at up to 2.5 mbar/min. Call
  the liquid gone only when the creep has stayed at **0.1 mbar/min or less for 10 min or more while the walls keep
  warming**. The plateaus were 1256 (11-02 morning), 1259 (11-02 evening) and about 1260 mbar (11-03 01:04). A 5-min
  pause fooled the control session once (11-02 09:53). With the current fill and setpoints it takes about 130 min.
- **A dry LN2 supply:** every pulse runs to the 6 min cap and the tree keeps rising (11-02/03 night, from 00:45). Tell
  Lucas once; he changes the dewar. It is not urgent (memory `ln2-empty-is-not-urgent`).

## O. Sphere experiments with the laser (Lucas's rules, 11-03)

Lucas, about 00:41 on 11-03: "the sphere evaporated and you kept taking data for a while after it finished ...
analyze the stills to determine whether you should halt the experiment." His rules:
- Watch the trap on the scatter camera (`ids-4103060588`) with stills, kept out of the recordings.
- **Big spheres only**: if the sphere is small once the mist settles, nebulize again.
- **No run without a sphere**, and stop the laser, the scope and the capture **the moment it is gone**.

Commands (from `runs/`):
1. Stills: `python -u watch_stills.py ids-4103060588 8 1` (8 h, every 1 s; writes `runs/sphere_watch/`).
2. A burst with the `nebulize_and_watch` tool: cameras `closeup, wide, topdown, qpdview`, `wait: false`, `post_s` up
   to 120.
3. Gate it: `python gate.py <burst HHMMSS> 4000`. Exit 0 = take it. Otherwise end the capture (the `finish` tool,
   or `POST /experiment/api/finish`) and burst again after 15 s.
4. Run the steps: `python -u impulse_cycles.py <tag> --no-neb --after-neb 0.5 --low 1.2 --cycles 30 --scope-s 300
   --watch --ref <HHMMSS-HHMMSS>`, where `--ref` is the 25 s of empty-trap stills just before the burst (at 1.95 A).
   It stops when the disk falls under `--present` (1500 px).
5. Look at it: `DAY=YYYYMMDD python impulse_qpd_view.py <tag>`; `DAY=YYYYMMDD python impulse_steps.py <tag> ...`.

**The laser's controls are unguarded on the DG1022Z** (`api.md` §3.3). Never call `/wfg/api/laser/enable` or
`/config`: Lucas enables and sets the rails. Command `current` only when he has asked for laser steps and his AI
access is on, and `disable` when done.

**Before the next run:** `impulse_cycles.py` still drives the old `/laser` (DG822) API. Port it to the DG1022Z
(`/wfg` and the Laser power card's API; `api.md` §3.3), and Lucas has to cable the laser back to the generator.
Stills taken while the laser is low are dark and say nothing; the disk check returns None then.

## P. Sizing a droplet (the b0 pipeline, 10-31 on)

`blob_track.py` → `life_fit.py` (wrapped by `score.sh`): the droplet's blob area at 30 DN in each close-up frame, then
d² = a + b t by size band, corrected for the pressure drift. **Calibrated b0 = 0.87 b + 1.48 D (≥ 20 µm) or
0.89 b + 1.48 D (12-20 µm)**, with D = (2-min trailing mean of fresh Setra #4) − Setra #4. `score.sh` writes into
`d1102/` and names `hold_20261102.csv`; `life_fit.py` reads `$HOLD_CSV` (default an old file). Set both for the day.
The size scale is the 30 DN blob, not calibrated in µm.
