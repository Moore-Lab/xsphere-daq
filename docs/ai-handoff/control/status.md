# Status (latest 2026-11-09 01:31 EST; the sections below are the 11-03 handover picture)

> **Latest, 2026-11-09 01:31 (AI control, back on this account; checked by the Scribe on the Pi and `runs/aic.py
> control` at about 01:32):**
> - **Operations are paused until the ballast's burst disc (BD3) is replaced.** It blew after the 11-05 18:46-18:54
>   cryopump sealed ~84-94 mmol in the 1 L ballast; on 11-08 Lucas shut the ballast hand valve and pumped the whole
>   system out. See `docs/session-log.md`, "2026-11-08 (12:50-13:20) — The ballast's burst disc blew", and memory
>   `ballast-disc-blew-open-to-air`.
> - **The cube is warm and empty:** walls about 242 K, Setra #4 2.7 mbar true, `p_xe_cube` 0.8 mbar raw, `vac_ghs`
>   ~1.8e-5 mbar. `xsphere_daq/cell_conditions.json` has the inventory as 0 (EMPTY, 11-08).
> - **Nothing is armed.** Heaters: dropped by a PV-interlock trip (RTDs stale); LN2: dropped by a slow-control
>   restart (both 11-08 03:11:46Z = 11-07 22:11:46 EST). The PID setpoints are parked at 3 K. XV3 is closed.
> - **No AI loop is running.**
> - Before restarting: replace BD3 and learn its rating; refill; re-measure the inventory and the film band (memory
>   `use-bench-skill-scripts-first`, `thin-film-by-warming`). The next Sunday 02:00 Pi backup is 11-15.
> - **Much changed between 11-03 and 11-09** and is NOT in the sections below: the DG1022Z on MOD IN (working since
>   11-05), the K-Cube QPDs (`/kcube`), the bench skills (`xenon-film`, `triple-point-hold`, `grow-sphere`;
>   `python -m xsphere_daq.xecell`, `nebcheck`), the camera role change (11-05 03:14: IDS "scatter"/"qpdview" are the
>   real top-down and side views), all data on `D:\xsphere-data` (11-08), the per-sphere pipeline `runs/spheres/`.
>   Read the memory index and the newest `docs/session-log.md` entries first.

*Earlier latest, 2026-11-03 23:08 (superseded):* Lucas paused to switch accounts; the night hold had stopped when XV3
was opened by hand. Resolved since: the hold resumed and the night ran on (see the log).

*Written by the Scribe from the outgoing control session's brief ("AI control") and `docs/session-log.md`. AI control
sends updates if this changes; the newest entry of `docs/session-log.md` wins over this file.*

## The rig right now

- **Arms** (Lucas, Control page): heaters and LN2 from 12:43:48-49 to **20:43:48-49**. The pneumatics are not armed.
  AI access for bursts was off at 12:51.
- **The cube settled at 14:28:54** (`runs/recondense_watch.py`): every wall within 0.21 K of its setpoint
  (top 170.0, bottom 168.3, nozzle 170.75 K), Setra #4 1126.5 mbar true. The fall 1256 → 1121 mbar (13:10-13:35)
  is about 15 mmol condensed (at 0.115 mmol/mbar, the every-valve-open figure of 11-02; ask Lucas what the hand
  valves are doing before relying on it).
- **The LN2 hold runs in AI control's session**, not yours. Its task output is visible only there; the files are
  `runs/hold_a_20261103.log` (thermostat output), `runs/tree_thermo_20261103.log`, `runs/wobble_ab_20261103.csv`
  (block marks, numbered from 4 after last night's 1-3). Setting A, 14 blocks of 30 min from 12:44:05, ending about
  19:50. The command (from `runs/`):

  ```bash
  PYTHONIOENCODING=utf-8 python -u wobble_ab.py --blocks A,A,A,A,A,A,A,A,A,A,A,A,A,A --block-min 30 \
      --log tree_thermo_20261103.log --marks wobble_ab_20261103.csv --block-start 4 --last-close 12:39:00 \
      --p-lo 1050 2>&1 | tee -a hold_a_20261103.log
  ```

  It runs as a background task in AI control's session. `tee -a` appended today's run after last night's
  (00:44-02:09, with "refused" and STOP lines), so `hold_a_20261103.log` is not a clean file for a watcher.

  **Restarted at 16:51:08** after a network timeout (procedures §F): blocks 13-18 with `--block-start 13
  --last-close 16:49:56`, teed into a new file, `runs/hold_a_20261103_1651.log`.

  **Update 19:51: the hold ended on schedule at 19:51:23 (blocks 13-18 done). No hold runs now.** The last pulse
  ran 19:41:39-19:43:37 and closed on the level probe (0.854 V), confirmed. At 19:51 XV3 was closed, the tree 145.8 K,
  Setra #4 1125.2 mbar true. No new control session had appeared, so nothing was handed over. Without pulses the
  liquid should last until about 21:50. What next (re-arm for a night hold, the new session takes over, or let it
  warm) is Lucas's call; the arms expire at 20:43:48-49. **A new session starting now has no hold to take over:** it
  needs Lucas's word and his arms before starting one (`procedures.md` §K; next block number 19 in
  `wobble_ab_20261103.csv`, last close 19:43:37).

  **Update 22:30: the cube is warm again.** No word came on the night; the arms lapsed at 20:43:48. The liquid was
  gone at about 21:55 (Setra #4 flat at about 1263 mbar true, about 132 min after the last close). The scatter stills
  stopped at about 22:29 and the 2 s logger ends at about 22:44.

  **Update 23:00: a night hold runs again in AI control's session.** Lucas, about 22:45: "Re-arm for the night"; he
  armed the heaters and LN2 at 22:58:41-42, to **06:58:41-42**. The hold started at 22:58:57 from a warm, all-gas
  cube (walls 175-176 K, tree 172 K, Setra #4 1266.4 mbar true): blocks 19-32, setting A, at his setpoints, ending
  about 06:00-06:10; the first pulse opened at 22:59:17. **Its output file is `runs/hold_a_20261103_2259.log`**; the
  2 s log is `runs/hold_20261103_night.csv` (from 22:58:55, 480 min); a settle watcher reads the tee file. Re-cooling
  takes 1-2 h. The handover protocol in the README applies to this hold.

  **Update 23:07: no hold is running; XV3 is in Lucas's hands.** Pulse 1 closed at 23:04:53 (tree turned). At
  23:06:14 XV3 was opened by hand (not by aicontrol: its last action was that close), and the thermostat stopped as
  designed after block 19 ("XV3 open but not by this loop: leaving it to the operator"). AI control stays off the
  valve and waits (`runs/wait_xv3_closed.py`) for XV3 to stay closed 5 min, then resumes the hold from that close,
  teed into a new file. The arms are still on to 06:58:41.

  Setting A is `--hi 146 --drop 0.4 --gap 4 --max-open 6`; the guards are `--p-hi 1400 --p-lo 1050`. Do not start a
  second LN2 loop. Agree with AI control who owns XV3 first (README, "Coordination").
- **Lucas has decided the hold passes to you** (about 14:53: "Hand it over"). The protocol is in the README,
  "Taking over the LN2 hold": AI control keeps it running until you message it, stops it right after a confirmed
  close, and gives you the last close time, the next block number, the arm expiry and the cube's state; you restart it
  with `--block-start <next> --last-close <time>`, teed into a new `hold_a_YYYYMMDD_HHMM.log`, ending at least 30 min
  before 20:43:48. The 2 s logger and the scatter stills stay in AI control's session; read them, don't duplicate the
  stills recorder.
- **State at 14:53** (AI control; checked on the logs): the last pulse 14:44:03-14:46:08, closed on the level probe
  (0.841 V); block 8 started at 14:46:12; the tree about 145 K, Setra #4 1126.8 mbar true, XV3 closed.
- **Read-only loggers running:**
  - `runs/hold_20261103.csv`: the 2 s log (XV3, probe, tree, Setra #4 true and its age, wall PVs, setpoints, heater
    outputs), from 12:44:03 for 600 min: `PYTHONIOENCODING=utf-8 python -u hold_watch.py --minutes 600 --every 2
    --p-lo 0 --p-hi 1400 --sat 101 --csv hold_20261103.csv --ignore-xv3 --ignore-arms` (from `runs/`).
  - `runs/sphere_watch/`: scatter-camera stills (`watch_stills.py ids-4103060588`), 8 h from about 14:30. They are
    the sphere check for laser runs, kept out of the recordings.
- **The laser.** Since this morning a Rigol **DG1022Z** drives the Mephisto's current-modulation input (MOD IN):
  the panel's `/wfg` page and the dashboard's Laser power card (0.1 A/V on top of the 1.000 A front-panel dial).
  `/laser` is the old DG822, now absent, and reports stale state (it still says 1.95 A, locked).
  - **The laser is not cabled to the DG1022Z yet:** its CH1 goes to PicoScope input D. Lucas moves the cable.
  - At 12:51 the beam was dark on the scatter stills (95th percentile 1 DN, against 138 at 1.95 A last night), so the
    sphere check cannot see a sphere until the beam is back near 1.95 A.
  - CH1's envelope is now reserved inside the instrument session, under both `/wfg` and the laser card; a refusal
    comes back 409 (DAQ log, "2026-11-03 (later) — CH1 is reserved before the laser goes back on MOD IN"). This
    closes the open item in the morning's entry.
  - `runs/impulse_cycles.py` still drives the old `/laser` API. **Port it to the DG1022Z before the next impulse run.**
  - **Nothing gates `/wfg/api/laser/*`**: `enable`, `disable`, `current`, `off` and `config` (dial, slew, guard rails)
    take no operator key and check no AI access (`xsphere-rigol-dg1022z/rigol_dg1022z/webapp.py`). On the DG822's
    `/laser`, enable, rails and slew needed the key and `current` needed AI access. The reservation still bounds the
    voltage envelope. **Rule:** never call `enable` or `config`; Lucas enables and sets the rails. Command `current`
    only when he has asked for laser steps and his AI access is on, and `disable` when done. AI control has told Lucas;
    it is a gap for the DAQ side.
- **The scope** (PicoScope 4824A, `/scope/api`): F ±2 V, G ±0.5 V, H ±0.5 V at 10 kHz; A off. QPD sum on F,
  positions on G and H; the chopper's REF OUT on E; the DG1022Z's CH1 on D for now.

## The last days, one line each

- **10-29 → 10-31.** The AI ran its own experiments under Lucas's agreed plans: the LN2 hold (setting A) became the
  standard, a "pressure wobble" A/B test ruled out short LN2 pulses, the gap series measured how the walls set a
  droplet's superheat (calibrated shrink rate b0), and the hold learned to ride ESP32 blips.
- **11-01.** The Sunday 02:00 Pi backup parked the heater PIDs and froze the cube; the gap series continued; a night
  hold ran unattended to 07:58.
- **11-02.** Morning review of three days; LN2 hold all day (1112-1135 mbar); the light test (beam on vs off: no
  difference, −15.1 vs −14.9 µm²/s); Lucas's 12:43 card blocks (analysed overnight: a damped oscillator,
  f0 9.0 Hz, Q 0.95, about 1.5 pN push); a warm-up timed the liquid at about 134 min.
- **11-02/03 night.** Laser-impulse runs on held droplets (1.95 → 1.5, then → 1.0 / 1.2 A, 5 s steps): cycles with
  a sphere i1 1, i2 1, i3 6, i4 1, i5 ~4. The LN2 dewar ran dry from 00:45; "Stop for tonight" at 02:09.
- **11-03.** The DG1022Z replaced the laser's DG822 (closed-loop checked on the scope, an arbitrary-waveform rate bug
  found and fixed); re-cool for trapping from 12:43, settled 14:28:54.

## Open questions and pending work

1. **Lucas's trapping today**, then whatever he asks. A new experiment needs his agreed plan first.
2. **Impulse analysis** of last night's runs: the Analysis session has the file list. The QPD as aligned on 11-02
   did not see the push axis; the close-up videos may be the measurement.
3. **`impulse_cycles.py` → DG1022Z**, and the laser cable back on MOD IN (Lucas). And **the `/wfg` laser endpoints
   have no operator-key or AI-access gate** (above): a DAQ-side gap, reported to Lucas.
4. **Sunday 11-08 02:00**: the Pi's weekly backup parks the PIDs (memory `sunday-0200-backup-parks-pids`). No
   unattended cold hold across it unless Lucas has moved the job.
5. The older questions in the previous version of this file (inventory, where xenon hides, holding a film) are
   mostly answered in `lessons.md` §8; the inventory figure in use is about 15-16 mmol of liquid with every valve
   open (0.115 mmol/mbar).

## Where the data is

| What | Where |
|---|---|
| Bursts, watches, notes (with conditions) | `journal` MCP tool; `runs/journal.jsonl`; captures under `runs/obs/<obs_id>/` |
| Full-rate camera videos | `xsphere-camera-dock/recordings/<camera>_<date>_<time>_*.mp4` (path in each `shot.json`) |
| 2 s hold logs | `runs/hold_YYYYMMDD.csv` (plus `hold_20261102_warm.csv`, `hold_20261102_night.csv`) |
| LN2 hold output and block marks | `runs/hold_a_YYYYMMDD.log`, `runs/tree_thermo_YYYYMMDD.log`, `runs/wobble_ab_YYYYMMDD.csv` |
| PicoScope DAQ files | `picoscope-4824a/recordings/<name>_<date>[_<time>]/` (h5; `Time` = END of each file) |
| Laser-impulse command and readback logs | `runs/impulse/cmds_<tag>.csv`, `runs/impulse/laser_<tag>.csv` |
| Scatter stills (sphere check) | `runs/sphere_watch/` (`stills.csv`, `latest.jpg`) |
| AI writes to the control service | `runs/aic_writes.log` |
| Lab-book figures and their script | `runs/labbook_20261101/` (`make_figures.py`, `manifest.md`) |
| Analyses by other sessions | `runs/oscillator_20261102/` (sphere 1 as an oscillator) |
| The rig model | `docs/system-model.md` |
| Day-by-day log | `docs/session-log.md` (newest first) and each submodule's own `docs/session-log.md` |
