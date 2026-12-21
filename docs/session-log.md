# xsphere-daq — Development Session Log

Running, chronological record of development for **this repo only** (`xsphere-daq`, the
top level). Changes inside a submodule are logged in *that submodule's* own
`docs/session-log.md` — write to the log of the repo you're actually modifying.

Scope of this log: top-level structure, submodule pointer bumps, top-level docs, and
(eventually) the centralized DAQ control panel / web app.

Per-repo logs:
- `xsphere-daq` — this file.
- `xsphere-camera-dock/docs/session-log.md`
- `xsphere-rigol-dg822/docs/session-log.md`
- `thorlabs-mc2000b/docs/session-log.md`
- `thorlabs-kpa101/docs/session-log.md`
- `xsphere-camera-dock/basler-acA1440/docs/session-log.md`
- `xsphere-camera-dock/zelux-cs165mu/docs/session-log.md`

Newest entries first. Keep entries short and factual; convert relative dates to absolute.
See the [README](../README.md) for project vision.

---

## 2026-12-21 00:08 — gasnet for the AI: read the netlist, predict, check on the demo

Lucas: "The important thing about this program is that the AI control session understands it. It should be
able to use the netlist to predict what will happen, and test its understanding using the demo."

- **`gasnet/teach.py`:**
  - the model's rules, ten short ones;
  - `netlist_doc`, the netlist as the model sees it: lines (merged fittings, with volumes), the parts between
    them, how each part's state is known, their parameters, what LN2 cools, and what heats what;
  - `check`, which scores an AI's `expect` against a run.
- **Web:** `GET /gasnet/api/netlist[?part=&hops=]`, and `POST /gasnet/api/demo/run`. That runs a self-contained
  case from a preset, `blank` or `live`, with an optional scenario `initial`, timed actions and `expect`.
  `api/forecast` takes `expect` too. A mistyped key is refused before the run.
- **MCP:** new tools `gas_netlist` and `gas_demo`, and `expect` on `gas_forecast`. A shared formatter puts
  "YOUR PREDICTIONS: n of m right" first, each PASS/FAIL beside what happened. A GAS HANDLING paragraph in the
  server's instructions says to use them before anything on the gas side moves, and to say whether a FAIL was
  its own misunderstanding or a limit of the model.
- **Dry run as the AI** (against :8020):
  - bottle + SV-1: 5 of 5 right (77.3 K, 2.2e-3 mbar, 96.6 mmol frozen in XB-1);
  - OVC safe pump-down: 4 of 4 right;
  - a blank rig with its own set-up: 2 of 2 right;
  - from the live rig, "SV-1 opens, so PI-1 falls" FAILS, because hand valve XV-1 is assumed shut. That is the
    lesson the loop is there to teach.
- Tests: 49 gas tests pass (3 new), and the MCP tests.
- The panel serves these endpoints only after a restart. The AI sessions get the new tools when their MCP
  server restarts.

---

## 2026-12-20 23:37 — Panel restarted for turbo damage and the outer vacuum

At Lucas' word in chat, "Restart it now", I followed the panel-restart checklist.

**Before the restart:**
- The panel was PID 22556, started 15:50 by another session's restart, under launcher cmd 30984.
- No driver, fill loop or hold watch was running.
- Nothing was recording, timelapsing, capturing on the scope or running a run list.
- The RGA was idle with its filament off.
- `launch_daq.bat` was unchanged since 11-04, and every `xsphere_daq` file compiled and imported.
- Saved state is in the session scratchpad (`restart2/`):
  - the scope was at its defaults (A only, ±5 V);
  - the laser card was disabled at 1.0 A;
  - Instrument was OFF and the AI held the controls.

**The restart:**
- `POST /shutdown` at 23:36:20; the panel exited in ~14 s.
- I closed launcher 30984 by PID and relaunched with `explorer.exe launch_daq.bat` at 23:36:43. It answered at 23:37:06.

**After the restart:**
- All five cameras connected, and the IDS settings came back by themselves (qpdview crop [128, 268, 412, 692]).
- The scope, both generators, the K-Cubes, tip-tilt, lens and chopper all answer.
- The RGA reconnected on COM10, filament off.
- The laser card is disabled at 1.0 A, Instrument is OFF and the AI holds the controls, as before.
- **/gasnet serves the new code:** the "ovc" preset, VP-4 read from `turbo_outer`, PI-5 dead, the "Don't open" list (empty: nothing closed next to either running turbo has more than 1 mbar behind it).
- I stopped the standalone :8020 copy.
- **Zelux 32943 (close-up) still delivers no frames**, as before.

---

## 2026-12-20 23:30 — gasnet: the outer vacuum as its own circuit (netlist rev C)

Lucas: the outer vacuum "has a turbo backed by a diaphragm pump, a valve after the turbo, then a pirani, then the
outer vacuum chamber". The system model already had that chain (OVC -- PTR90 #2 -- manual gate valve -- TURBOVAC
90 i -- backing).

- **Netlist rev C** (`R3-xenon.psch` and its JSON drawing, drawn above the cryostat): OVC-1 (chamber) -- T-11 --
  PI-5 -- XV-12 (gate valve) -- VP-4 (turbo) -- VP-3 (diaphragm) -- ATM-5. No gas path to the xenon side. 86 parts.
- **Registers:** VP-4 = `turbo_outer_*` (was an "extra" drawn beside the netlist; that extra and the OVC-gauge extra
  are gone). PI-5 = `vac_outer`, which has read 0 V since 11-18 (4.8e-12 mbar): below `dead_below_mbar` (1e-9, under
  a PTR 90's 5e-9 floor) a gauge is "dead" and the zone falls back to a hand value or "assumed empty". VP-3 has no
  register and is assumed on while VP-4 runs. Backing pumps are now matched to their own turbo; before, VP-1 followed
  any turbo.
- **Air, not xenon:** OVC-1 has `contents: air`, so the live page fills its zone with air; new scenario key
  `pressure_air`.
- **Guesses to confirm:** OVC volume 30 L; both forelines (VP-2 to VP-1, VP-4 to VP-3) 0.5 L, about a metre of KF25.
  With the default 2 mL foreline, the backing pump could take only that much per step.
- **Model fixes found on the way:**
  - A turbo switched on now decides at once whether it is at speed. Before, a preset's running turbo escaped damage
    from the first valve opened onto it.
  - The live build re-decides after filling the gauges, so a contradiction is a check rather than damage at t = 0.
  - A pump never takes a zone below its ultimate (a 5 s step went to 2.9e-10 against 1e-8).
  - A pump never pushes its outlet past the foreline limit in one step (a starting turbo had packed 13 bar into the
    foreline).
- **Demo:** the presets now have the OVC pumped (XV-12 open, VP-3/VP-4 on). The new "ovc" preset has it vented with
  VP-4 running behind the shut XV-12: opening XV-12 damages VP-4. The safe order is checked in the browser on :8020:
  VP-4 off, XV-12 open, ~15 min of roughing to 1 mbar, VP-4 on, under 1e-3 mbar in about a minute, 1e-8 after,
  nothing damaged.
- Tests: 46 gas tests pass (OVC circuit, dead gauge, backing-pump assumption, air fill, both orders).
- Live in the panel since the 23:37 restart.

---

## 2026-12-20 23:17 — gasnet: more than 1 mbar onto a running turbo damages it

Lucas: "when we open the valve to a running turbo and the pressure is greater than 1 mbar we damage the turbo".

- **Model:** a turbo at speed whose inlet goes above `damage_inlet_mbar` (1 mbar; other pumps never) is damaged. It
  stops, passes gas, and refuses to start until set `replaced`. The event names the valve or pump moved in the
  minute before. One switched on against more than 1 mbar is only *starting* (throttled, as before) and reaches
  speed below it, so the presets and the live state never damage it at t = 0.
- **Guards:** `GasNet.turbo_guards()` opens each closed valve next to a running turbo's inlet on a copy of the
  model (~1.3 ms each) and lists those that would put more than 1 mbar on it. On R3: with XV-8 open, AV-2 (the
  AI's pump pneumatic) is the one that matters.
- **Page:** damaged turbo drawn with a red cross; guard valves outlined amber with the reason in their tooltip; a
  "Don't open" list in both modes; damage events in red; "Replace it" in the demo. A live check flags a turbo the
  registers say runs while the model puts more than 1 mbar at its inlet.
- **AI:** `gas_state` lists DON'T OPEN valves; `gas_forecast` says TURBO DAMAGED with when and why.
- **Fixed on the way:** the demo appended each event and chart row twice when a click's poll overlapped the timer's
  (one poll at a time now, and replies from a restarted demo are dropped); a chart tooltip could stay stuck after
  the side panel redrew under the cursor.
- Tests: 45 gas tests pass (6 new: damage and replace, below the limit, starting against pressure, live guard and
  forecast, the live check, the demo API). Checked in the browser on :8020: film preset, AV-2 opened, VP-2 damaged
  at 1015 mbar, 134 mmol pumped to the room through it, replaced.
- Live in the panel since the 23:37 restart.

---

## 2026-12-20 14:38 — Panel restarted for the gas page

At Lucas' word in chat, "Restart it now", I followed the panel-restart checklist.

**Before the restart:**
- No driver or fill loop was running.
- Nothing was recording, timelapsing, capturing on the scope or running a run list.
- `launch_daq.bat` was unchanged since 11-04, and every `xsphere_daq` file compiled and imported.
- Saved state is in the session scratchpad:
  - the scope was already at its defaults (A only, ±5 V);
  - the IDS cameras restore their own saved settings;
  - the laser card was disabled at 1.0 A;
  - Instrument was OFF and the AI held the controls.

**The restart:**
- `POST /shutdown` at 14:37:26; panel 29012 exited in ~14 s, with no respawn.
- I closed its launcher (cmd 25488) by PID. The older launcher window from the morning's hard kill (cmd 19120) was left.
- Relaunched with `explorer.exe launch_daq.bat` at 14:38:06; it answered at 14:38:23.

**After the restart:**
- All five cameras connected, and the IDS qpdview crop came back by itself.
- The scope, generators, K-Cubes, tip-tilt and lens all answer.
- The laser card is disabled at 1.0 A and Instrument is OFF, as before.
- **/gasnet is live**, and the "Gas handling" tab shows. I stopped the standalone :8020 copy. The AI's gas tools now reach the panel's /gasnet by default.
- **The close-up Zelux 32943 delivers no frames**: 0 fps, errors climbing, snapshot 503. It was the same before the restart (8622 errors), and the restart did not clear it. It needs a look at the rig, perhaps a replug.

## 2026-12-20 12:20 — The gas page: the P&ID with the rig's states, hand valves, what-ifs and a demo

Lucas asked for a demo in the DAQ webapp. The page should show the P&ID, read and print every state (sensor values and commanded values) and let him set the ones nobody reads (hand valves). He wants to see the turbo on it. A dropdown switches between reading the states and a Demo where clicking, say, a solenoid fills its flask, changes the temperature and so the pressure. That way the model's logic can be judged, and in Read states the AI can anticipate what its actuators will do.

**Built, all uncommitted:**
- `xsphere_daq/gasnet/live.py`:
  - maps the registers onto netlist tags (`read_tags`);
  - keeps the hand-set states in `HandStates`: JSON plus a jsonl log, on `D:\xsphere-data\gasnet` for the rig;
  - `LiveModel.build` makes a simulator from the registers and the hand-set states, and records where each state came from: register, hand or assumed;
  - `checks` compares the gauges against the valve states;
  - `forecast` and `run_forecast` run what-ifs from the live state, and `summarize` says what changed, including lows and highs and when.
- `xsphere_daq/gasnet/web.py`:
  - the FastAPI app: layout, live view, hand states, forecast, and demo sessions on their own clock;
  - `serve()`, and `python -m xsphere_daq.gasnet serve --port 8020` to run it beside a panel.
- `xsphere_daq/gasnet/static/gasnet.{html,js}`:
  - the drawing comes straight from flow-suite's JSON export (`rigs/R3-xenon/R3-xenon.json`, copied from the hand-off; a test pins it to the `.psch`);
  - pipes are coloured by zone pressure, LN2 lines show whether they hold liquid, the OVC turbo sits beside the cryostat;
  - popovers per part, a states table, what-if charts, and demo history charts.
- `rigs/R3-xenon/R3-xenon.demos.json`: three demo presets (film, warm bottle, empty). Params gain:
  - TI-1..3 = bottom/top/nozzle `_cal`, HTR-1..3 = pid_bottom/top/nozzle (inferred);
  - LI empty/full volts, LI-2 dead;
  - PI-4 → `p_chamber_setra4`, PI-3's ~1 mbar xenon ceiling;
  - VP-2 → `turbo_ghs_*`, and the `live` extras (OVC turbo, Setra #3, OVC gauge, barometer).
- `panel.py` mounts `/gasnet` (`_gasnet_app`, never raises). `shell.js` adds the "Gas handling" tab and drops it on a panel that predates it. It is not under the controls lock or Instrument, since it writes nothing to the rig.
- `agent_mcp.py`: `gas_state` and `gas_forecast`, at `XSPHERE_GASNET_URL` (default the panel's /gasnet).
- `tests/test_gasnet_web.py`: 19 tests. With `test_gasnet.py`, 39 pass. The experiment, controls, instrument and panel suites: 234 pass.

**Checked in the browser:**
- Read states against the live registers (standalone on :8020): AV-1/2/3 open, SV shut, VP-2 1200 Hz with its bearing-temperature warning, the heaters off at the 3 K placeholder, LI-2 dead.
- Setting XV-1 open put PI-1's 2.30 bar into XB-1 (96 mmol). The what-if "SV-1 opens" gave PI-1 2.2e-3 mbar and 96.4 mmol frozen in XB-1. With the solenoid left open the model drains the dewar in 1 h 40 (no PLC auto-close in the model).
- Demo "bottle": SV-1 → JK-1 fills → XB-1 77 K → PI-1 2.2e-3 mbar.
- Demo "film": the cube cryopumps empty in a minute. The ballast bleeds through PV-2. The warm-up check flags XB-1 + cube at 2.22 bar warm, over BD-2.
- A sim panel on :8056 showed the tab in the shell.
- The sim cryostat exposed a false check (PTR 90 at its xenon ceiling against a Setra at 980 mbar), now fixed.

**Not done:** the live panel at :8000 has no /gasnet until it is restarted (Lucas' call; panel-restart checklist). Until then the page runs on :8020. Nothing has been set by hand on the rig's file yet, so every hand valve reads as assumed. The register mapping for TIs, heaters, pneumatics and solenoids is inferred and needs Lucas to confirm it.

## 2026-12-20 10:42 — gasnet: a gas-flow simulator built on the P&ID netlist

Lucas handed over the R3 xenon netlist (rev B, from flow-suite) and its P&ID. He asked for a simulator: give it the valve states and it says where the gas goes. His requirements:
- open paths act as instant;
- MFCs and similar parts limit the rate;
- cryopumping condenses gas, and the condensed moles are tracked, so a warmed bottle's pressure is known;
- the LN2 levels set the bottles at 77 K or room temperature;
- the coldest chamber TI sets the chamber pressure;
- every valve's state is shown.

**Built, all uncommitted:**
- `xsphere_daq/gasnet/`:
  - `netlist.py` reads `.psch` and JSON;
  - `substances.py` has the xenon, krypton and argon curves, solid and liquid, with a virial gas;
  - `model.py` is the simulator: zones, phase-boundary equilibrium, needles, MFCs, the regulator, pumps, burst disks, LN2, the chamber;
  - `scenario.py` runs scenarios and writes CSV and plots;
  - `__main__.py` is the CLI.
- `rigs/R3-xenon/`: the netlist copy, the drawing, and a params file giving every number's source.
- `rigs/demo-mfc/`: a small MFC demo.
- `scenarios/01-05`: into vacuum, cryopump and seal, the 11-05 ballast burst, the 12-06 regulator freeze, and the MFC demo.
- `docs/gasnet.md`, and a pointer in system-model §4.

**Checks:** `tests/test_gasnet.py`, 20 tests, all passing in 14 s, including every bundled scenario's own `expect` checks and mass conservation.

**Findings to confirm with Lucas:**
- XB-1 sealed warm holds at most 179 mmol (BD-1); the ballast at most 85 mmol (if BD-3 is 15 psig).
- The modelled S with every valve open is 11.4 mL/K, against 9.54 measured. The gap is ~0.5 L warm, mostly the guessed CF pump-line volumes.
- The netlist-to-register map is inferred: SV-1 = XV2-LN2, SV-2 = XV1-LN2, AV-1/2/3 = ballast/pump/bottle.

---

## 2026-11-08 (12:50-13:20) — The ballast's burst disc blew: what the slow-control records show

Lucas found BD3 (on the 1 L ballast) blown and asked whether the ballast pneumatic was shut during the cryopump.
From `runs/pressure_1s_20261105.csv` (register: True = open, as Lucas's 11-07 22:20 "ballast shut" confirms):

- **11-05 18:40-18:58** (not 11-06): both pneumatics shut and ballast LN2 on (18:40). The ballast pneumatic opened
  and the cube cryopumped into the ballast, 1157 → 83 mbar (18:46-18:54). Bottle LN2 came on at 18:52 with the
  bottle pneumatic still shut. At **18:54:13 the ballast pneumatic shut and the bottle pneumatic opened in the same
  second**, and the rest went into the bottle.
- After that the ballast pneumatic did not change once, in 1 s logs with no gaps, until at least 11-07 08:00. The
  ballast LN2 valve never opened again. The cube side stayed at high vacuum all of 11-06.
- **Sealed in the ballast:** its share at 18:40 (47.6 mmol) + 36.6 mmol of cube gas + 0-10 mmol of liquid =
  **84-94 mmol**, i.e. **2.07-2.32 bar abs (15-19 psig) at 296 K**. The bottle got ~52 mmol (Setra #2 1220 warm on
  11-06). Total ~140, the 11-01 inventory: nothing was lost in the pump-downs.
- The bottle beside it went from frozen to ~262 K by 23:00 on 11-05 and was near 296 K by mid-morning on 11-06. So a
  15 psig disc would have gone between ~23:00 on 11-05 and ~10:00 on 11-06 (BD3's rating is not documented).
- **This explains all of 11-07.** At the 14:13 let-in the chamber went straight to ~1037 mbar and stayed there. It
  should have been ~1280 if the ballast still held its xenon. Overnight and this morning, Setra #1 true matches the
  KHVN altimeter within 0.2-1.2 mbar while the weather moved 2.4 mbar (`runs/ballast_disc_20261108.png`).
  - Because the gas handling is open to the room through the ballast branch (PV2 needle), the cube's temperature never
    moved the pressure.
  - The gas is mostly air, so nothing condensed at 162 K and the bursts were dry.
  - Nitrogen does not cryopump at 77 K, so the bottle cryopump "bottomed out" with Setra #2 near 1 bar.
  - The control session's "cube cut off / frozen plug" diagnosis of 11-07 was wrong.
- `cell_conditions.json`: inventory, film band and ballast notes marked invalid (inventory at most ~52 mmol, mixed
  with air, until re-measured after a freeze-pump).

## 2026-11-08 (02:00-03:12) — Dropbox recordings all back on D:; the always-on archive is the only camera record

- Lucas made `Dropbox\Microspheres\Xenon\XSphere_DAQ_recordings` online-only (C: went to 205 GB free), then the second
  restore run downloaded and copied the online-only half: 2,295 files, 01:42-03:03, ~24 MiB/s. In all, 3,586 files
  (218.01 GiB, 07-15 to 11-04) were SHA-256 verified with 0 failed, and nothing was deleted from Dropbox. The first
  start died on a `PermissionError` renaming the progress file; `write()` now retries.
- `D:\xsphere-data\camera\recordings` is complete: 4,519 files, 253.8 GiB. One file was already broken in Dropbox
  (`camera_1_20260715_160514.mp4`: never closed, no moov atom). README and `_migration\MANIFEST.md` §3 updated.
- Catalog rebuilt: 2,655 datasets, 1,331 events, 132 spheres. The Scribe was told.
- Left for Lucas: right-click the Dropbox folder → "Make online-only" again, to free the ~110 GiB it downloaded onto C:.
- At Lucas's request ("I dont know how to stop that timelapse") the control session's 0.1 Hz `runs/cam_schedule.py`
  timelapse was stopped with its stop file `runs/cam_schedule.stop`. Since then the always-on archive records all five
  cameras at 1 Hz (it showed them "superseded" while that manual timelapse ran).

## 2026-11-08 — Xenia: PDF record and an optimal filter

- `runs/spheres/s9_pdf.py`: the sphere record as one PDF (`report/xenia_record.pdf`, 48 pages); the artifact's images did not render on the phone.
- `runs/spheres/s5c_optfilter.py` + `s7d_optfilter.py`: fusions and kicks weighted by measured noise (time-domain optimal filter). The quiet stretch is the wrong noise (the mist buffets the drop 3-30x harder; chi2/dof 40-2600); the drop's own motion in the mist works (chi2/dof 0.2-4). With f, Q free the filter matches the least-squares frequencies (median +0.28 Hz) but is unstable on big merges, so the shape is fixed there. The delta-impulse collision holds only for small fusions; the big ones start 2.5-8x faster than the pair's momentum (the front still pushes). Results in `S-20261104-0323/README.md` (Optimal filter).

## 2026-11-08 — Per-sphere event analysis (`runs/spheres`), first sphere: Xenia (S-20261104-0323)

**Context.** Lucas asked for a named sphere with every nebulizer burst tagged and every event after it classified
(fusion, fission, evaporation, nucleation), the motion recorded and fitted (fusions as delta impulses from the pair's
centre of mass and momentum), the conditions at each event, a timeline, a viewer per event and a lifetime summary,
in a form that later runs on every sphere in the register.

- New pipeline `runs/spheres/` (stages s1-s8, shared `sphere_common`, `sizer`, `tracker`, `fitmodels`); method and
  naming in `runs/spheres/README.md`. Sphere ids `S-<date>-<HHMM of the first catch>`, drops lettered by catch order.
- Xenia = the 11/4 big sphere (caught 03:23:23, 28.8 → 107 µm, cryopumped 03:32:41, the speck of the night).
  40 bursts, 11 fusions with named drops, 106 caught droplets, 15 drops caught, 2 lost; results in
  `runs/spheres/S-20261104-0323/README.md`, viewer `report/index.html`.
- The closeup's hw timestamps are rounded to 1 ms: frame times now come from the hw frame counter
  (`sphere_common.frame_times`). Older walkthrough code (`wt_common.frame_times`) still uses the rounded stamps.
- 25 Hz background: pole pieces tracked every frame (`s1b_poles.py`); a band-passed, phase-shifted lock-in of the pole
  motion removes 90 % of the line in height and, with two references, most of it along the slot.

## 2026-11-08 (00:07-02:00) — All experiment data moves to the new data drive D:\xsphere-data

**Why.** Lucas installed an 8 TB drive (D:, "XStorage") and asked for all data on it, now. C: had 15 GB free.

**The switch, with no panel restart.** Each data folder was renamed, a junction was put at the old path pointing to
D:, and the old contents were moved across with robocopy /MOVE:
- `xsphere-camera-dock\captures` → `D:\xsphere-data\camera\captures`. The swap was timed between two ticks of the
  control session's live 0.1 Hz timelapse, and no frame was missed.
- `xsphere-camera-dock\recordings` → `camera\recordings`
- `picoscope-4824a\recordings` → `scope\recordings`
- `recordings\` → `daq-recordings`
- `runs\obs` → `bench\obs`, at about 02:00, with the control session's OK.

That moved 222,860 files (75.8 GiB) with no failures. Old paths keep working. C: went from 15 to about 95 GB free.

**Also today** (agents' entries below and in the submodule logs):
- the legacy dock folders and verified copies of the Documents experiment folders moved to D:;
- the Dropbox recordings are restored (half by 01:19, the rest by 03:03: entry above);
- the data catalog (`xsphere_daq/dataindex.py`);
- the always-on 1 Hz archive with timelapse all and record all (live after a panel restart);
- the biweekly reducer.

The layout and the archive contract are in `D:\xsphere-data\README.md`. The Scribe has been asked to document the
data holdings and to review `index\spheres.csv`.

## 2026-11-08 — Data catalog and sphere register (`xsphere_daq/dataindex.py`)

- Lucas: "We should have some sort of index so you and I can later look up data. All spheres should get some
  index." New `python -m xsphere_daq.dataindex`: `build`, `at "<time>"`, `find`, `spheres`, `sphere <id>`,
  `summary` (`--json` for machines). It writes only into `D:\xsphere-data\index\`; the data and `runs\` are
  read, never changed.
- **The catalog** (`index\catalog.sqlite`, `catalog.csv`): one row per dataset. That is each recording bundle,
  each camera folder of a timelapse, each snapshot, archive camera-day and scope run folder, plus the legacy
  and imported folders. From `runs\` it adds the logs and pressure CSVs, the bench captures (`runs\obs`) and
  the run lists. Each row has its start and end, cameras and roles, size, frames and rate, settings, and
  which time source was used. Recordings are timed by `_timestamps.npy` from the sidecar's `start_unix`.
  Scope files are timed by the h5 `Time`, which is when the file was written, so a file starts at
  `Time - n/Fsamp`.
- **`at "2026-11-05 18:46:10"`** lists what covers that moment and where in it: the frame of a video, the
  scope file and sample, the nearest picture, the pressure-log row or log line. It also shows the sphere in
  the trap and the journal entries nearby. If nothing covers the moment, it gives the nearest data.
- **Incremental.** Files with the same path, size and mtime are not read again, and files that have gone
  are dropped. The first build ran while the Dropbox recordings were still being copied onto D:. It took
  ~5 min, mostly slow cold reads of 3500 small h5 files on the busy drive. A rebuild takes ~2 s.
  Run `build` again when the copy is done.
- **Sphere register** `index\spheres.csv`: edited by hand and the source of truth (`build` never rewrites
  it). It was seeded with 132 spheres from 10-25 to 11-07, taken from the journal, this log, the 11-05 grow
  logs and the memory notes: 94 confirmed, 29 from notes, 9 guess. The Scribe should review it.
  `index\events.csv` is the journal as a timeline, plus an optional hand-kept `events_manual.csv`.
- `index\README.md` explains how to look things up, in plain words. Tests: `tests/test_dataindex.py`,
  8 passed.

## 2026-11-08 — Always-on camera archive, timelapse all, record all (panel side; needs a restart)

- The dock now has an always-on archive (every camera at 1 Hz onto `D:\xsphere-data\camera\archive`,
  the README contract) and timelapse-all / record-all routes; see the dock's session log. Lucas: a
  permanent record that never freezes the camera settings, and easy ways to take data.
- `xsphere_daq/panel.py`: the lifespan starts the archive after `start_all` and stops it before
  `stop_all` (`_archive_start/_archive_stop`, never raise); the dock gets `role_of` from the
  experiment roles (`_camera_role`, live, so `--roles` counts) for `frames.csv` and folder names.
- Dashboard: an "Acquire" card, on top of the side column: timelapse all at 1 Hz / 0.2 Hz /
  0.1 Hz / 1 min or a typed interval, optional tag, stop; record all with a running clock and
  stop; one archive line (on, rate, archiving / superseded, free space) that opens the new page.
- `static/timelapse.html|js|css` + a shell entry "Timelapse & archive" (last in the rail, so no
  Alt+digit moves): archive on/off, rate, size, per-camera toggle and counters, today's frames;
  timelapse all with every camera's timelapse (stop buttons, others' marked); record all;
  storage (drive free, each day folder's frames and size, reduced or when due, the reducer task).
- Both pages feature-detect: against the running (old) panel `/cameras/all/status` is 404 and
  they say "restart the panel", with the controls locked and a 30 s re-check. Checked read-only
  against the live panel on :8000 (GETs only).
- `tests/conftest.py` points `XSPHERE_DATA_ROOT` at a temp dir; `tests/test_panel_archive.py`
  (2): lifespan runs and stops the archive with roles, page served and in the shell. Suite: 223
  passed, 2 skipped (run with the Thorlabs discovery stubbed so tests never load the Zelux SDK).
- After a restart a running manual timelapse (runs/cam_schedule.py's, 0.1 Hz) supersedes the
  archive on its cameras again once the script restarts it (it re-checks every 30 s).

## 2026-11-08 — Camera archive reduction: 1 Hz for two weeks, one frame per 100 s after

- `xsphere_daq/archive_reduce.py` (new) thins the always-on camera archive on `D:\xsphere-data`
  (contract: `D:\xsphere-data\README.md`, "The always-on archive"). For each day folder that ended more than 14 days
  ago and has no `REDUCED.json`, per camera it keeps the first frame in each 100 s bin and deletes the rest. Then
  it rewrites `frames.csv` with the kept rows and writes `REDUCED.json` last. Lucas asked for this: always 1 Hz for
  at least two weeks, 10 mHz forever.
- It only deletes contract-named `.png` files under `camera\archive\<day>\<camera>\<HH>\`. It doesn't follow
  junctions or symlinks, and it leaves and reports anything else. It never looks at `camera\captures` (manual
  timelapses) or `recordings`. Times come from `frames.csv`, or from the file name when a frame isn't listed. An
  interrupted run is simply redone next time. Each day it processes gets one line in
  `camera\archive\reduce_log.jsonl`.
  `python -m xsphere_daq.archive_reduce --dry-run` shows what it would do without changing anything.
- Windows scheduled task `xsphere archive reduce`: every 14 days at 03:30 (first run 11-08 03:30, a no-op), as xbox,
  only when logged on. It runs `xsphere_daq\archive_reduce_task.cmd`, which logs to
  `D:\xsphere-data\camera\archive\reduce_task.log`. With a 14-day cadence, each frame stays at 1 Hz for 14 to 28 days.
- Tests: `tests/test_archive_reduce.py`, 16 passed, 1 skipped (file symlinks need admin; junctions are tested).

## 2026-11-07 16:30 — LN2 keeper: the tree target is an argument

- `runs/ln2_keeper.sh` takes the thermostat's tree target as a 5th argument, `HI` (default 146 K, as before):
  `bash runs/ln2_keeper.sh none 2000 0.4 6 143`. Lucas asked for 143 K so the bottom can reach 166 K; at 146 K the
  bottom heater sat at 0 % with the bottom at 167 K. Edited while no keeper was running.
- `xsphere_daq/cell_conditions.json`: inventory 143 -> 119 +/- 6 mmol (all gas at 1039 mbar Setra #4 true, walls
  166-167 K, 11-07 16:39-16:50; Lucas: xenon likely lost pumping the last sphere). The film band is moved by the
  model to 909-921 mbar and marked `predicted` until today's bursts measure it.
- `runs/burst_check.py`: a second opinion on a bench burst from its stored per-frame scores. nebcheck's drum test
  takes the peak spot score over the whole window, after-burst frames too, so drift read as "drums" twice today
  with nothing on the disc; here drums need the on-time change to beat the pre-roll's largest. Agrees with nebcheck
  on ten 11-05 bursts (7 mist, 3 drums).
- `xsphere_daq/xecell.py`: `flood_mmol_today` used every valve open even with a bottle pinned shut in the conditions
  file (it gave -24 mmol with the ballast shut); it now respects `valves` booleans. `plan` skips its shut-a-bottle
  what-ifs when a bottle is already shut (they subtracted the stranded gas twice and crashed in `tsat`).
  `cell_conditions.json`: ballast `false` (shut 11-07 ~22:20 at ~810 mbar, ~33 mmol in it), inventory = the open
  side, 86 +/- 12 mmol; predicted band 951-965. Tests: `tests/test_xecell.py` 10 passed.
- `runs/step_down.py`: steps the bottom setpoint down (top/nozzle a fixed gap above) until the chamber pressure
  falls, then holds; floor and dwell as arguments. Started 19:26 at Lucas's "keep going down until a puddle appears".

## 2026-11-06 (to 13:35) — DG1022Z: generator noise on the /wfg page, and a CH1 release

The driver side is in `xsphere-rigol-dg1022z`'s log (three entries on 11-06):
- **Noise lines follow the cutoff.** The looped buffer at the old 100 Hz repeat made 200 Hz "noise" out of two sines.
- **The Noise tab drives the generator's own Gaussian noise**, set as on the front panel. Lucas's oscillator may be
  narrower than 1 Hz, so the looped buffer is now kind `bandnoise`.
- **Release CH1 / Reserve CH1 for the laser** buttons on the /wfg page, for bench work with MOD IN unplugged.

Here: the dashboard's *Laser power* card treats a released CH1 as unavailable and says "CH1 released to the /wfg
page". Lucas restarted the panel at 13:22 onto the noise code; the release needs another restart.

## 2026-11-05 (afternoon-evening) — Pump-down support scripts; 11-04 recordings moved to Dropbox

- `runs/cell_watch.py` (new): one line per event for a Monitor. It reports nebulizer bursts on and quiet, Setra #4 crossing marks, settling, and a status line. On start it reads the panel's history, so a restart remembers recent bursts. It doesn't print a liquid estimate while a bottle is shut.
- `xsphere_daq/xecell.py`: `now` warns when a bottle is shut, because its "condensed" number then counts the stranded gas as liquid.
- `runs/grow_watch.py`: `--scale 1` for a camera ROI crop at full scale. Without it, the 1016 px crop used from ~13:25 read 1.42x too big.
- `runs/p_log.py` (new): a plain 1 s logger of the `fill_watch.py` columns that never stops on events (`fill_watch.py` exits on steps, levels and valve moves). It writes `runs/pressure_1s_20261105.csv`.
- `runs/faint_watch.py` (new): finds a faint compact spot of either sign in averaged close-up snapshots and skips elongated edges. With `--changes` it reports only moves, fades, appearances and losses.
- 19:16:58, at Siddhant's request: all camera-dock recordings dated before 11-05 (1248 files, 116.1 GB, all 11-04) moved from `xsphere-camera-dock/recordings/` to `C:\Users\xbox\Dropbox\Microspheres\Xenon\XSphere_DAQ_recordings\` under the same names. Scripts that open those recordings by path (the labbook `make_figures.py`, `scan_*_1104.py`, `labbook_20261104/*`) need the new folder.

## 2026-11-05 (11:42) — LN2 keeper: a deadline at any time of day

- `runs/ln2_keeper.sh` only stopped at a morning deadline (it tested `now >= DEADLINE && now < 1200`); with an afternoon deadline it would have restarted forever. It now fixes the deadline as a clock time when it starts (the next HHMM, today or tomorrow) and computes each run's minutes from that.
- Siddhant logged on (~11:40) for pump-on-sphere attempts and asked to return to the hold. The operator renewed the heater and LN2 arms at 11:40 (to 19:40). The keeper restarted on setting A at 11:42 with `none 1930`. The cube had gone 52 min without LN2 (10:50-11:42; tree 158 K, Setra #4 1156 mbar rising 1.2 mbar/min).

## 2026-11-05 (morning, to 08:50) — The laser card gets a sine, with no step (code only, not live yet)

**Why.** Lucas wants the generator's own sine on the laser. A reserved CH1 changed shape only with its output off, and
off puts MOD IN at 0 V, the 1.0 A dial. At 1.9 A that is two ~0.9 A steps. He asked for the dip to go. The driver
side is in `xsphere-rigol-dg1022z`'s log.

**Here.**
- Dashboard *Laser power* (DG1022Z) card: a row with ± amplitude (A, peak), Hz, **sine** and **stop**.
  - Sine needs the controls enabled; stop never does.
  - The current box locks while a sine runs.
  - The readout shows ±mA, Hz and the 1.800–2.000 A swing.
- `.claude/launch.json`: `daq-sim-wfg` (port 8040) is a fully simulated DG1022Z and scope. `daq-wfg` would reach for
  the real generator.
- Checked in that simulated panel: sine and stop from the card. Parent suite 205 passed, 1 skipped.

**Not live.** The running panel (PID 17640, since 11-04 02:00) still has the old code. Going live needs:
1. A panel restart. It parks the laser dark and brings it back locked at 1.0 A, and AI access needs re-arming.
2. Then `xsphere-rigol-dg1022z/tools/live_sine_scope_check.py`, first at a dark 0.5 A. It records input D (the MOD IN
   tee) at 1 MS/s across start, retune and stop.

Use the sine at 1.9 A only after that measurement is clean.

## 2026-11-05 (morning) — Three bench skills as scripts and one cell model

**Why.** Lucas: the AI has three skills, learned under one set of conditions:
- a misting film with a steady pressure;
- three phases held;
- spheres grown large.

He asked for them to cost less computation (scripts) and to come with their limits, including how they carry over
when the conditions change ("fewer moles of xenon ... changes the temperature for the optimal layer").

**New.**
- `xsphere_daq/xecell.py`: the cell as one model. While xenon is condensed, P is the saturation pressure of the
  coldest condensate, and the gas fills S = V_cold/T + V_warm/T_room (+1 L per open bottle).
  - `now`: the live cell, read-only. Gives the pressure and slope, the liquid's temperature, mmol condensed, the
    film verdict against today's band, and warnings.
  - `plan`: the cell as it is, with a bottle shut (its gas stranded), another inventory, and which valve
    settings suit which inventory.
  - `inventory`: n from an all-gas plateau.
  - `growth`: stall size and superheat.
  - Its rig numbers live in `xsphere_daq/cell_conditions.json`, each with its source and expiry.
- `xsphere_daq/nebcheck.py`: mist / drums / nothing from a burst record's stored camera scores, so no pictures are
  needed. Cameras are found by serial (IDS 0615 sees the nebulizer disc).
  - `day`: the timeline, plus the pressures where the film flooded and recovered.
  - `fire`: one bench burst, scored.
- `runs/evap_test.py`: a no-burst d^2 evaporation test with a robust slope, giving the superheat and the stall it
  sets.
- Skills `.claude/skills/xenon-film`, `triple-point-hold` and `grow-sphere`; the guide `docs/cell-model.md`;
  tests `tests/test_xecell.py` (10 pass).
- Two read-only agents gathered the history: every film point and inventory change since 10-15, and every
  triple-point hold.

**Findings.**
- **The film is a pressure band, with hysteresis.** 897 bursts from 11-05 were scored.
  - Mist scored a diffuse haze of 21-41 on IDS 0615; floods scored 0.5-1.3, with rings at 2.9-53 x noise.
  - Falling, the film misted down to Setra #4 true 1118. Rising after a flood, it drummed up to 1126, and mist was
    back by 1128-1130.
  - The flooding amount is ~14-16 mmol of liquid in the cell.
  - Across days the split sat between ~1105 and 1124 on Setra #4 true. Setra #1 raw - #4 true went from about +5
    (10-31) to about -6 (11-05), so the band is re-measured daily.
- **Inventory 143 +/- 6 mmol.** All-gas plateaus at Setra #4 true 1252-1273 (10-29 to 11-03), and the Scribe's
  139-144 after the 11-04 refill. With every valve open that is 8.7 mbar/mmol and ~7 mmol per K of liquid.
  - Now (08:28): 1134 mbar, ~13 +/- 11 mmol condensed.
  - The model gives the 10-31 split (1115) from the inventory alone.
- **Inventory ranges, from the model:**
  - every valve open: a film for 113-174 mmol;
  - one bottle shut: 78-117 mmol;
  - both shut: 44-60 mmol, but a warm-up is unsafe above 40.
  - With 20 mmol less (every valve open) the film moves to ~945 mbar, the liquid to 163.8 K and the bottom setpoint
    to ~165.3. Shutting both bottles at today's film strands 92 mmol in them, and a warm-up of the cube side would
    then reach 2.6 bar, over the burst disk.
- **The growth law.** In 413 burst pairs of policy A, each burst added a fixed volume (d^3 +17-25e3 um^3 at
  35-110 um), with 3 s and 5 s bursts alike.
  - Evaporation is heat conduction: 8k/(rho L) = 95 um^2/s per K, against ~100 measured (10-29).
  - Stall d* = 2 gain / (3 K tau) = 93 um, against the largest spheres of 85-110 um.
- **Pressure response.** Top and nozzle together move the pressure ~10-25 mbar per K (11-05 step 1), against
  ~57 mbar/K for the bottom (10-31).
- **Sizer noise.** The close-up sizer can flip between two readings of one sphere (99 / 87 um at 04:55), so a 60 s
  evaporation test pins K only to about +/-10 um^2/s. Robust re-fits gave -20 for step 1 and -56 for step 1b.
- **Untouched.** `runs/ln2_keeper.sh` has its `--hi 146` hard-coded but runs the hold now (to 10:50), so it was not
  edited: bash reads scripts as it runs them.

## 2026-11-05 (03:31) — MOD IN works: a ±0.1 A sine shows on both QPDs

**What ran.** Lucas asked for a ±0.1 A sine on the laser. It went from 03:31:04 to 03:31:35: 1.9 A ± 0.1 A at 0.5 Hz, for 30 s.
- It was played by stepping `/wfg/api/laser/current` every 0.1 s, so CH1 stayed on DC inside its reservation and the card's slew limit smoothed the staircase.
- Before: the control session was told (its grow run images the droplet with this beam), and AI access was on.
- After: back to 1.9 A DC, laser controls locked (`disable`).
- Script and log: the session scratchpad, `laser_sine.py` and `laser_sine_log.json`.

**Result.** MOD IN is cabled and works: the K-Cube sums follow the current.
- The DG1022Z readback reached 1.8–2.0 A (8.0–10.0 V).
- QPD sums, as a lock-in at 0.5 Hz:

| QPD | Mean sum | Swing at 0.5 Hz | Off-frequency floor |
|---|---|---|---|
| New (69254645) | 0.419 | ±0.039 (9.4 %) | 0.002 |
| Original (69254669) | 0.230 | ±0.023 (10 %) | 0.005 |

- The original QPD also wanders slowly with the grow run.
- The QPDs lag the readback by only ~0.02–0.05 s. The DG822-era note had the QPD landing 2.3–2.6 s after the POST.

**Limit.** This path reaches about 2 Hz. A faster sine needs the instrument's own SIN, but the reservation only changes a shape with the output OFF, and OFF puts MOD IN at 0 V, the 1.0 A dial. That means two ~0.9 A steps at 1.9 A. The options are a code change (a checked DC→SIN handover with the output on) or a dial change. Not done.

## 2026-11-04 (01:00–01:30) — The launcher turns the DG1022Z on; a hung Kinesis forces a reboot

**`/wfg` said Not Found, then "disabled".** The panel that had run since 11-03
00:20 predated the DG1022Z work. The rail is a static file read fresh from
disk, so it showed the new *Waveforms DG1022Z* entry while the old process had
no route behind it. Lucas restarted at 01:04, onto the new code (tests: 187 + 1
skipped parent, 151 dock), but `launch_daq.bat` never passed `--wfg`, whose
default is `off`. **`launch_daq.bat` now sets `WFG=auto` and passes
`--wfg %WFG%`.** It was edited only after a clean `POST /shutdown` (nothing
recording), with the old launcher's cmd closed and 8 s without a respawn
(the 10-26 trap).

**The stub page no longer sends people to pip** for a subsystem switched off at
launch. "disabled with --X off" now says to turn it on in `launch_daq.bat`.
Other reasons keep "install the missing dependency".

**Kinesis would not die.** The new `/kcube` found both KPA101s "in use by
another program": Kinesis (PID 10316, open since 10-23). Lucas ended it, and so
did I. It reported exited but kept one thread stuck in the FTDI driver, with
1095 handles, and D2XX still listed both cubes as open.
`pnputil /restart-device` on 69254645 was refused ("pending system reboot to
complete a previous operation"). That device now carries DN_NEED_RESTART, set
either by that attempt or by the hung close. Hubs were not restarted: 69254669's
hub shares a root hub with a Zelux. A physical replug or a reboot frees the
cubes; Lucas chose the reboot. The control AI's overnight LN2 thermostat
(runs/tree_thermo.py and friends) runs on this PC, so the control session and
the Scribe were told before the panel went down. Lucas: the Pi's slow control
runs the cryostat through it.

**Next launch** brings up `/wfg` (DG1022Z) and `/kcube`. The cubes still need
their first read-only connect: which serial is which QPD, the sum scale, and
the X sign. The DG1022Z's CH1 still goes to scope input D. Still open: the
laser endpoints under `/wfg/api/laser/*` are ungated.

## 2026-11-03 (late) — The KPA101 K-Cubes join the panel (`/kcube`)

Lucas added a second QPD with its own KPA101 K-Cube; the new QPD is on scope **A/B/C**
(sum/X/Y), the original on **F/G/H**. Both cubes (69254645, 69254669) now have a driver
in a new repo, [`thorlabs-kpa101`](../thorlabs-kpa101/docs/session-log.md) (git-initialised;
**not committed, no GitHub repo, not a submodule yet**: Lucas's call). It follows the
SIMPLE K-Cube driver's layers, but speaks APT over `ftd2xx` rather than pylablib. pylablib
would have pulled in pyserial, which silently moves the chopper's driver off its Win32
backend. `ftd2xx` 1.3.8 is the only package installed.

What matters at panel level:

- **`--kcube SPEC`** (`auto` default on the command line, `sim`, `off`, or serials
  separated by commas) mounts `/kcube`, one card per cube; `create_panel` defaults to
  `off`, so no test can take the real cubes. Rail entry "K-Cube KPA101", last in
  Subsystems.
- **Connecting only reads** (`_kcube_connect`), and **shutdown only releases**
  (`_kcube_release`): a KPA101 runs its loop standalone, so unlike the chopper there is no
  safe stop. Every cube is left in the mode it was in.
- Settings (mode, PID and filters, output limits, open-loop demand) sit behind a per-cube
  lock that closes itself after 10 min. Opening it, and every write, need the operator key,
  the laser card's rule.

**Not yet on hardware:** the Kinesis GUI held both cubes all evening, so nothing has been
read from them by this code. Kinesis's own log says 69254669 is KPA101 fw 2.0.3, HW v3, in
use since 10-13, and that 69254645 was first plugged in today at 16:42, so it is probably
the new QPD. It also shows that **Kinesis pushes its saved settings into a cube whenever it
connects**. 195 passed + 1 skipped in the parent (+8 in `tests/test_panel_kcube.py`); 105
passed + 4 skipped in the new repo.

## 2026-11-03 (later) — CH1 is reserved before the laser goes back on MOD IN

The DG1022Z gap from this morning's entry, closed. Detail is in
[`xsphere-rigol-dg1022z/docs/session-log.md`](../xsphere-rigol-dg1022z/docs/session-log.md);
what matters at panel level:

**The waveform page and the laser card are two doors into one CH1.** The laser
view's enable lock, slew limit and guard rails bind only callers that go
through it — Apply on `/wfg` uploads an arbitrary buffer at up to 20 Vpp onto
the same channel. The envelope now lives in the instrument session underneath
both, so a refusal happens at the driver and comes back **409** with text that
says what to change.

**`_wfg_safe_stop` was undoing its own work.** It parked the laser dark and
still driving, then released the session, whose `park()` switched the output
OFF — and a stopped MOD IN reads 0 V, the front-panel dial current. Shutting
the panel down would have turned the laser on. Verified fixed through that
exact function on hardware: **DC −10.000 V, output ON**; CH2 parks off as
before.

**`_wfg_connect` no longer pulses the channel.** It adopts a channel already
driving DC inside the envelope rather than switching it off and back on, so
restarting the panel under a running laser disturbs nothing. Seen working
after a hard-killed process left CH1 at +3.00 V.

A guard rail typed on the laser page now re-reserves the channel, so 1.5 A
moves the instrument's ceiling to +5 V. Ramp unchanged at 14.4–15.8 V/s.
45 tests in the submodule, 187 + 1 skipped in the parent.

**Still true:** CH1 goes to PicoScope input D. Nothing here reaches the laser
until the cable moves.

## 2026-11-02 — The optical chopper (Thorlabs MC2000B) joins the panel (`/chopper`)

Lucas connected an MC2000B by USB (FTDI, COM9; firmware 4.16; blade MC1F10HP) and cabled it:
**EXT REF IN ← DG822 CH2**, **REF OUT → PicoScope input E**. Its driver is a new submodule,
[`thorlabs-mc2000b`](../thorlabs-mc2000b/docs/session-log.md) (Moore-Lab, public, `1554cb9`,
registered here in `4678c62`); the generator's CH2 reservation is in
[`xsphere-rigol-dg822`'s log](../xsphere-rigol-dg822/docs/session-log.md). This entry is the
parent's side.

- **`xsphere_daq/chopper_link.py`**: the wiring (overridable by a "chopper" block in
  experiment.json; refuses the nebulizer's channel), CH2 reserved to **0-5 V EMF into High-Z**
  whenever the generator is here — with `--chopper off` too, the cable being there either way —
  `RigolReference` (the chopper page's CH2 hook: set up with the output off, only frequency
  retuned live, refused while a burst holds the rig), one chopper snapshot refreshed off the
  request path (records, rig_status and DAQ files read it, never the serial port), a periodic
  CH2 re-read so the reservation's watchdog runs with no page open, and the simulators cabled
  the same way.
- **panel.py**: `--chopper auto|sim|off|COMn` (CLI default auto; `create_panel` default off, so
  no test can take the real COM9), mounted at `/chopper`, opened after the scope, **blade
  stopped at shutdown** after the generator's outputs-off (`_chopper_safe_stop` says why), a
  connect that retries a briefly busy port, and every PicoScope DAQ file given a `Chopper`
  module (`daq.extra_modules`, an uncommitted hook in picoscope-4824a).
- **Records**: `conditions()["chopper"]` and `shot._lean`, so every shot and run record carries
  it; one guarded `Chopper:` line in agent_mcp's rig_status.
- **Shell and dashboard**: a "Chopper MC2000B" rail entry (last, ◐); a dashboard card
  (run/stop, frequency, reference mode locked while running, REF OUT, and in an EXT mode the
  CH2 reference). Checked in the browser on the simulators: EXT-INNER, CH2 to 300 Hz, the
  simulated chopper LOCKED with REF OUT 300 Hz.
- `tests/test_hw_loopback.py` now refuses CH2 and input E (they are the chopper's) and never
  allows CH1; docs/system-model.md §5.4 (the AI reads it), README, requirements.txt,
  docs/ai-handoff/control/api.md, and `--chopper` in every local launch config.
- `tests/test_panel_chopper.py` (13); parent suite 158 passed before the laser work landed.

**On the chopper itself (approved by Lucas):** read-only checks, then spin tests through the
driver — lock in 11.5 s at 100 Hz, relock in 7.8 s after a retune, every setting restored. An
earlier raw probe of mine sent `enable=2` expecting an error: any nonzero value enables, and the
blade ran ~1 min at 258 Hz (15:16-15:17) before `enable=0`. That is why the driver sends only
0/1.

**The live panel's generator session is stale since 16:26.** DG8A262801366 re-arrived on USB at
16:26:32 (PnP LastArrivalDate), long after the panel (PID 23348, 10-28) opened it. Since then
its writes are refused (`instrument refused OUTPut2 OFF`, twice) while its reads fail silently,
so /rigol/api/state, the nebulizer state and readiness's "generator connected" show the last
values from before 16:26. AI bursts were armed at the time. The CH2 → chopper external-sync test
stopped there, before writing anything. A reconnect needs the explicit resource (two DG822s
are on the bus now): not done, Lucas's call. A stray request of mine also posted CH1 output OFF
while checking this (no burst was running, CH1 was off: no effect; it should not have been sent).

**Not yet done:** the external-sync bench test (CH2 square into EXT REF IN, lock, REF OUT on E,
what the blade does when CH2 goes off); the live panel's restart, which brings `/chopper` in; the
Rigol checks the reservation cannot make itself (VOLT:UNIT?, COUP?, TRACK?, COUNter?, VOLLimit;
xsphere-rigol-dg822 DESIGN §7). The panel wiring is uncommitted, in files shared with the laser
and roster work.

---

## 2026-11-03 — The laser's generator is now a DG1022Z, with arbitrary waveforms

Lucas replaced the DG822 that drove the Mephisto's current modulation input
with a **DG1022Z** (`DG1ZA262302976`, USB PID 0x0642 — the DG800 series is
0x0643). The old laser DG822 (DG8A253704064) is off the bus, which also means
the existing `/laser` subsystem had been reporting **stale state from an absent
instrument** — it claimed 1.95 A. Harmless, since the laser is not connected to
anything at the moment, but it was lying.

**New submodule** `xsphere-rigol-dg1022z`, mounted at `/wfg`, with its own
log — the instrument-level findings (8192-point buffer, ASCII upload wedges it,
levels clamp silently, `:VOLT:OFFS` is 13.9× faster than `:APPL:DC` for ramps)
are recorded there, not here.

**Closed-loop proof**, CH1 driving and PicoScope input D measuring through the
panel's own scope API, which is the arrangement Lucas asked for:

| | |
|---|---|
| DC −10…+10 V | max error **6–8 mV** across runs, fit slope 1.0004 |
| sine, 1–8 Vpp, 100 Hz–20 kHz | RMS within **0.13%**, frequency within **5 ppm** |
| Dirac comb, 10 tones ×100 Hz | tones on 100…1000 Hz to **0.004 Hz**, RMS **100.1%** of predicted |
| white noise, 2 kHz brick wall | band edge **2002 Hz**, RMS **100.1%**, **59 dB** stop-band rejection |

**These are the corrected figures.** The first pass had arbitrary playback
running **1.22× fast** — in its default `FREQ` arb mode the DG1022Z derives the
sample rate from a fixed 10,000-point buffer whatever was uploaded. The Scribe
caught it reading the figure for the lab book; my own tone check used a ±75 Hz
window and missed it, and RMS is frequency-blind so every agreement figure
survived the bug untouched. Fixed by driving `:FUNC:ARB:SRATe` directly, with a
regression test. The submodule's log has the full account.

Driven from the web page rather than a script, the comb measured **100.1%** of
what the page predicted. Figure:
`xsphere-rigol-dg1022z/docs/closed-loop-verification.png`.

The Monte Carlo over comb phases took crest factor 3.397 → **1.641**, i.e.
**RMS ×1.887** — nearly double the output power at the same peak. C1/C2
continuity across the buffer wrap is guaranteed by construction (every tone an
integer harmonic of the fundamental) rather than optimised towards, and
measured by a seam metric rather than asserted.

**Panel.** `--wfg SPEC` (default `off`) mounts `/wfg`; `auto` means the serial
`DG1ZA262302976`, never first-found — there are three Rigol generators on the
bench now. `_wfg_connect` claims CH1 at **0 V**, which is what MOD IN already
reads with the output off, so bringing the DAQ up disturbs nothing;
`_wfg_safe_stop` parks it at −10 V with the output **still driving**, the same
asymmetry the DG822 laser channel has and for the same reason.

**Dashboard.** The *Laser power* card now reads the DG1022Z and talks amps
(0.1 A/V into MOD IN, added to the 1.000 A dial): 1.5 A → +5.00 V, 1.75 A →
+7.50 V, verified on the hardware. Same gas-valve-style enable lock, same
ungated OFF. The old DG822 laser card is no longer created — a second,
permanently-unavailable "Laser power" card is noise; its page stays at `/laser`
in case that generator returns. The card reports the *achievable* ramp rate
(~16 V/s, set by the 0.5 V step cap over the observed step period) rather than
claiming the 20 V/s setting.

**Rail.** A *Waveforms DG1022Z* entry alongside Laser power.

187 parent tests pass; 18 in the new submodule.

**Open:** the DG822's instrument-level channel reservation has no equivalent on
the DG1022Z yet. While CH1 goes to the scope rather than to MOD IN that is
tolerable; it should be closed before the laser is cabled back up.
*(Closed the same day — see the entry above.)*

## 2026-11-02 — Laser: graceful startup, an Enable lock, guard rails, and one arm for both

Four changes Lucas asked for after the first cut, all simulator-tested; full suite 187 passed.

- **Graceful startup.** `_laser_connect` now calls `prepare(target_v=0.0)`: the channel is claimed at **0 V**, which is what MOD IN already reads with the output off, so switch-on is not a step and a running laser is not disturbed by a DAQ restart. `prepare()` itself was reordered to come up neutral and *ramp* to its resting level rather than applying it before switch-on — applying −10 V first made the instant of switch-on a 1 A step down, exactly what the manual's soft-start exists to avoid.
- **An Enable lock**, the twin of the gas valves' `pneumatic_control_enabled`, on both the laser page and the dashboard card. Locked by default on every panel start; while locked **no** level can be commanded (not even a lower one). It does not expire — an unlock that lapses mid-adjustment is its own hazard — and locking again deliberately does **not** move the laser. This replaces the earlier narrower "arm to raise": one deliberate unlock, rather than two overlapping gates. `Laser OFF` remains gated by nothing whatsoever.
- **Operator guard rails** (min/max amps, laser page). The ceiling is pushed into the DG822 channel reservation's `vmax`, so the instrument session enforces it as well as the arithmetic here, and a ceiling set below the present level ramps the laser down immediately. The floor is software-only on purpose: a floor that reached the reservation would clamp the off level away and the laser could not be turned off. `off()` ignores both rails.
- **One arm covers the nebulizer and the laser.** The laser's mutating routes take the operator key and judge operator-vs-AI with `experiment.app.state.is_operator` (newly published for exactly this); a caller without the key is allowed only while `bench.arming()` says AI access is on — the dashboard's single button. Arming lets the AI *use* a laser the operator has enabled; enabling, the rails, the slew rate and the dial reading are operator-key-only, because a lock the AI can open is not a lock.

A bug the tests caught and that is worth keeping caught: the bring-up ramp was initially refused by its own Enable gate, since a panel correctly comes up locked. System-chosen resting levels now bypass the gate (`_off=True`); only operator/AI commands are subject to it. Also fixed: refusals on the laser page were being overwritten by the 500 ms poll before they could be read, so the laser looked like it had silently ignored you.

## 2026-11-02 — The Mephisto's pump current on a second DG822 (`/laser`)

A second DG822 (**DG8A253704064**, the nebulizer's is DG8A262801366) drives the
InnoLight Mephisto's rear-panel **"Current Laser Diode" MOD IN**: ±10 V at
**0.1 A/V**, bandwidth ~5 kHz [manual §5.2], **added to** the front-panel 10-turn
Injection Current dial. With the dial at 1.000 A: −10 V = 0 A, 0 V = 1.0 A,
+10 V = 2.0 A (the software cap). Both generators were identified on the bus by
read-only query before anything was written; neither was driven.

**Zero volts is not off — it is half power, and that shapes everything.** An output
that stops (switched off, generator rebooted, USB pulled, panel shut down) puts MOD
IN at 0 V, which is the dial: the laser *comes on* at 1.0 A. The only generator
state meaning "laser off" is **output enabled, holding −10 V**. So:
- CH1 is reserved with `dc_level=True, on_violation="restore_dc"`, so the watchdog
  restores the level instead of switching the output off (see the submodule's log);
- `panel._laser_safe_stop` ramps to −10 V and releases VISA with the output **still
  driving** — the deliberate opposite of `_rigol_safe_stop`'s outputs-off;
- `launch_daq.bat` says so, because a generator still outputting after shutdown
  would otherwise read as something left running by mistake.
The laser's own OFF button and its interlock remain the only true off; nothing here
replaces them.

**Slew limiting.** The manual's own soft-start exists because "a rapid increase of
the injection current has to be avoided" (limited heat conductivity in the diode
heatsink) [§3.3]; it gives no number. Agreed with Lucas: **20 V/s = 2 A/s**, a full
swing in ~1 s. No single step exceeds 0.5 V (50 mA), so a slow SCPI write lengthens
the ramp instead of turning it into a step. **Measured on the simulator and against
the real generator's write cadence: writes land ~25 ms apart, so ~20 V/s is also
about the fastest this DG822 sustains smoothly** — 100 V/s would have degraded to
roughly the same rate with 4× coarser steps. The page reports the achievable rate
when the setting exceeds it.

**Arming.** Raising current requires arming (expires, default 120 s); lowering and
off never do, so a mis-click cannot add light.

**The dial is not readable** — a potentiometer with no readback, so every current
shown is "commanded volts + a number the operator typed", and the 2.0 A cap moves
with it. The manual's diagnostics **pin 2 gives actual injection current at 1 V/A**;
cabling that to the PicoScope is the only independent check. Not yet done.

**`--rigol auto` no longer discovers.** Two identical DG822s are on the bus and a
nebulizer burst on a pump-current input is unrecoverable, so `auto` takes
DG8A262801366 by serial and **refuses** rather than falling back to the laser's
(`panel._pick_generator` → `_NO_SAFE_GENERATOR`).

New: `xsphere_daq/laser_link.py` (policy: conversion, slew, arming, fail-state),
`xsphere_daq/laserpanel.py` (`/laser`, with the second generator's ordinary DG822
page nested at `/laser/generator`), `static/laser.{html,css,js}`, a "Laser power"
dashboard card (amps in, Enter to ramp; OFF never gated), a rail entry, and
`tests/test_panel_laser.py` (19 tests). Panel takes `--laser SPEC`, default **off**.
Full suite 177 passed. **Exercised against the simulator only — the real second
generator has not been driven.**

**Note on `launch_daq.bat`:** it was edited while a panel launched from it was
running (cmd PID 20384). The edit was reverted and re-applied, and CRLF endings
restored, but the byte layout has changed under the running `cmd`, so a respawn on
shutdown is possible — see the standing note about checking for respawn before
relaunching.

## 2026-11-03 — A new lab-book day: re-cool for trapping

- **12:43, Lucas:** "we are going to start trapping soon. I have rearmed. Please prepare for nebulizing."
  Heaters and LN2 armed 12:43:48-49 to 20:43:48-49 (control page); pneumatic not armed.
- **The state at 12:43:** all gas. Setra #4 1256.8 mbar true (last night's no-liquid plateau was ~1260),
  walls top 171.9 / bottom 173.2 / nozzle 170.6 K, heaters at 0 %, setpoints 170.0 / 168.3 / 170.75. Tree 159.9 K,
  well below last night's 176 K, so someone ran LN2 this morning; the supply is no longer dry.
- **12:44:05: the hold restarted**, setting A, 14 blocks of 30 min to about 19:50 (runs/hold_a_20261103.log,
  tree_thermo_20261103.log, wobble_ab_20261103.csv from block 4). 2 s logger from 12:44:03 for 600 min
  (runs/hold_20261103.csv).
  - Pulse 1, 12:44:25-12:49:50 (327 s): the tree rose 160.0 → 162.45 K (warm line), then turned: LN2 is flowing.
- Scatter stills again (scratch d1103/watch, 8 h) for the sphere check; settle watcher (recondense_watch.py) on
  this run's hold output (its first launch tripped on last night's "refused" line in the shared thermostat log).
- **The laser path changed this morning:** the DG822 that drove MOD IN was replaced by a DG1022Z (`/wfg`; see
  "The laser's generator is now a DG1022Z" above). `/laser` now reports stale state (it still says 1.95 A, locked).
  At 12:51 the scatter stills were dark in the trap ROI (95th percentile 1 DN, against 138 at 1.95 A last night):
  the beam is off or low, so the sphere check cannot see a sphere until it is back near 1.95 A.
- **14:28:54: settled** (recondense_watch): walls within 0.21 K of setpoint, Setra #4 1126.5 mbar true. The fall,
  1256 → 1121 mbar (13:10-13:35), is about 15 mmol condensed.
- **~14:2x, Lucas:** "I am going to allow another session to use the AI controls. Please ensure that things are
  well enough documented (a task for the scribe) so that I can open this directory with another session and they
  can read and learn what to do."
  - Copied my scratch scripts into `runs/` (gitignored, main checkout only): impulse_cycles.py, disk_check.py,
    gate.py, watch_stills.py, recondense_watch.py, flat_watch.py, wait_mist_window.py, blob_track.py, life_fit.py,
    score.sh, neb_on_wait.py, wait_rearm.py, impulse_qpd_view.py, impulse_steps.py. Outputs now go to
    runs/impulse/ and runs/sphere_watch/; the scope folder is impulse_<date>; the viewers subtract the capture
    length from `Time` (it is the capture END). Last night's command/laser logs are in runs/impulse/.
  - The stills recorder now runs from runs/ (runs/sphere_watch/, 8 h from ~14:30).
  - **impulse_cycles.py still drives the old `/laser` (DG822) API**; it needs porting to the DG1022Z before the
    next impulse run.
  - Briefed the Scribe to update docs/ai-handoff/ (README, control/status, procedures, api, lessons, the memory
    copies, a script index). Done by the Scribe; nothing committed. (Its correction: CH1's reservation on the
    DG1022Z was closed later on 11-03.)
  - **Gap found:** the DG1022Z's `/wfg/api/laser/*` routes (enable, disable, current, off, config with rails and
    slew) check neither the operator key nor AI access (rigol_dg1022z/webapp.py 332-360). The DG822 `/laser` page
    gated enable/rails/slew by the operator key and current by AI access. Flagged to Lucas; the handoff docs give
    the AI the rule by hand.
- **~14:53, Lucas: "Hand it over"** (the LN2 hold, to the new control session when it starts). No new session yet,
  so the hold keeps running here. When the new session messages "AI control", I stop the hold right after a
  confirmed close and send it the last close, the next block number and the state; it restarts with
  `--last-close` and tees into a new hold_a_YYYYMMDD_HHMM.log. State at 14:53: last pulse 14:44:03-14:46:08 (closed
  on the level probe), block 8 from 14:46:12, tree 145.05 K, Setra #4 1126.8 mbar, XV3 closed.
- **16:50:34: the hold stopped on a network timeout.** Block 12's pulse 1 opened 16:47:55; at 16:49:54 the
  thermostat closed on the level probe (0.841 V), the close call to aicontrol timed out ("closing on exit: stopped:
  TimeoutError"), and the keeper stopped after block 12. XV3 read closed from 16:49:56 (2 s log; Pi desired 0 /
  state 0), so the close landed (or the PLC closed it on the full vessel).
  - At 16:51 aicontrol answered in 0.2 s (`aic.py control`): arms still on to 20:43:48. No new control session yet.
  - **16:51:08: restarted** (blocks 13-18, `--last-close 16:49:56`, first pulse after 2.8 min), teed into a new file
    `runs/hold_a_20261103_1651.log`; blocks end about 20:00.
- **19:51:23: the hold ended on schedule** (blocks 13-18 done). Last pulse 19:41:39-19:43:37, closed on the level
  probe (0.854 V), close confirmed. At 19:51: XV3 closed, tree 145.95 K, Setra #4 1125.2 mbar true. The arms expire
  20:43:48-49; no new control session has appeared, so nothing was handed over. Without pulses the liquid should
  last until about 21:50 (~130 min after the last close).
- **~21:55: the liquid is gone** (no word from Lucas on the night; the arms lapsed at 20:43). Setra #4 (true):
  1125 (19:50) → 1186 (21:00) → 1254 (21:30) → 1261.7 (21:50), then 1263.05-1263.5 from 22:00 to 22:20 (≤0.02
  mbar/min) while the walls warmed 171.9 → 173.5 K. About 132 min after the last close (19:43:37), as before.
  The Scribe's check: a false pause at ~21:30 (5-min slope −0.2 at 1254), then a re-rise at up to 0.73 mbar/min to
  1262 by 21:50; the ≤0.1 mbar/min-for-10-min rule is met from about 22:00.
- **~22:45, Lucas: "Re-arm for the night"**, and he armed heaters and LN2 at 22:58:41-42 (to 06:58:41-42).
  - At 22:57 the cube was warm and all gas: walls 174.9-176.3 K, tree 172.0 K, Setra #4 1266.4 mbar true.
  - 22:58:57: the night hold started (blocks 19-32, setting A, last close 19:43:37), teed into
    `runs/hold_a_20261103_2259.log`; blocks end about 06:00-06:10. First pulse opened 22:59:18.
  - 2 s logger from 22:58:55 for 480 min: `runs/hold_20261103_night.csv`. Settle watcher on the new tee file.
  - Pulse 1 22:59:18-23:04:52 (334 s, the tree turned, close confirmed). **~23:06:13: XV3 opened by hand** (first open row 23:06:14 in the 2 s log; not
    aicontrol: its last action is my 23:04:53 close; no other control session). The thermostat stopped as designed
    ("XV3 open but not by this loop: leaving it to the operator") after block 19, 23:06:14.
  - I stay off the valve. `runs/wait_xv3_closed.py` (new, read-only) waits for XV3 to stay closed 5 min; then I
    resume the hold from that close, since Lucas armed for a night hold.
- **23:08, Lucas: "I am out of credits so I need to switch to a new account. We will pause here."**
  - Stopped the resume waiter, so nothing restarts on its own. **XV3 was still OPEN at 23:08:09** (by hand; Pi
    desired 1 / state 1); arms on to 06:58:41-42; walls 176.0-176.9 K, tree 170.2 K, Setra #4 1268.2 mbar, probe
    0.854 V. No AI loop drives anything. The read-only night logger may keep running.
  - Refreshed docs/ai-handoff/memory/ from the live memory folder; added a "Latest" block at the top of
    docs/ai-handoff/control/status.md for the next session.
  The scatter stills stopped at ~22:29 (8 h); the 2 s logger runs to ~22:44.
- **23:1x: a new control session on Lucas's new account** (this conversation, resumed). It read this log and
  `docs/ai-handoff/`. No outgoing "AI control" session was live, so there was nobody to hand over from. The Scribe is
  up on the new account.
  - 23:11:43: XV3 still open from Lucas's hand fill (probe 1.62 V and rising, tree 163.15 K). Walls 176.0-177.1 K,
    Setra #4 1268.2 mbar true, heaters 0 % at his setpoints. Arms heaters + LN2 to 06:58:41-42.
  - **XV3 closed at 23:11:45** (2 s log), not by the AI, and stayed closed. The probe read 1.63 V at the close, short
    of a full vessel's ~2.30 V, so it may have been Lucas by hand rather than the PLC (the Scribe's check). By 23:25 the
    tree was at 124 K and Setra #4 at 1224 mbar true and falling: the fill is condensing xenon fast.
- **~23:26, Lucas: "Yes, resume"** (the night hold).
  - **23:26:54: hold restarted**: blocks 20-32 (13 × 30 min, setting A, his setpoints 170.0 / 168.3 / 170.75), with
    `--last-close 23:11:45` and the chamber guard on Setra #4 at 1050-1400 mbar true. Teed into
    `runs/hold_a_20261103_2327.log`; marks continue in `runs/wobble_ab_20261103.csv`. It ends about 06:00-06:10, at
    least 30 min before the arms expire.
  - No pulse until the tree's 60 s mean passes 146 K: it was 121 K at 23:26, after the fill.
  - The settle watcher reads the new tee file: `recondense_watch.py hold_20261103_night.csv
    hold_a_20261103_2327.log 2026-11-04T03:00`.
  - **The 2 s logger had died at 23:25:37** (PID 15116, started by the old session; most likely it went down with the
    old account's app). Found at 23:57; the hold doesn't depend on it, since it reads the Pi directly. Restarted from
    this session at 23:57, appending to the same `runs/hold_20261103_night.csv` (430 min, to about 07:07). **Gap in
    the 2 s log: 23:25:37-23:57:22.** Block 20 (23:26:54-23:56:56) ran no pulse: the tree was still under 146 K.
  - At 23:57: walls 170.6 / 168.2 / 171.5 K (setpoints 170.0 / 168.3 / 170.75), heaters 17-37 %, Setra #4
    1143.7 mbar true, tree 142.3 K.
  - Blocks 21-23 ran normally: 2, 3 and 3 pulses, every close confirmed. From 00:20 to 01:28 Setra #4 spanned 1119.4-1137.5 mbar
    true. The walls stayed within 0.6 K of setpoint except for seven brief excursions, about 2 min in all.
    The largest was the bottom, 1.07 K under for 12 s at 01:18, a minute after a pulse; three of the seven came
    between pulses (the Scribe's check of the 2 s log).
- **11-04 ~01:27: the DAQ PC is to be rebooted** (the DAQ developer session, at Lucas's request). The Thorlabs Kinesis
  app hung on exit and holds both KPA101 K-Cubes in the USB driver. The DAQ session also shut the panel (port 8000)
  down ahead of the reboot. Lucas: "the slow control control the cryostat": the Pi keeps the heaters going through it.
  - **01:28:3x: the hold stopped by me between pulses.** The last pulse (block 23's third) closed at 01:27:48,
    confirmed. Block 24 had started at 01:27:52 and could not open before 01:31:47 (4-min gap). I killed wobble_ab,
    thermo_keeper and tree_thermo together. **XV3 was closed after the stop** (01:28:36: Pi desired 0 / state 0).
    The marks file's last row is block 23; block 24 has no row.
  - The 2 s logger and the settle watcher stopped too (the settle watcher never reported "settled"; by the numbers
    above the cube was effectively settled from about 00:20).
  - **State at 01:28:36:** walls 169.9 / 168.1 / 170.8 K, Setra #4 1127.0 mbar true, tree 146.05 K, arms heaters + LN2
    to 06:58:41-42.
  - With no pulses the pressure should start to climb about 15-20 min after the last close (about 01:45). The liquid
    should last about 130 min, to about 03:35.
  - **To resume after the reboot**, from `runs/`: `wobble_ab.py --blocks A,... --block-start 24 --last-close <the last
    confirmed close, 01:27:48 unless another pulse ran> --p-lo 1050`, teed into a new `hold_a_20261104_HHMM.log`,
    with the last block ending by about 06:28. Also restart the 2 s logger into a new `hold_20261104_night.csv`.
- **11-04 02:02: back after the reboot** (Lucas: "okay were back"). Checks at 02:02:28: mqtt connected; XV3 closed
  (desired 0); no AI action since "LN2 cryostat closed" at 01:27:50 (the audit time; the thermostat log said 01:27:48);
  tree 154.15 K, probe 0.80 V (vessel empty); Setra #4 1140.6 mbar true (up from 1127.0 at 01:28, so the liquid is
  still there); walls 170.26 / 168.70 / 171.22 K on setpoints 170.0 / 168.3 / 170.75, PIDs live (pv_expr rtd2, not
  parked); interlocks OK; arms heaters + LN2 to 06:58:41; the panel at :8000 up.
  - **02:02:40: the 2 s logger restarted** into `runs/hold_20261104_night.csv` (gap 01:28:38 → 02:02:40).
  - **02:02:42: the hold resumed**, blocks 24-31 (8 × 30 min, the last ends about 06:03), `--last-close 01:27:50`,
    teed into `runs/hold_a_20261104_0203.log`; the marks still go to `wobble_ab_20261103.csv` and the thermostat log to
    `tree_thermo_20261103.log`. The gap was long past, so pulse #1 opened at once: **02:03:00**, confirmed.
  - The settle watcher (`recondense_watch.py`, deadline 05:00) and a trouble monitor on the hold log are running.
  - **02:16:54: a false "SETTLED".** The watcher fired at the pressure peak (Setra #4 about 1144.2 at 02:14, turning
    down), where the 10-min slope crosses zero, not on a plateau. The tree was still cooling (148 K). I told the Scribe not
    to use it and set the watcher to run again from about 02:42.
  - **After the reboot the hold cycles faster.** Block 24: 5 pulses; block 25 (02:33:47-03:03:48): 6. Before the reboot,
    blocks 21-23 had 2-3, each about 120 s and closed on the probe (0.84-0.87 V), with the tree's 60 s mean only just
    reaching 146.0 K about 10 min apart. Now each pulse opens as soon as the 4-min gap ends, with the tree's mean at
    146.2-150.5 K. Four of block 25's six closed on "tree turned" after only 14-62 s, and the other two closed on the
    probe after 90-96 s.
    - 2 s log, 00:30-01:28 vs 02:33-03:04: tree 144.7-147.5 vs 141.6-151.0 K; Setra #4 1119.4-1135.7 vs 1124.8-1142.4
      mbar true; bottom wall 167.2-169.1 vs 168.0-168.9 K.
    - My first reading (the cold mass still recovering from the 35 min gap) was wrong. **The cause is a jumpy tree
      RTD.** From about 02:15 the tree reading (`t_lnvessel_base`, PLC RTD4) jumps between about 148 and 144 K within a
      second, with XV3 open or closed. The Pi's own `/api/state` shows it on fresh timestamps (03:09: 148.15 → 144.35
      → 148.25 → 143.85 K), so it is the reading, not my logger. An Al tree cannot move 4 K in a second.
      - 2 s jumps of more than 2 K: none from 00:30-01:28 or 02:03-02:15; 8 % of samples 02:03-02:33, 16 % 02:33-03:09,
        in bursts (02:25-02:35, 02:50-03:10).
      - Most go down: 144 samples sit more than 1.5 K under the local median, 56 above. The level probe flickers at the
        same moments (0.79 ↔ 0.84 V).
      - The tree's close rule needs two samples 0.4 K under the peak, so a dip ends a pulse after 14-36 s, and a probe
        flicker can too. Little LN2 goes in, the tree is back over 146 K by the end of the 4-min gap, and the loop pulses
        every ~5 min.
      - Not harmful so far: Setra #4 1125-1142, the walls on setpoint. If the reading stuck low, the loop would stop
        cooling and the cube would warm slowly. If it stuck high, the loop would overcool until the 1050 mbar guard
        stopped it.
      - The cause at the rig is unknown: an intermittent lead on the 3-wire pill, frost, or something switched on
        around 02:15. I asked Lucas.
  - **03:07:46: a close refused** ("at most one command per 10 s"). Pulse 1 of block 26 opened at 03:07:40, and a probe
    flicker closed it after 8 s, too soon after the open. The loop's retry closed XV3 at 03:07:59, confirmed (open
    19 s in all). The settle watcher read the "refused" line as a stopped hold and exited. I narrowed its stop check
    to "open refused" and "CLOSE FAILED" and restarted it (deadline 05:30).
  - **03:16:25-03:18: a fast pressure dip, and the hold stopped on its low-pressure guard.** Setra #4 fell from about
    1135 (the fall began about 03:16:25; 1121.7 at 03:16:35 was already partway down) to 841.5 mbar true (03:17:27),
    above the 817.7 triple point. **The trap was the primary bottle:** XV2 (`valve_primary_xe`, the LN2 valve on the
    primary bottle's cryoflask) was open 03:15:49-03:17:24 in the panel's 5 s record (the Scribe's find). The bottom
    came as it closed. No AI command touched XV2 (`aic_writes.log`). The panel record is saved as
    `runs/labbook_20261101/data/slow_history_20261104_0320.json`. After the dip the pressure overshot to about 1156
    (03:18:28) and was back near 1133 by 03:20. Setra #1 and the
    primary bottle fell with it (919 → 889 and 872 → 842 mbar between 03:17:13 and 03:17:17). Then it came back:
    875 at 03:17:40 and 1117.4 at 03:18:04. The loop's pulse 3 of block 26 had opened at 03:16:37. At 1028.0 mbar
    true it stopped (guard 1050) and closed XV3 on exit at 03:16:57, confirmed. The settle watcher stopped with it.
    - A dip that recovers in about a minute is the pump-on-sphere signature (10-29), so this is taken as the
      operators' procedure, not a loss. I pushed Lucas "Is this you?" at 03:17. Lucas, about 03:19: "Yes, I tried to
      pump down a sphere". Pneumatics all open
      and the ballast valve closed throughout; vac_ghs 1.14 mbar as always.
    - **03:18:00: the hold restarted** with the guard lowered to **150 mbar** (as on 10-29, so it rides through
      dips): blocks 27-32, the last ends about 06:18; `--last-close 03:16:57`; teed into
      `runs/hold_a_20261104_0318.log`.
  - **03:32:40-03:33: everything pumped to a few mbar; the hold stopped and was not restarted.** Setra #4 held
    1145-1147 until 03:32:40, then fell: 332.1 (03:32:46), 102.2 (03:32:52; the 150 mbar guard stopped the loop with XV3
    already closed, last close 03:31:42), 29.7 (03:32:58), 2.45 mbar true (03:33:33). At 03:33:23-32: Setra #1 2.5 →
    1.1 mbar, the primary bottle line 2.6-2.8 mbar, XV2 (`valve_primary_xe`) open, the ballast pneumatic closed
    (`pneumatic_ballast` False; it read True at 03:17), the bottle and pump pneumatics open, vac_ghs 0.99 mbar. The
    walls were held at 168.2-170.6 K.
    - The sequence, from the panel's slow record (the Scribe; saved as
      `runs/labbook_20261101/data/slow_history_20261104_0334.json`): 03:30:58 the ballast pneumatic closed; 03:31:03
      the bottle pneumatic closed; 03:31:08 XV2 opened. The isolated primary bottle cooled from about 1095 to 2.2 mbar
      by 03:32:38, while the cube held 1143-1146. At 03:32:43-48 the bottle pneumatic reopened, and Setra #4 went
      1145.3 → 796.7 (03:32:42) → 102.2 → 2.45 (flat from 03:33:08). Setra #1 raw read 0.86 by 03:33:38, the bottle
      2.6-2.8: the system model's signature of a recovery into the bottle.
    - An earlier short XV2 opening, 03:20:22-52, dipped Setra #4 from 1133 to 1060.8 (03:20:54), back by 03:21:10. That
      was a second small pump-down; the 150 mbar guard rode through it.
    - The inventory is in the primary bottle. It is not lost. The cube holds no liquid, so there is nothing for the LN2 hold to keep. I left it stopped
      and asked Lucas whether this was intended.
  - **04:39 Lucas: a sphere is held at high vacuum.** "We have a sphere pumped down at high vacuum. Xenon is in the
    bottle and closed (beside the xenon crystal in the trap)." He asked for a 1 Hz timelapse on all cameras plus a
    1 min video of all cameras every 10 min, "until I tell you otherwise". At 04:42 the cube read 0.81 mbar, the walls
    134.2 / 136.0 / 120.9 K (top / bottom / nozzle), the PIDs at 0 %, the LN2 vessel base 96.5 K. The wide camera
    shows the sphere as a dark disk in the beam. The LN2 hold stays off.
    - **The disk is the limit.** C: had 12.2 GB free: the five 03:41-04:38 "high" recordings hold about 30 GB. At
      "high", one 1 min set of all five is ~0.5 GB (the 103 fps closeup ~400 MB of it). Full-size PNG stills of all
      five at 1 Hz are 3.4 GB/h, half-size 0.8 GB/h (measured 04:40). The recorder refuses below 5 GB free. Lucas is
      freeing space; until then the stills are half size and the videos "standard".
    - **04:42:20: `runs/cam_schedule.py --tag vacuum_sphere`** started. It uses the dock's own timelapse (PNG of the
      live view, 1 s, half size) into `xsphere-camera-dock/captures/timelapse_20261104_0442_vacuum_sphere/<role>_<camera>`
      and the dock's recorder (60 s limit) into `xsphere-camera-dock/recordings/`, video sets at 04:42:20 + n × 10 min.
      It restarts a stopped timelapse, skips a set below 5.5 GB free and stops the stills below 2.5 GB free. Its log:
      `runs/cam_schedule_20261104_0442_vacuum_sphere.log`. `python cam_schedule.py --stop` stops the timelapses.
      The first set (04:42:20) was 145 MB in all: closeup 104 MB with 6198 frames at 103 fps, the rest 5-18 MB. The two
      IDS cameras dropped 56 and 30 frames of ~1800, the Zelux cameras 4 and 0.
    - **04:47:55-58: switched to full-size stills and "high" videos** ("Yes, switch"; Lucas had freed space to 31-33 GB).
      The half-size run ended on its stop file at 04:47:55 (336 stills per camera, none missed). The new run,
      `cam_schedule.py --tag vacuum_sphere_full --resolution full --quality high --video-anchor 04:42:20`, started at
      04:47:58. So the stills have a 3 s gap. Its stills go to `captures/timelapse_20261104_0447_vacuum_sphere_full/`
      at ~3.1 GB/h. The video sets stay on the 04:42:20 + n × 10 min grid at ~0.5 GB each (~3.1 GB/h). Its log is
      `runs/cam_schedule_20261104_0447_vacuum_sphere_full.log`. `--video-anchor` is new; it keeps a restarted
      schedule on the old grid. The first high set (04:52:20) was 501 MB: closeup 389, wide 38, topdown 24,
      scatter 33, qpdview 17 MB. By 04:53 Lucas had freed C: to 54 GB.
    - **04:56:16: stills paused at Lucas's word** ("pause the timelapse and resume when i tell you"). By then each camera
      had 498 full-size stills, none missed. The videos keep their 10 min grid; the next set is due 05:02:20.
      `cam_schedule.py` now has a pause file: `runs/cam_schedule.pause` present stops the stills and keeps them
      stopped; removing it restarts them. `--folder` reuses a stills folder. The run restarted at 04:56:19 with the
      pause file present and `--folder captures/timelapse_20261104_0447_vacuum_sphere_full`, so resumed stills
      continue in the same folders. Log: `runs/cam_schedule_20261104_0456_vacuum_sphere_full.log`.
    - **04:57:06: stills resumed** ("okay, resume"), into the same folders; the gap is 04:56:16-04:57:06. No video set
      fell in the pause. C: 62 GB free.
    - **Who did the post-pump-down steps.** These come from the Scribe's slow record, and none were the AI's. Lucas
      (04:59): "yes, I set the setpoint and ln2 fills. We have a sphere in high vacuum so we are cooling the walls."
      So his steps were the heater setpoints to 4 K at 03:42:42 (outputs 0) and the XV3 fills, 03:42:13-03:48:29 and
      04:20:50-04:28:42, each to a full probe. The turbo step (vac_ghs 0.27 → ~4e-5 mbar at 04:02-04:03) is not yet
      attributed.
  - **07:02:40: the night's end.** The 2 s logger stopped on its 300 min limit. `runs/hold_20261104_night.csv` holds
    8884 rows, 02:02:40-07:02:38. The LN2 hold has not run since 03:32:52, and the heater and LN2 arms ran out at
    06:58:41. Only the camera schedule still runs, at Lucas's word.
    - By 07:00 each camera had ~7,160 full-size stills (none missed) and 12 video sets since 04:56. C: has 125 GB free.
    - The registers at 07:03:
      - Walls 101.2 / 101.1 / 96.4 K (top / bottom / nozzle cal), tree 91.05 K, top clamp 117 K. They are cooling as
        Lucas intends.
      - LN2 probe 1.80 V. XV3 closed. `valve_cryostat_auto_close` reads False, which the system model lists as on.
      - Setra #4 2.37 raw (its floor), Setra #1 0.75 mbar, vac_ghs 6.7e-6 mbar, the pump pneumatic open.
      - The ballast and bottle pneumatics closed. The primary bottle reads 522 mbar and rising: its cryoflask has been
        empty since XV2 closed at 03:37 (level 1.08 V, the empty baseline). The closed bottle is warming back towards
        the ~2.8 bar its full inventory gives at room temperature. This is expected, not a leak.
  - **12:27: the capture slowed at Lucas's word** ("we can reduce the data to a picture every minute and a 30 second
    video every 30 minutes"). The 1 Hz run stopped at 12:27:29 with 27,023 full-size stills on the closeup and wide and
    27,022 on the other three, none missed,
    and 45 one-minute video sets since 04:56, the last at 12:22:20. The new run started at 12:27:37 into the same
    folders (`captures/timelapse_20261104_0447_vacuum_sphere_full`):
    `cam_schedule.py --tag vacuum_sphere_slow --every 60 --video-every 1800 --video-s 30 --resolution full
    --quality high --video-anchor 04:42:20`. Videos stay on the 04:42:20 grid, now every 30 min; the first is due at
    12:42:20. Log: `runs/cam_schedule_20261104_1227_vacuum_sphere_slow.log`. C: had 103 GB free. The new rate is
    ~0.55 GB/h (stills ~50 MB/h, videos ~0.5 GB/h), which is about a week of room.
    - Video sets at 12:42:20 and 13:12:20 both finished: 30 s each, ~250 MB a set (closeup ~190 MB).
  - **13:33:08: stills paused at Lucas's word** ("pause the timelapse"). Each camera had 66 stills since 12:27:37,
    none missed. The pause file is `runs/cam_schedule.pause`. The videos keep their 30 min grid; the next set is
    due 13:42:20.
  - **13:38:55: videos paused too, at Lucas's word** ("Pause videos too"). The script has no video-only pause, so I
    stopped the scheduler with `runs/cam_schedule.stop` (exit 0). No set ran after 13:12:20.
    - At 13:38:41 high-quality recordings were running on the three Zelux cameras (closeup, wide, topdown). They were
      not the scheduler's, most likely started from the panel, and I left them running.
    - To resume: delete `runs/cam_schedule.pause`, then rerun the 12:27 command (same `--folder`, `--video-anchor
      04:42:20`); it removes the stop file itself.
  - **~13:59: the sphere lost; warming to trap again** (Lucas: "we lost the sphere, start warming up so we can trap
    again - I will open all the valves later, once the temperature has stabilized at our normal level"). The capture
    is over: no stills since 13:33, no scheduled videos since 13:12; the pause file is removed.
    - 13:58:41: Lucas armed heaters and LN2, to 21:58:41. Limits: setpoints 150-180 K, no step or rate limit.
    - **13:59:54: setpoints 4 K → his normal top 170.0, bottom 168.3, nozzle 170.75** (`aic.py set`, confirmed;
      setpoint_expr now constants, pv_expr rtd3/rtd2/rtd1). By 14:00:09 every heater was at 100 %, ~1.42 A each.
    - At the start: walls 95.3 / 95.7 / 90.7 K (top / bottom / nozzle PID PVs), tree 88.35 K, LN2 probe 0.94 V,
      XV3 shut. Setra #4 2.23 true (floor), vac_ghs 4.9e-3 mbar (7.8e-6 at 12:33). The pump pneumatic is open, the
      turbo at 1200 Hz, the bottle and ballast pneumatics closed, the primary bottle at 2255 mbar.
    - The heaters will sit at 100 % long past 5 min, so pid_saturated will drop the AI heater arm. The setpoints stay
      in the PLC; the arm only gates AI writes.
    - Watcher `runs/warmup_watch.py` (read-only) logs every 10 s to `runs/warmup_20261104.csv`. It exits when
      every wall is within 0.3 K of its setpoint for 10 min, or if a setpoint changes, a PID parks, or the data goes
      stale. Lucas opens the valves after that.
    - The heater arm dropped at 14:05:08 (pid_saturated on all three zones), as expected. The LN2 vessel ran dry at
      about 14:20; after that the tree warmed ~1.1 K/min.
    - 15:37:28: Lucas re-armed the heaters, to 23:37:28. At 15:39 the walls were on their setpoints (top 170.03,
      bottom 168.42, nozzle 171.04 K; outputs 18 / 0 / 8 %), the tree at 156.65 K, vac_ghs 0.051 mbar.
  - **15:39:47: the tree thermostat on XV3, at Lucas's word** ("Can you use the LN valve?"):
    `tree_thermo.py --hi 146 --drop 0.4 --gap 4 --max-open 6 --pulses 60 --minutes 360 --p-lo 0 --p-hi 1400
    --ride-interlock-disarms` (setting A; log `runs/tree_thermo_20261104.log`).
    - `--p-lo 0` because the cube is at vacuum with its xenon in the closed bottle: there is nothing to freeze, and
      the usual 1000 mbar floor would stop it at once. Once Lucas opens the valves the chamber rises into the usual
      range, and the 1400 mbar ceiling still applies.
    - 15:40:06: pulse 1 opened (tree 60 s mean 156.75 K), confirmed; the service's auto-close deadline is 16:00:06.
    - ~15:43, Lucas: "fill LN so you can hold the chamber". Asked which kind of fill; he chose the thermostat's
      pulses over a full fill to the probe (which would drop the tree to ~105 K and pull the walls below setpoint).
    - Pulses: #1 15:40:05-15:45:43 (337 s, warm line, closed on the tree turning at peak 159.25 K); #2
      15:49:50-15:51:28 and #3 15:56:32-15:58:20 (99 and 108 s, both closed on the probe rule at 0.841 V).
    - 16:00: tree 149.25 K; walls 169.92 / 168.45 / 170.29 K (top / bottom / nozzle), outputs 0 / 0 / 11 %. Since
      15:39 the walls have stayed in 169.55-170.71 / 168.11-169.19 / 170.27-171.10 K. vac_ghs 0.061 mbar.
    - ~16:02: the watcher's settle rule changed (the Scribe's point: the pulses move the walls ~0.5 K, so "always
      within 0.3 K for 10 min" may never hold). It is now "every wall's 10-min mean within 0.3 K of its setpoint,
      and no reading more than 1.0 K off" (`--band 1.0`). The last 10 min to 16:01:38: means −0.11 / +0.39 /
      −0.30 K (top / bottom / nozzle), worst 0.45 / 0.81 / 0.54 K.
  - **16:03: Siddhant filled the xenon back** ("im going to open valves and fill Xe soon keep an eye"; at 16:12 he
    said the messages from ~16:03 on were his, so these valve moves are Siddhant's, not Lucas's). Watched with
    `runs/fill_watch.py` (read-only, 2 s rows in `runs/fill_20261104.csv`, wakes on a valve change, a level or a step).
    - Just before: vac_ghs rose 0.06 → 0.32 mbar at ~16:01-16:02, with no logged valve change.
    - 16:03:08: the ballast pneumatic opened; by 16:03:11 the bottle pneumatic too. The pump pneumatic stayed open.
    - Setra #1 (the lines) jumped to 1679 mbar by 16:03:33, with the bottle falling 2268 → 1619; the chamber stayed at
      2 mbar until ~16:03:50 (the chamber valve, manual, opened then). vac_ghs read 1.1-1.3 mbar from 16:03:33.
    - By 16:04:15 everything had equalized near 610 mbar (chamber, Setra #1 and bottle within ~35 mbar). Then it
      kept rising: 51 then 29 mbar/min in the first two minutes, 4-5 mbar/min from 16:07, 705 mbar at 16:09.
      *(Corrected after the Scribe's check: I first wrote "~1 mbar/min by 16:08".)* Below the 817.7 triple point, so the
      condensate is solid: 705 mbar is solid xenon at about 159.5 K, ~8 K under the coldest wall RTD (bottom 167.9).
    - The thermostat's pulse #4 (16:03:37-16:05:19, 102 s, closed on the tree turning) fell during the fill; the
      tree went on to 143.15 K by 16:09. The walls held 169.1-169.9 / 167.7-168.2 / 170.2-170.4 K.
    - One 2 s row at 16:09:04 read the ballast pneumatic shut; the 5 s slow record shows it open throughout, so a
      blip or under 5 s (the Scribe's check; I first wrote "closed, open again by 16:09:29").
  - **16:09:57: the thermostat restarted with its usual 150 mbar floor** (`--p-lo 150`, otherwise unchanged,
    340 min). XV3 confirmed closed before the restart.
  - **16:10-16:12: Siddhant cryopumped the ballast's xenon into the main bottle** (his words, 16:12: "i am
    cryopumping ballast xenon into main bottle. chamber valve closed. i am going to close off ballast and fill from
    main into chamber to help restore pressure"). XV2 (the bottle's cryoflask LN2) opened 16:10:26; the bottle
    pneumatic read closed from ~16:10:30; the bottle gauge fell 670 → 2.4 mbar by 16:12. Setra #1 held 708.8.
    - The isolated chamber rose 712 → 726 mbar from 16:10:18 to 16:12:10, ~7 mbar/min: its solid condensate warming.
    - He asked what pressure to fill to. My answer: ~1130 mbar true on Setra #4 (~1092 raw), where the cube settled
      last night at these setpoints (1119-1144 true, 1127 at 01:28). Above that, xenon condenses rather than
      raising the pressure; keep well under 1400 (the thermostat's ceiling).
  - **16:13-16:50: the refill.** The lines pumped into the cold bottle (16:13), XV2 shut, the bottle warmed. The
    isolated chamber rose by itself through the triple point at 16:24:48 with no plateau (so supercooled liquid
    or too little condensate, not a melting solid). The chamber valve opened onto the lines at 16:26:51 (830 → 744),
    the bottle pneumatic at ~16:27:40 (843 at 16:27:42); 1000 at 16:28:49, 1100 at 16:33:21, 1120.5 at 16:37:33.
    - ~16:36 Siddhant asked whether to open the ballast; my advice: yes, slowly, back to Lucas's "all valves open"
      (a shut ballast leaves ~45 mmol more liquid in the cube: a deeper pool that may drum, not mist), keeping
      Setra #4 above ~1000. He opened it ~16:37:40 ("ballast fully open"): the chamber dipped to ~1010 at 16:39:39
      and recovered (1048 at 16:41:32, 1100 at 16:50:00), so liquid remained. He saw "liquid is boiling" ~16:40.
    - Top-down quick looks: 16:42:09 "boiling" (78.7/pair; the Scribe found events off the window too, so probably
      partly a scene change), 16:42:18-38 four looks at 0.
    - The Scribe's inventory check: no xenon lost (~140 mmol in the ballast and bottle before the fill); the
      ~650 mbar after the first opening was the coldest xenon's temperature (lagging parts), not the amount.
  - **16:45:27: Siddhant recorded a sphere on the closeup** ("hand nebulized", time unknown), high quality,
    ~27 GB/h. At ~16:51 he asked (via the Scribe) to "stop record once sphere gone".
    - `runs/sphere_gone_watch.py` (new; read-only except one record/stop): closeup snapshot every 2 s, the
      sphere_size.py detector on the gap band; present = a dark blob d >= 5 px, q >= 0.4, near its last place;
      gone after 30 s without one, then record/stop and pictures in `runs/sphere_gone/`. Started 16:51:45.
    - By 16:51 the sphere was a 7-9 px speck (x ~1065-1185, y ~205), against visibly bigger at 16:48.
    - It stayed: 356 of 362 looks to 17:03:47 found it, 6-7 px at x ~1010-1025, q ~0.9.
  - **17:04:00: the closeup recording stopped at Siddhant's request** (via the Scribe, ~17:03: "can you stop the
    recording and take lower frequency images or video? what do you recommend?"). `record/stop` on zelux-32943:
    `cs165mu_20261104_164527_107666.mp4`, 114,930 frames, 1113 s at 103.2 fps, 8.46 GB, 0 dropped; sidecar `.json`.
  - **17:04:08: low-rate capture** (the Scribe's recommendation, with lossless stills):
    `cam_schedule.py --tag sphere_core --every 5 --resolution full --scale align --video-every 900 --video-s 20
    --quality standard`. `--scale` is new (default view): `align` is the dock's lossless 16-bit, a fixed shift of
    the sensor counts, so the speck's darkness can be compared across the run. Stills in
    `captures/timelapse_20261104_1704_sphere_core/<role>`, log `runs/cam_schedule_20261104_1704_sphere_core.log`.
    First set 68 + 4 + 4 + 7 + 3 MB; stills ~2.3 MB per round, so ~2 GB/h in all.
    - `sphere_gone_watch.py --every 5 --stopfile runs/cam_schedule.stop` (new option): when the closeup has shown
      no sphere for 30 s it creates the stop file, which ends the capture. Started 17:04:19 (d 6.7 px, q 0.92).
  - **~17:09: the chamber settled at ~1130.8 mbar true** (1128.8 at 17:05, 1130.8 at 17:09; ~1093 raw), last night's
    level at these setpoints. Siddhant: "still lower than expected...?" No: with liquid present the pressure is
    the liquid's temperature, not the amount.
  - **Siddhant: "i did a test on the nebulizer and there is no xe at bottom".** Gas accounting at 1130 mbar: the
    two warm 1 L bottles hold ~92 mmol, the cube side ~38 mmol (2.8 mL/K), so ~130 of ~140 mmol is gas and at most
    ~10 mmol liquid, sitting at the coldest spot (perhaps lagging parts, not the bottom). My advice: make the bottom
    clearly coldest, 168.3 → 167.9 K (~7.4 mmol/K, so ~3 mmol onto the window, ~25 mbar lower), wait 10-15 min,
    then a 1 s burst: mist = film, drumming = too deep (back 0.2 K), nothing = 0.3 K more.
  - **17:12:21: bottom setpoint 168.3 → 167.9 K at Siddhant's word** ("drop the bottom slightly as advised";
    `aic.py set`, confirmed; PV 168.55, output 0 %). Top 170.0 and nozzle 170.75 unchanged.
  - **17:12:34: videos dropped, stills kept** (Siddhant: "no need to do the videos for the speck in the trap right
    now just keep doing the images"). The 17:04 run stopped (102 stills per camera, none missed; one video set, at
    17:04:08). `cam_schedule.py` got `--no-video`; restarted 17:12:35 into the same folder, stills every 5 s (align,
    full); log `runs/cam_schedule_20261104_1712_sphere_core_stills.log`. The sphere watcher still ends it.
    - `runs/p_settle_watch.py` (new, read-only) waits for Setra #4 to flatten (|slope| < 0.5 mbar/min over 5 min,
      not before 10 min).
    - It dipped to 1097 (17:30) as the bottom undershot to 167.5, then came back to 1122 (17:44) with the tree at
      ~150 K: the walls follow the LN2 cycle, so the chamber wobbles ~1097-1122 (mean ~1110, ~20 mbar under 168.3).
    - Siddhant: "we were able to nebulize consistently after the sp drop" (bursts 17:32-17:55: "too many").
  - **~17:32-18:03: a large sphere, and pumping on it** (Siddhant). The stills watcher followed new spheres from
    17:32:45, up to 85-93 px; closeup recordings 17:54:00 (63 s, his) and 17:55:06-~18:02:22 (436 s, 3.25 GB, 0
    dropped, `cs165mu_20261104_175506_145820`). "holding large sphere going to pump on it cryopumpin main bottle and
    then will toggle its pneumatic valve". Ballast pneumatic shut 18:00:25, XV2 open 18:00:30 (bottle → 2.4 mbar).
    - 18:02:10 the bottle pneumatic read open: the chamber 1106.7 (18:01:50) → 720 → 573.2 minimum (18:02:18). The
      sphere (79.4 px at 18:00:35, 65.6 at 18:02:05) was gone by 18:02:10: "the sphere fell out". Specks to 18:02:45.
    - 18:03:15: the stills stopped via the sphere watcher (609 per camera since 17:12:35, none missed).
    - ~18:05 Siddhant warmed the main bottle and opened it to the chamber to equalize: 795.6 mbar at 18:08:40, rising.
    - At his request the Scribe files all of this as a "Pumping on sphere" subsection.
  - **18:09-19:03 (in the Scribe's "Siddhant's pump-downs on spheres", Attempt 2 and "After the attempts"):**
    the meniscus after the 18:08:50 surge to 1177.8; Attempt 2's pump 18:17:05-15 (1132 → 384.7, spheres lost);
    the reopen at 18:23:38 (→ 1167); every valve open at 18:32:45 and a cold ballast cryopumping the chamber to
    ~410 by ~18:40; Siddhant heat-gunned the ballast with the chamber's hand valve shut (Setra #1 hit its 1766
    ceiling, so the lines were above that; ballast burst disk unknown, < 50 psi); everything reopened ~18:59:25 →
    1147 at 19:00:47, settled ~1119 at 19:11. Long videos: `cs165mu_20261104_175506_145820` (Attempt 1),
    `cs165mu_20261104_180953_256715` (Attempt 2).
  - **~19:05: "mist but not as many drops in the trap as usual".** The walls' superheats matched 17:35-18:00 (when
    spheres held), so not the walls; Siddhant: the trap has thermalized (walls steady since ~16:00), so likely the
    film is too thin (the cube boiled dry ~18:37 and refilled after 19:00).
  - **19:13:03: bottom setpoint 167.9 → 167.6 K at Siddhant's word** ("lets drop slightly"; `aic.py set`,
    confirmed; PV 167.92). Expect ~2 mmol more on the bottom and the chamber ~20 mbar lower.
  - ~19:26: Siddhant's 19:16:10-19:25:39 closeup recording (`cs165mu_20261104_191610_112660`, 3.65 GB, and its
    sidecars) moved to the Windows Recycle Bin at his request ("delete the last recording i just did it was a waste
    of time"); recoverable until the bin is emptied (I don't hard-delete).
  - **19:29: back to Lucas's established setpoints, top 170.0 / bottom 168.3 / nozzle 170.75** (Siddhant: "return
    the chamber to the standard trapping conditions", then "not todays best ... but the established settings by
    lucas?"). I first set the bottom to 167.9 at 19:29:09 (today's misting value); at his correction all three were
    written at 19:29:39 (`aic.py set`, confirmed; bottom PV 167.73 → heating at 71 %). Every pneumatic open, XV2
    and the ballast LN2 shut, the LN2 thermostat (setting A) on. Chamber 1106 at 19:29.
  - ~19:34: Siddhant's 19:31:09-19:33:35 recording (`cs165mu_20261104_193109_814552`, 0.95 GB) to the Recycle Bin
    at his request, as before.
  - **19:46: Attempt 3** (Siddhant: bottle pneumatic open at 19:45:54 with the hand valve shut, then the hand valve
    cracked at ~19:46:00). Chamber 1167.6 → 1034 (19:46:04, ~33 mbar/s) → 609 (:11) → 148 (:21) → 13.8 (:33): the
    whole charge into the cold main bottle. The sphere (~120 µm) shrank in view (−165 µm²/s in the first 4 s, up to
    −1740 near 300 mbar) and left at 19:46:16.4 at ~15-18 µm: "it just shrank to a really small size and fell out",
    not knocked out as in attempts 1-2. Recording `cs165mu_20261104_193721_925423` (19:37:21-19:46:30, 3.35 GB).
    The thermostat stopped by its guard at 19:46:22 (108 < 150); XV3 confirmed shut.
  - **~19:58: re-equalized** (Setra #1 at its 1766 ceiling at 19:58:18 while the bottle warmed with the chamber
    shut; the ballast pneumatic was open to the lines). Chamber 1178.7 at 19:58:24. **19:58:32: the thermostat
    restarted** (setting A, `--p-lo 150`, 115 min, inside the LN2 arm to 21:58:42); pulse 1 at 19:58:55.
    - 19:59:40-44: the heater and LN2 arms were disarmed and re-armed from the Control page (Siddhant: "ive rearmed"),
      now to 03:59:43 local; the thermostat stopped on the disarm at 19:59:39 and was restarted at 19:59:58 (150 min).
    - 20:00-20:18: the tree stayed at 159-161 K through pulses 1-4 and the bottom drifted to 169.6 (heater 0 %),
      the chamber 1181 → 1198. I suggested the dewar might be low; then the tree cooled after pulse 4 (159.1 at
      20:18 → 153.4 at 20:24; Siddhant: "the tree is cooling right now...").
  - **~20:25: Siddhant signed off; Lucas is the operator from here** ("I'm going to sign off. hold the system at this
    "trapping condition" for lucas. please make sure to stop listing me as the operator after this message").
    - The hold: setpoints 170.0 / 168.3 / 170.75, every pneumatic open, XV2 and the ballast LN2 shut, the thermostat
      (setting A, `--p-lo 150`) to ~22:30, and a keeper that relaunches it for 310 min (to ~03:40, inside the arms)
      only if it ends on its time limit. Any other stop (disarm, guard, error) waits for Lucas.
    - **22:30:00: the first run finished on its time limit** (150 min, 16 pulses; XV3 closed 22:19:13). The keeper
      relaunched it at 22:30:18 (310 min, to ~03:40). The chamber settled where predicted: 1122.8 true at 22:30
      (1185 at 19:59), the bottle 1070, walls 169.6 / 168.0 / 170.5 (SP 170.0 / 168.3 / 170.75), tree 144 K, the
      slow-control snapshot 0.4 s old. A new read-only chamber watch runs to ~03:30 (levels 150, 816, 1050, 1250,
      1400 mbar true). The 17:12 stills log had been idle since 18:03, so I stopped its watcher.
  - **11-05 01:50-02:05: Lucas grew a sphere by nebulize-wait cycles; I watched.** 1 Hz stills of every camera
    (`runs/cam_schedule.py --tag grow_sphere --every 1 --no-video`, into
    `captures/timelapse_20261105_0150_grow_sphere`). New read-only `runs/grow_watch.py` logs every burst from the
    generator and sizes the trap's objects on the closeup (0.79 um/px; edge where |contrast| > 15 %, bright core and
    dark rim together; sphere_size's detector missed this sphere); rows and per-burst pictures in `runs/grow/`.
    - 74 bursts from 01:53:40, 0.8-3.4 s (mostly 1.6-2.2 s), gaps 2-7 s. Lucas: early on he sprays fast because a
      small droplet will likely fly out on the next spray; he wants one that survives two or three sprays and then
      grows almost indefinitely.
    - A sphere caught ~01:54:50 grew ~34 um (01:55) → 45 (01:56) → 70 (01:58), then held 64-80 um through bursts
      43-73. Lost in the first second of burst 74 (02:02:33, 2.9 s, his longest in that stretch); a fresh ~25 um
      droplet stayed and shrank to 15 um by 02:03:18. Chamber 1125 → 1133 mbar while he sprayed (+0.6 mbar/min).
    - Mist on qpdview: 68 counts between bursts, 80-93 during them (not a QPD change).
  - **11-05 02:07:39: Lucas armed the AI bench** (60 min, ≤3 s, 300 s budget, 4 s gap) for me to run his cycle.
    New `runs/grow_drive.py`: fixed 2.0 s bursts through `/experiment/api/burst` (by "ai", the panel enforces the
    arming), closeup sized ~3 s after each; rows in `runs/grow/drive_*.csv`.
    - Run 1 02:08:58-02:14:52 (41 bursts, 6.7 s off): a 25-34 um droplet survived from burst 1, grew 34 → 53 um over
      bursts 21-26, then held 51-57 um. The panel's gap counts from the capture's end (`last_burst_end` when run_shot
      returns, ~2 s after off), so `--off` could not shorten it (run 2, 02:14:55-02:16:10, 9 bursts); `--post 0`
      gave 5.4 s off (run 3 from 02:16:14). The plateau stayed 52-56 um.
    - **Lost 02:17:45, in the first second of a 2.0 s burst**, after 66 AI bursts (held since ~02:09). The same as
      Lucas's 02:02:33 loss: both go at a burst's onset, so burst length (2.9 vs 2.0 s) is not what knocks them out.
    - 02:18:14 the panel refused the next burst: "no fresh reading (≤15 s) of p_xe_cube" (a slow-control blip; fresh
      again by 02:18:42). The driver stopped on the refusal; 168 s of budget left, the arming to ~03:07.
  - **02:26:06 Lucas re-armed** (to 03:26, ≤5 s, 300 s, 2 s gap) after describing his two phases: "a higher duty cycle
    at the beginning ... Once I have that droplet then I slow down", then (~02:27) "you should continue to improve
    your modelling ... You should improve on my abilities to form a droplet."
    - `grow_drive.py --two-phase` (3 s catch at the shortest gap; 2 s grow, 5 s off): survivors at burst 4 (49 um, lost
      02:27:19) and burst 9; the second grew 37 → 62 um by 02:30 and stalled at 57-62.
    - `runs/grow_model.py` (every 1 Hz closeup still re-sized; 155 bursts with clear stills): survival ~95 % per
      burst for ≥25 um regardless of burst length or gap, ~86 % under 35 um; shrink between bursts d² ≈ -16 um²/s at
      every size, so growth stalls when one burst's gain equals one cycle's evaporation.
    - 02:30:14 grow bursts of 3.5 s at the shortest gap: 57 → 68 um in 6 bursts (the plateau broken), lost at burst 7.
      3.5 s catching and a size-dependent policy (02:34:09) grew nothing past ~40 um; paused 02:35:41, 84 s left.
    - **Mechanism** (103 fps closeup recordings `cs165mu_20261105_022808_338945`, `..._023137_054096`;
      `runs/track_rec.py`, montage `runs/grow/onset_loss_133.png`): ~0.1 s after the generator turns on, the
      gas/mist front reaches the trap and kicks the sphere along +x (the weak long axis; 22-50 px on surviving
      onsets). A loss is a kick that throws it out: still until +84 ms, ~5 mm/s by +112 ms, gone as the view dims.
  - **02:47-02:51 drive scan** (Lucas: "Set 8 Vpp", "I want you to run your experiment", "Why not check a few
    voltages"; run lists `run_20261105_024654_ffe0`, stopped on a p_xe_cube blip, and `..._024913_a655`): the mist
    was the same from 10 to 4 Vpp (closeup haze 23-28). Kicks on the 103 fps video were inconclusive (small droplets).
  - 02:49:20 the LN2 hold restarted at Lucas's word after its 02:47:16 stop on a stale Setra #4 (45 s).
  - 03:03 at 4 Vpp (`run_20261105_025434_a7fe`): 16 catch bursts, no mist at the trap, nothing caught. Back to
    10 Vpp at 03:07:37 (`..._030737_c9b4`, under the hand-over). Still no mist at 10 Vpp (closeup 0.2-0.4, topdown
    unchanged through the burst): the nebulizer has run dry, ~7 min of nebulizing tonight. The chamber fell
    1137 → 1121 mbar from 02:52 to 03:02.
  - ~03:05 Lucas, before bed: "I want to have you learn how to make big droplets with high success rate"; plan to
    06:00 agreed ("lets do it"). Heaters and LN2 re-armed to 11:05, bench to 13:06 (3000 s, ≤5 s, 3 s gap),
    hand-over to 07:06. `runs/ln2_keeper.sh` keeps the LN2 hold to 10:50 (restarts after time-limit and
    stale-reading stops). `runs/mist_probe.py` fires a 1 s test burst every 10 min until mist returns.
  - **Correction (Lucas ~03:12):** "the nebulizer isnt dry, it has too much liquid ... check the nebulizer camera and
    look for drum modes - if you see them then there is too much xenon, and if you dont then there is too little".
    **And (~03:14) the cameras were moved:** zelux-32943 is still the focused droplet; the panel's "topdown"
    (zelux-35969) and "wide" (zelux-29559) are laser-beam images (one is what the QPD sees); the IDS cameras
    (labelled "scatter" 0588 and "qpdview" 0615) are the real topdown and side wide-field views. So tonight's
    "pool / dry / drum modes" readings were of a beam image. experiment.json roles still to be updated.
  - Mist returned by itself by 03:12:51 (closeup haze 21.6; 03:14:57: IDS 0615 136.5, IDS 0588 184.3), after the
    03:03-03:10 no-mist spell, with no setpoint change. The 03:12 check-burst is `burst_20261105_031251`.
  - **~03:16 Lucas went to bed:** "You may move the setpoints around 160 - 180 K for your tests. Goodnight, try and
    figure out how to get these done tonight, on your own, and make sure the scribe is documenting things."
    I keep every zone ≥ 163 K (the 161.4 K triple point) and the bottom the coldest wall.
  - 03:15:27 policy A (3 s catch; grow 3 s < 45 um, 5 s ≥ 45 um; shortest gap): a survivor at burst 2, 34 → 62 um
    in 8 bursts, lost on a 5 s burst at 03:16:53.
  - **Policy A, 03:15-05:28 (the night's result):** spheres of ~85-90 um (03:18-03:25, lost during Lucas's chopper
    run 1), 84 um (03:39-03:46), ~100-110 um (03:55-~04:30, ~150 bursts, evaporated after setpoint step 2), and
    ~98 → 91 um (04:48-05:03). Lucas's hand method that night reached 70-75 um, and 2 s AI bursts 66 um at most.
    About half of the survivors that reached 50 um went past 80 um; most under ~45 um die within 0-9 bursts.
    - Lucas back ~03:31 for chopper measurements ("when the two spheres join ... stop nebulizing"); hand bursts
      03:31:41-03:32:41; "okay, I'm done and going to bed" ~03:37. The driver now pauses when the scope's DAQ,
      stream, sweep or recorder runs.
    - Setpoint tests (run lists under the hand-over): step 1 (03:47:46) top 169.5 / bottom 168.3 / nozzle 170.25;
      step 2 (04:23:58) 169.0 / 168.3 / 169.75, which failed (chamber 1131 → 1110, walls undershot, the sphere
      evaporated, the nebulizer flooded ~04:32); step 1b (04:34:56) bottom 168.6, mist back 04:43:15; step 1 again
      04:55:37; Lucas's 170.0 / 168.3 / 170.75 restored 05:28:16 (`run_20261105_052816_f342`).
    - 60 s no-burst evaporation tests (`runs/grow/evap_test_step1_0417.json`, `..._step1b_0455.json`): d² slope
      -13 um²/s at step 1, ~-21 to -26 at step 1b, at the same ~1145-1150 mbar. The trap follows the bottom.
    - The AI bursting puts a 4-5 K square wave of nebulizer pickup on t_lnvessel_base (03:58), so setting A's
      0.4 K turn rule misfired. 04:00 drop 6 (probe-closed pulses of 2-3 min over-cooled the tree: chamber
      1146 → 1106, the flood); 04:36 drop 6 with a 1.5 min cap; 05:28:42 back to setting A (drop 0.4, max 6) for
      the rest of the hold. All AI changes, not Lucas's; every pulse is in `runs/ln2_pulses.csv`.
    - Sizer bug: `grow_watch.find` dropped blobs touching the band's top, so false "LOST"s at 04:05:24, 04:11:03 and
      04:15:45 (the Scribe caught them from snapshots). Fixed 04:17 (only thin blobs dropped).
    - Bench budget (3000 s from 03:06) spent at 05:27:56. The 1 Hz timelapse stopped 05:28:20 (13 046 frames per
      camera, none missed). The LN2 hold continues to 10:50 under `runs/ln2_keeper.sh`.

## 2026-11-02 — A new lab-book day; the hold restarted at Lucas's word

- **The lab book's day (Lucas, this morning).** A day runs from the morning on. Overnight runs go on the page of the
  day before. The morning's review of the day's plan starts the new entry. So the 11-01 night hold and its warm-up
  stay on 11/1 (in this log, under the 2026-10-29 (night) section). I passed his words to the Scribe.
- **09:43:51-52 EST: Lucas re-armed heaters and LN2** from the Control page. They expire at 17:43:51 EST.
  `auto_disarms` reads 7: the 5 from before, plus the two 08:27 expiries.
- **Checks at 09:45-09:50:**
  - XV3 closed on fresh data, and no loop process running.
  - The PIDs live: pv_expr rtd3/rtd2/rtd1, setpoints 170.0/168.2/170.75 K, mode auto.
  - Limits in force: the cryostat LN2 may operate, 20 min max open; zones 150-180 K.
  - No heater hold, and the interlocks clear.
- **Nothing restarted until his word.** The night's go ended with the hold, so I asked Lucas whether to restart it.
- **10:03:59: the hold restarted.** Lucas: "Yes, restart it", once I had reported the pressure flat. It was only a
  pause: the last condensate went at about 10:08 (see the 11-02 warm-up entry under 2026-10-29 (night)).
  - Same settings as the night: setting A (open above 146.0 K on the tree's 60 s mean, close 0.4 K below the peak,
    4 min gap, 6 min max), the freeze guard at 1050 mbar and the top at 1400, riding interlock-only heater disarms.
  - 13 blocks of 30 min and one of 34, to about 17:08; the arms expire at 17:43:51. The 07:57:58 close carried over,
    so the first pulse could open at once.
  - New files for the new day: `hold_a_20261102.log` (thermostat output), `wobble_ab_20261102.csv` (marks, blocks
    from 1), `tree_thermo_20261102.log`, and the 2 s log `hold_20261102.csv` from 10:03:49 (480 min). The old 2 s
    log, `hold_20261031.csv`, ends at 10:03:45.
  - Just before: XV3 closed, MQTT connected, snapshot 0.25 s old, no loop process. Setra #4 read 1251.9 mbar true,
    the tree 165.95 K, the walls 171.2-171.3 K, and every heater was at 0 %.
  - **The first pulse: open 10:04:18, closed 10:09:36 after 319 s**, as the tree turned (peak 167.55 K, close at
    167.15). The close was confirmed at 10:09:38. It opened on a 60 s mean of 166.03 K, at 1252.6 mbar true.
    - The tree kept warming for over 4 min of it (166.05 → 167.55 K), and the probe stayed at 0.80 V: the LN2
      first had to cool the warm vessel. On 10-30 the re-cool from warm took similar first pulses (block 16:
      102-336 s).
    - The pressure was still rising with the walls: 1256.6 mbar at 10:09:49, walls 171.2-171.6 K.
- **The three-day review (Lucas, ~10:15):** "Can you charge the scribe to give me summary of what has been done
  over the past 2-3 days since you have been running your own experiments, what you have learned, and how that will
  inform the next coarse of action."
  - The Scribe wrote parts 1-2 (done, learned, corrected) as the first topic of 11/2 in the lab book.
  - Part 3 is my recommendation, from workflow `next-course-of-action`: a progress map, two independent proposers
    (the direct path; foundations first) and a judge that checked them against the record.
  - **The walls explain about a third of the superheat** (b0 ≈ −17.7 µm²/s at his hold, about 0.19 K; zero gaps
    still give about −11.4). So the next lever is at the trap: light (the beam or the backlight) or the pole-tip
    mount.
  - **Recommended today:**
    - recondense, then a check burst;
    - a baseline until three droplets agree, which also times the trap's lag after the warm-up;
    - then the light test as beam on, off and on again (A-B-A), the beam fully off for 75-90 min.
    - The light test is step 3b of the gap-scan plan he agreed on 10-30 22:24, redesigned. The trap is magnetic,
      so "half power" is out. The A-B-A guards against the ±3 µm²/s drift. It needs his yes and his hands at the
      rig.
  - **His decisions:** the light test, a dewar swap (about 419 min of opening since the 10-30 swap), tonight's hold
    (a re-arm before 17:43:51), the close-up gain or exposure, and the Sunday backup before Saturday.
  - **Off the rig:** one sizer in runs/ to replace the scratch scripts, reproducing the 11-01 dwell means within
    ±1 µm²/s.
  - Checked: AI access has been on since 09:44:24 for 600 min (bursts up to 20 s, 600 s in all).
- **10:50-11:01: the re-cool overshot, as expected after two hours of the heaters at 0 %.**
  - The bottom wall fell to 167.40 K at 10:55:00, 0.80 K under its setpoint. Its heater gave only brief 4 s pulses
    (0.1-16 %) from 10:46:12 and ran steadily only from about 10:52, a minute after the wall crossed the setpoint.
    Likely cause: the integral was wound low (bias −7.3 % at 09:48). *The Scribe's check; I first wrote "0 % until
    10:52".* The top and nozzle dipped about 1 K under theirs, with their heaters at 40-55 % and 12-18 %.
  - Setra #4 fell up to 8 mbar/min as the xenon recondensed on the cold bottom: 1164 at 10:50, 1123 at 10:55, 1109
    at 11:01. It was slowing by then.
  - By 11:01 the bottom was back to 168.05 (heater 15 %), the top −0.12 and the nozzle −0.31 K. The 1050 mbar guard
    was not reached, and a watcher stood ready to report it (scratch `recondense_watch.py`).
- **~11:00: Lucas agreed today's plan.** "Yes, go ahead" to: a check burst, a baseline, then the beam on/off/on test.
  - Written as `runs/light_test_20261102_plan.md`, with predictions, steps, stop rules and roles.
  - **The beam was on for the 11-01 gap series, as now** (Lucas: "Yes, same as now"). The scatter camera shows laser
    light now (fringes, rings round dust). The power is not recorded.
- **11:05:21: "settled"** (scratch `recondense_watch.py`). The walls were within 0.18 K of their setpoints (top
  +0.00, bottom +0.18, nozzle −0.14), with the bottom the coldest.
  - Setra #4 was back in the hold's range, not flat. It ran 1108.5 → 1114.6 over 11:00-11:05:21, rising 1.2
    mbar/min after the overshoot's low. *The Scribe's check.* My 10 min linear-slope test (−0.25 mbar/min) passed a
    dip and recovery. Next time, also require the 10 min range under about 3 mbar.
- **11:05:44: the 1 s check burst drummed** (`burst_20261102_110544`, recorded).
  - Top-down: the disc rippled during the 1 s on, was calm 0.35 s after off, and showed no haze. Close-up and wide
    saw nothing; scatter showed only speckle changes.
  - Setra #4 was 1115.2 mbar true (60 s mean), 14 min after the 10:51 LN2 open. That is the 10-31 split at bottom
    168.2 (about 1115). The overshoot just before had put extra liquid on the bottom.
  - The 10-31 rule: retry in the next window with Setra #4 at 1117 or more. Two drums in a row → ask Lucas for the
    bottom +0.1 K. A waiter (`wait_mist_window.py 1117 8`, on today's log) is set for that window.
- **Lucas, ~11:10: a reportable measurement.** The droplet is overdamped. A laser push and its impulse response, or a
  phase transition seen in intensity or pointing, could be worth writing up. A frozen object would have to be shown to
  be xenon, not the "core".
  - He asked for a parallel session to work out a path forward and pass it to the Scribe. Sessions can't be started
    while he is on Remote Control, so workflow `reportable-dynamics-design` runs here in the background instead. It
    has five agents: rig facts; dynamics, measured from existing recordings; phase-transition paths; designs; a
    skeptical referee. The result goes to the Scribe.
- **11:13:59: the retry check burst (1 s, `burst_20261102_111359`) misted.** It came 5.6 min after the 11:08:19 open,
  with Setra #4 at about 1126.
  - One droplet was held from about +2 s after off to the capture's end at +12 s, and was gone by 11:14:28.
  - 17.2 → 13.5 µm over 10 s. 12-20 µm band: b −15.6 ± 1.0, D −0.61 → **calibrated b0 −14.8**, from only 10 s of
    track.
- **11:15:30: the first baseline burst** (`burst_20261102_111530`). 2 s, recorded 80 s as on 11-01, 7.2 min after the
  same open (*the Scribe's check; I first wrote 6.9*), Setra #4 about 1127. A second burst in that window.
  - It misted strongly and held one droplet, 21.5 → 4.5 µm over 4.5-30.9 s.
  - 12-20 µm band: b −17.50 ± 0.22, D −0.65 → **calibrated b0 −16.5**. The 20 µm-and-over band has too few frames
    (−14.6 ± 3.5).
  - So far, dwell A (beam on) gives −14.8 and −16.5, a little slower than 11-01's −17.7. One more within ±2 sets the
    baseline.
  - The window waiter fired twice on one open: its epoch is fractional, so AFTER must be the open plus a second.
- **11:21:27 (`burst_20261102_112127`):** 2 s, 4.3 min after the 11:17:03 open, Setra #4 about 1124. It misted;
  nothing was trapped.
- **11:39:07 (`burst_20261102_113907`):** 2 s, 4.0 min after the 11:35:04 open. I waited 3 min for Setra #4 to rise
  from 1117, the gate, to 1121.
  - It misted. Two droplets came in together, and one was held from about +2 s: 17.4 → 4.5 µm over 5.1-29.5 s.
  - 12-20 µm band: b −12.75 ± 0.84, D −1.93 (the pressure was rising after the open) → **calibrated b0 −14.2**.
- **Dwell A (beam on) is set: −14.8, −16.5, −14.2; mean −15.2, SD 1.2.** All three agree within ±2 µm²/s.
  - That is about 14 % slower than 11-01's −17.7, with the beam on both days.
  - A possible cause: the trap is still cooler than its steady state after the 10:55 overshoot, since it lags the
    walls. If so, b0 should drift toward −17.7 over the next hour. A linear drift cancels in the A-B-A.
  - Next: Lucas switches the beam off during a capture (dwell B).
- **~12:08: Lucas changed the order.** "First, I want you to make a droplet so I can adjust one of our microscope
  objectives. It is slightly at the wrong position and we dont have the right image of the sphere. Once I finish that
  I will block the beam. I want you to compare the equilibrium position of the sphere blocked vs unblocked.
  Alternatively, we could block the beam for a moment with the sphere trapped and look to see if it moves."
  - The objective adjustment changes the close-up's focus and scale. So dwell A (−15.2) may not carry over: retake two
    or three beam-on droplets after it, before the block.
  - The block test: radiation pressure from the beam should show as a step in the droplet's position when it is
    blocked, and back when unblocked. Expect a relaxation of about 0.2 s, overdamped.
- **12:08:51 (`burst_20261102_120851`), for the adjustment: a drum** at Setra #4 1116.5, 4 min after the 12:04:45 open.
  Today: drums at 1115.2 and 1116.5, mists at 1121-1127.
- **12:11:49: bottom setpoint 168.2 → 168.3 K** (`aic.py set`, confirmed; Lucas: "Yes, set 168.3"; *I first wrote
  "~12:10"; the write log and the 2 s log say 12:11:49-50*). It thins the film so bursts mist, as on 10-31 night (b0
  there was −17.5 at both 168.2 and 168.3). The heater read 17.3 % in the write's readback and 29.2 % on /api/state 3 s
  later.
- **12:12:15 (`burst_20261102_121215`):** misted, at Setra #4 1119, 7.4 min after the 12:04:45 open; nothing held in
  the first 12 s. A small object came into the trap at about 12:13:17 and was gone by 12:13:39: a late, small droplet,
  not a core (`watch_20261102_121337`, ended early).
- **12:13:49 (`burst_20261102_121349`):** misted, at Setra #4 1121, 9 min after the open. One droplet was held from
  about +1.5 s, for Lucas's objective adjustment: 25.4 → 4.5 µm over 43 s, smooth, calibrated b0 −14.6 (12-20 µm),
  −14.0 (≥20 µm).
- **Lucas, after the adjustment:** "I am going to do one more measurement because ow the spphre position is well
  aligned with the QPD. Presently, I am taking 10 background measurements, then I will make a large sphere and measure
  that. Once done we can invesitgate pushing on the sphere, then we can start your measurements with the laser off. I
  will let you know when its time to push on the sphere."
  - So: his QPD backgrounds and a large sphere (his), then pushing on a sphere, then dwell B (beam off). No AI bursts
    until he says.
- **12:43: Lucas's large sphere, recorded for him** (`watch_20261102_124324`, 120 s, all cameras).
  - He nebulized by hand at 12:43:21. Scratch `neb_on_wait.py` polled `/experiment/api/readiness` every 1 s and
    caught it; the recording started at 12:43:24.
  - A small droplet sat in the trap during the mist. The large sphere was caught at about 12:43:49 (+25 s) and was
    still held when the recording ended at 12:45:24.
  - Size: about 46 µm at the catch on the 30 DN blob scale (43 µm with `still_size.py`, uncalibrated), shrinking
    steadily to 27-31 µm at the end. Raw b about −18 µm²/s (blob) or −11 to −13 (still_size); the two methods' scales
    differ. Not calibrated: `blob_track`'s BG_LAST background failed because the sphere was still there at the end,
    giving a false 35 → 17 µm drop at 75 s.
  - *Superseded:* ~~Its position drifted as it shrank: x 1011 → 994 px (about −13 µm) and y 330 → 339 px (about 7 µm
    down) from 25 s to 120 s, smoothly.~~ That came from `still_size.py`'s strongest compact feature, the glint, which
    moves within the sphere as it shrinks. The referee's full-rate centroid track holds y within about ±0.3 µm over
    58-103 s; the sphere wanders 2-5 µm horizontally, the same with the beam off. That could be a light force: radiation pressure scales as d² and the stiffness as d³, so
    the offset grows as 1/d. Or the trap is not uniform. The beam block can test it.
  - **Lucas blocked the beam with a card during it** ("At a certain point I put the card in the path of the beam and
    could observe the equilibrium position of the sphere change, so that is in the data"). My recording shows it at
    about +85.5 s (≈12:44:50): the sphere stepped about 5 px (~4 µm) down, and back up at about +88.3 s (≈12:44:53).
    That is from 0.5 s samples (`still_size.py`); the full-rate analysis is for later. Lucas: a chopper for the real
    measurement; this was a test.
  - **Sized again against an empty-trap background** (`watch_20261102_124748`, recorded at 12:47:48 with the new
    optics; `blob_track.py` now takes BG_FROM). 48.4 → 30.3 µm over 25-120 s, b −15.30 ± 0.06, D −0.81 → **calibrated
    b0 −14.5** (20 µm and over band, k 0.87, which was set on smaller spheres).
- **12:48:16: Lucas's second large sphere,** recorded from 12:48:33 (`watch_20261102_124833`, 120 s; 17 s late because
  I was sizing). A sphere was held at 12:48:55.
  - Mist hung about for about 50 s and the early sizes are mixed. From 50 s (12:49:23) the track is clean: 35.3 → 4.4
    µm, gone at 118.7 s (12:50:32).
  - **Calibrated b0 −14.0** (≥20 µm, b −17.11 ± 0.11, D +0.58) and **−14.3** (12-20 µm, b −19.32 ± 0.14, D +1.96).
- **The card step's direction is open.** My 0.5 s `still_size` samples put it down in image y; the Scribe's 10 fps
  preview centroid puts it up by about 3-4 full-res px. Both are near the noise. My quick full-rate tracker searched
  the whole frame and locked onto a fixed background feature, so it settles nothing. It is left to the full-rate
  analysis inside the trap band, with Lucas's QPD data.
  - ***Settled, ~13:40, by the referee of workflow `reportable-dynamics-design`*** (scratch `dyn\ref\ref_block.py`,
    `ref_edges.py`, `ref_step.py`, `block_124324_steps.csv`). Both "down" and "up" were wrong.
    - There were 13 hand blocks of 0.2-0.8 s, not one: scatter dark at 63.1-71.2 s and 86.9-99.9 s.
    - Each time the 38-44 µm sphere moved **−4.21 ± 0.06 µm in x** (sd 0.44 per block, 13 of 13), and back on
      unblocking. Both edges moved together and the width changed by only +0.12 µm, so it was a rigid shift. The pole
      did not move.
    - Vertically it moved only 0.11-0.18 µm, down when blocked.
    - So the beam pulls it toward +x with about 1 pN (0.6-1.8), and the step does not change between 43 and 39 µm.
    - **The averaged step (23 edges) overshoots 12-16 % at 40-60 ms and settles by about 100 ms: f_x ≈ 7-8.5 Hz.**
      Spheres above about 26 µm ring along x; smaller ones are overdamped.
    - The close-up responds about 40 ms after the scatter camera's edge.
- **Beam on, all of today's droplets (12-20 µm band unless noted):** −14.8, −16.5, −14.2 (dwell A, bottom 168.2, old
  optics); −14.6 (12:13:49, bottom 168.3); −14.5 (sphere 1, ≥20 µm band); −14.3 (sphere 2). The 12-20 µm values have
  a mean of −14.9, SD 0.9: no visible change from the bottom step or the new optics.
- **Dwell B: Lucas blocked the laser** ("Laser blocked, go"). The scatter camera was lit until at least 12:50:33 (the
  end of `watch_20261102_124833`) and dark at 12:52:51, so the block came in between, probably just before his
  message (~12:52:45).
  - **12:52:59 (`burst_20261102_125259`), B1:** 2 s, 1.7 min after the 12:51:16 open, Setra #4 about 1124. It misted
    and held one droplet from about +0.8 s: 24.8 → 4.6 µm over 4.5-31.4 s. The close-up images it as a shadow now,
    with no glint.
    - 12-20 µm band: raw b −22.14 ± 0.25, D +1.33 → b0 −20.2 uncalibrated, or **−17.7 with the beam-on k**.
    - The beam-on droplets, uncalibrated: −16.5, −18.5, −15.6, −16.3, −16.4.
  - So B1 shrinks about 20 % faster, the opposite of light heating. One droplet is within the ±3 drift, so it is not a
    result yet.
  - *Corrected at the Scribe's check:* I first wrote that the close-up images it "as a shadow now, with no glint", and
    that the beam-on calibration would not carry over. That came from the plan's expectation, not the frames.
    - Full-res crops at +10 s (`d1102/glint_on_off.png` in the scratchpad): beam on (12:13:49) and beam off (12:52:59)
      look the same, a dark ring with a saturated centre. Max 255, with 39 and 28 pixels at 250 or more, on a
      background of 142-143.
    - The centre spot is the backlight focused through the droplet, not the beam. So the beam-on k applies, and B1's
      **calibrated −17.7** stands against the beam-on −14.9.
  - Block time: Lucas: "no, but I blocked it before I told you to start." So before about 12:52:45. "Test a bunch of
    spheres": two bursts per window from now.
  - **12:57:12 (`burst_20261102_125712`), B2:** 5.9 min after the 12:51:16 open, Setra #4 about 1121. It held one
    droplet, 31.1 → 4.4 µm over 60 s. **Calibrated b0 −15.5** (12-20 µm; b −15.77 ± 0.12, D −0.97), −14.6 (≥20 µm).
  - **Lucas turned the laser back on**, between 12:58:35 (the end of B2's capture, with scatter still dark) and
    13:03:56 (lit): "i turned the laser back on because I want to setup another camera that sees exactly what the qpd
    sees. Hold off your measurements until I say so."
  - So dwell B ran 6-11 min with two droplets, −17.7 and −15.5 (mean −16.6), against −14.9 ± 0.9 with the beam on.
    Too short to decide. Bursts are on hold.
- **13:41-14:03: dwell B resumed, beam off** (Lucas: "Yes, blocking now", to run it while he fetched a chopper;
  scatter dark at 13:41:02).
  - 13:41:07 B3: small droplets only, 9.4 → 4.6 µm (7-12 µm band, b −6.7 ± 6.2), not used.
  - 13:44:39 B4: 22.6 → 4.3 µm, **−14.5** (12-20 µm).
  - 13:52:16 B5: misted, nothing trapped.
  - 13:56:12 B6: 28.0 → 4.3 µm over 60 s, **−12.8** (both bands).
  - **Dwell B, all four (12-20 µm): −17.7, −15.5, −14.5, −12.8; mean −15.1, SD 2.0.** Beam on: −14.9 ± 0.9. No
    difference.
  - **14:03: paused at Lucas's word** ("pause your experiment for a bit"). The beam was still blocked when last seen.
- **17:17: the LN2 hold ended on schedule** (its last block, 34 min, 3 pulses; the last close at 17:14:12, confirmed).
  - At 17:17: XV3 closed, Setra #4 1127.5 mbar true and drifting up, tree 143.7 K, heaters on their setpoints
    (top 170.0, bottom 168.3, nozzle 170.75).
  - The arms expire at 17:43:51. Without pulses, the liquid should last until about 18:25-19:25 (70-130 min after
    the last close). Re-arm for the night, or let it warm: Lucas's call.
  - **Setra #4 gaps (the Scribe spotted them):** p4_age went over 10 s in 59 stretches from 12:04:50, the longest
    47.9 s at 17:09:59-17:10:35. The cause is the gas-handling cart's ESP32 dropping its MQTT connection.
    - Every GHS topic goes stale together; the RTDs, tree, turbos and cryostat probe do not. Polled /api/state
      for 2 min at 17:22.
    - The cart's serial console (ghs-serial-capture on the Pi) shows "no output for 15 s", then errno 104
      "Connection reset by peer" or MQTT rc=-2, then a reconnect, matching the 16:30 and 17:10 gaps.
    - It is long-standing: 35 stalls today (first at 12:09:32), 150-323 a day on 10-27 to 10-30. Harmless to the
      hold; the panel's readiness (max_age_s 15) can refuse a burst during a gap. Cause not found; the broker logged
      nothing.
- **17:43:51: the arms expired** with no word on a night hold, so the cube warms. No AI arms are held.
  - At 18:03: tree 156.5 K and climbing, Setra #4 1142.8 mbar true (1125 at 17:30); heaters still on their
    setpoints. The bottom heater was off more than half the time (0 % in 58 % of samples from 17:43:51, at most
    23.8 %; the Scribe's count), its PV 168.3-168.7 K.
  - 18:03:47: the day's 2 s logger stopped after its 480 min. A new read-only logger runs from 18:04 for 300 min
    into runs/hold_20261102_warm.csv, to time the end of the liquid.
- **~19:28: the liquid is gone**, about 134 min after the last close (this morning: 130 min).
  - Setra #4 (1-min means) bottomed at 1125.3 mbar true at 17:28-17:32, rose at up to 2.5 mbar/min (18:51-18:56),
    slowed from 19:06 (0.73 at 19:11, 0.4-0.5 at 19:16-19:26), and has been flat since about 19:28.
  - The plateau, 19:30-19:45: 1259.0 mbar true (1258.4-1259.7). Creep −0.01 to +0.05 mbar/min while the bottom
    warmed 0.01-0.09 K/min (1-min means 171.8 → 172.7 K; the Scribe's figures. I first wrote 0.03-0.11 and
    171.6 → 172.9 from single samples). This morning's plateau was 1256.1.
  - Rise 133.7 mbar × 0.115 mmol/mbar ≈ 15 mmol of liquid, the same as this morning (about 16).
  - The watcher (flat_watch.py: under 0.1 mbar/min for 10 min, bottom warming) fired at 19:45:06, flat since
    19:35:05.
- **22:19: Lucas re-armed heaters and LN2** (control page, to 06:19:27; pneumatic not armed): "I rearmed, prepare to
  start misting". AI access for bursts is still off.
  - At 22:20 the cube was warm and empty: walls 181.8-183.2 K, tree 179.3 K, Setra #4 1271 mbar true, every wall
    12.7-13.7 K above the 169.0 K dew point. Nothing to mist until it recondenses.
  - **22:20:39: the hold restarted** at his setpoints (170.0 / 168.3 / 170.75), setting A, 14 blocks of 30 min to
    about 05:21 (runs/hold_a_20261102_night.log, tree_thermo_20261102_night.log, wobble_ab_20261102_night.csv).
    First pulse opened 22:21:15.
  - The warm-up logger stopped; a 2 s logger runs from 22:20:41 for 480 min (runs/hold_20261102_night.csv).
  - Watching the recondense with recondense_watch.py, now also requiring a 10 min Setra #4 range under 3 mbar.
    Expect 1-2 h (61 min this morning from cooler walls; 80 min on 10-30).
  - Lucas, ~22:25: "Droplets for me. I installed control for the laser and chopper. I want to do some tests, then I
    will hand over to you." The laser/chopper interface is still being worked on; not to be checked until he says it
    runs. So after the settle: bursts on his cue, for his tests.
  - The hold ran 6 pulses: 334 s (the warm line), then 89-99 s each by the thermostat's clock (89-97 s by XV3 in
    the 2 s log, the Scribe's check), the tree turning every time (block 1: 5 pulses, 22:21-22:49; block 2: one,
    22:53:39-22:55:18, closed and confirmed). The tree went 179.3 K → 165.2 K at the last close (163.05 K at the
    22:56:45 disarm); the walls stayed at 180-184 K, every heater output 0, Setra #4 at 1272.
  - **22:56:45-46: Lucas disarmed heaters and LN2 from the control page**, and **XV3 reopened at 22:56:47-49**, not
    by aicontrol (its last action was the 22:55:19 close). He is cooling by hand with the valve open. The hold
    stopped ("ln2 disarmed") after block 2. I stay off the valve; the read-only logger and settle watcher keep
    running.
- **11-03 ~00:00: Lucas turned AI access on and set a new experiment:** "catch a sphere and give it impulses with
  the laser ... changing the laser power from 1.95 A to 1.5 A, waiting 5 seconds, then changing back to 1.95 A ...
  a few times with a sphere, until it vaporizes, and with multiple spheres ... record the data with the cameras and
  the picoscope."
  - The cube had recondensed under his hand cooling: Setra #4 fell 1233 → 1134 mbar at 23:31-23:51 (about 11 mmol
    at 0.115 mmol/mbar); at 00:01 walls within 0.42 K of setpoint, P 1142 and rising 1 mbar/min.
  - Laser: the panel's `/laser/api/current` (DG822 #2 CH1 → Mephisto MOD IN, 0.1 A/V on a 1.000 A dial), enabled
    by Lucas; AI access lets me command it, no key. Ramps run about 1.3 A/s, so 1.95 → 1.5 A takes about 0.35 s.
    Each POST took about 2.0 s to return, so the step time must come from the QPD trace, not the command log.
  - Scope: QPD on F/G/H (Lucas's 12:4x files: F ±2 V, G ±0.5, H ±0.2 at 10 kHz). I enabled F/G/H; H overflowed
    at ±0.2 with the trap empty (+0.197 V), so H is at ±0.5. A read 0 V and is off.
  - **00:04:45: I broke the panel's scope link.** `stream-start` at 10 kHz ran 2 s and died with an access
    violation in the driver; the next start failed (ps4000aSetDataBuffer PICO_DRIVER_FUNCTION), a block capture
    too, ping "alive false". `close` worked; `open` gives PICO_NOT_FOUND and `list` finds no unit, while Windows
    still shows the 4824A present (USB\VID_0CE9&PID_1202\JY1400294). Needs a USB replug or a panel restart.
  - 00:05:48 dry run, trap empty, no scope (scratch impulse_cycles.py dry2): 1.95 → 1.5 → 1.95 A worked, back at
    1.95.
  - ~00:21: Lucas restarted the panel; the scope came back (alive). I re-set F ±2 V, G ±0.5, H ±0.5 (A off) and
    used DAQ mode instead of streaming: 2^17 samples (13.1 s) per file at 10 kHz, ~40 ms between files, into
    picoscope-4824a/recordings/impulse_20261103/<tag>/. Lucas re-enabled the laser; I ramped it 1.5 → 1.95 A.
  - QPD sum F with the trap empty: 1.47 V at 1.95 A, 0.29 V at 1.5 A, so the step cuts the beam power about 80 %.
  - **Runs (2 s bursts, cameras recorded; script `impulse_cycles.py` logs commands and the laser readback in
    scratch d1103/):**
    - s1 00:22:48: caught, but the script's nebulizer detection never saw the burst; no laser steps.
    - s2 00:25:05: caught, lived about 30 s after the burst; 6 cycles from 11.5 s after it (2 with the sphere).
    - s3 00:27:33, s4 00:28:58, s5 00:30:22: caught; first step 5-8.5 s after the burst; 5 cycles each.
    - s6 00:32:31: only a tiny droplet, gone by about 8 s; its cycles are an empty-trap control.
  - First look (imp/steps.py): G/F and H/F jump by +0.05 to +0.09 at every step **with the trap empty too**, so
    G and H carry offsets that do not scale with F. The sphere's motion has to come from the transient shape
    (the trap's τ and ringing) after subtracting the empty-trap step, or from camera tracking.
  - The Scribe: a scope file's `Time` attribute is when it was written, the END of its 13.1 s capture (start =
    Time − 13.107 s). Corrected, each F edge comes 2.32-2.58 s after its command's t_sent, in all five runs.
- **~00:36, Lucas's new plan:** "do 10 spheres with the impulse, from 1.0 A to 1.95 A (1.5 to 1.95 wasnt a big
  enough push), then do 10 spheres with a ring up crossing 4 hz to 12 hz (I think resonance is around 7 hz). In all
  tests you should try and get bigger spheres." Watch on ids-4103060588 (scatter) with 1 Hz stills, re-nebulize
  when small.
  - Stills: scratch `watch_stills.py`, d1103/watch/ (JPEG every ~2 s in practice, stills.csv, latest.jpg).
  - The sphere is a dark disk in the beam. `sphere_check.py`: pixels in a 240 × 260 ROI more than 25 DN below the
    empty-trap median (ref_empty.npy, 11 stills at 1.95 A). Empty 0-25; i2/i3-like 1700-3000; i1 3500-5100; the
    00:42:55 sphere 6500-10000. Stills at 1.0 A read dark, so a still counts only when the beam looks high.
  - Lucas, ~00:41: "the sphere evaporated and you kept taking data for a while after it finished ... analyze the
    stills to determine whether you should halt the experiment." So `impulse_cycles.py --watch`: no start without
    a sphere (score ≥ 300); after each high hold, a still from ≥ 3 s after the up command; when the sphere is gone it
    stops the scope DAQ and finishes the camera capture (POST /experiment/api/finish). Scatter not recorded.
  - i1 00:38:12 (big, 5 cycles, gone by 00:39:37) and i2 00:39:46 (medium, 5 cycles) ran without the check, as
    did i3's first burst (00:41:23, medium, lost while I wrote the check). i3 00:42:55: big, run with the check.
  - The ring-up can't go through the laser page: ramps ≤ 1.3 A/s in 50 mA steps; the laser channel's reservation
    allows only DC levels (apply/presets/arb refused, a watchdog restores DC); the chopper's MC1F10HP inner ring
    starts at 20 Hz.
  - The cube is warming without LN2: XV3 closed since 22:59:30, Setra #4 1138 (23:50) → 1195 mbar (00:37), about
    6.5 of the ~15 mmol condensed already gone; liquid likely out around 01:15-01:30.
- **00:44: Lucas re-armed AI access (30 s, 60 min) and heaters + LN2 (to 06:59:32).** 00:44:49: the hold restarted
  (setting A, 11 blocks; runs/hold_a_20261103.log, tree_thermo_20261103.log, wobble_ab_20261103.csv).
- Lucas, ~00:45: "Lets do 1.2 A to 1.95 A." Then, ~00:54: "wait, lets not do the sine sweep." The ring-up is off.
  - i4 00:44:51 (1.2 A): 5 cycles, stopped by the check (score 24).
  - i5 00:47:08 (1.2 A, big): **ran all 30 cycles, but the sphere was gone by about 00:48:25** (only ~4 cycles had
    it). The fixed empty-trap reference failed: the beam pattern shifted (LN2 pulse) and scored ~3000 with no
    sphere. i5's cycles 5-30 are an empty-trap control, not sphere data.
  - **New check, `disk_check.py`:** reference = the 25 s of empty-trap stills just before each burst; score = area
    of the biggest compact dark region ((ref − still) > 25 DN, opened with a 5 px disk, roughly round and filled).
    Rechecked on the stills: i1 gone by 00:38:53 and i2 by ~00:40:26 (each about 1 cycle with a sphere); i3 (00:42:55)
    7200-8300 at first, 0 by 00:44:28 (its 6 cycles good); i5 0 from 00:48:27, no false positive after. `gate.py`
    takes a sphere only at area ≥ 4000.
  - 00:55:55 burst: small (1021), gone at once; finished. 00:56:28 burst: nothing.
- **00:57: the LN2 supply looks dry.** Pulse 1 (00:45:09) ran to the 6 min cap; pulse 2 (00:55:15) open 105 s; the
  tree rose 163.4 → 165.5 K throughout. Setra #4 1214 (00:45) → 1248 mbar (00:57), walls 170.7-171.0 K: the liquid is
  nearly gone. Bursts paused.
  - Recheck of i4 with disk_check: the disk shrank 4927 px (00:44:56) → 1330 (00:45:36), a linear trend to 0 at
    about 00:45:50; its cycles began 00:45:36.7, so about 1 cycle had the sphere. After that the stills read 0-1340
    px with no trend: beam-pattern shifts during LN2 pulse 1. **Cycles with a sphere: i1 1, i2 1, i3 6, i4 1, i5 ~4.**
    The check now needs 1500 px to count a sphere (was 300).
  - The Scribe: F at 1.0 A 0.002 V, at 1.2 A 0.013 V, at 1.95 A 1.44-1.57 V, so both low levels are the beam
    nearly off. F's 10-90 % rise takes 0.40-0.54 s (1.0 A) and 0.28-0.35 s (1.5 A), slower than the trap's ~150 ms
    settling (the Analysis session: Q 0.95, f0 9 Hz), so these steps should be close to quasi-static.
- **~02:09, Lucas: "Stop for tonight."** He disarmed heaters and LN2 at 02:09:05-06, during the hold's pulse 3
  (block 3, open since 02:05:33). The thermostat's close was then refused ("not armed"; it printed CLOSE FAILED), but
  the Pi showed XV3 desired 0 / state 0 and the 2 s log read it closed from 02:09:26. The hold stopped after block 3.
  - The supply stayed dry: every pulse since 00:45 ran to the 6 min cap, the tree rose to 176 K, Setra #4 1267 mbar
    at 02:09. **The liquid was gone at about 01:04** (the Scribe's reading, checked): 5 min slopes +2.67 mbar/min
    at 00:55-01:00, +0.86 at 01:00-01:05, then +0.08 to +0.12 for 30 min at 1260-1262 mbar while the walls warmed
    0.04-0.11 K/min. That matches the earlier plateaus (1256 and 1259).
  - Stopped the scatter stills; locked the laser controls (/laser/api/disable) at 1.95 A; scope idle (F/G/H on).
  - The read-only 2 s logger (runs/hold_20261102_night.csv) runs on to about 06:20.
- **~13:30, Lucas's new detection optics** ("okay, I have aligned with the second camera"). *I first wrote ~13:50;
  the Scribe drew its figure from the message at 13:37.*
  - After the tube lens, a beam splitter. One side goes to a camera that sees the whole field of view.
  - The other side: a short focal length lens to blow up the image, an iris to filter out the beam and pole pieces,
    then a beam sampler. About 1 % goes to a camera, and the rest to the QPD.
  - So the new camera sees what the QPD sees: a diagnostic for pole-piece drift inside the chamber.
  - The panel lists five cameras. `ids-4103060615` (C1285R12M, 792 × 782, 26 fps) is not one of the AI's roles in
    `xsphere_daq/experiment.json`. Adding a role there needs a panel restart. Asked Lucas which camera it is.
  - **It is the QPD-view camera; added as role `qpdview`** (Lucas: "Yes, add it").
    - `xsphere_daq/experiment.json`: a fifth camera role, and in `shot_defaults.cameras`.
    - `xsphere_daq/agent_mcp.py`: the camera help text and the instructions now name five roles.
    - Tests: 145 passed, 10 skipped. **Takes effect at the next panel restart**, which Lucas times because it drops
      every camera feed briefly.
  - The scratch `life_fit.py` and `wait_mist_window.py` now read today's 2 s log through `HOLD_CSV`, and
    `life_fit.py` prints the calibrated b0 per band. It reproduces burst_20261101_135646 (−16.58, −16.41).

---

## 2026-10-30 — rig_status and the Experiment tab read the generator's output too

- **Follow-up to the 2026-10-29 history fix.** `conditions()` showed the DG822 session's cache. It feeds:
  - the Experiment tab;
  - rig_status's "Nebulizer: output" line, its readiness block and its "may burst" verdict.

  It now calls `nebulizer(fresh=True)`, like the history: one `:OUTPut1:STATe?` per call, under the session's lock.
- **When the generator cannot be asked, its output is unknown.** A fresh read with no answer now gives `output: None`;
  it used to keep the stale cached value.
  - Readiness then says "generator not available: could not read CH1's output", not "nebulizer output is already
    ON". This applies wherever readiness is checked: `/api/readiness`, a burst's refusal and the status.
  - rig_status prints "output unknown" whenever the generator is unavailable (`agent_mcp.py`).
  - The Experiment tab already showed "unavailable" there, without an on/off state.
- **Extra queries.** The Experiment tab polls every 2 s once opened, while the browser window is visible: 0.5 a second.
  rig_status, shots, run snapshots and journal notes add one each. The front-panel check in the 10-29 entry covers
  these too.
- **Tests:** `tests/test_nebulizer_history.py` now has 6.
  - Two new ones, plus status checks in the simulator test.
  - With only `conditions()` back on the cache, the 3 status tests fail and the 3 history tests pass.
- **Still on the cache:** a shot's recorded generator state (its settings for the record) and the run executor's
  availability check.
- **Takes effect at the next panel restart.**

---

## 2026-10-29 — Dashboard: remove a camera (✕) and add one, without a restart

**Why.** Lucas: "On the dashboard I want to be able to remove a camera ... and there should be a way to
add cameras." The dock now changes its roster while it runs (xsphere-camera-dock's log, same date); this
repo owns the seam around it. Committed 2026-11-09; live since the 11-08 panel restart.

- **Dashboard.** Each tile has a ✕ that asks first (the safe answer under Enter); a 409 shows its reason
  in place (recording, timelapse, or a capture using the camera). "+ camera" opens a box: type a token
  (`zelux:32943`, `ids:4103060615`, `sim`) or press scan, which lists attached units
  (`/cameras/drivers?scan=1`; it touches the hardware, so only on the button). A ✕ removes the camera
  from the panel for every page; "arrange"'s − only hides it in this browser. The buttons show only once
  the dock answers `/drivers`, so a page served by an older panel shows none.
- **Kept on disk with `--roster FILE`.** Every add or remove writes the file atomically; a restart
  brings up the file's cameras, and the command line only seeds a file that does not exist yet. No file
  and `[]` differ: `[]` means every camera was removed, and a restart must not bring them back. An
  unreadable file falls back to the command line, loudly. `launch_daq.bat` does not pass `--roster`
  yet, so on the rig a change lasts until the panel restarts.
- **Busy guard** (`_camera_busy`): while `rig.action_lock` is held (a burst, a watch, a run-list step),
  a camera that plays a role cannot be removed. A camera no role points at can always go.
- Tests: `tests/test_panel_roster.py`, hardware-free.

---

## 2026-10-29 (night) — Toward a droplet that lasts: the pressure lag, and a live shrink-rate meter

Lucas asked how to make a droplet last indefinitely in its saturated vapour. The approach agreed in chat:
- Use the droplet's shrink rate b = d(d²)/dt as a thermometer: about −100 µm²/s per K of superheat.
- Remove the pressure wobble.
- Measure the beam's and the gradients' share.
- Null what remains with the setpoints.
- Hold the droplet with a slow loop on its size.

The surface-tension floor is about 1-2 mK: in perfectly saturated vapour a 30 µm droplet lasts about 70 min and a
50 µm one about 5 h (lifetime ∝ d³). This entry is step 1, done off the rig.

- **`runs/wobble_check.py`** (read-only). It covers every shrink rate measured on a resolved sphere on 10-28 and 10-29:
  21 windows, of which 12 undisturbed, 1 in mist and 8 pumping.
  - Each window is matched to the chamber pressure: Setra #4, or Setra #1 for 03:4x with every valve open.
  - From that it takes D, how far the pressure sits below its own τ-minute low-pass, in mbar.
  - **All windows, τ = 2 min: b = −14.4 − 1.48 D µm²/s, r = −0.97.** Heat-flow theory predicts −1.54 per mbar
    (100 µm²/s per K at 65 mbar/K). The pumping windows, out to −162 µm²/s, sit on the same line.
  - **The 12 undisturbed windows:** r = −0.55, −0.64 and −0.70 at τ = 0.5, 1 and 2 min, then −0.44 at 5 min and
    −0.16 at 10 min. The slopes are −0.9 to −1.3.
  - **The slowest rates (−5 to −6 µm²/s)** all came while the pressure was rising: after a pump-down, or in mist.
  - **The fastest (−15, −26)** came while it fell. The 15:46 droplet sits about 7 below the line, which fits the trap
    still lagging the 171 → 168 K cool-down.
  - **Reading:** the gas at the trap catches up with a pressure change in about 1-2 min, so changes on that scale
    reach the droplet at the theory's rate.
    - The LN2 cycle's swings give D of about ±2-4 mbar, which is ±3-6 µm²/s.
    - The static part, b0 ≈ −14 µm²/s (≈ 0.14 K), is the larger term, so the beam and gradient tests matter as much
      as quieting the LN2.
  - **Caveats:** only 12 undisturbed windows, some from one sphere; three came right after pump-downs; the sizes are
    mixed.
  - Writes `runs/wobble_check.png`.
- **`runs/shrink_meter.py`** (read-only). It runs live (the panel's `/experiment/api/look/closeup`, 5 Hz, 24-29 ms
  per frame) or on a recorded capture (`--replay OBS_ID`, `--pcsv` for the pressure).
  - It sizes with `sphere_size.py`'s measurement, through a streaming version of its tracker and sphere choice.
  - Every 10 s it fits d² over the last 20 s, with merges handled as in `sphere_size.py`.
  - Each report gives d, b ± σ, Setra #4, D and b0 = b + 1.48 D. When a sphere is lost, it fits the whole track.
  - CSVs: `runs/shrink_<stamp>.csv` and `…_reports.csv`; a replay writes into the capture's obs folder.
- **Meter replays against `sphere_size.py`:**

  | Capture | Meter | Offline |
  |---|---|---|
  | 10-28 S1, sphere 1 | −11.1 to −14.1 (20 s windows) | −12.1 |
  | 10-28 S1, sphere 2 | −11.6 (whole track) | −11.6 |
  | 10-28 16:57, before the pump | −4 to −8 | −5 to −12 |
  | 10-28 16:57, pumping | −55, −150 | −51, −162 |
  | 10-29 17:00 droplet | −14 ± 5 | −10.4 |

  - The 17:00 droplet is tracked only from 17:00:13: the beam toggling flips it between bright and dark.
  - Earlier fits ran on epoch timestamps and returned b = 0. Fixed by fitting relative to the window end.
- **Live run** at 23:33, 90 s, cube warm, no sphere: it found the gap band at y 169-308, about 35 px higher than at
  17:00, and read P from the Pi. D needs 4 min of history before it prints.
- **`runs/size_method_figure.py` → `runs/size_method.png`** shows Lucas how the diameter is measured, on four
  recorded frames.
  - The figure shows the contrast map, the ring-averaged profile with the rim peak, and its outer half-peak (the
    edge). The cross-check is the area inside that half-peak contour.
  - Edge and area agree within 1 µm at quality ≥ 0.93: spheres of 53, 26 and 13 µm.
  - The beam-on 17:00 frame, at the gap edge, has quality 0.32 (edge 8.1, area 12.0 µm) and stays out of fits.
  - S1 sphere 1's d² line gives −12.0 µm²/s. It bends below the line in its last ~5 s above the 12 px floor: blur
    or real.
- **Lucas: the AI cannot switch the beam, so plan with the LN2, valves and heaters only.** The plan is
  `runs/superheat_20261030_plan.md`, not agreed yet. Its phases:
  1. a quieter LN2;
  2. bursts at both ends of the LN2 cycle;
  3. a gap scan, testing whether the walls or the trap set the static 0.14 K;
  4. a pressure-rise test with the heaters, then with the bottle.
- **His question: do spheres grow above +20 mbar?** It is the pressure's rise above its 2-min mean that counts,
  not its level.
  - b crosses zero at D = −9.7 mbar (all windows) or −15.4 (undisturbed only).
  - No sphere has been measured beyond −10.
  - Holding D there needs a rise of 5-8 mbar/min. That costs 0.7-1.8 mmol per rise, the whole film within minutes.
  - Tonight's hold: D had a standard deviation of 2.6 mbar (3.9 µm²/s of b). It ran −1.7 mbar 0-2 min after a pulse
    and +1.1 at 14-18 min.
- **Lucas agreed two steps only: "Get to a reasonable temperature for nebulizing and then get rid of the pressure
  wobble."** The rest of the plan waits for more detail.
- **Step 1, the cool-down (10-30, 00:01-01:38).** It started from a warm cube: walls 178.3-179.8 K, Setra #4
  1246.6 mbar true. The setpoints stayed at top 170.0, bottom 168.1 and nozzle 170.75, with `thermo_keeper.py`
  pulsing XV3 (tree above 146 K, close when it turns).
  - The first pulse ran 337 s before the tree turned, because the line was warm.
  - By 01:38, after 12 pulses, the walls were on average within 0.21 K of their setpoints, and Setra #4 was 1131.9
    mbar true. *Corrected 10-31 (the Scribe's check, confirmed in `hold_20261030.csv`):* it was not flat. It rose
    from 1124.8 at 01:32 to 1132.1 at 01:38, about 1.2 mbar/min, with the bottom PV 0.37 K over its setpoint.
- **Step 2, the wobble A/B, started 01:40:32.** `runs/wobble_ab.py` runs four 30-min blocks, A, B, A, B:
  - A is tonight's pulses: close when the tree turns, at most 6 min, 4 min gap.
  - B is short pulses: at most 45 s, 3 min gap.
  - The cool-down loop was stopped between pulses, with XV3 closed and no loop process left. `--last-close` (new)
    carries the real last close (01:34:31) into block 1's gap.
  - The logger writes `runs/hold_20261030.csv` every 2 s. Block marks go to `runs/wobble_ab_20261030.csv`.
  - `runs/wobble_ab_report.py` scores each block by D's standard deviation, from fresh Setra #4 readings only
    (22 % are over 10 s old). The aim is ≤ 1 mbar, against 2.6 in the evening hold.
- **Block A ran clean (01:40-02:10, 2 pulses). The test was paused at 02:13 for Lucas's pump-downs:** block B was
  stopped before its first pulse, between pulses, and the hold went back to A's pulses.
- **Pump-down 1 (02:14-02:23): Lucas pumped on a trapped 46 µm sphere.**
  - **Through the needle valve:** Setra #4 went from 1132 to 967 mbar. *Corrected 10-31 (the Scribe's check,
    confirmed in the logs):* every gauge froze 02:14:15-02:14:43 (Setra #4 age up to 26 s), so the pumping's start
    isn't logged. The first fresh reading was about 1060 mbar at 02:14:43-45, then about 2.6 mbar/s to 967 at
    02:15:20.
  - *Corrected 10-31:* the sphere's last good fit was 25.7 µm (32.5 px, quality 0.95) at 02:14:43.2
    (`shrink_20261030_021422.csv`), not ~16 µm at 02:14:46; the 1 Hz frames show a speck at 02:14:47-48. Its d²
    rate rose from about −30 to −83 to −111 µm²/s over 02:14:22-43 (the Scribe's fits).
    Lucas: spheres sometimes just evaporate to a small size this way.
  - **Through the main bottle:** 967 → 613 mbar in 4 s (02:15:20-24), then 96 mbar by 02:15:34. It crossed the
    triple point in about a second, and the puddle flash-froze (Lucas). *Added 10-31 (the Scribe's check):*
    Setra #4 then has a gap, 02:15:34-02:16:58. Setra #1 bottomed at 10.8 mbar true at about 02:16:00, so the
    chamber probably went well below Setra #4's next reading.
  - **Recovery:** back above 816 mbar at 02:22:22, then 866 → 1124 mbar in 20 s from 02:22:38.
  - **Next:** the same with a large sphere, pumping fast through the bottle once a puddle has re-formed.
  - **Estimate (not measured):**
    - Freezing costs a sphere about 20 % of its mass: cooling to 161.4 K plus the heat of fusion, about 7 % off
      its diameter.
    - Free-floating, it may supercool first.
    - Frozen at ~90 mbar, it sits ~33 K below walls at 168-170 K, so it would sublime in seconds (−2000 µm²/s).
  - **Topdown caution:** the bright floor at 02:14 was taken with the nebulizer on. A clear floor afterwards does
    not by itself mean the puddle had gone.
- **Loops and recording during the pump-downs:**
  - The LN2 thermostat's 150 mbar chamber guard tripped at 02:15:33 (no pulse open). It was restarted at 02:17 with
    `--p-lo 5`.
  - An ESP32 dropout disarmed the AI heaters at 02:48:18. The thermostat closed pulse 4 on exit, and the keeper
    waits for a re-arm.
  - `runs/hold_watch.py` got `--ignore-arms`, to log through disarms; the logger runs with `--p-lo 0`.
  - The 1 Hz pictures are panel monitors (480 px JPEGs, written only when a monitor stops):
    - `runs/obs/monitor_20261030_021351` (02:13:51-02:46:56, 1984 per camera, 287 MB);
    - `monitor_20261030_024815` from 02:48:15 on.
  - The shrink meter's frame CSVs are `runs/shrink_20261030_021422.csv` and `runs/shrink_20261030_024817.csv`.
    The second monitor ended at 02:59:08 with 654 snapshots per camera (96 MB). Both were stopped when Lucas left.
- **02:55, Lucas done for the night:** "You can continue your tests. Please document them and dont use the
  pneumatic valves. You may use the heaters and ln2 valves." He disarmed the pneumatics (02:51) and armed the
  heaters and LN2 until 14:52Z.
  - He also said: "the heater disarm is tripping. We need to fix that in a parallel session." That session is
    "Stop ESP32 dropouts from disarming the AI heaters". It works in `xsphere-slow-control`
    (`aicontrol/arms.py`, `slowcontrol/controllers/interlocks.py`), on a branch, deploying nothing.
- **The LN2 loop now rides through interlock-only heater disarms** (`tree_thermo.py --ride-interlock-disarms`,
  passed on by `thermo_keeper.py` and used by `wobble_ab.py`).
  - When the slow-control interlocks drop the heaters arm (a GHS ESP32 dropout), the heater PIDs keep running.
    The loop goes on only while every PID holds its wall: setpoint 100-300 K, PV no more than 1 K below it.
    Otherwise it stops, and the keeper retries every 60 s.
  - These still stop it as before: a Control-page disarm, an expired arm, the LN2 arm off, aicontrol's PV
    interlock, a stale or out-of-range Setra #4.
  - Checked against 11 crafted `/api/state` payloads (all as expected).
  - Why: without it, the first dropout of the night would have stalled the unattended test until morning.
- **Hold restarted at 02:56:** pulse 1 ran 02:56:48-02:59:41, after an 8-min LN2 gap. It was swapped for the
  riding hold at 03:00 (guard 850-1400 mbar), between pulses. The logger runs to morning.
- **Plan for the night:**
  1. Settle.
  2. A fresh A, B, A, B set: the cube changed after the pump-downs, and block A at 01:40 stays for reference.
  3. Score it with `wobble_ab_report.py`.
  4. Hold with the better setting until about 10:30, then stop the loop with XV3 closed, before the arms
     expire at 10:52.
- **Settled at 03:08:14:** walls within 0.29 K, Setra #4 1141.9 mbar true.
  - The pressure had risen from 1125 to 1143 mbar during and after the LN2 gap (02:45-03:03) and was coming
    back down (1141.6 at 03:07).
  - That relaxation should add only about 0.3 mbar to block 1's D standard deviation. Block 3, also A,
    checks it.
- **The heater-disarm fix is ready but not deployed:** branch `claude/heater-arm-esp32-grace` (1c20b49) in
  `xsphere-slow-control`, built on b51f193, the code the Pi runs.
  - On a GHS ESP32 dropout, aicontrol now keeps the AI heaters arm (refusing heater writes) for 120 s, then
    disarms.
  - The parallel session reports 1396 tests passing. Its 31 new tests (`tests/test_aicontrol_grace.py`) pass
    here too.
  - The write-up, with deploy and rollback steps and open questions, is that branch's `docs/session-log.md` and
    `docs/level-stale-grace.md`. Deploying is Lucas's call.
- **The A, B, A, B set started at 03:09:27,** after the hold was stopped between pulses (last close 03:06:02,
  XV3 closed, no loop left). Marks go to `runs/wobble_ab_20261030_night.csv`. Score it with
  `python runs/wobble_ab_report.py --marks wobble_ab_20261030_night.csv`.
- **The set finished at 05:10:07** (exit 0; every block ended with XV3 closed). No ESP32 disarm came during it.
  Scored after each block's first 5 min; figure `runs/wobble_ab_20261030_night.png`:

  | Block | Setting | Time | Pulses | D std (mbar) | Tree (K) | Setra #4 (mbar true) |
  |---|---|---|---|---|---|---|
  | ref | A | 01:40-02:10 | 2 | 1.47 | 143.9-147.2, flat | 1126, flat |
  | 1 | A | 03:09-03:39 | 2 | 2.59 | 143.3-147.2, flat | 1143 → 1117 → 1130 |
  | 2 | B | 03:39-04:10 | 8 | 1.39 | 145.3 → 154.6 | 1130 → 1142 |
  | 3 | A | 04:10-04:40 | 4 | 2.60 | 155.4 → 144.8 | 1143 → 1111 |
  | 4 | B | 04:40-05:10 | 7 | 1.42 | 144.8 → 153.4 | 1111 → 1137 |

- **B cannot hold the tree.** Its 46-48 s pulses never dipped it: 0.0-0.1 K each, against 1.4-4.3 K for A's pulses.
  The probe stayed at 0.802 V, so no liquid reached the vessel before the valve closed.
  - B had about A's LN2 duty (18-22 % open), yet the tree warmed 0.3 K/min through both B blocks, and the
    pressure rose with it.
  - The cool-down saw the same thing from the other side: a warm line takes minutes before cold reaches the tree.
- **B's lower score is not a quieter LN2.** Under B the pressure was drifting with the tree, and the pulses left
  no mark of their own.
  - Both A blocks that scored 2.6 started with the pressure moving.
  - Block 1 started in the relaxation after the 02:45-03:03 LN2 gap. It fell 26 mbar in 14 min, far more than
    the 0.3 mbar I expected at 03:08.
  - Block 3 started by pulling the tree back from block 2's drift.
  - The one steady A block, at 01:40, scored 1.47, the same as B.
- **Reading:** the pressure follows the tree's slow swings: block 3's 9.5 K pull-down brought it down 34 mbar, about
  10 min later. Single A pulses with the tree steady moved it 0-2 mbar. So far the wobble target (≤ 1 mbar) is
  not met by either setting, and a steady tree matters more than the pulse shape.
- **The plan's own short-pulse setting was a 2 min gap, not 3.** I had widened it so each pulse's cooling would
  show before the next. It is added to `wobble_ab.py` as setting C (45 s pulses, 2 min gap) and runs next.
  If its pulses also never reach the tree, it fails like B. `wobble_ab.py` also takes `--block-start` and
  per-block minutes (`C:40`). `wobble_ab_report.py` takes `--out` and plots only the blocks' span.
- **05:11: hold back on A** (`thermo_keeper.py`, riding, guard 850-1400 mbar, until 10:29) to pull the tree back
  from block 4's 153.5 K. C takes over at a pulse boundary once the tree has settled.
  - Four pulses (93-114 s, each closed by the probe) brought the tree to 146 K by 05:29. The pressure dipped as
    after block 3: 1140 mbar at 05:20, 1113 at 05:36.
- **05:36:19: block 5, C, for 50 min,** after the hold's close at 05:35:44. The hold was stopped in the gap,
  with no loop process left and XV3 closed. It starts where block 4 (B) did, with the pressure rebounding after a
  pull-down. Then the same sequencer holds on A until 10:25 (`--blocks C:50,A:238 --block-start 5`).
- **C fails like B; stopped by hand at 05:56:15, after its 5th close (XV3 closed, no loop left).**
  - No C pulse dipped the tree: after each open it never went below its value at the open. The probe stayed at
    0.80 V.
  - Over the 12 min from its first pulse, the tree warmed 0.37 K/min with XV3 open 31 % of the time. B had warmed
    it 0.35 K/min at 23 % open over the same 12 min of block 4. The extra open time bought nothing.
  - **So 45 s pulses deliver nothing to the tree, with a 2 or 3 min gap.** Every pulse has to cool the line first,
    and the cold reaches the tree only after 1.5-3 min. Tonight's A pulses closed at 93-192 s, once the tree
    had turned or liquid had reached the probe.
  - Block 5 is written into the marks file by hand. It is too short and too far from steady to score.
- **A short-pulse thermostat cannot quiet the LN2 here.** What is left to try needs Lucas: a pulse that closes
  sooner after the tree turns (`--drop` below 0.4 K, near the 0.1 K resolution), or a steadier tree from other
  means.
- **05:56:56: hold on A in nine 29.8-min blocks until 10:25** (blocks 6-14, `--last-close 05:56:04`). Each
  block is scored, which also gives A's wobble in steady state over several hours. A first launch got its length
  wrong (30 min, from a typo) and was restarted before its first pulse.
- **A in steady state wobbles about 2.4 mbar, not 1.5.** Block 6 (pulling back from C) scored 1.82, block 7
  (steady, 06:27-06:57) 2.40. That is the evening hold's 2.6 again. The quiet 01:40 block was the exception.
- **Where the wobble comes from** (`runs/wobble_mechanism.py` → `runs/wobble_mechanism_20261030.png`, 06:05-07:00):
  - The tree swings about 4 K per LN2 cycle (143.2-147.2 K). Pulses come in pairs. The first closes as the tree
    turns and dips it about 1 K. The second, 4 min after the first closes, finds the line cold and dips it
    3.3 K.
  - The heater PIDs do not hold the walls against that swing. The walls move ±0.4 K around their setpoints,
    following the tree about 5 min later: below the setpoint while the tree is cold, above it while it is warm.
  - The pressure follows the bottom wall, the liquid's side, about 3 min later: r = 0.90, 26 mbar per K of
    bottom PV. It follows the top (r 0.69) and nozzle (r 0.73) walls less well, and the tree itself 7 min
    later (r 0.70).
  - So P swings 1117-1136 mbar per cycle. It rises for about 10 min from the first pulse of a pair and peaks
    about 4 min after the second, as the walls catch up with the warm tree. That rise is the evening hold's
    "D −1.7 mbar just after a pulse".
  - The 01:40 block had the same tree swing, but the pressure moved only 1-2 mbar after each pulse. What
    differed (the liquid before Lucas's pump-downs, or the heater outputs) is not known.
- **What could make it quieter (not tried; Lucas's call):**
  - A smaller tree swing: avoid the second, cold-line pulse of each pair, for example with a longer gap or a
    shorter cap after a pulse that turned the tree.
  - Walls that reject the swing better: stiffer heater PIDs, or a feed-forward from the tree. That is slow
    control's side.
- **The hold ended at 10:26:18, as planned.** Block 14's last pulse closed at 10:26:11 (confirmed), and the
  sequencer finished. No loop process is left, and XV3 reads closed. Nothing on the LN2 runs now, so the cube
  starts to warm. The 2 s logger runs until about 10:56 and records the warm-up. The heaters and LN2 arms expire
  at 10:52 (14:52Z).
  - No ESP32 disarm came all night after 02:48 (auto-disarms still 11), so the ride-through never had to act.
  - **After the release** the tree warmed 0.29 K/min: 146.3 K at 10:31, 154.7 at 11:00. Setra #4 rose from
    1129 to 1142 mbar true, and was climbing about 0.7 mbar/min by 11:00. The walls stayed within 0.2 K of their
    setpoints, but the bottom heater was at 0 % from 10:41, so the bottom wall is no longer held. The logger
    stopped at 11:00:12, its 480 min up. Nothing runs on the rig from this side now.
- **11:16: hold restarted at Lucas's word ("Yes, after I re-arm").** He re-armed heaters and LN2 at 11:15 (until
  23:15Z, 19:15 EDT). The tree was at 157.8 K and Setra #4 at 1146.9 mbar true.
  - The settings are the night's: A, riding through interlock-only heater disarms, guard 850-1400 mbar.
  - It runs as fifteen 30.3-min blocks (`wobble_ab.py --block-start 15`, marks `runs/wobble_ab_20261030_day.csv`)
    until 18:50, 25 min before the arms expire. Each block is scored, to follow the quiet and noisy hours.
  - The 2 s logger restarted too, appending to `runs/hold_20261030.csv`.
- **11:21:43: the hold stopped for the heater-grace deploy.** Lucas had the heater-disarm session deploy it, and
  restarting `xsphere-aicontrol` drops the arms.
  - The loop stopped on "ln2 disarmed", 43 s after its only pulse closed (11:16:25-11:20:59, 275 s, warm line;
    the tree went 157.9 → 159.3 K before turning). XV3 read closed and no loop process was left.
  - It relaunches once Lucas re-arms, with `--last-close 11:20:59`.
- **13:22: no re-arm in two hours, and the liquid has boiled off.** The watcher's 120 min ran out with both arms
  off; a new one waits up to 5 h. With no LN2 since 11:21 the tree warmed 157.0 → 169.1 K, and the walls ended
  5.5 K (bottom), 3.6 K (top) and 1.9 K (nozzle) over their setpoints, with all heaters at 0 %.
  - Setra #4 rose 1153 → 1266 mbar true by 12:40, following the bottom wall at 32-69 mbar/K. From 12:40 it
    stopped (≤ 5 mbar/K, 1269-1273 mbar) while the walls kept warming 0.5-0.9 K per 10 min: no liquid is left,
    the xenon is all vapour.
  - So the relaunch starts with a cool-down from a 169 K tree, which has to recondense the xenon before there is
    anything to nebulize.
- **13:40: hold relaunched at Lucas's word ("Yes, I'll re-arm").** He re-armed the heaters at 13:38:59 and LN2 at
  13:39:00 (until 01:39Z, 21:39 EDT). The tree was at 170.4 K, the walls 173.6-174.9 K, Setra #4 1273 mbar true.
  - Fifteen 30.2-min A blocks (`--block-start 16`, marks `runs/wobble_ab_20261030_day.csv`) until 21:14, 25 min
    before the arms expire. `--last-close 11:20:59` lets the first pulse open at once (without it the sequencer
    assumes a close just now and waits the 4 min gap).
  - The 2 s logger restarted at 13:40 to run until 21:45, appending to `runs/hold_20261030.csv`.
  - **The cool-down took 80 min.** The first pulse ran 336 s and the tree rose 170.4 → 171.9 K before turning (warm
    line). From the second pulse the tree fell about 0.7 K/min and was back under 148 K at 14:26. The walls cooled
    only 0.06-0.25 K/min while the tree was above 157 K, then 3-4× faster: the bottom reached its setpoint at 14:41,
    about an hour sooner than those first rates said.
  - Setra #4 held 1275 mbar until 14:13, then fell 24 mbar in 4 min as the xenon condensed. It began while every
    wall RTD still read 172-175 K, 3-5 K above the 169 K dew point (the tree was at 154 K), so it condensed on a
    spot colder than any RTD. It undershot to 1112 mbar at 14:50, with the bottom 0.6 K under its setpoint. From
    15:00 to 16:00 it ran 1122-1142 mbar (*corrected 10-31, the Scribe's check; this said 1132-1142*), with every
    wall within 0.4 K of its setpoint.
  - The first settled block, 19 (15:12-15:42), scored D std 1.49 mbar, mid-range for A. Block 16 (13:40-14:11),
    with no liquid in the cube, scored 0.22 mbar while the tree swung 157-172 K. The wobble needs liquid: it is the
    liquid's vapour pressure following the walls.
- **16:06: the LN2 supply looks empty.** The pulses had been getting longer: 172 s (15:48), 233 s (15:58), then two
  that ran the 6 min cap (16:06, 16:16) while the tree rose through both (146.9 → 149.8 K, 151.5 → 155.0 K) and the
  probe stayed dry. XV3 read back closed after each. At 16:22 the cube still held: Setra #4 1139 mbar, walls within
  0.4 K of their setpoints, the top heater at 0 %. Lucas was told (one push): refill to keep the hold, or stop it.
  - With no answer the hold kept pulsing (every pulse to the 6 min cap; it would cool again by itself after a
    refill). All heaters were at 0 % from about 16:55. Setra #4 followed the bottom wall up at 34-56 mbar/K, 2.9-3.3
    mbar/min, and passed 1200 mbar at 16:53. At 17:15 it stopped following (≤ 2 mbar/K), and it has been flat at
    1269.3 mbar since 17:20: the liquid was gone about 70 min after the last pulse that cooled (15:58-16:02),
    against 79 min at midday.
- **17:38: Lucas changed the LN2 dewar.** The hold was still running and a pulse had been open since 17:36:53
  (tree 168.75 K, walls 172.1-173.0 K, Setra #4 1269.5 mbar). With the line warm again, the first pulse or two
  may run long before the cold reaches the tree. From the 13:40 cool-down the cube should be settled around
  18:45-19:00, leaving about two hours of hold before 21:14.
  - It went faster than at 13:40. The pulse open at 17:36:53 turned the tree after 302 s (warm line), and the
    pulses after it closed in 89-107 s, some on the probe. Setra #4 began to fall at 18:01, the tree's 2-min mean
    was under 148 K at 18:17, and the bottom wall reached its setpoint at about 18:30. Setra #4 dipped to about
    1117 mbar and was steady at 1122.8-1125.0 mbar by 19:00, with every wall within 0.2 K of its setpoint.
- **21:15:33: the hold ended** ("all blocks done"). The last pulse closed on the probe at 21:11:06 (CLOSE ok
  21:11:08). XV3 read closed at 21:15:43 and no loop process was left. The arms expire at 21:39 and the logger
  stops at 21:45. Nothing else runs on the rig from this side.
  - At 21:45:11, the logger's last row: tree 154.7 K, Setra #4 1134.1 mbar, walls within 0.35 K of their
    setpoints, the bottom heater at 0 %. From the day's two warm-ups the liquid should last until about 22:30.
- **Where in the LN2 cycle it is calm** (Lucas: the most stability is between fills, while the heat change is
  gradual and the PID keeps up). Binned by minutes since a fill opened:
  - On the evening's settled blocks, D averaged −0.09 to +0.16 mbar from 0 to 10 min after a fill opened. It was
    +2.0 and +1.5 mbar at 12-14 and 14-16 min, when the bottom wall was 0.07-0.14 K under its setpoint.
    *Caveat added 10-31 (the Scribe's check):* in blocks 26-29 the fills came every 10-12 min, so nothing was
    sampled past 12 min. The 12-16 min values come from one cycle, block 30's 20-min gap after 20:48:59. The
    night's blocks (next bullet) are the evidence across many cycles.
  - The night's settled A blocks show the same, larger: −0.4 to −0.9 mbar for 0-8 min, then +1.7 to +2.1 at
    12-18 min, with the bottom 0.06-0.21 K under its setpoint.
  - So the disturbance is each fill's cold reaching the bottom wall, about 12 min after the fill opens, faster than
    its PID can follow. Bursts timed 0-10 min after a fill opens avoid most of it.
- **Next experiment proposed: the gap scan,** `runs/gap_scan_20261031_plan.md`, for 10-31 with Lucas at the rig.
  It asks whether the walls or the trap set the static superheat (b0 ≈ −14 µm²/s, now at least 10× the wobble's
  part), with one big step to a 0.5 K gap first. **Agreed by Lucas at 22:24, and he asked to start it now.**
- **22:25: gap scan, step 0 (cool down and hold).** Heaters and LN2 armed (since 19:40, until 03:40). AI access
  off, so no bursts yet. Setra #4 1185 mbar and rising, tree 162 K, the bottom 1.3 K over its setpoint (top +0.26,
  nozzle +0.05 K; *corrected 10-31, the Scribe's check; this said all walls 1.1-1.3 K over*), heaters at 0 %: the
  cube was still warming from the 21:15 release and some liquid was left.
  - The A hold runs as ten 28.9-min blocks until 03:15, 25 min before the arms expire (`wobble_ab.py`, marks
    `runs/wobble_ab_20261031.csv`, log `runs/tree_thermo_20261031.log`, `--last-close 21:11:06`).
  - The 2 s logger writes `runs/hold_20261031.csv` until about 03:49.
  - Settled by about 23:30: Setra #4 1113-1119 mbar, walls within 0.2 K of their setpoints. (*The Scribe, 10-31:*
    Setra #4 peaked at 1220 mbar at 22:41, dipped to 1102 at 23:10, and sat at about 1115-1120 after 23:30.) Lucas swapped the
    dewar at about 23:50; the pulses after it closed normally (00:00 on the probe after 115 s, 00:11 after 148 s).
  - **01:17:35: AI access on** (60 min, 30 s budget). The shrink meter runs live (`shrink_meter.py --minutes 300`).
  - **01:18:00 check burst (1 s, 6 min after a fill opened): it drummed.** The top-down camera showed the liquid
    on the nebulizer rippling during the burst and settling within 0.3 s after; the close-up and wide saw nothing.
    The film is too deep (as Lucas saw at 16:40 on 10-29, at Setra #4 ~1092-1128, before the bottom went 167.7 →
    168.1 and it misted at 1124-1130). Setra #4 is 1118 mbar. Per the plan: ask Lucas for the bottom +0.1 K.
  - **01:37:22: bottom setpoint 168.1 → 168.2 at Lucas's yes** (`aic.py set`, confirmed). Today's gaps are now
    1.55 K (top) and 2.43 K (nozzle) calibrated, and the 0.5 K step becomes top 168.95, nozzle 168.82.
- **01:49: paused for the night** (Lucas: "I'm going to bed. Let's continue in the morning").
  - He disarmed LN2 (01:49:25) and the heaters (01:49:30) from the control page. The hold stopped at 01:49:24 on
    "ln2 disarmed"; its last pulse had closed at 01:47:56 (CLOSE ok). No loop process was left.
  - **XV3 opened at 01:49:33 from the control page** (`valve_cryostat_desired` true, auto-close on): not the AI's,
    whose arm was already off. Lucas confirmed it was his overnight fill.
  - Stopped: the watchers, the settle watcher and the shrink meter. No spheres were trapped tonight; one burst
    (01:18) was fired. AI access was still on at 01:50 and expires by itself at about 02:17.
  - The 2 s logger keeps writing `runs/hold_20261031.csv` until 08:30, to record the night.
- **The night (`runs/hold_20261031.csv`): the cube was parked frozen.**
  - Lucas's fill ran 01:49:33-01:55:25 (6 min). It filled the vessel to the probe (1.93 V); the vessel was dry
    again by 02:41, and the tree bottomed at 96.5 K at 02:50.
  - **02:01:19-23: every setpoint went to 4.0 K** (gradient mode, base 4.0 K), so the heaters went off. Not the
    AI's: `runs/aic_writes.log` ends at 01:47:58. The same park as the 10-25 overnight fills.
  - Setra #4 crossed the triple point at 02:10:43, with the walls at 161-162 K, and sat on the gauge's floor
    (2.68 mbar) 03:24-04:03. The walls bottomed at 118.1 K (nozzle, 03:20) and 123.3-123.5 K (top and bottom,
    03:42).
  - Then everything warmed by itself, 0.10 K/min over the last hour.
  - **08:30:** walls 150.5-152.7 K (calibrated), tree 150.6 K, Setra #4 260 mbar and rising about 2 mbar/min. That
    is the vapour pressure of solid xenon at about 147 K, 3-4 K under the coldest wall RTD: the xenon is solid.
    Left alone, it would reach the triple point at about 11:00.
  - The logger restarted at 08:31 into the same file for 8 h (`--sat 101`, so heaters at 100 % during a warm-up
    don't stop it).
- **Where the gap scan stands, for the morning:** step 0. The film drummed at 01:18 with the bottom at 168.1; the
  bottom has been at 168.2 since 01:37 to thin it, not yet checked with a burst. Then the baseline at today's gaps,
  and the 0.5 K step (top 168.95, nozzle 168.82). Needed: heaters and LN2 armed, AI access, the beam, and a
  warm-up from frozen: the setpoints back (bottom 168.2, top 170.0, nozzle 170.75) with the A hold, then the film
  checked again, since the xenon has frozen and will melt again.
  - The PIDs will run at 100 % on the way up, and pid_saturated drops the AI heater arm after 5 min at 99 % or
    more. So arm the heaters once the walls are near their setpoints: the AI needs that arm only from the 0.5 K
    step. LN2 can be armed from the start.
- **Morning: gap scan step 0, a cool-down after all.**
  - The xenon melted by itself: Setra #4 crossed 816 mbar at 11:38:26 (walls 168.8-170.1 K), then jumped 819 → 985
    mbar between 11:40 and 11:43, likely melt running onto warmer surfaces and evaporating. The walls were already
    169-171 K, above the bottom's 168.2, so step 0 became a cool-down, not the warm-up written at 08:30.
  - 11:47: Lucas armed the heaters and LN2, both to 19:47. Limits in force: setpoints 150-180 K, LN2 open at most
    20 min. No dewar change reported; the one from 23:50 has given about 26 min of flow.
  - **11:49:01: setpoints back at Lucas's yes** ("Yes, set them"; `aic.py set`, confirmed): bottom 168.2, top 170.0,
    nozzle 170.75. Each zone kicked to 100 % for 4-8 s; then the bottom went to 0 % and the nozzle (0.9 K under its
    setpoint) to 27 %.
  - **11:49:33: the A hold**, ten 30-min blocks from block 9 (`wobble_ab.py --block-start 9 --last-close 01:55:25`;
    marks `wobble_ab_20261031.csv`, log `tree_thermo_20261031.log`).
    - Watchers: `holdwatch.py` (stops, refusals, disarms, time caps, Setra #4 outside 900-1300 mbar) and
      `settled_wait.py` (walls within 0.3 K of their setpoints and Setra #4 flat to 0.3 mbar/min, over 10 min).
    - The first pulse (312 s on a warm line) pushed warm gas: the tree rose 168.4 → 170.3 K and the walls about
      2 K, to 172.5-173.6 K, with the nozzle's setpoint kick. Later pulses closed on the tree turning after 96-200 s.
  - **12:54:12: settled.** Walls within 0.23 K of their setpoints; Setra #4 1126 mbar, flat (−0.08 mbar/min over
    10 min). That is about 6 mbar above last night's settle at bottom 168.1, as expected for +0.1 K (63.5 mbar/K).
    The cool-down took 65 min from the hold's start. AI access on at about 12:58 (300 min, 30 s budget).
  - **12:58:36 check burst (1 s, 6 min after the 12:52:31 pulse opened): it misted.** (`burst_20261031_125836`)
    - Top-down: haze filled the bore during the burst and cleared about 1 s after off.
    - Close-up and wide: mist at the trap, clear 1.3 s and 2.1 s after off.
    - Scatter: one droplet crossed the beam 1.4-2.5 s after off; nothing was held.
    - So the bottom at 168.2 gives a misting film; at 168.1 it drummed (01:18). Step 0 is done.
  - **Step 1, baseline (from 13:00; the imaging beam on).** The live shrink meter runs from 13:00:47
    (`shrink_20261031_130047.csv`). Bursts of 1 s, each right after an LN2 pulse opened:
    - 13:09:23 (`burst_20261031_130923`): one sphere held, 35 px = 28 µm at 13:09:28.4. The meter got almost no frames
      while the capture ran (36 rows in 22 s), so it never qualified as a sphere. Two decent frames, 28 µm at
      13:09:28.4 and ~10 µm at 13:09:49.4, give b ≈ −32 µm²/s; with D +2 to +3 mbar, b0 ≈ −28. Two points only.
    - 13:12:05 (`burst_20261031_131205`, 75 s capture): only small droplets, the last gone 8-12 s after off.
    - 13:26:12 (`burst_20261031_132612`, recorded full-resolution close-up, replayed with `shrink_meter.py
      --replay`): one droplet held about 7 s; the meter sized it at 5.5-6.4 µm, too small to fit.
    - **Method:** the live meter starves while a burst's capture runs, and the capture's own film is 480 px wide
      (a 28 µm sphere is ~12 px). A held sphere needs `record=true` and a long capture, then a replay.
    - **1 s bursts give spheres of 6-28 µm that live 8-25 s,** too short for the meter's 20 s fit. On 10-29 at
      17:00 a ~25 µm droplet lived ~64 s at b ≈ −10 µm²/s.
    - Waited 13:30-15:03 for Lucas on longer bursts (one phone push at 14:22); he OK'd 2 s at about 15:03.
    - 15:04:05, 2 s (`burst_20261031_150404`, recorded): misted, nothing held. Fired 16 min after the 14:48:06
      pulse opened, outside the calm window: the AI went by an earlier clock check. Since then the time since the
      last open is checked right before each burst.
    - **15:08:29, 2 s, 5 s after a pulse opened (`burst_20261031_150829`): a drum.** Top-down: ripples on the
      nebulizer disc during the burst, settled about 0.4 s after, no haze; close-up: nothing. The film is too deep
      again. Setra #4 had drifted from 1118-1124 (13:00-13:30) to 1108-1117 mbar. Next: a 1 s check burst; if it
      drums too, ask Lucas for the bottom +0.1 K (168.3).
    - **15:23:33, 1 s (`burst_20261031_152333`): misted** (top-down haze, mist on the close-up and wide). The 15:08
      drum was a passing upset, probably from the 2 s burst 4.5 min before it. Bottom stays at 168.2; back to 1 s.
    - 15:27:17, 1 s (`burst_20261031_152717`): a sphere held from +1 s (two droplets merged) until at least
      +25 s, gone by +45 s.
    - **Replays of the small droplets** (`shrink_meter.py --replay ... --dmin 7 --window 3-6`; whole-track fits):
      13:26 track 95, 8.6 → 5.3 µm in 7 s, b −8.3 ± 0.9; 15:23 track 88, 8.3 → 5.6 µm in 4.3 s, b −6.4 ± 0.9;
      15:27 tracks of −5.8 ± 0.9, −11 ± 4.5 and −1.6 ± 0.5 µm²/s (the tracker switches droplets). D +1.1 to +1.8.
      Lifetime against size says the same: ~10 µm droplets lasting 25-30 s need |b| of about 3-5 µm²/s.
    - **Provisional: b0 ≈ −4 ± 3 µm²/s at today's gaps,** against −14 on 10-28/29 at nearly the same gaps. The
      droplets die young because they start at 8-12 µm, not because they evaporate fast. The 13:09 two-point
      −28 rested on one 35 px frame grabbed during a capture; the 6-9 px blob the live meter followed for a minute
      afterwards was probably that sphere, shrinking slowly. Caveat: sizing is validated down to 13 µm only.
    - **Reading:** the trap lags its flange and went to ~120 K overnight, so it may still sit colder than its
      equilibrium, lowering the superheat at the sphere. If so, b0 drifts back toward −14 as it warms. The plan's
      walls prediction at a 0.5 K gap (−3 to −4) is already met, so the gap step cannot tell walls from trap now.
  - **~15:55: Lucas chose to track the b0 drift at fixed conditions instead of the 0.5 K step.** One recorded 1 s
    burst per LN2 cycle, right after a pulse opens, each scored the same way (scratch `drift_score.py`: replay with
    `--dmin 7`, one common b over all the burst's sphere tracks, b0 = b + 1.48·D) into `runs/drift_20261031.csv`.
    - First three: 13:26 b0 −6.3 ± 0.9; 15:23 −4.2 ± 1.2; 15:27 +0.8 ± 0.8 (seven tracks, droplet swaps; weakest).
    - Lucas renewed AI access at about 16:04 (300 min, 30 s budget).
    - **16:12:24 (`burst_20261031_161224`): a drum** (top-down 66 DN, close-up nothing). The film state follows the
      pressure: mist at Setra #4 1120-1136 mbar (12:58-13:26, 15:04, 15:23, 15:27), drum at 1117 (15:08, 16:12).
      Setra #4 drifted from ~1125 to 1110-1117 over the afternoon. Retry next cycle; two drums in a row → ask Lucas
      for the bottom at 168.3.
    - 16:22:23 (`burst_20261031_162223`, Setra #4 1122-1128): misted, droplets held ~18 s; b0 +0.4 ± 1.6 (b +0.6,
      D −0.2). These droplets are 6-8 µm, near where the edge sizing flattens: treat each point as about ±3.
    - 16:32: the 2 s logger hit its 480 min and was restarted into the same file (an 11 s gap).
    - 16:43:20 (`burst_20261031_164320`, Setra #4 1115-1119): a drum. The rule holds over eleven bursts: drum at
      ≤ 1119, mist at ≥ 1120. **From here a burst waits for fresh Setra #4 ≥ 1121 within 8 min of a pulse opening**
      (scratch `wait_mist_window.py`), instead of moving the bottom mid-series.
  - **16:54:39: the A hold's ten blocks were done** (last close 16:46:12). Restarted at 16:54:47 as five more blocks
    from block 19, to about 19:25, before the LN2 arm's 19:47 expiry (`--last-close 16:46:12`, same log and marks).
  - 17:23:05 (`burst_20261031_172305`, first pressure-gated window: Setra #4 1121 → 1126): misted; a sphere held
    to at least +12 s; b0 −4.2 ± 0.6 (b +0.2, D −2.9). Its last track was lost at 6.6 µm (from 6.9): droplets are
    lost at 5-7 µm, at the detection floor or by leaving the trap.
  - **b0 series so far:** −6.3 (13:26), −4.2 (15:23), +0.8 (15:27), +0.4 (16:22), −4.2 (17:23); mean −2.7, scatter
    about ±3. No drift toward −14 in four hours. On 10-29 a 25 µm droplet lived 64 s (b ≈ −10); today 6-10 µm
    droplets last 20-40 s, which also needs |b| of only ~1-4 µm²/s.
  - **The series stalled after 17:23:** Setra #4 stayed at 1112-1118 (drum range) through every pulse window; the
    pressure-gated waiter timed out at 18:55 with no window in 90 min. Asked Lucas (chat ~18:26, phone 18:55):
    bottom to 168.3 to continue, or wrap up. No answer by 19:10.
  - **19:09-19:10: the A hold stopped on an aicontrol timeout.** Block 23's pulse (opened 19:06:26) closed on the
    tree turning at 19:09:31, but the `set_ln2_valve` close call timed out, and so did the exit retry at 19:09:51
    (`TimeoutError`); the sequencer exited with code 1 at 19:10:11. **XV3 did close, at 19:09:31-33** (Pi state:
    `valve_cryostat` and `_desired` false). When checked at 19:10 aicontrol still showed the 19:06:29 open as its
    `last_action`. Its audit, read at 20:50, stamps the close at 19:10:32, 61 s after the call: the write hung that
    long, so the thermostat's 20 s call timed out and the exit retry was refused ("another AI write is in
    progress"). Not restarted then: the close path had just failed and the end of the day is Lucas's call (phone
    push 19:11). Without LN2 the liquid should be gone by about 20:20-20:30.
  - **20:51:59: the A hold restarted at Lucas's word** ("Restart the hold"). He re-armed heaters and LN2 at
    20:48:49, to 04:48. aicontrol answered in 0.2 s, and its LN2 timers were clear.
    - After 100 min with no LN2: tree 163.9 K, Setra #4 1218 mbar and rising about 2.2 mbar/min, bottom PV
      170.2 K (setpoint 168.2), heater outputs 0-4 %.
    - Restarted as twelve 30-min A blocks from block 24 (`--last-close 19:10:32`, same log and marks), ending
      about 02:52 at the latest. The first pulse opened at 20:52:17 (tree 60 s mean 164.2 K, Setra #4 1226 mbar).
    - It ran 294 s on the warm line and closed on the tree turning at 20:57:11 (peak 165.55 K). Both valve calls
      came back in about 2 s, confirmed. Setra #4 was still rising (1238 mbar), as expected with the cooling's lag.
    - Setra #4 peaked near 1240 mbar, then fell as the xenon re-condensed, dipping to 1108 at about 21:47.
    - **22:01:05: settled.** The walls were within 0.21 K of their setpoints, and Setra #4 was at 1122.3 mbar,
      flat (+0.21 mbar/min over 10 min). That is 69 min from the restart (the morning's took 65), and on the
      mist side of the film rule (≥ 1120).
  - **22:53: Lucas turned AI access back on, to continue the drift series** ("Access on, continue"; 176 min,
    300 s budget). Setra #4 had slid back: from 22:03 it swung 1107-1120.5 mbar each LN2 cycle, peaking 4-6 min
    after a pulse opened, just under the 1121 gate.
  - **22:57:02: bottom 168.2 → 168.3 at Lucas's yes** ("Yes, 168.3"; `aic.py set`, confirmed). Expected about
    +6 mbar (63 mbar/K), so the peaks should reach about 1126. This is a new condition for the drift series: the
    gap to the trap is 0.1 K smaller. Bursts wait for the cube to settle at the new setpoint, then for the same
    window (Setra #4 ≥ 1121 within 8 min of a pulse opening).
  - **23:12:37: settled at 168.3.** Walls within 0.11 K, Setra #4 1121.4 mbar (−0.18 mbar/min); the cycle's peak
    rose from about 1120 to 1125.7 (23:06). Prediction, written before the bursts: b0 rises while the trap lags
    the bottom flange, then partly falls back.
  - **~23:10: Lucas asked for an independent review** of the AI's effectiveness: what it needs, whether measuring
    without pneumatics works, whether it needs gas in/out. A separate session cannot be started from Remote
    Control, so it runs as a background workflow (`ai-effectiveness-review`).
  - **~23:25: Lucas asked what b0 is, why one burst per LN2 cycle, and how to size droplets better.** He proposed
    isolating the cube with valves, more pressure sensors, and two bottles for the inventory: one cryopumped, one at
    higher pressure, to blow in a little xenon when the bottom runs dry and cryopump gently when too much drips down.
    - Inventory estimate: with every valve open at 1.12 bar, about 90 mmol of the ~0.125 mol is warm gas in the two
      1 L bottles and about 38 mmol cube-side vapour (V/T ≈ 2.8 mL/K), so the liquid is a remainder of a few mmol.
      Each LN2 cycle's ~13 mbar swing moves about 1.5 mmol between vapour and liquid (hence the film mists only
      near the pressure peak); room temperature moves about 0.3 mmol/K. Estimates, not measurements.
    - One burst per cycle is a choice, not a lack of xenon: the same phase of the cycle, a burst upsets the film
      for minutes, and the window opens only near the peak. Two per window are possible (15:23 and 15:27 misted).
    - Sent to the Scribe. A design study of sizing options and the two-bottle scheme runs as a second workflow.
  - **~23:34: the Scribe found the film rule was read on the wrong gauge.** The mist/drum numbers (mist ≥ 1120,
    drum ≤ 1119) came from the burst records' `p_xe_cube` (Setra #1 raw), but `wait_mist_window.py` gated on Setra #4
    true from `hold_20261031.csv`, which reads 4.5-5 mbar lower. Checked against all 13 burst records:
    - on Setra #4 true at bottom 168.2, mists ran down to 1114.3 (15:04, 2 s) and 1116.7 (15:27), and drums up to
      1115.2 (16:43). The split is about 1115, with under 1 mbar of overlap;
    - so the 1121 gate was about 5 mbar too strict. The Scribe: every window in the 17:23-19:06 stall peaked at
      1118.1-1120.8 on Setra #4 true, in the mist range. The stall, and the case for 168.3, came from this mix-up.
    - Gate corrected to Setra #4 true ≥ 1117 (about 2 mbar above the highest drum). Lucas: two bursts per window
      ("Yes, two").
  - **23:35:39 (`burst_20261031_233539`): the first burst at 168.3 misted,** 2.8 min after the 23:32:48 pulse opened
    (Setra #4 true 1119.9). One droplet was held from about +1.5 s to the capture's end at +45 s and was still there
    at 23:36:43; the close-up was recorded for 120 s more (`watch_20261031_233647`); gone by 23:38:55. The longest
    hold today.
  - 23:39:03 (`burst_20261031_233903`, the window's second, 6.2 min after the open, Setra #4 true 1124.6): misted;
    a smaller droplet held from about +2 s to at least +12 s, gone by +60 s.
  - 23:41:52 (`burst_20261031_234152`, right after the 23:41:43 pulse opened, Setra #4 1126.3) and 23:44:54
    (`burst_20261031_234454`, 3.1 min after it, Setra #4 1125.9): both misted; small droplets held about 8 and 12 s.
  - **Scores at 168.3** (`drift_score.py`: replay with dmin 7, b0 = b + 1.48·D):
    - 23:39:03: b −3.4 ± 0.9, D −2.5 → b0 −7.1 (7.3 → 6.2 µm, 8 tracks);
    - 23:41:52: b −7.1 ± 0.5, D −1.5 → b0 −9.4 (7.0 → 6.1 µm);
    - 23:44:54: b −10.7 ± 1.2, D −0.3 → b0 −11.1 (7.5 → 5.1 µm), taken during the top-RTD glitch below.
  - **The 23:35:39 droplet was big, and the meter missed it** (a dark rim with a bright centre; no sphere frames).
    - Sized by blob area in every frame (scratch `blob_track.py`): about 33 → 22 µm over 6-48 s (45 DN edge),
      inside the validated range. Its d² slope is −15.7 (45 DN), −18.7 (30 DN) and −19.2 µm²/s (20 DN); with D about
      −1.5 mbar, b0 is about −18 to −21.
    - It lived about 75 s (gone by about 23:37:00), as its size and slope predict: not a slow evaporator. I first
      called it a 2-minute hold; the 2-min watch saw it only in its first ~10 s.
  - **So the measured b depends on droplet size:** a resolved 33-22 µm droplet gives −16 to −19 µm²/s, while 5-8 µm
    droplets give −3 to −11 tonight and −6 to +1 this afternoon. The d² law makes b independent of size, so the
    small-droplet slopes are most likely pulled toward zero by blur near the resolution limit.
    - **The afternoon's b0 ≈ −2.7 (≈ 0.03 K superheat) is withdrawn** as a measure of the superheat. One resolved
      droplet puts it at about 0.2 K, close to 10-28/29. That is one droplet; more big ones are needed.
  - **23:44:11: the top RTD read 155.4 K for a moment** (from 170.3), then recovered over about 2 min (160.7, 164.1,
    166.4, 168.0 ... 169.5 at 23:46:25). The top PID output sat at 0 % for about 65 s, then 47-59 %. Setra #4 stayed
    at 1126 mbar, so the wall did not cool 15 K: a sensor or readout glitch, 16 s after the 23:43:55 LN2 close.
    aicontrol showed the arms on, no interlock and no heater hold.
  - **~23:55: Lucas: work autonomously.** "you dont need to ask me ... You can use ln2 with the cryostat but no
    cryopumping into the bottles or using the pneumatic valves. Giveme updates ... you can probably nebulize for as
    long as you want, so long as it isnt running dry (no mist) for more than a few seconds." Bursts are 2 s from
    00:00 ("Yes, 2 s"), two per window unless a big droplet is still held.
  - **11-01, 00:00:27 window: both 2 s bursts held one big droplet each** (blob area at 30 DN, scratch
    `blob_track.py` and `life_fit.py`; D from fresh Setra #4 against its 2-min trailing mean):
    - 00:00:35 (`burst_20261101_000035`, 5 s after the pulse opened, Setra #4 1125.7): 32.4 → 4.9 µm over
      6.5-49.7 s, gone about 46 s after the burst; b −23.5 ± 0.1, D −0.73 → b0 −24.6.
    - 00:04:31 (`burst_20261101_000431`, 4.0 min after the open, Setra #4 1127.5): 29.2 → 4.8 µm over 6.5-43 s;
      b −23.1, D −0.33 → b0 −23.5.
    - The 23:35:39 droplet by the same method: 37.3 → 24.8 µm, b −18.7, D −1.46 → b0 −20.9.
    - **Within each droplet the slope does not change with size:** 00:00:35 gives −23.3, −23.8 and −23.7 µm²/s at
      ≥ 20, 12-20 and 7-12 µm; 00:04:31 gives −22.3, −24.0 and −22.0. So blob-area sizing does not read small
      droplets low. The meter's lower slopes for small droplets (`drift_score.py`) are now the suspect, not small
      sizes as such. Today's small-droplet bursts are being re-sized by blob area to settle it.
    - The 30 DN edge is a choice: on the 23:35 droplet it gives −18.7, against −15.7 at 45 DN and −19.2 at 20 DN.
      So absolute values carry about ±10 % until the edge is calibrated.
  - **Re-sized by blob area (30 DN), every recorded burst today gives b0 ≈ −23 µm²/s** (scratch `blob_track.py`
    from 2 s after the burst, `life_fit.py`; the four drums held nothing):

    | Burst | Bottom (K) | d (µm) | b (µm²/s) | D (mbar) | b0 |
    |---|---|---|---|---|---|
    | 13:26 | 168.2 | 16.7 → 5.2 | −29.5 | +0.93 | −28.1 |
    | 15:23 | 168.2 | 10.5 → 4.7 | −22.6 | +0.98 | −21.2 |
    | 15:27 | 168.2 | 23.5 → 4.9 | −25.1 | +0.32 | −24.6 |
    | 16:22 | 168.2 | 17.9 → 4.5 | −23.0 | +0.33 | −22.5 |
    | 17:23 | 168.2 | 25.3 → 4.7 | −16.5 | −1.56 | −18.8 |
    | 23:35 | 168.3 | 37.3 → 24.8 | −18.7 | −1.46 | −20.9 |
    | 23:39 | 168.3 | 21.0 → 5.0 | −19.0 | −1.28 | −20.9 |
    | 23:41 | 168.3 | 14.2 → 4.8 | −22.3 | −0.48 | −23.0 |
    | 23:44 | 168.3 | 15.7 → 4.7 | −25.7 | 0.00 | −25.7 |
    | 00:00 (2 s) | 168.3 | 32.4 → 4.9 | −23.5 | −0.73 | −24.6 |
    | 00:04 (2 s) | 168.3 | 29.2 → 4.8 | −23.1 | −0.33 | −23.5 |

    - Means: −23.0 ± 3.5 at 168.2 (five) and −23.1 ± 1.9 at 168.3 (six). No difference between the two setpoints.
      (*Corrected later the same night:* "no drift" was wrong. On the calibrated scale the afternoon slid from −21.0
      to −14.8 in 4 h at fixed conditions; see below.)
    - **The meter had tracked the wrong objects.** At 23:39 it followed 7.3 → 6.2 µm specks while the held droplet
      went 21 → 5 µm. The afternoon's b0 ≈ −2.7 is withdrawn entirely; the rows of `runs/drift_20261031.csv` are
      the meter's.
    - Cross-check of the method on the 10-29 17:00 droplet (`watch_20261029_165955`, background from the
      recording's end): −13.7 µm²/s at 30 DN and −9.8 at 45 DN, where the meter said about −10. So by the same
      method today's droplets evaporate about 1.7× faster than on 10-29: about 0.25 K superheat today, 0.15 K then.
    - Absolute values move with the edge threshold (30 against 45 DN: 16-30 %). Comparisons at one threshold are
      fair.
    - So the gap scan's step 2 (0.5 K gaps) is informative again: the case for skipping it rested on the meter's
      −2.7.
  - **00:12:25: gap scan step 2, the 0.5 K gaps** (`aic.py set`, confirmed): top 170.0 → 169.05, nozzle 170.75 →
    168.92, bottom 168.3. The plan was agreed on 10-30 at 22:24, and Lucas had me work autonomously from 23:55; he
    was told by phone push. The baseline at today's gaps is the table above (b0 −23 ± 3, eleven droplets).
    - Predictions (the plan, scaled to −23): if the walls set the superheat, b0 → about −6 at a 0.5 K gap; if the
      trap does, b0 stays near −23. Across days b0 has not followed the gap (10-29 17:00: −13.7 at about 1.9/2.65 K
      raw gaps, by this method), which leans toward the trap.
    - Stop rules (plan): Setra #4 falls more than 10 mbar and stays down, or the bursts stop misting → step back;
      a heater at 95 % or more for over 2 min → back off.
    - **The pressure fell, and kept falling.** Setra #4 went from 1122.8 (00:11) to 1109.4 mbar (00:27), about
      1 mbar/min. It did not recover after the 00:18:28 pulse, as it had after every pulse before the step.
    - The cooled walls undershot their setpoints: top 168.64 against 169.05, nozzle 168.63 against 168.92, with the
      bottom at 168.41. Calibrated, that put the top level with the bottom (−0.02 K) and the nozzle 0.10 K above it.
      Either xenon was starting to move to the top, or the liquid was cooling with less heat from above.
    - At 1109 mbar the film would drum, so bursts would have held nothing.
  - **00:28:51: stepped back to the plan's 1.0 K gap** (`aic.py set`, confirmed): top 169.55, nozzle 169.42, bottom
    168.3. That keeps a 0.5 K margin against the undershoot, and the gap scan still gets a point between today's
    ~2 K and 0.5 K. If the walls set the superheat, b0 at a 1.0 K gap should be about −11 rather than −23.
  - **00:30: the independent review finished** (workflow `ai-effectiveness-review`: four readers, four assessors,
    a red team, a writer). Lucas's doc: "Control AI review, 22 Oct to 1 Nov",
    https://claude.ai/artifact/Teo1xxKaQHQRs5SqvvN3bU. It found a real bug:
    - **Image scale.** Tonight's recordings are 1352 × 556 crops at 1×1 binning (sidecar `roi [28, 328, 1352,
      556]`, `um_per_px 0.790755`), but `sphere_size.frame_source` reported their width so that every caller
      scaled sizes by 1440/1352. So sizes read 6.5 % high and |b| 13 % high. Fixed in `frame_source`: an ROI crop
      at 1×1 binning reports the full width, so the scale is 1. Check: the 00:00:35 droplet now gives b −20.70
      (was −23.48, a ratio of 0.882).
    - Corrected, the eleven droplets give b0 −20.3 ± 3 (168.2) and −20.5 ± 1.6 (168.3), about 0.22 K superheat.
      The 10-29 crops were 1436 px wide (0.3 %), so −13.7 stands, and today is about 1.5× faster, not 1.7×.
    - Its decision rule for the gap test, adopted: |b0| under about 10 means the walls set the superheat, over about
      17 means the trap, and in between means both.
  - **00:32:59: the 2 s logger reached its 480 min** and was restarted at 00:33:07 into the same file (a 10 s gap).
  - **The 1.0 K gap: the first two droplets give b0 ≈ −16.7, against −20.4 at today's gaps** (corrected scale,
    blob 30 DN). Lucas renewed AI access (about 450 min from 00:39). At this gap the pressure peaks near 1115-1116,
    so the gate went to Setra #4 ≥ 1115.
    - 00:39:12 (`burst_20261101_003912`, 2 s, 4.1 min after the 00:35:03 pulse opened, Setra #4 1115.2): misted;
      19.4 → 4.5 µm over 6.5-31 s; b −15.6, D −0.58 → b0 −16.5.
    - 00:43:32 (`burst_20261101_004332`, 8.4 min after the open, Setra #4 1116.1): misted; 27.5 → 4.6 µm over
      6.5-51.5 s; b −16.7, D −0.13 → b0 −16.9. By size band: −15.7 (≥ 20 µm), −17.1 (12-20), −20.4 (7-12).
    - Against the predictions (walls: about −10; trap: about −20) this is in between. On the review's rule
      (|b0| < 10 walls, > 17 trap) it is "both", leaning to the trap. A straight line through the two gaps
      (b0 = a + k·gap, with today's gaps averaging about 2.1 K) gives k ≈ −3.4 µm²/s per K and a ≈ −13 at zero gap:
      about two thirds of the superheat would not come from the walls. The trap lags its flange, so b0 may still
      drift; more droplets at this gap follow.
    - At this gap the pressure cycle is flatter and peaks later: 1116.5 at 00:43, a trough of 1109.6 at 00:52, then
      a peak of 1114.7 at 01:01, 9-10 min after the 00:51:50 pulse opened. The waiter's 8-min, 1115 window missed it.
    - 01:04:14 (`burst_20261101_010414`, 12.3 min after the open, Setra #4 1114.3): misted, so the split is lower at
      this gap. The droplet's whole life was recorded, 37.3 → 4.2 µm over 6.5-82 s: b −18.2, D +0.06 → b0 −18.1.
      Gate now Setra #4 ≥ 1114 within 12 min of an open.
    - **Three droplets at the 1.0 K gap: b0 −16.5, −16.9, −18.1, mean −17.2 ± 0.8**, against −20.4 at today's gaps.
      There is no drift toward smaller |b0| yet.
    - 01:13:29 (`burst_20261101_011329`, 6.1 min after the 01:07:20 pulse opened, Setra #4 1114.1): 17.6 → 4.6 µm;
      b −15.8, D −0.98 → b0 −17.3. 01:18:04 (`burst_20261101_011804`, 10.7 min after the open, Setra #4 1115.9):
      misted; 33.5 → 4.4 µm over 6.5-72 s; b −16.5, D −0.02 → b0 −16.6.
    - **Five droplets at the 1.0 K gap: −16.5, −16.9, −18.1, −17.3, −16.6; mean −17.1 ± 0.7**, against −20.4 (n 11,
      sd about 2.5) at the original gaps. A drop of 3.3 µm²/s, about 16 %, for a gap cut from about 2.1 to 1.0 K.
      No drift over 40 min.
  - **01:19:53: back to the original gaps** (`aic.py set`, confirmed): top 169.55 → 170.0, nozzle 169.42 → 170.75,
    bottom 168.3. Three check droplets come next; they should return to about −20 if the 1.0 K change was the gap's
    doing and not drift.
    - 01:42:50 (`burst_20261101_014250`, Setra #4 1116.1, right after the 01:42:33 pulse opened): a small droplet,
      10.7 → 4.5 µm; raw b0 −19.9.
    - 01:47:28 (`burst_20261101_014728`, 4.9 min after the open, Setra #4 1115.2): 25.6 → 4.3 µm; raw b0 −18.4.
  - **~01:55: the blob sizing is calibrated against the 10-28 S1 spheres** (workflow `blob-sizing-calibration`: two
    independent calibrators and a reconciler; scripts and outputs in the scratchpad's `calib/`).
    - On S1 (full frames, no glint) the 30 DN blob slope is 14-17 % steeper than the validated edge: −14.42 and
      −14.07 against −12.07 and −11.65 µm²/s (k = 0.837, 0.828). The S1 recordings are `watch_20261028_185555`
      and `watch_20261028_191443`; the burst folders hold no recording.
    - Tonight's crops differ (a darker background and a saturated glint in every droplet over about 19 µm), so no
      fixed DN threshold transfers. Measured on tonight's own frames against glint-tolerant full-ring edges,
      k = 0.87 ± 0.02 for d ≥ 20 µm and 0.89 (+0.03/−0.06) for 12-20 µm. It is applied per band, before the pressure
      term: b0 = k·b30 + 1.48·D. Nothing below 12 µm is calibrated.
    - **Calibrated b0:** original gaps −17.5 ± 1.4 (bottom 168.2, n 4) and −17.5 ± 0.6 (168.3, n 5), about 0.19 K
      superheat (0.17-0.20 K over the k range); **1.0 K gap −14.6 ± 0.3 (n 5), about 0.16 K.** Uncalibrated, these
      were −20.4 and −17.0. The step is 17 % either way.
    - A line through the two gaps gives about −2.6 µm²/s per K of gap and −12 at zero gap: about two thirds of the
      superheat is not from the walls. For comparison, 10-28 S1 gave −12.1/−11.6 at 0.6-0.9 K gaps.
    - The two checks after the return: 01:47:28 calibrates to −15.7, between the two sets; 01:42:50 is too small to
      calibrate (−19.3 extrapolated). Both came within 25 min of leaving the 1.0 K gap, so the trap may still have
      been warming back. More checks follow.
  - **Daylight saving ended at 02:00 EDT; the clock now reads EST**, so 01:00-02:00 repeats. From here, times are
    EST, with epoch times.
    - 01:02:35 EST (`burst_20261101_010235`, epoch ≈ 1793512955; 11 s after the 01:02:24 EST pulse opened; Setra #4
      1117.6): 28.3 → 4.5 µm over 5.5-57 s. Raw b −15.8, D −1.19 → raw b0 −17.6. **Calibrated −15.6** (≥ 20 µm:
      0.87 × −15.65 + 1.48 × −1.30 = −15.5; 12-20 µm: 0.89 × −15.67 + 1.48 × −1.11 = −15.6).
    - **43 min after the return the checks sit at −15.6 and −15.7**, between the 1.0 K set (−14.6) and the original
      set (−17.5). The trap seems to follow the walls slowly, as it lags its flange. If so, the 1.0 K droplets
      had not reached their steady state either, and the 17 % step is a lower bound on what the walls contribute.
    - 01:17:54 EST (`burst_20261101_011754`, epoch ≈ 1793513874; Setra #4 1118.3): 23.7 → 4.7 µm; raw b0 −20.8,
      **calibrated −17.9**. 01:36:11 EST (`burst_20261101_013611`, epoch ≈ 1793514971; Setra #4 1116.3):
      28.4 → 4.5 µm; raw b0 −19.8, **calibrated −17.3**.
    - **The return, in minutes after 01:19:53 EDT (calibrated):** +28 −15.7, +43 −15.6, +58 −17.9, +77 −17.3. The last
      two average −17.6, back at the original −17.5. So the step went −17.5 → −14.6 at 1.0 K, came halfway back in
      half an hour and fully back in an hour. A reversible step argues against pure drift, though it does not prove
      it, and it fits a trap that follows the walls with a time constant of roughly 30-60 min.
    - **But drift can't be ruled out** (the Scribe's caveat, which the data back). At fixed conditions the calibrated
      afternoon slid 13:26 −21.0, 15:27 −18.5, 16:22 −15.8, 17:23 −14.8, then came back to −16.0 to −19.2 in the
      evening. So ±3 µm²/s drifts over hours happen, bigger than the 2.9 step. The gap result is suggestive, not
      conclusive. To separate the two: alternating steps (original → 1.0 K → original → 1.0 K), each held 1-2 h so the
      trap settles, with droplets at the end of each dwell, or a bigger step. That is a daytime run with Lucas.
  - **01:54:52 EST: the hold's twelve blocks were done** (last close 01:52:14 EST, confirmed; XV3 reads closed;
    aicontrol shows no LN2 timer). Bursts ended with the 01:36:11 EST check. AI access still runs to about 08:54 EST,
    unused.
    - **The arms were renewed:** aicontrol's audit shows heaters and LN2 re-armed from the control page at
      05:55:58Z (01:55:58 EDT), for 8 h to 08:55 EST. That was right after Lucas read that the hold would end and the
      cube would warm.
    - Read as wanting the cube kept cold overnight (the review's recommendation 7, and the 10-30 overnight hold ran
      clean), within his autonomy grant (LN2 on the cryostat).
    - **01:55:55 EST: the A hold continues** as thirteen 30-min blocks from block 36, ending about 08:25 EST, before
      the arms expire (`wobble_ab.py`, no `--last-close` because of the DST-ambiguous clock; the first pulse waits
      the 4 min gap). No bursts and no heater writes overnight. Setpoints: top 170.0, bottom 168.3, nozzle 170.75.
    - The 2 s logger runs to about 07:33 EST. A follow-on logger is chained to start then (epoch 1793536392, 150
      min).
    - Watching for stops, failures and Setra #4 outside 1050-1250 mbar. A stop with XV3 closed is safe and waits
      for the morning; XV3 left open would be closed at once.
  - **02:00 EST: the slow control lost MQTT, and the overnight hold ended.**
    - The Pi's `/api/state` reports `mqtt_connected: false`; Setra #4's age grew from 13.7 s at 02:00:14 past 60 s.
    - The thermostat stopped at 02:00:23 EST ("readings stale for 20 s; pulses 0"), so block 36 never opened XV3.
    - At 02:00:32 EST aicontrol auto-disarmed heaters and LN2: "the slowcontrol snapshot is 31 s old (> 30 s)".
      The sequencer exited at 02:00:38 ("ln2 disarmed").
    - The logger stopped at 02:01:03 EST on its 60 s stale rule.
    - **XV3 is closed**: the last action was the close at 01:52:16 EST (confirmed), aicontrol shows no LN2 timer,
      and nothing opened it since.
    - Only Lucas can re-arm, and aicontrol will not take writes while the snapshot is stale. So there is no LN2
      tonight. The cube warms, and the liquid should be gone about 70-80 min after the last cooling pulse (opened
      01:49:36 EST), around 03:00-03:10 EST. The PLC's heater PIDs run on their own; the arms only gate AI writes.
      With every valve open the pressure settles near the all-gas plateau (about 1250-1275 mbar), well below the
      burst disks. *Corrected 08:30 EST: the warming forecast was wrong. After the disarm the heater setpoints read
      3 K and every output 0 %, so the cold LN2 vessel froze the xenon first. It was all gas only at about 06:18 EST
      (see 02:18 below). The plateau forecast held (1252-1263 mbar).*
    - Not pushed to Lucas at 02:00: nothing is unsafe, and nothing can be done remotely while MQTT is down. It goes
      in the morning report.
    - A read-only watcher polls the Pi every 30 s, logs when MQTT comes back, and then restarts the 2 s logger. The
      chained follow-on logger was cancelled.
  - **02:18:14 EST: MQTT was back.** That is the first fresh snapshot the 30 s watcher saw. The 2 s logger then ran to
    08:18:15 EST, and was restarted at 08:22:56 EST for 300 min (read-only).
    - **The xenon froze first.** After the disarm the heater setpoints read 3 K (the placeholder) and every output
      0 %, while the LN2 vessel base was still about 145-150 K from the 01:49 pulse. So the cube cooled:
      - walls 164.2-164.6 K by 02:20 (panel history);
      - Setra #4 (true) crossed the 817.7 mbar triple point at 02:32:13 EST (Setra #1 true at 02:32:40), with no
        freezing plateau: the liquid supercooled;
      - it bottomed at about 719.8 mbar (lowest reading 719.5) at about 03:08 EST; the nozzle RTD, the coldest, read
        160.85 K at 03:03;
      - it came back above the triple point at 04:04:49 EST, between the 2 s samples (817.65 at 04:04:48; 04:04:43
        from a 1-min mean; Setra #1 at 04:04:23), after 1 h 32 min below it.
    - **Then it warmed with the LN2 vessel,** about 4.5 K/h (147 K at 02:18, 180 K at 08:18).
      - From 04:06 the pressure followed the condensate up at 3.8-4.0 mbar/min (10-min windows 3.2-4.6). *Corrected
        09:10 (the Scribe's check): I first wrote 1.5-1.8, which holds only after 05:38.*
      - It slowed over 05:34-05:40 to 1.4-1.8 mbar/min, as the tree passed the dew point: 05:40 against the panel's
        dew point, 05:36-05:38 against the true pressures. Until then the condensate warmed about as fast as the tree
        (a rate, not a location: the tree is not where the xenon sits). After that the last of it sat at a spot
        warming about a third as fast as the walls (0.026 against 0.08 K/min).
      - A sharp knee at 06:18:05 ± 0:30 EST and 1252.3 mbar: the last condensate gone.
      - Since then it creeps up as gas, about 0.1 mbar/min (1263 at 08:18).
    - **At the knee the wall RTDs read 173.8/173.9/173.1 K** (top/bottom/nozzle), 4.2-5.1 K above the panel's
      168.85 K dew point. The tree read 170.9 K, 2.0 K above it. So the last xenon sat at a spot 4-5 K colder than any
      wall RTD. *Corrected 09:10 (the Scribe's check): my first wall values were from 2.3 min before the knee.*
    - **The PID PV registers froze at the disarm** (170.217/168.747/170.393). So the hold CSV's `pv_*` columns are not
      measurements after 02:00 EST. The LabJack RTDs (`t_cube_*_cal`, in the panel history) are.
    - **08:18 EST:**
      - walls 182.2-183.3 K (±1 min means; the 183.9 I first wrote was a single live register read), 13-14 K above
        the 169.0 K dew point;
      - LN2 vessel base 180.2 K;
      - Setra #4 true 1263 mbar.
      All gas, nothing to nebulize. The cool-down will take longer than the 1-1.5 h forecast. Arms disarmed; AI
      access unused, ends about 08:55 EST.
    - **Sent to the Scribe for the 11/1 report,** with a question for Lucas. A stale-data disarm zeroes the heaters
      while the LN2 vessel is still cold, so a disarm in a cold hold freezes the cube. Should it hold a safe setpoint
      instead?
  - **09:35-10:35 EST: re-armed, then the cube froze again; the heater PIDs are parked.**
    - Lucas opened XV3 by hand at 09:35:03 and armed heaters and LN2 at 09:35:23, until 17:35 EST. Limits in force:
      setpoints 150-180 K, LN2 open at most 20 min.
    - His open ran 12.5 min, to 09:47:32. The probe reached 2.33 V and the LN2 vessel base fell from 186 K to 106 K
      by 10:20. The vessel was dry again by about 10:15.
    - The heaters did nothing. Setra #4 true fell 1269 → 1106 (10:20) → 818 (about 10:27) → 611 mbar (10:33).
      The walls fell from 189 K to 156-158 K by 10:32, still falling 0.7-1 K/min. The xenon froze again.
    - **Why the heaters are dead: the slow-control service restarted in the 02:00 outage.** That leaves every
      `pid_*_pv_expr` and `setpoint_expr` empty, the documented "restart hazard" (system-model §3.4).
      - Each PID keeps its last PV (170.217/168.747/170.393) with setpoint 3 K and output 0 %. Gradient base is
        3/0/0.
      - **So last night's 02:00 heater loss came from this restart, not from the aicontrol disarm.** The disarm
        only gates AI writes. *Corrects the 08:30 question to Lucas and the memory note.*
      - The AI cannot set PV sources, and aicontrol refuses a setpoint raise without a live PV source. The fix is
        the **defaults** button next to the PV column on the dashboard's temperature card, which needs Lucas.
    - 10:31 Lucas: "Yes, go" to the cool-down to his hold (top 170.0, nozzle 170.75, bottom 168.2), then the
      alternating gap series. A read-only watcher (`pv_source_wait.py`) waits for the PV sources.
      - Then: step the setpoints up from just above the walls, keeping every output under about 90 % (the
        5-min saturation disarm), through the melt to his hold.
      - The LN2 thermostat starts once the vessel base passes 146 K.
    - **10:37:45: Lucas pressed defaults.** PV sources are rtd3/rtd2/rtd1, and the PID PVs were within 2 K of the
      sensors by 10:40.
    - **10:40:55: setpoints top 155.0, bottom 154.0, nozzle 154.5** (confirmed): just above the walls, with the
      bottom lowest.
      - Outputs: top 45-88 %, bottom 12-40 %, nozzle about 45 %.
      - The fall stopped by 10:44: walls 152.4-153.5 K, vessel base 123.6 K, Setra #1 about 425 mbar raw.
    - **10:44: `runs/heat_ramp.py` (new) runs the climb.**
      - It starts aicontrol's ramp to top 170.0, bottom 168.2, nozzle 170.75 at 0.3 K/min once every wall is within
        1.5 K of its setpoint and every output averages under 80 %.
      - It pauses the ramp if a heater stays at 95 % or more for 60 s, and resumes when the walls catch up.
      - It unloads a zone held at 99 % or more for 200 s.
      - Log: `runs/heat_ramp_20261101.log`.
      - The LN2 thermostat (A) starts after the ramp, so the two never write at the same time.
    - **The climb: ramp running by about 10:48, done 11:40:07 at 0.3 K/min.** No pause was needed.
      - Outputs stayed between 12 % and 60 % all the way. The walls tracked their setpoints within about 0.5 K.
      - Setra #4 true bottomed at 402.6 mbar at 10:43. It crossed the triple point going up at 11:26:08, about 15 min
        after the walls passed 161.4 K: the coldest xenon lags the walls, as before. It read 1009 mbar at 11:40.
      - At the end: walls 170.8/169.3/170.9 K, bottom output 0 % (1 K over its setpoint), vessel base 155.6 K and
        warming (no LN2 since 09:47).
    - **11:40:35: the A hold, eleven 30-min blocks to about 17:10, before the arms expire at 17:35.**
      - `wobble_ab.py --last-close 09:47:32`; marks in `wobble_ab_20261101.csv`, log `tree_thermo_20261101.log`.
      - Pulse 1 opened at 11:40:53 (vessel base 155.7 K, Setra #4 1015 mbar).
      - `settled_wait.py` watches for walls within 0.3 K and Setra #4 flat to 0.3 mbar/min, over 10 min.
    - **12:29:02: settled.** Walls within 0.24 K of their setpoints; Setra #4 1108.7 true, +0.17 mbar/min.
      - That is 13-17 mbar below the 10-31 settles at the same setpoints (1122-1126; the Scribe's figures).
      - Lucas turned AI access on without a word in chat: 307 min, 480 s budget, bursts up to 15 s.
    - **12:39:04 mist check (`burst_20261101_123904`, 1 s, 5.5 min after the 12:33:24 open, Setra #4 1113.2 true):
      it misted, and trapped a droplet.**
      - Top-down: haze filled the bore and cleared about 0.8 s after off.
      - Close-up: a droplet was held from about +0.2 s to the capture's end at +11.8 s.
      - `watch_20261101_123938` (60 s, recorded) caught the rest of its life.
    - **Is there a common gauge shift since the 02:00 outage? An open question, from the Scribe's 10:28 freeze.**
      - The 10:27:45 freeze jumped 794.9 → 804.5 mbar in 14 s (Setra #4 true), checked here.
      - That puts three features since 02:00 at 804.0-804.5: the 02:37 freeze peak (804.05), the 03:59 stall onset
        (804.06) and this peak. 817.7 − 804.3 = 13.4 mbar, the size of today's settle gap.
      - The relative drift between the gauges (1.5-1.8 mbar, mostly 01:20-03:00) also spans the outage.
      - If both gauges read about 11-13 mbar low since then, the triple-point features and the settle gap are both
        explained, and today's mist at 1113 matches last night's ~1115 split.
      - Against: Setra #4 read 818.1 at the 10-31 melt, and the 10-31 freeze peaked 4.9 below that.
      - No isolated reference exists to test it. The primary bottle gauge follows the cube with every valve open;
        the backup gauge reads 71.14 now against 77.61 on 10-22, one 6.47 mbar step.
      - Test: the next camera-confirmed three-phase state, or a zero check of both gauges.
      - The shrink-rate b0 uses pressure changes (D), so the series does not depend on this.
    - **The 12:39 burst's object is still in the trap at 12:45 and has stopped shrinking: most likely a solid core.**
      - Sized with `still_size.py` (scratchpad, new): blob area at 30 DN against each frame's own 12 px Gaussian
        blur, because frame-differencing cancels an object that stays put. Uncalibrated; compare across times only.
      - In `watch_20261101_123938`, from about +32 s after off: 15.8 → 14.3 → 12.1 → 10.8 → 8.7 µm in the first
        16 s, about −11 µm²/s, an ordinary droplet's rate. Then 8.0-8.8 µm, flat, to the end at 56 s.
      - In `watch_20261101_124455`, 6 min after the burst: 7.8-8.5 µm, flat.
      - An abrupt stop at an ordinary rate means a non-volatile core left after the xenon shell evaporated, not a
        droplet coming into balance. A pressure rise of ~10 mbar above its 2-min mean would be needed to stop a
        xenon droplet, and none came.
      - Extrapolated back, it trapped at about 24 µm, so the core is roughly 4 % of the droplet's volume. That is
        far too much for dissolved impurity: more likely a particle (ice? oil? a fragment) thrown off the nebulizer
        coated in xenon, perhaps loosened by the two freezes.
      - Last night's droplets shrank to 4.5 µm and vanished, with no core.
      - The 12:45:10 window's bursts are held so as not to disturb it. One more look comes at that LN2 cycle's
        pressure peak: a xenon droplet's size would follow the swing, a core's would not.
      - **12:50:43 (`watch_20261101_125043`, 12 min on, 5.5 min after that open, Setra #4 ~1115): 7.7-8.4 µm.**
        So the size held through the cycle's swing (1113 → 1117 → 1115).
        - A xenon droplet's rate would move by ~3 µm²/s per 2 mbar, about 900 µm² of d² in 5 min. This changed
          by none.
        - **A non-volatile particle, ~8 µm (uncalibrated), stably trapped.** Not the "droplet that doesn't
          evaporate" we want, but it shows the trap holds an 8 µm object for 12 min and more.
        - It also says something on the nebulizer, or in the xenon, is non-volatile at 168 K: water ice or oil
          most likely. The two freezes are a candidate for having put it there.
      - Asked Lucas whether to keep it or resume the series. The series resumes at the first window after 13:05
        unless he wants it kept.
  - **13:07: no answer from Lucas, so the gap series resumed.** Dwell 1 is at the original gaps (top 170.0,
    bottom 168.2, nozzle 170.75).
    - **13:12:54, `burst_20261101_131254`** (2 s, 5 min after the 13:07:48 open, Setra #4 1114.5): misted, and
      trapped a droplet next to the core.
      - It was first tracked at about 15.8 µm (small; last night's started at 23-28).
      - **12-20 µm band: raw b −16.08 ± 3.42 over 4.5-14.8 s, D −0.39 mbar, so calibrated b0 ≈ −14.9 µm²/s**
        (0.89 × b + 1.48 D).
      - The whole-life fit (−2.4) is not usable: once the droplet was gone the tracker drifted to noise.
    - **The core left during burst 1.** `still_size.py` finds it at 8.2-8.5 µm at the capture's start, and nothing
      at 60-80 s. So it was held from 12:39 to at least 13:12:55, about 34 min.
    - **13:15:23, `burst_20261101_131523`** (2 s, 7.5 min after the open, Setra #4 1115.0): misted, nothing trapped.
      The trap is empty at 13:17.
    - **13:22:56: the 2 s logger hit its 300 min.** It was restarted at about 13:23:40, a ~45 s gap just before the
      13:23:45 burst.
    - **Dwell 1, the rest** (every burst 2 s and recorded; calibrated b0 = 0.87 b + 1.48 D for ≥20 µm, 0.89 b +
      1.48 D for 12-20 µm). Results table: `runs/gap_series_20261101.csv`.
      - 13:23:45: 22.1 → 4.7 µm, clean. **−16.5 (≥20), −18.7 (12-20).**
      - 13:26:07: 20.2 → 4.7 µm. **−14.4 (≥20, only 85 frames), −17.5 (12-20).**
      - 13:35:05: 39.0 → 4.3 µm over 76 s, the largest so far. **−20.7 (≥20), −20.1 (12-20).** The ≥20 calibration
        was set on smaller spheres, so this one may sit outside it.
      - 13:37:37: 16.5 µm start. **−14.3 (12-20), poorly determined (±4).**
      - **Dwell 1, 12-20 µm band: mean −17.1 over five droplets; −18.8 over the three well-determined ones.** Last
        night's original-gap value was −17.5.
  - **13:39:22: step to the 1.0 K gap** (`aic.py set`, confirmed): top 170.0 → 169.55, nozzle 170.75 → 169.42,
    bottom 168.2 unchanged. `step_watch.py` watches it, with a stop below 1095 mbar.
    - The walls settled slowly. At 13:55 the top was 0.42 K under its setpoint and the bottom 0.23 K over;
      Setra #4 was 1111.4, about 3 mbar down.
    - One burst per LN2 window while the trap settles, to see how fast b0 follows the step:
      - 13:45:46 (+6 min): 22.2 → 4.9 µm. **−14.2 (≥20), −15.5 (12-20)**, each ±2.
      - 13:56:46 (+17.5 min): 25.3 → 4.9 µm. **−16.6 (≥20), −16.4 (12-20).**
      - 14:07:35 (+28 min): 24.6 → 4.6 µm, clean. **−14.7 (≥20), −15.8 (12-20).**
      - 14:18:46 (+39 min): 15.5 µm start. **−14.0 (12-20), poorly determined (±2.4).**
    - **The pressure eased down at the 1.0 K gap.** On LN2-cycle means (the Scribe): 1116.3 → 1112.9 → 1111.1 →
      1110.9 → 1109.4, and 1104.5 at 14:30. The LN2 cadence slowed: no pulse from 14:16:00 to 14:34:28.
      *Corrected (the Scribe's check): not less heater power, which was as in dwell 1. The 14:13:41 pulse
      (142 s, a normal length) took the vessel base to 141.9 K, where every other pulse from 12:33 to 14:34
      reached only 144.6-145.2 K. So the rewarm to 146 K took 18.4 min instead of 7.7-9.6. Setra #4 followed it
      down to 1103.8 at about 14:29. Why that pulse cooled deeper is unknown.*
      - **14:30:28 (+51 min, outside a window, Setra #4 1104.5): no mist.** Top-down shows the disc rippling (drum)
        with no haze.
      - So today's mist line on Setra #4 true lies between 1104.5 (drum) and 1109.4 (mist).
    - **The end of the dwell, in the 14:34:28 window.** The pressure swung back up to 1116.7-1118.1.
      - 14:39:32 (+60 min): misted; a 13.2 µm droplet, only the uncalibrated 7-12 µm band, so not used.
      - 14:42:03 (+63 min): 26.0 → 4.7 µm. **−14.3 (≥20).** The 12-20 band (−12.8 ± 2.7) is noisy, so prefer the
        ≥20 value.
    - **Dwell 2 (1.0 K): ≥20 µm mean −15.0 over 4 droplets, 12-20 µm mean −14.9 over 5 (−16.1 for the two
      well-determined). Dwell 1: −17.2 and −17.1.**
      - So b0 is about 12 % slower at the 1.0 K gap, the same direction as last night's 17 % (−17.5 → −14.6).
      - The +6 min droplet already read low (−14.2/−15.5, ±2), so the trap's lag is not resolved by these points.
  - **14:43:38: step back to the original gaps** (`aic.py set`, confirmed): top 169.55 → 170.0, nozzle
    169.42 → 170.75. Dwell 3 tests whether b0 returns.
    - One burst per window while the trap returns, then two per window at the end. The release comes before the
      arms expire at 17:35.
    - **Dwell 3 droplets** (calibrated; ≥20 / 12-20 µm):
      - 14:50:00 (+6 min): **−16.3 / −18.9**. Already back at dwell 1's level.
      - 15:10:02 (+26 min): **−13.1 (noisy, ±2.3) / −16.2**.
      - 15:19:25 (+36 min): **— / −19.7**. The ≥20 band has too few frames.
      - 15:40:28 (+57 min): a 12 µm, noisy track; not used.
      - 15:42:57 (+59 min): **— / −15.4**.
      - 15:49:05 (+65 min): **−15.9 / −19.8**.
      - 15:51:35 (+68 min), the last burst: **−16.5 / −19.5**.
  - **The series result (`runs/gap_series_20261101.csv`), calibrated b0 in µm²/s:**
    - **12-20 µm band**, the band with the most droplets:
      - dwell 1 (original) −17.1 ± 1.1 (n = 5);
      - dwell 2 (1.0 K) **−14.9 ± 0.7** (n = 5);
      - dwell 3 (original again) −18.3 ± 0.8 (n = 6).
      - Original, dwells 1 + 3: −17.7 (n = 11). So the 1.0 K gap is **16 % slower**; Welch t = 3.05.
    - **≥20 µm band:** −17.2 ± 1.9 (n = 3), −15.0 ± 0.6 (n = 4), −15.5 ± 0.8 (n = 4). Original −16.2 against
      1.0 K −15.0, 8 % slower: the same direction, weaker. This band has fewer frames per droplet.
    - **A-B-A: the effect is reversible, so it is not drift.**
      - It reproduces last night's 17 % step (−17.5 → −14.6) on a second day.
      - How fast the trap follows stays open. My fits put the +6 min droplets at the new level both ways. The
        Scribe's independent film sizing puts both at the old level (13:45:46 −17.1, 14:50:00 −16.7). With one
        droplet per step at ±1-2, neither "fast" nor last night's 30-60 min lag is shown. *Corrected after the
        Scribe's check; I had first written "fast".*
      - The Scribe's film sizing gives the same result, slightly weaker: dwell means −16.9, −15.0, −17.1, which
        is 11 % slower, t 2.4. Setra #4 followed the step and came back (dwell means 1115.7, 1111.1, 1114.7). The
        walls held within 0.03 K of their setpoints on dwell means.
    - **The size of it:** at about −93 µm²/s per K, −17.7 → −14.9 is about 0.19 → 0.16 K of superheat at the trap.
      - Narrowing the gaps by 0.45 K (top) and 1.33 K (nozzle) took off about 0.03 K. Zero gaps would give,
        linearly, about −12, still far from 0.
      - **So the gaps are not what sets most of the superheat.** The plan's light test (beam or backlight, Lucas's)
        is the next candidate.
    - **Mist line today:** 1104.5 drummed (14:30:28) and 1109.4 misted. Of the series' 20 bursts, 19 misted and 18
      trapped a droplet; 13:15:23 misted without a trap. Counting the 12:39 check, 21 bursts and 19 droplets.
    - **Budget:** 41 of 480 s used.
    - **Release:** no more bursts. The A thermostat runs to the end of its blocks at about 17:10, so the cube stays
      cold for Lucas to decide. XV3 is checked closed after that. The arms expire at 17:35, and the setpoints stay
      at the hold.
  - **17:15: the A thermostat finished; XV3 is closed.** Its eleventh block ended at 17:15:10 (exit 0).
    - The last pulse ran 16:58:26-17:01:21 (175 s) and closed when the tree turned, at a 146.95 K peak. The
      readback confirmed the close. At 17:15 `valve_cryostat` and its desired state read False, with auto-close on
      and auto-open off.
    - Nothing of mine writes to the rig now. The read-only 2 s logger runs to about 18:23 and records the warm-up.
    - **At the release:**
      - Setra #4: 1110.1 mbar true, back down from a 1119.6 post-pulse peak.
      - Tree: 145.2 K and warming about 0.3 K/min.
      - PIDs (top / bottom / nozzle): errors −0.29 / −0.14 / +0.04 K; outputs 62 / 10 / 11 %.
    - **Forecast, from the 10-30 release:**
      - Within about 20 min of the last pulse, the bottom heater reaches 0 % and the pressure starts to climb.
      - The liquid is gone about 80 min after the pulse, near 18:20, unless Lucas re-arms for a cold hold.
      - To be checked against the logger.
  - **18:11-18:13: Lucas re-armed, and the hold is back on for the night** ("Yes, I'll re-arm").
    - He armed heaters and LN2 at 18:11:04 EST, until 02:11:04 EST (8 h). The PID PV sources were live (rtd3 /
      rtd2 / rtd1), with the setpoints at the hold.
    - **The warm-up without LN2, 17:01-18:13, against the 17:15 forecast** (5-min means of the 2 s logger):
      - The pressure began to rise 15 min after the last pulse, as forecast: Setra #4 true 1108.9 at 17:16:31,
        1127 by 17:30.
      - Then it held at 1127-1129 for 20 min (17:30-17:50) while the bottom heater wound down. It climbed again
        from about 17:50, at up to 1.7 mbar/min (1158.6 by 18:15).
      - The bottom heater reached 0 % only at about 18:00, an hour after the pulse, not within 20 min as forecast.
        The bottom wall then left its setpoint (169.09 K by 18:15).
      - The tree warmed 0.37 K/min at first, slowing to 0.17, to 160.0 K at 18:13.
      - "Liquid gone near 18:20" was not tested: the hold restarted first.
    - **18:12:54: `wobble_ab.py`, fifteen 30-min A blocks (12-26),** `--last-close 17:01:21`, with the day's guards
      (850-1400 mbar true, 90 s stale, riding interlock-only disarms). It ends about 01:43, 28 min before the arms
      expire. Pulse 1 opened at 18:13:14 (confirmed) on a warm line.
    - The 2 s logger restarted at 18:13 for 840 min (to about 08:15), into the same file.
    - The recovery took five pulses, 18:13-18:43. Two closed on the probe, the rest when the tree turned. Setra #4
      peaked at 1181.2 mbar true at 18:29, overshot to 1096.2 at 18:54, and was back at about 1120 by 19:04.
  - **18:15-19:06: an overnight-risk review, then the hold restarted with a tighter freeze guard.**
    - The review was a read-only workflow (`overnight-hold-risk-review`, 8 agents). It read the Pi over ssh and
      the local logs and code. Each finding that drives tonight was put to skeptics.
    - **The 02:00 outages are the Pi's weekly backup.**
      - Root's cron `0 2 * * 0 /usr/local/bin/runbackup.sh` runs `docker-compose down` on the IOTstack, mosquitto
        included, takes the backup, and brings it back up. It takes about 16.5 min every Sunday at 02:00 local, and
        grows about 40 s a week.
      - The chain: slow control trips its PV interlock at +10 s (SP 3 K, OUT 0 %); aicontrol disarms at +30 s; slow
        control's MQTT watchdog exits at +60 s; systemd restarts it every 60 s, and the fresh process has empty PID
        expressions.
      - Seen on 10-11, 10-18, 10-25 and 11-01, and on none of the 18 other nights since 10-10.
      - Tonight is Monday, so it does not fire. Next: Sunday 11-08, 02:00 EST.
      - Two skeptics re-derived this from the Pi and did not refute it. Memory: `sunday-0200-backup-parks-pids`.
    - **Findings for Lucas (daytime):**
      - Defaults restores only the PV sources. The setpoints stay at 3 K until written; on 11-01 that took a
        separate write 3 min later.
      - The PLC closes XV3 itself on a full vessel (probe 2.30-2.34 V). All 7 long fills since 10-25 ended that
        way. `system-model.md` calls that close inoperative. It is blind in an MQTT outage.
      - aicontrol refuses AI closes once LN2 is disarmed. With the broker down, nothing remote can close XV3.
      - The Pi's root NVMe SSD timed out and reset once, at 10-31 19:09-19:10 EDT. That hung aicontrol for 61 s and
        ended the 10-31 thermostat with a TimeoutError.
    - **Residual risks tonight are unscheduled and unlikely:** a slow-control crash or deploy, an NVMe stall, or a
      stuck tree RTD. At worst, each gives one full fill (the PLC closes it), or a freeze if the PIDs park.
    - **19:05:53: the hold stopped between pulses.** The last close was 19:03:02, confirmed. No loop process was
      left, and XV3 read closed.
    - **19:06:00: it restarted with the freeze guard at 1050 mbar** instead of 850.
      - 850 sits only about 0.6 K above the triple point.
      - The lowest reading tonight is 1096.2; the day's settled hold never went below 1103.8.
      - A trip stops the hold with XV3 closed.
      - `wobble_ab.py` now takes `--p-lo`; the default stays 850, for a start from a melt.
      - Blocks 13-25 (13 × 30 min) run to about 01:36, 35 min before the arms expire.
    - **The dewar:** XV3 has been open about 263 min (98 openings) since the last logged swap, at 10-30 23:50 EDT.
      Tonight's pulses still close on the probe or the tree's turn, so it is still delivering.
  - **22:50-23:58: Lucas re-armed before bed, and the hold now runs until morning** ("Yes, before bed").
    - **`wobble_ab.py`, two fixes for a night run** (tested; the running hold was not affected):
      - `--last-close` now takes a close from before midnight. A relaunch after midnight used to put that close
        about 24 h ahead, so no block would ever pulse. It steps back a calendar day, so DST and month ends are
        right; checked on today's 25-hour day, across midnight and across a month end.
      - A failed read of XV3's state between blocks is retried for about 2 min instead of ending the run.
    - **23:56:23: Lucas renewed both arms.** They now expire at 07:56:23 EST (12:56:23Z). A watcher polling
      `get_ai_control` (read-only) saw it at 23:57:08.
    - **23:57:57: the hold stopped between pulses.** The last close was 23:55:16, confirmed by its readback. XV3 read
      closed on a 0.3 s snapshot with the broker up. No loop process was left, and the 2 s logger kept running.
    - **23:58:09: it restarted as blocks 22-36** (14 × 30 min, then 27 min), with the freeze guard at 1050 mbar.
      - It ends at about 07:25, 31 min before the arms expire.
      - Block 22's first segment (23:36:52-23:57:57) has no row in `wobble_ab_20261101.csv`.
      - The first pulse after the restart was normal: open 00:09:41 (tree 60 s mean 146.00 K, reading 146.25;
        Setra #4 1111.4 mbar true), closed as the tree turned at 00:12:38 after 178 s (180 s on the 2 s log), close
        confirmed.
    - **Before the restart the hold was steady.** The 18 pulses from 19:15 to 23:52 each closed as the tree turned,
      after 160-184 s on the 2 s log (159-184 s on the thermostat's timer). Opens were 13.7-19.5 min apart, median
      16.2. Setra #4 read 1109.8-1123.0 mbar true from 19:05 (median 1115.2, 5-95 % 1111.4-1121.0).
      - *Corrected at the Scribe's check:* I first gave 159-190 s (that took in the 18:59:53 pulse, 188 s), 15-18
        min and 1110-1117 mbar.
    - **The dewar:** about 315 min of opening since the 10-30 23:50 swap (18 openings, 51.9 min, since 19:06). The
      pulse lengths are not creeping up. If it runs dry overnight, the pulses hit the 6 min cap and the cube warms;
      the 1400 mbar guard or the last block ends the hold.
  - **23:58-07:31 (11-02): the night hold ran to the end, every block clean.** Figures from the 2 s log
    (`hold_20261031.csv`) and the thermostat log.
    - **How it ended:** blocks 22-36 finished with "all blocks done" at 07:31:18. Nothing went wrong: no trip,
      refusal, stale reading or traceback, and no gap over 10 s in the 2 s log. `auto_disarms` stayed at 5, and no
      heater hold.
    - **Pulses:** 29 (two per block; block 28, 03:04-03:34, had one). Every one closed as the tree turned.
      - 160-190 s on the 2 s log, median 178 (160-191 s on the thermostat's timer); 85.2 min of opening in all.
      - Open to open 13.4-19.3 min, median 15.4. The probe never passed 0.82 V.
      - The last close was 07:28:32 (07:28:35 on the 2 s log).
    - **Pressure:** Setra #4 1110.9-1126.1 mbar true, median 1117.6, 5-95 % 1112.7-1123.0. The hourly medians
      stayed at 1115-1118 all night.
    - **Walls on their setpoints all night:**
      - top 169.3-170.7 K (median 170.00, SP 170.0);
      - bottom 167.1-169.1 K (median 168.22, SP 168.2);
      - nozzle 170.1-171.5 K (median 170.75, SP 170.75).
      - The tree ran 142.65-147.25 K.
    - **Heater outputs:** medians top 34 %, bottom 12 %, nozzle 14 %.
      - The bottom dropped to 0 % in short runs, 18 % of the time in all, none longer than 16 s.
      - Three 100 % readings overnight, each one update of 4-6 s: top 04:58:14, bottom 04:59:13 and bottom
        06:42:30. Nothing came near the 300 s saturation limit. (*Corrected at the Scribe's check:* I first gave
        two, having printed only the longest run per zone.)
      - Over the whole hold from 19:06 there were seven. The bottom also read 100 % at 20:31:31, 21:15:07, 21:20:29
        and 23:23:31.
        - Each came with a sudden 0.56-0.96 K step down in that wall's reading (from 3 rows before), back within
          0.15 K after 14-32 s. (*Measured at the Scribe's check; I had eyeballed 10-20 s.*)
        - Only two (23:23:31, 06:42:30) fell on a pulse close, so the LN2 is not the cause. The steps look like
          reading glitches that the PIDs kick against.
        - The 06:42:30 step, 167.93 → 167.14 K, is the bottom's lowest reading of the night.
    - **Block ends drift late.** A block whose time runs out mid-pulse waits for the close, so the 15 blocks ended 6
      min late (07:31 against 07:25), 25 min before the 07:56 expiry. Keep the 30 min margin.
    - **The dewar:** 85.2 min of opening tonight, about 400 min since the 10-30 23:50 swap. Pulse lengths stayed
      flat: 162-180 s for the first four, 176-190 s for the last four.
    - **Lucas renewed the arms a second time, at 00:27:04** (heaters 05:27:04Z, LN2 05:27:05Z). They now expire at
      08:27:04 EST. The watcher had already exited after the 23:56 renewal, so I saw it only at 07:31.
    - **07:32:52: one more block (37, 24 min) to about 07:57**, 30 min before the 08:27 expiry. Same settings and
      guard; the 07:28:32 close carried over.
      - It ended at 07:58:03 ("all blocks done") after two pulses, 07:41:51 (181 s) and 07:55:15 (163 s), both
        closed as the tree turned.
      - The last close, 07:57:58, was confirmed, 29 min before the expiry. XV3 read closed on fresh data, no LN2
        timer was pending, and no loop process was left.
    - **The whole night hold, 19:06-07:58:** 49 pulses, every one closed as the tree turned.
      - 160-190 s (median 176), 142.9 min of opening; open to open 13.4-19.5 min (median 15.7).
      - Setra #4 1109.8-1126.1 mbar true (median 1116.7, 5-95 % 1111.8-1122.1).
      - No gap over 10 s in the 2 s log.
      - A tree glitch, found by the Scribe: 143.65 and 141.65 K at 22:49:43-46, mid-pulse, with 146.25 on either
        side. The thermostat reads about every 15 s and missed it, so the 22:49:33 pulse ran its normal 174 s.
        Had it read the glitch, that pulse would have closed early, which is harmless.
      - The dewar has now given about 406 min since the 10-30 23:50 swap.
    - **Warm-up forecast:** from past holds, the pressure starts to climb 15-20 min after the last cooling pulse,
      and the liquid is gone 70-80 min after it: about 08:15 and 09:10-09:20.
    - A read-only watcher waits until 12:00 for a morning re-arm, or for a disarm that is not the expiry.
    - 08:13:09: the 2 s logger reached its 840 min. It restarted at 08:13:32 for 240 min, to about 12:13, into the
      same `hold_20261031.csv`, to record the warm-up. The rows jump from 08:13:07 to 08:13:32 (25 s). At 08:13 the
      tree was at 147.35 K and warming, and Setra #4 read 1115.9 mbar.
    - **07:58-10:08: the warm-up. The liquid lasted until about 10:08, 130 min after the last close, and about 16
      mmol had been condensed.** From the 2 s logs, checked by five read-only agents (workflow `warmup-end-check`).
      Setra #4 true and the wall values are 60 s centred means unless noted.
      - **Setra #4:** 1117.1 at 07:58, then a low of 1115.6 at 08:10:25 (single rows down to 1115.2). It began
        rising at about 08:15: a hinge fit gives 08:14-08:17, 16-19 min after the close. Then 1118.8 at 08:20, past
        the night's top at 08:28, 1146.9 at 09:00, 1179.7 at 09:20, 1224.8 at 09:40 and 1245.4 at 09:50. The night's
        top is 1125.7 on 60 s means; one single row read 1126.1 at 06:50.
      - **Rate:** 0.33 mbar/min over 08:10-08:20, 1.35 over 09:00-09:10, and 2.2-2.3 over 09:17-09:47 (fastest 2.37,
        from 09:23). It slowed to 2.06 over 09:40-09:50.
      - **The end came in two steps.**
        - The main rise rolled off from about 09:47 and stopped abruptly at 09:53:20, at 1249.1 mbar.
        - The pressure paused there until 09:58:29, then rose again: 0.51 mbar/min before any LN2, then about 1.0
          while the restarted hold's first pulse warmed the tree.
        - It stopped for good at 10:07:40-10:08:10, at 1256.1 mbar. Setra #1 shows the same steps at the same times.
        - The re-rise was not the gas warming, which can give at most 0.05-0.1 mbar/min with every valve open (after
          10:08 it crept +0.05-0.07). So about 0.8 mmol stayed condensed somewhere, probably at a lagging cold spot,
          until about 10:08. The LN2 restart at 10:04 leaves that end slightly uncertain.
        - **I called the 09:53 pause the end, and the hold restarted at 10:03:59, during the re-rise.** A 5 min pause
          is not proof. Call the liquid gone only after the creep has stayed at 0.1 mbar/min or less for at least 10
          min.
      - **The walls** (setpoints top 170.0, bottom 168.2, nozzle 170.75 K):
        - bottom: last within 0.2 K at 08:35 (within 0.1 K until 08:23); its heater at 0 % from 08:56:19;
        - top: last within 0.2 K at 09:16; its heater still pulsed up to 25.5 % after 09:00, and was at 0 % from
          09:51:08;
        - nozzle: never left its setpoint. It sat 0.02-0.46 K above it from 08:12:45, its heater pulsing 0-6.7 %
          after 09:00;
        - at 09:50: top 170.78, bottom 170.73, nozzle 171.05 K. (*I first logged 170.8, 170.5 and 171.1, which were
          the 09:48 readings.*)
      - **The tree** warmed from 146.35 K (08:10) to 164.85 K (09:50).
      - **The saturation temperature** from Setra #4 (Clausius-Clapeyron through the triple point and the normal
        boiling point): 166.74 K at 08:10, 168.72 at 09:50, 168.77 at the 09:53 stop.
        - The bottom RTD stood 1.35-1.69 K above it while the bottom held its setpoint. Then the gap grew: 2.02 K at
          09:50 and 2.21 at the stop. (*I first wrote "stayed 1.4-1.9 K", from samples every 10 min.*)
        - These are raw RTD2 values; the calibrated scale reads about 0.26 K lower.
      - **How much liquid.** Every valve is open: Lucas said "everything is connected", and Setra #2 tracked the cube
        with no lag on the every-valve-open relation (Pb = 0.965 × P4 − 17).
        - At 0.115 mmol/mbar, 1115.6 → 1256.1 mbar is about 16 mmol (14-17): about 15.2 by the 09:53 stop and 0.8 in
          the tail.
        - A bottom-up volume sum gives 0.120-0.128 mmol/mbar, so 16-17 mmol.
        - The design study had estimated 12-20 mmol at the mist split.
      - **Against 10-30.** From the last close to the knee took 73 min on 10-30 and 130 min today.
        - 10-30: a rise of 3.1 mbar/min, the knee at 1268 mbar, the plateau at 1269.3.
        - Today: a rise of 2.2-2.3 mbar/min, the plateau at 1256.1-1256.8.
        - The plateaus differ by 13 mbar, about 1.5 mmol. Either there is less xenon now, or both gauges carry the
          ~11-13 mbar low shift suspected since the 11-01 outage.
      - The xenon began recondensing at about 10:18:40, at 1256.8 mbar.
  - **09:10 EST: why the freeze and the melt read below the triple point.** The Scribe found two features below
    817.7 mbar and asked whether the gauge reads low there. Three agents checked it from the files, independently;
    the 10-31 precedents were confirmed by two of them and by me.
    - **The freeze, 02:37 EST.**
      - The liquid supercooled about 0.5 K, to 792.2 mbar on Setra #4 true (795.8 on #1).
      - It nucleated at 02:37:14 and jumped about 12 mbar in 20 s, to 804.0 (806.5 on #1), then fell again.
      - A freeze that peaks below the triple point is normal here. On 10-31 the same gauge saw a supercooled freeze
        peak at 813.2 (02:11 EDT), then read the melt that morning as a flat plateau at 818.09 ± 0.30 (11:38-11:40
        EDT, 85 s).
      - The peak tracks how deep the liquid supercooled: the jump was +10 to +12 mbar both times.
    - **The way up, 03:59-04:04 EST.**
      - A latent-heat stall with an abrupt onset: 4.4 → 1.0-2.1 mbar/min, at 804-812 (807-815 on #1). It cost about
        20 J, roughly 9-10 mmol of fusion.
      - Then a catch-up at about 10.6 mbar/min, with a 20 s slowdown at Setra #1 true 817.3-818.6 (#4 814.4-816.0).
      - A melt at an exposed surface pins the pressure at the triple point, as on 10-31. So a stall below it means
        the exposed surface stayed solid: either a base melting under a crust, or a second, colder deposit. Likely,
        not proven.
    - **The gauges explain at most ~3 mbar.** Setra #1 true reads 2.5-3.2 mbar above Setra #4 true near the triple
      point.
    - **The two "true" scales part with pressure.**
      - #1 − #4 is about +5 at 720 mbar, +2.5-2.8 at 817.7, 0 near 930 and −6.7 at 1252.
      - The relation also wandered 1-1.8 mbar overnight.
      - The one-point calibration is exact only near the triple point. Which gauge is right elsewhere needs the
        planned second fixed point (krypton), or a zero check of both.
    - **Not excluded, but unlikely:** both gauges dropping 11-13 mbar since 10-31, which would put both features at
      the real triple point. Their levels do coincide (freeze peak 804.0/806.5, stall onset 804.1/807.2). But Setra #4
      read 818.1 at the 10-31 melt, and the two gauges would have had to move together.
  - **01:00: the design study finished** (workflow `sizing-and-xenon-supply-design`). Lucas's doc: "Droplet sizing
    and a two-bottle xenon supply", https://claude.ai/artifact/1cjmTRANwqzr1V7JVa24ZF. Main points:
    - The meter's 10-31 failure was a clipped glint: each droplet has a saturated spot (≥ 250 DN) that breaks the
      dark ring the edge finder needs. A free fix is lowering the gain about 6 dB, or halving the exposure; that
      needs Lucas's OK, and is best done between series, not in the middle of one.
    - The close-up is about NA 0.07 (probably a Navitar Zoom 6000). Higher NA (about 0.15) only pays off for
      droplets under 10 µm. Software (glint masking, a physical image model) and a 455 nm backlight come first.
    - With every valve open, 0.115 mmol of xenon moves per mbar of cube pressure; with the bottles shut, 0.034. The
      liquid at the mist split is probably 12-20 mmol, not "a few" (my earlier estimate), mostly off the
      nebulizer face.
    - The two-bottle scheme: the sink on XB1 (47 psig disk), a supply of at most 1.5 bar on the ballast if BD3
      allows, fixed orifices on every AI gas path, a chamber manometer and a passive relief. First, a bottles-shut
      test with someone at the bench. Nine questions are for Lucas, among them the three burst-disk ratings and
      the inventory.
  - **The window waiter tripped on midnight and on the end of daylight saving.** It put the logs' clock times on
    the wrong day: a false window at 23:59:59, checked and not used. Then tonight's 25-hour day put it an hour off,
    and it skipped the 00:00:27 window, which was used by hand. It now takes pulse openings from the 2 s logger's
    epoch times and XV3 column. DST ends at 02:00, so log clock times repeat 01:00-02:00 tonight.
- **The day's A blocks** (`wobble_ab_report.py --marks wobble_ab_20261030_day.csv`, figure
  `runs/wobble_ab_20261030_day.png`; tree swing is the 5-95 % range; pulse times from `tree_thermo_20261030.log`):

  | Block | Time | State | D std (mbar) | Tree swing (K) | Pulses: open, closed on | Bottom PV 60 s std (K) |
  |---|---|---|---|---|---|---|
  | 16 | 13:40-14:11 | no liquid, cooling | 0.22 | 13.2 | 102-336 s, tree | 0.252 |
  | 17 | 14:11-14:42 | condensing | 3.08 | 10.9 | 100-132 s, tree | 1.797 |
  | 18 | 14:42-15:12 | settling | 7.46 | 3.7 | 151-206 s, tree | 0.429 |
  | 19 | 15:12-15:42 | settled, old dewar | 1.49 | 2.6 | 157-182 s, tree | 0.136 |
  | 20 | 15:42-16:12 | old dewar failing | 0.62 | 3.7 | 172-361 s, last at the cap | 0.119 |
  | 21-23 | 16:12-17:43 | no LN2; liquid gone 17:15 | 0.65, 0.35, 0.55 | - | 6 min cap | - |
  | 24 | 17:43-18:14 | new dewar, condensing | 3.07 | 14.4 | 89-107 s, tree and probe | 0.599 |
  | 25 | 18:14-18:44 | settling | 5.97 | 2.1 | 86-126 s, probe | 0.726 |
  | 26 | 18:44-19:15 | settled, new dewar | 0.98 | 2.1 | 120-126 s, probe | 0.092 |
  | 27 | 19:15-19:45 | settled, new dewar | 0.69 | 2.0 | 115-121 s, probe | 0.108 |
  | 28 | 19:45-20:15 | settled, new dewar | **0.29** | 1.7 | 108-111 s, probe | 0.068 |
  | 29 | 20:15-20:45 | settled, new dewar | 0.50 | 1.8 | 108-111 s, probe | 0.073 |
  | 30 | 20:45-21:16 | settled, new dewar | 1.59 | 4.6 | 142-157 s, probe | 0.122 |

  - With no liquid (16, 21-23) the score is small however far the tree moves: the wobble is the liquid's vapour
    pressure following the walls.
  - Blocks 26-29, on the new dewar, are the quietest A blocks so far (0.29-0.98 mbar). Every pulse closed on the
    probe after 108-126 s, and the tree swung 1.7-2.1 K. In the night's settled A blocks the pulses closed when
    the tree turned, after 136-202 s, and the tree swung 2.6-3.9 K. Block 30 went back to longer pulses (142,
    157 s), a 4.6 K swing and 1.59 mbar.
  - So a fresh, strong supply, which gets the cold to the tree quickly, may be what keeps the hold quiet. Not
    established: the night's quiet blocks 12-14 closed when the tree turned, after 142-202 s, and block 11 swung
    only 1.9 K yet scored 2.05. Checking it (when the dewars were changed overnight, or logging the dewar's level)
    is Lucas's call.
- **The A blocks** (D std after each block's first 5 min; P range from fresh Setra #4; the pressure's slope
  against the bottom wall's 60 s PV, at the best lag):

  | Block | Time | D std (mbar) | P range (mbar) | Bottom PV 60 s std (K) | P vs bottom PV |
  |---|---|---|---|---|---|
  | 6 | 05:57-06:27 | 1.82 | 16.5 | 0.158 | 34 mbar/K, r 0.93 |
  | 7 | 06:27-06:57 | 2.40 | 17.0 | 0.171 | 25 mbar/K, r 0.83 |
  | 8 | 06:57-07:27 | 1.63 | 10.1 | 0.139 | 21 mbar/K, r 0.79 |
  | 9 | 07:27-07:57 | 1.57 | 10.8 | 0.162 | 11 mbar/K, r 0.65 |
  | 10 | 07:57-08:27 | 2.10 | 12.9 | 0.222 | 17 mbar/K, r 0.87 |
  | 11 | 08:27-08:57 | 2.05 | 14.8 | 0.215 | 17 mbar/K, r 0.92 |
  | 12 | 08:57-09:27 | **0.58** | 5.4 | 0.108 | 6 mbar/K, r 0.35 |
  | 13 | 09:27-09:56 | **0.83** | 4.8 | 0.089 | 4 mbar/K, r 0.49 |
  | 14 | 09:56-10:26 | 1.11 | 9.8 | 0.094 | 15 mbar/K, r 0.67 |

- **From about 09:00 the hold got quiet by itself.** Blocks 12-13 met the ≤ 1 mbar target, with the same
  settings, the same mean heater outputs (33/12/14 %) and the same tree swing (about 143.7-147.2 K).
  - Two things changed together: the bottom wall held its setpoint better (60 s std 0.09-0.11 K, against
    0.14-0.22), and the pressure followed it less (4-15 mbar/K, against 17-34).
  - The cause is unknown. The quiet 01:40 block looked the same. Figure for 08:50-09:55:
    `runs/wobble_mechanism_20261030_b12.png`. Its title, written for 06:05-07:00, does not fit this window: here
    the walls did not follow the swing.
  - Worth finding what changes in the cube between a 2.4 mbar hour and a 0.6 mbar hour. The liquid's amount or
    place on the bottom window is one candidate. The cameras were not recording.
- **Step 2, where it stands:**
  - Short LN2 pulses do not work here, at a 3 or 2 min gap: no liquid reaches the tree, so it warms. A stays.
  - Under A the wobble ranges from 0.6 to 2.6 mbar in steady state. How closely the walls, and the liquid,
    follow the tree's swing decides it, not the pulse settings tried.
  - The night's figure, all blocks: `runs/wobble_ab_20261030_night.png`.

## 2026-10-29 (afternoon) — Holding the cube for trapping, and a droplet's evaporation measured

- **Hold (14:37, Lucas trapping).** The cube was warming about 5 K/h on its own: setpoints 165 K, heaters at 0 %,
  LN2 vessel empty (base 168 K). Setpoints went to the PVs then (top 171.40, bottom 171.15, nozzle 170.75) and the
  LN2 thermostat ran (`runs/thermo_keeper.py` → `tree_thermo.py --hi 146`). Lucas's own fill (XV3 open until
  14:47:37) and two pulses took the tree to about 144 K; the heaters were back in control by about 15:00.
- **`runs/hold_watch.py`** (new, read-only): every 5 s it logs XV3, the probe, the tree, Setra #4 and each zone's
  PV, setpoint and output to `runs/hold_20261029.csv`. It stops on an XV3 change (unless `--ignore-xv3`), a heater
  at 95 % or more for 60 s, Setra #4 leaving a window, a disarm, or a stale snapshot.
- **Pump-downs.** At 15:13-15:19 and 15:26-15:30 the chamber fell to about 550 mbar (Setra #1) and recovered. The
  pumped xenon goes into a cold trap and comes back; no valves are closed (Lucas, 18:48). `vac_ghs` sat at about
  1.1 mbar all afternoon, so it says nothing about where the gas goes. The thermostat stopped on its 1100 mbar guard
  and was restarted with a 300 mbar guard. The bottle pneumatic read closed from about 15:35 and open again by 18:41.
- **Evening pump-downs on a trapped sphere while nebulizing** (scope F/G/H ±2 V, 10 kHz, 6.55 s files; four cameras):
  - 18:33-18:36: Setra #4 1114 → 1050 at 18:35:09 → 1132 (`pumpdown_20261029_183327`, videos from 18:34:08).
  - 18:38-18:46: 1101 → about 288 at 18:41:32, recovering 2.8 mbar/s, 1117 by 18:46:20 (`pumpdown_2_…183831`,
    `pumpdown_3_…184005`, videos from 18:38:18). The thermostat stopped on its 300 mbar guard at 18:40:59.
  - The Scribe has both, with file names and pressure traces.
- **Evening hold (18:47-20:05).** Setra #4 averaged 1124 mbar true (1115-1131). The bottom averaged 168.15 K
  (167.3-168.7), the top 170.0 and the nozzle 170.75. Mean heater outputs were 32 / 11 / 13 % (top, bottom, nozzle).
  - Six LN2 pulses of 1-3 min kept the tree at 141-150 K: the first two close together after the guard stop, then
    every 13-18 min.
  - At 20:04:48 aicontrol disarmed the AI heaters. Its reason was "slowcontrol interlocks turned not-ok
    (level_stale/ballast)", a gap in the ballast level reading, the same as at 03:38. The interlocks were OK again
    by 20:06, but the arm stays off until Lucas re-arms it. Meanwhile the PIDs keep the setpoints.
  - The thermostat stopped with the arm, and `thermo_keeper.py` waits for the re-arm. `hold_watch.py` stopped on
    the disarm and restarts when the keeper logs "heaters armed".
  - There was no re-arm before the keeper's 120 min ran out at 20:47. By then, with no LN2 since 19:56, the tree
    had warmed 145 → 157 K and the bottom 168.1 → 168.56 K with its heater at 0 %. Setra #4 had risen 1124 → 1144
    mbar true.
  - At 20:49 the keeper and the watcher's waiter were restarted, again waiting for the re-arm. They run until the
    LN2 arm expires at 22:36.
  - Still no re-arm when both ended at 22:34. XV3 was closed, and the LN2 arm was due to expire at 22:36:30 with
    the heater and pneumatic arms already off. With no LN2 for 2.6 h the cube was warming about 2.6 K/h with every
    heater at 0 %: top 173.56, bottom 173.25, nozzle 172.64, tree 169.05 K. Setra #4 read 1236 mbar true and was
    rising about 50 mbar/h. The bottle, ballast and pump pneumatics all read open.
- **Liquid on the nebulizer.** Lucas set bottom 168.0 and top 170.0, then asked for enough liquid to nebulize.
  - Bottom 168.0 → 167.7 at 15:37. With the vessel empty it only got there once the tree was back near 146 K.
  - 15:41 too little; 15:46 mist. By 16:40 the nebulizer drummed without mist: Setra #4 had fallen 1124 → 1092,
    about 2.4 mmol more liquid at 0.074 mmol/mbar (bottle closed, ballast open). Bottom → 168.1 at 16:43.
- **A droplet's evaporation** (`burst_20261029_154608`, 3 s burst). On the close-up it shrank 9.6 → 4.3 µm in
  2.9 s on a straight d² line: b = −41.7 ± 0.9 px²/s = −26.1 µm²/s, 2.2× the 10-28 S1 rate.
  - Reading: in pure xenon vapour the rate is set by heat conducted from superheated vapour,
    b = 8kΔT/(ρL) ≈ 100 µm²/s per K (k 3.5 mW/m/K, ρ 2.92 g/cm³, L 96 J/g), so about 0.26 K at the trap.
  - Against the bottom, the top wall read +1.9 K and the nozzle +2.8 K. On 10-28 the gap was 0.6-0.9 K with b
    12 µm²/s: both times the trap sees about 15 % of the top-bottom gap.
  - The 113 kHz mist is about 8 µm (Lang), so its drops last d²/b ≈ 2.5 s.
  - The 2 s burst at 15:43:27 trapped nothing; a ~9 µm object already in the trap vanished when the mist arrived.
- **Depth right again** (`burst_20261029_165911`, 1 s at 16:59:11): it misted with no drumming, and Setra #4 settled
  at 1129-1130 from 17:00. It trapped a ~25 µm droplet that lived ~64 s (`watch_20261029_165955`), b ≈ −10 µm²/s:
  2.5× slower than at 15:46 at nearly the same walls and pressure. Most likely the trap (on washers) had caught up
  with the bottom by 17:00, while at 15:46 it still lagged the 171 → 168 K cool-down. Lucas switched the scatter
  beam on and off during its life; the size tracking is too sparse to say whether the beam changes b.
- `t_bottom_clamp` (PLC RTD5, stuck at 163.25 K for about 27 h) reads live again from about 16:38, at 166.3-166.5 K.
- The QPD retake at ±200 mV waits until trapping is over.

## 2026-10-29 (later) — The history logs the generator's own output, not its cache

- **Why.** The 5 s history's `nebulizer_on` was the DG822 session's cached state (`Rig.nebulizer()`,
  `state(refresh=False)`). On 10-29 Lucas stopped the mist at 03:46:32, but the history said on until 03:47:35.6 and
  off from 03:47:40.6, so the night was first written up as "the film ran out".
- **When the cache refreshes.** Only when something reads the generator through the panel. Nothing server-side
  refreshes it, and the history never did.
  - A page polling `/rigol/api/state` refreshes it, once a second. The Rigol tab does, and so does the dashboard's
    generator card while it is shown in a visible window.
  - A write to the channel refreshes it too: `set_output` and the other setters re-read it.
- **Which off paths bypass it.**
  - The Rigol tab, the dashboard card and bursts all go through `set_output`, which writes the cache at once.
  - The session's own burst timer also writes it at once (off, before the disable is confirmed).
  - The generator's front panel bypasses it, as do another program talking to the DG822 and a power cycle. The cache
    keeps the old state until the next poll or write.
  - On 10-29 the rows kept their 5 s spacing, so the session lock was free: a switch through the panel would have
    shown within a tick. So the mist was stopped outside the panel, most likely with the DG822's Output key.
- **Fix** (`xsphere_daq/rig.py`, `_compact`). Each tick calls `nebulizer(fresh=True)`: one `:OUTPut1:STATe?` under
  the session's lock. For scale, an open Rigol tab costs about 16 queries a second.
  - `nebulizer_on` follows the real output within a tick.
  - It is None when the generator cannot be asked (disconnected, or no answer).
  - `ready` uses the same reading. The session's cache is left alone, and the submodule is unchanged.
  - Chosen over logging the cache's age: an age only says how far to distrust the value, and the session zeroes its
    read time on every write, so it is not a clean age anyway.
- **Tests:** `tests/test_nebulizer_history.py`, 4 tests, all failing if the history reads the cache again.
  - A fake whose cache and instrument disagree, both ways: one query a tick, under the lock; None on no answer.
  - The sampler thread at a short tick.
  - The real `DG822Session` on its simulator, with the front panel switched behind its back.
- **Takes effect at the next panel restart** (the operator's; the running panel was not touched). The history is
  in memory, so every row after the restart is read from the generator.
- **Check before relying on it: the front panel.** In remote mode the DG800 locks every key but Power and Help/Local.
  - If a query alone puts it there, the Output key would re-lock within 5 s of each Help/Local while the panel
    runs. Today that only happens while a page polls.
  - Quick test with today's panel: open the dashboard with its generator card shown (queries only, about 16 a
    second). If the DG822's keys still work, a query every 5 s is harmless.
- **Older history rows.** A switch through the panel was logged within a tick. A switch outside it, on or off, was
  logged late, so its logged time is an upper bound. The 10-29 on-time, 03:41:44, may be one too.
- **Still on the cache:** a shot's recorded generator state. `conditions()` asks the generator too since 2026-10-30
  (see that entry). A burst re-checks with `fresh=True` before it fires.

---

## 2026-10-29 (midday) — The side camera's vibration is the QPD's G and H

- Lucas asked whether the vibration seen on the side camera (IDS 4103060588) is what the QPD shows on scope channels
  G and H.
- **Recorded together at 12:12:42:**
  - A 45 s side-camera video (30 fps, 0.2 ms exposure).
  - Inside an 84 s scope DAQ record of F, G and H at 25 kHz, with Lucas's channel settings.
- **Yes:**
  - The camera's two leading modes of image change follow QPD H (r = 0.95) and G (r = 0.93) at a 16-19 ms readout lag.
  - Coherence is 0.9 or more from 0 to 5 Hz.
  - H is roughly vertical and G horizontal on the camera image.
- **The motion is slow.** G and H are 1.3-1.4 mV rms, nearly all below 15 Hz, so the camera sees it directly, not
  aliased.
- **Files:** figure, scripts and README in `runs/vibration_20261029/`.
- An earlier pair (12:06-12:09) was not simultaneous, and the beam was dark on the camera for 6.5 s of it.
- **12:47, after Lucas tightened things:** not measurably stiller.
  - The camera's image change, as a share of its level, was 5.0 % at 0.05-1 Hz (before: 4.2 %) and 4.5 % at 1-5 Hz
    (before: 3.7 %); unchanged above 5 Hz (`cam_spectrum.py`, `cam_before_after.png`). The two QPD takes 6 min apart
    before differed by 8-30 % in G and H rms, so these differences are inside that scatter.
  - The QPD can't say. G and H sat at −50.00 mV, the bottom of their ±50 mV range, for the whole record: the
    tightening moved the beam on the QPD (before: G +0.3, H +26 mV). F rose from 59 to 71 mV. The camera pattern also
    changed shape.

---

## 2026-10-29 (night) — Droplet-lifetime plan agreed; start blocked by an ESP32 dropout

- **Plan agreed** (`runs/droplet_20261029_plan.md`). Lucas asked for a plan before any experiment (memory updated). The
  plan holds the nozzle at 172.5, finds the misting depth with the bottom (predicted ~1205-1245 Setra #4 true), then
  scans burst length (A) and the bottom temperature and gradient (B).
- **LN2 fill at ~01:40:** the walls fell from ~184 K (all gas, Setra #1 1274 raw) and overshot to 165.7 K. Setra #1
  bottomed at 1032 raw at ~01:58, then recovered to ~1140 as the heaters caught up.
- **Not started.**
  - Lucas armed the heaters at 03:37:12. A GHS ESP32 dropout tripped `level_stale` and aicontrol disarmed them at
    03:38:31, so the Phase 0 ramp was refused.
  - `tree_thermo.py` stops whenever the heaters are disarmed, so the LN2 loop could not run either.
  - Lucas pulsed LN2 into the ballast (XV1, ~03:43:05-03:46:42, 3.6 min) and primary-bottle (XV2, 03:45:01-03:47:28,
    2.5 min) cryoflasks.
    - No gauge showed pumping.
    - No dropout long enough to trip the interlock followed; Setra #4 froze for 8 s and 12 s.
    - (XV1 corrected by the Scribe from the dashboard's slow history. This entry first said ~1.5 min from 03:45: XV1 had
      opened before the AI's logger started at 03:43:18.)
  - At 03:50 he stopped for the night.
- **Lucas trapped a 40 µm sphere in continuous mist** (generator on by hand from 03:41:44, mist stopped by him at
  03:46:32; the AI did not notice at the time). From the Scribe's analysis (`runs/labbook_20261029/manifest.md`):
  - **b = −8.7 px²/s (−5.4 µm²/s) in the mist (03:42:50-03:46:31), less than half the 10-28 S1 rate** (−19; 10-28's
    short windows before the pump gave −8 to −9). After the mist stopped it was −12.1 px²/s (03:46:33-03:47:11). Below
    the 9.5 µm floor at 03:47:11.
  - Conditions: Setra #4 1166 → 1175 true. Walls (calibrated 60 s means): bottom 169.15-169.27 K, top +0.46-0.70 K,
    nozzle +0.12-0.22 K above the bottom. Setpoints were 10-28's, with the cube drifting warm on an empty LN2 vessel.
  - Lucas stopped the mist at 03:46:32, so the film lasted at least 4.8 min; how much longer it would have gone is
    unknown. Setra #1's rise stopped at the same moment: 3.6 mbar/min in the mist against 1.5 before it.
  - (Corrected from the Scribe's check with Lucas: this entry first said the film ran out at 03:46:32 and called b the
    slowest yet. The panel history shows `nebulizer_on` until 03:47:40 because `rig._compact` logs the generator
    session's cached state, so it is not a reliable off-time.)
- **New:** `runs/thermo_keeper.py`. It waits for the owner's heater arm, applies agreed setpoints once, runs
  `tree_thermo.py`, and resumes after a `level_stale` auto-disarm once he re-arms. It exits if he disarms on the
  Control page. Started once tonight; never set anything.
- **End (03:50):**
  - AI loops stopped; XV1, XV2 and XV3 closed; pneumatics in their standing configuration (all open).
  - Lucas disarmed LN2 on the Control page at 03:50:37, so nothing is armed. At 03:51:24-34 all three heater setpoints
    went to 4 K (top, bottom, nozzle), presumably also him: not through aicontrol, whose rail is 150-180 K.
  - The LN2 vessel is empty, so the cube warms to all gas.
- **Overnight, from the 2 s log** (`runs/droplet_20261029_2s.csv`, read-only, 03:43-08:43):
  - The pool was gone by ~05:00. Setra #4 rose from 1166 true (03:43) to 1257 (04:44), then only ~1 mbar per K as the
    walls warmed: 1279.6 true at 08:43, walls 188.8-190.1 K.
  - **Inventory unchanged:** at 07:46, walls ~185 K, Setra #1 read 1274 raw, as at 01:00 (1274 at 184 K), before the
    LN2 fill and the cryoflask pulses. The all-gas knee, ~1257-1262 Setra #4 true at 171-174 K walls, matches the
    plan's ~1263.

---

## 2026-10-28 (evening) — Pumping on a trapped sphere, and a saturated-vapour scan

New AI control session (new account) from 15:54. Siddhant ran the bench procedures from about 16:13; Lucas armed
and owned the setpoints before that. Pressures are Setra #4 (chamber gauge) in true mbar unless stated.

- **Control restored.** At 15:54 the LN2 vessel was empty and the cube was warming (pool evaporating). The AI LN2 thermostat
  (`runs/tree_thermo.py`) ran from 16:06 once heaters were armed. The owner asked for setpoints to change only when asked:
  the AI's 16:24 change was reverted.
- **Pump on a trapped sphere, three attempts** (bottle shut; ballast cooled on LN2, which pumped the lines; lines refilled from
  the bottle; chamber reopened):

  | Attempt | Start | Pump rate | Sphere lasted | Gone at |
  |---|---|---|---|---|
  | 1 (16:57) | 1144 | 5-6 mbar/s | ~20 s | ~1025 |
  | 2 (17:58) | ~1010 | ~3.5 mbar/s | ~28 s | ~960 (S4 fell to 941 when the pump closed at 17:58:31, then rose) |
  | 3 (18:00) | ~998 | ~3.7 mbar/s (998 → 855 in 39 s) | ~28 s | ~885 |

  - None reached the triple point (817.7 true, 790 raw). The pool's evaporation, fed by the bottom heater, limits the pump.
  - The wall gradient was cut before attempts 2 and 3 (setpoints bottom 166.7, top/nozzle 167.8). The calibrated 60 s gaps
    fell from top +1.3 / nozzle +4.5 K (attempt 1) to about 0.5-0.8 K. Before that, lots of mist reached the trap but no
    large drops.
  - (Corrected 10-29 from the logs by the Scribe. This entry first said attempt 2 lasted ~26 s and was gone at ~950;
    that attempt 3 started at ~985 and pumped at ~4.5 mbar/s; and gave the gradient as ~1.8 → ~1.0 K.)
  - Next levers: start near ~860 true, cut the bottom heater at the pump start, and open the needle wide.
- **Line-refill arithmetic** (used to plan the reopen): bottle 1 L + lines 0.3 L, so a refill lands at about
  0.77 × P_bottle + 18 mbar. Reopening onto lower lines costs the pool ~0.012 mmol per mbar of difference.
- **Saturated-vapour scan** (`runs/satvap_20261028_plan.md`):
  - Gauge: the shrink rate of a trapped sphere, b = d(d²)/dt, from the close-up video. New tool `runs/sphere_size.py`
    (0.79 µm/px).
  - Base: every valve open, misting at ~1120 true with bottom 168.5. "Every valve open" starts at about 18:14:30. At
    18:09:49 only the ballast pneumatic opened onto the lines. Setra #4 stayed flat at 950, and Setra #1 was pumped to
    247, then rose to 1476 as the ballast warmed. The chamber and bottle opened at about 18:14:30.
  - **S1 (calibrated gap ~0.6-0.9 K): b = −19.3 and −18.6 px²/s (about −12 µm²/s).** Earlier spheres: 17:56 at ~1.0 K
    gave −24; under pumping −70 to −200.
  - With every valve open the depth follows the pressure: mist at ~1116-1123, drum at ~1105. Lowering the top and nozzle
    cools the cube and thickens the pool, so each step needs a small bottom correction to hold ~1120.
  - S2 (calibrated gap ~0.24-0.36 K) was not completed; S3 not started.
- **GHS ESP32 dropouts:** 16:48, 18:57 and 19:40 (the last ~22 min). Each blinds Setra #1, #2 and #4. The level_stale
  interlock disarmed AI heaters each time (16:49, 18:58, 19:41), and the LN2 loop stopped on stale Setra #4. Two of them
  came right after XV1 or a pneumatic switched. Needs a hardware look.
- **Attribution:** Siddhant also ran the 10-27 ballast cryopump test and its nebulizing scan (session log, handoff docs and
  lab book corrected).
- **End of day (20:05):**
  - AI loops, watchers and loggers stopped. XV3, XV1 and XV2 closed; every pneumatic open; every hand valve open (safe mode).
  - Setpoints left at bottom 168.75, top 169.75, nozzle 169.35. With no LN2 the cube warms to all gas overnight.
  - Still armed: heaters (to 04:03) and ln2 (to 02:18), for the owner to disarm.
- **Files:**
  - `runs/hold_watch.py` (new, read-only), `runs/sphere_size.py` (new).
  - `runs/cryopump_20261028.csv`/`.log`, `runs/tree_thermo_20261028.log`, `runs/hold_watch_20261028.log`.
  - Captures `watch_20261028_165705`, `175628`, `175819`, `180004`, `185555`, `191443` and bursts in the journal.

---

## 2026-10-28 — Handoff folder for the new AI account

The owner is moving AI control and documentation to a different Claude account. So the control session and the scribe wrote `docs/ai-handoff/`:
- `README.md`: start here, setup for the new account, reading order, ground rules.
- `control/`:
  - `lessons.md`: inherited knowledge with numbers and past mistakes.
  - `api.md`: the xsphere MCP tools, panel HTTP API, Pi `/api/state`, the aicontrol service and the `runs/` scripts. Written from the code by a helper agent, read-only.
  - `procedures.md`.
  - `status.md`: state at handoff and open questions.
- `memory/`: copies of the project auto-memory, plus how to install them.
- `scribe/` (by the scribe): README, `notion.md`, `style.md`, `sources.md`, `lessons.md`, `open-items.md`, and `tools/` (`check_page.py`, `reorder_topics.py`, `upload_files.sh`).

- **The 10-27 lab-book entry** was published before the switch. The package is `runs/labbook_20261027/`: six figures
  from the CSV logs and burst frames, plus `manifest.md` with the topic texts. The scribe checked every number against
  the CSVs and corrected seven.

Corrections made along the way:
- `docs/system-model.md`: Setra #4 is on the cube side of the chamber valve, not on Cross A. Evidence from 10-27.
- `runs/pool_20261027_prediction.md`: the overnight kink was at about 01:37, not 22:50.
- The lab book got the same correction from the scribe.
- The frozen-snapshot check is now `now − snapshot.generated_at` (`snapshot_age` restarts on reconnect).
- `runs/pool_watch.py`'s docstring had the `pid_saturated` timing wrong (it is 300 s).

---

## 2026-10-27 — Thin pool from the gas side, and the ballast cryopump test

The owner asked for a thin pool for nebulizing (AI on heaters, LN2 cryostat, AI bursts) while he aligned the laser.

- **Mist from the gas side.** At 10:23 the cube was at 217 K, all gas. Condensation began at 1263 raw on Setra #1 (dew point 168.9 K true; the top and bottom sensors read about 2.1 K high).
  - It drummed at about 10 mmol condensed (`burst_20261027_151058`).
  - It misted at about 3.4 mmol (`burst_20261027_152943`): three droplets were still in the trap 11-12 s after off, when the light went off.
  - So no recess fills before the nebulizer wets (`runs/pool_20261027_prediction.md`).
  - Afterwards, though, Setra #1 was not a depth gauge: the face was dry at 1241 and at 1226. The film window today was about 1.7 mmol wide. At 16:56 the owner trapped a drop by hand, and the bottom ran dry after 2-3 drops.
- **Slow start.** The morning LN2 ran out by about 10:40 and the cube stalled at 174 K until the 14:11 fill.
  - That fill took the tree to 109 K. The top saturated and the bottom PID wound up, so the pool overshot.
  - The heater interlock is **above 99 % for 300 s** (not 20 min).
  - Lowering a setpoint kicks that zone's output to 0 % for one cycle.
- **Arm drop.** At 16:14 the GHS ESP32 dropped out; the level_stale interlock disarmed the heaters. The owner re-armed.
- **Ballast cryopump test (Siddhant, at the bench; recorded on 10-28 at their word), 18:03-18:50.**
  - Steps: LN2 on the ballast flask with the chamber and bottle hand valves shut; ballast pneumatic closed at about 78 mbar; bottle refilled the manifold, then closed; chamber reopened.
  - The cold ballast took about 60 mmol, its own litre plus about 0.3 L of manifold.
  - With only the cube and lines connected, the film moves about 2.4 mmol per K, about 30 mbar per mmol.
  - Nebulizing scan on Setra #4: low mist at about 1147 raw, no mist (too deep) at 1112, mist that runs out at 1118. The sweet spot is about 0.2 mmol wide.
  - The test was stopped at 18:49 and safe mode restored: all valves open, AI setpoints dropped to 150 K.
- **Setra #4 is the chamber gauge** (owner). Setra #1 (`p_xe_cube`) sits on Cross A and reads the lines whenever the chamber valve is shut. The AI LN2 loop's Setra #1 guard tripped on the manifold pump-down, so it ran with the guard off until end of day.
- **End of day.** The AI loop was stopped and XV3 closed by hand at 18:50:06; killing the loop had left a pulse open about 76 s. AI bursts had expired.
- **LN2 loop guard fixed (owner's request).** `runs/tree_thermo.py` now guards on Setra #4, the chamber gauge (true = raw × 1.03455), not Setra #1.
  - Its age is checked on the Pi's clock (`--p-max-age`, 45 s).
  - The default window is 1000-1400 mbar true: above the triple point, and wide enough for an all-gas cube at the start of a cool-down.
  - For a triple-point hold, pass a narrow window such as `--p-lo 790 --p-hi 860`.
  - Dry runs confirmed both the out-of-window and the stale stops.
- **Files.**
  - `runs/pool_watch.py`, `runs/window_watch.py`.
  - `runs/cryopump_log.py` (new `--csv` option).
  - Logs: `runs/pool_20261027.csv`, `runs/cryopump_20261027.csv`, `runs/tree_thermo_20261027.log`.

---

## 2026-10-26 (afternoon) — A thin film on the nebulizer, with every valve open

The owner asked the AI to prepare the liquid for nebulizing while he aligned the laser. He armed heaters, LN2 (cryostat) and AI bursts; every valve stayed open.

- **Result.** A thin film that mists, at about 1105 mbar true. The bottom was the coldest wall, with PID setpoints bottom 168.7-168.85, top 169.35 and nozzle 169.65 K. The 16:45 burst trapped droplets for 8.9, 5.9 and 3.1 s with no extra vapour (`burst_20261026_164531`).
- **Recipe** (heaters and LN2 only, no gas moves):
  1. Keep the cube under control first: LN2 present, heaters between 0 and 100 %.
  2. Keep the bottom the coldest wall, with top and nozzle 0.5 K above.
  3. Warm until the pressure stops following the walls. At that point the inventory is down to a film.
  4. Confirm with a 1 s burst: mist means a film, drumming means too deep, nothing means empty.
- **Pitfalls.**
  - **The cube was uncontrolled.** The cube was free-running: LN2 empty, heaters at 0 %, walls above setpoint. Restoring cooling is the first step (the owner's "obvious thing").
  - **A false film.** A pressure plateau while the bottom is not the coldest wall is liquid redistributing to colder walls. At 16:02 the film misted at 1073 mbar, but liquid went back to the window once the bottom was coldest again (drumming at 1049-1084).
  - **A narrow window.** With every valve open the film moves about 7.5 mmol per K of bottom temperature, against about 1 mmol between mist and drumming. Closing bottle and ballast would cut this about 3.5×.
  - **LN2 from an empty vessel.** The first 4-5 min of a pulse warm the tree (warm line). The probe guard then closes pulses as soon as liquid arrives. With the walls at 168 K the tree target is about 145 K, not 135.
  - **PID windup.** After hours at 0 % the PIDs respond slowly, then overshoot. The pressure lags setpoint changes by about 10 min (mass flow to the bottles).
- **Also.** Liquid was found in the morning: the pressure followed the liquid curve, +70 mbar for +1.3 K. The 15:25 burst drummed with no mist (pool too deep).
- **Files.**
  - Prediction and outcome: `runs/settle_20261026_prediction.md`.
  - Logs: `runs/settle_20261026.csv`, `runs/cryopump_20261026.csv`.
  - Watchers: `runs/settle_watch.py`, `runs/cryopump_log.py`.
  - Bursts: 152553, 160245, 161739, 162448, 162553 (dark), 162913, 164531.

## 2026-10-26 — A second Thorlabs DCx joins the roster (ids:4103060615)

The owner plugged in a second DCx, the same model as the scatter camera (C1285R12M), with
serial 4103060615. Identified without touching the live panel's SDKs: Windows' device list
showed two `uc480 cmos, 1280x1024` devices, and uc480 enumeration gave the new serial as
free and 4103060588 as in use.

- **Works through the panel.** On a side panel (:8032, `daq-ids` launch config, now with
  `--slow off` as well as Rigol and scope off), it came up as `ids-4103060615`: 1280×1024,
  no acquisition errors, snapshot served. The frame was near-black, so the lens was capped
  or the scene was dark. The driver picked the right camera by serial with two attached.
- **Bandwidth.** Both DCx sit on one external USB 2.0 hub (Genesys GL850G, `VID_05E3
  PID_0610`, root port 4). With both running at full frame, 24 MHz pixel clock and 13.96 fps
  set, the new camera delivered 2.8–14 fps and the live one dipped to 12, with zero driver
  errors: frames simply went missing. Each wants ~18 MB/s, which together saturates one
  USB 2 link. The live camera was back to a steady 14.0 fps once the side panel stopped.
  The Zelux are on their own root ports and were unaffected. The fix is physical: give the
  new DCx its own PC port. Otherwise lower one camera's pixel clock or fps, or use an ROI.
- `launch_daq.bat`: CAMERAS gains `ids:4103060615`, and the serials comment says to keep
  the DCx on separate ports. README Status says two DCx.
- **The live panel was not restarted.** Its roster is fixed at startup (the runtime roster is
  still in the `roster` worktree, not main), so the dashboard shows the camera only after a
  restart. At the time AI access was on (operator-armed, ~28 min left, 4 bursts used), and
  the cube was cold with liquid (~1093 mbar, ~169 K). `tree_thermo.py` and `cryopump_log.py`
  were running, both talking to the Pi directly rather than to the panel. The owner then
  asked for the restart anyway.
- **Restart, and a trap in the launcher.** POST /shutdown at 16:55, with nothing recording,
  outputs off and the scope idle. Six seconds later a panel was running again with the OLD
  roster. Its parent was the 10/25 launcher window, not the new launch. cmd.exe reads a
  running batch file by byte offset, and `launch_daq.bat` had grown 153 bytes above the
  launch line while that window sat in it. When the old panel exited, cmd resumed before the
  launch line and ran it again with the CAMERAS it had set on 10/25. The new launch lost the
  bind race and exited, and the race cost each Zelux 9–10 acquisition errors. The second
  POST /shutdown left that window at its pause (its offset now matches the file). No respawn
  in 8 s, then a clean launch (PID 18104, 16:56:57).
  **Don't edit `launch_daq.bat` while a panel launched from it is running**, or edit it and
  then close that console rather than letting it continue. Older launcher windows still
  sitting at "press any key" (10/22, 10/24, 10/25) would resume mid-line on a keypress and
  fail harmlessly on a command `l`: checked against the file.
- **Up:** the dashboard shows five tiles. Zelux 30 fps with 0 errors and orientations kept.
  The real DG822 is connected with both outputs off, and the real 4824A is open. AI access came
  back **off** (it is in memory only); the operator re-arms it. Both DCx are still on the
  shared hub, so the scatter camera reads 11–12 fps and the new one 2.8–14, with 0 errors.
- **Shared hub, settled in software for now.** The owner kept the new DCx on the hub and
  asked for its pixel clock to come down, to give the scatter camera its 14 fps back. The
  scatter camera (588, 24 MHz, untouched) was sampled once a second, with the new camera
  (615) at each clock:

  | 615 clock | scatter s < 13.5 fps | scatter mean | 615 fps |
  |---|---|---|---|
  | 22 MHz (as found) | — | 13.3 (min 12.0) | 12.7 |
  | 12 MHz | 1/40 | 13.93 | 7.0 |
  | 10 MHz | 4/40 | 13.79 | 5.8 |
  | **8 MHz** | **0/60** | **13.99** | **4.7** |
  | 6 MHz | 0/60 | 13.97 | 3.5 |
  | 615 disconnected | 0/40 | 13.98 | — |

  The control (615 disconnected) shows the dips at 10–12 MHz are leftover contention, not
  jitter in the scatter camera itself. **615 is left at 8 MHz**, the highest clock that
  tested clean. Its operator's gain 58 and ~9.8 ms exposure were restored after the
  disconnect. That costs it 4.7 fps at full frame; an ROI would raise that.
  A reconnect or restart puts the clock back to the camera's 24 MHz default, so the setting
  is saved as preset `shared-hub-8mhz` on `ids-4103060615` (gitignored, includes
  `pixel_clock`). The lasting fix is still its own PC port.
- No experiment role yet: `experiment.json` maps closeup/wide/topdown/scatter to the other
  four cameras, so the AI tools do not see this one until it is given a role.


## 2026-10-26 (night) — Xenon moved by hand, trapped droplets, and why they evaporate

The owner moved xenon himself while the AI watched (22:56–23:31): into the ballast, then into the
main bottle, then back. He then nebulized by hand and asked how to keep the droplets from
evaporating. From 23:48, under supervision, the AI had heater setpoints, the XV3 loop, bursts,
and (00:05–01:06) the bottle pneumatic.
- **Cryopumping lessons.**
  - Both Setras sit on the cart side of the needle, so during a flow they read low. Trust the
    camera until the valve is shut.
  - A valve opened across a pressure difference makes a gust. At 23:26:44 the ballast, warmer
    than the cube, blew in +60 mbar and knocked a trapped pair out.
  - Pumping on the puddle freezes its surface: fast gives a frosted, cracked layer; slow at the
    triple point gives clearer solid (the owner's observation).
  - The owner prefers the main bottle (50 psi disk) over the ballast (smaller disk).
- **Trapped particles** (package with clips, figures and captions: `runs/labbook_20261026/manifest.md`).
  - Particles stayed trapped from 23:05 to 23:26 with the cube side at about 240–700 mbar, below
    the triple point. One swung about 19 µm along the axis at 23:05.
  - A second particle drifted in and merged at 23:20:48–23:21:02. The operator saw about six
    fuse during a voltage-only nebulizer run (23:14:32–57; no recording during it).
  - With no liquid, the nebulizer's voltage alone made the trapped particle jump up 6–7 µm again
    and again (23:23:08–38, 1 s monitor), so the particles are likely charged.
  - The pair was blown out by the ballast gust at 23:26:44.
  - Hand-nebulized liquid droplets at about 850 mbar lasted 19–30 s, evaporating steadily, with
    a merge at 23:33:50.
  - The two-lobed spot at the lower pole face is a fixed glint.
  - The DAQ history (5 s) logs the generator output, so it records hand nebulizer use too.
- **Droplet lifetimes** (`runs/droplet_tracks.py`; the figure of merit is the brightness fall
  rate, proportional to the trap-to-puddle ΔT if brightness ∝ r²).
  - Heat-limited evaporation: a droplet of 10 µm radius lasts about 4 s ÷ ΔT in K.
  - 13 AI bursts plus the owner's hand puffs gave lifetimes of 1–17 s under nominally similar
    setpoints.
  - Clearest effect: extra vapour. The refill at 23:28 gave 19–30 s droplets; a 2 s bottle pulse
    (+20 mbar) at 00:07:49 gave 8.9 s. It lasts a minute or two and adds xenon.
  - A smaller gap helped sometimes (00:26: 8.5 s; series A at 00:45: 12–17 s) and not other times
    (00:35; series B at 00:49).
  - The heaters wander ±0.2–0.4 K as LN2 pulses land, the same size as the gaps being set. Only
    the bottom RTD is calibrated.
- **Nozzle loop.** Kp 14 / Ki 565, against top 35 / 311 and bottom 41 / 158. Its integrator climbs
  about 1.5 %/min per K (estimated), so it lags every change in LN2 cooling and has gone colder
  than the bottom. Retuning is the owner's call. The Control page's floor for a pneumatic minimum
  interval is 2 s.
- **Wrap-up incident.** The XV3 loop opened a routine pulse at 01:06:04. The owner disarmed at
  01:06:15, so the loop's close was refused. The PLC timer closed it. From now on the AI stops
  its loops and confirms the valves are closed before asking for the disarm.
- **Next session.**
  1. Calibrate the top and nozzle RTDs against the bottom at the triple point (holding all three
     close).
  2. Faster nozzle PID (the owner's call).
  3. Steady cooling: frequent small pulses, heaters at 30–60 %.
  4. Several bursts per condition at a fixed delay after an LN2 pulse; step the gap with the
     calibrated sensors.
  5. Try a controlled small over-supply of vapour (bottle pulse) as the trapping recipe.
  6. Repeat the triple-point calibration with krypton.
  7. Gauges on each bottle's side of its valve, to equalize before opening (owner's plan).

---

## 2026-10-25 (evening) — Triple point held 50 min with AI LN2 top-ups; calibration fixed

The owner asked for three phases held 30-60 min, then gave the AI the cryostat LN2 valve (XV3) for
small top-ups. Setup on the Pi's Control page: an `ln2` arm, plus cryostat rails of "may operate"
with 20 min max open. The service closes any AI-opened valve after that, and the PLC auto-close
stays on. `runs/aic.py` reaches only `set_ln2_valve` for the cryostat, besides heater setpoints and
notes.
- **Why one fill can't hold it.** Hold 4 (18:54-19:12, 18 min) ended because the LN2 ran out and
  the bottom heater sat at about 4 %, with no room left to cool. A full fill (19:00-19:12)
  overshoots the other way: the top heater ran at 80-100 % and everything froze.
- **Probe-closed pulses** (`runs/ln2_pulse.py`).
  - Pulses 1-4 (20:25-21:26) closed on the level probe, at +0.15 to +0.02 V.
  - The tree dipped 19, 8, 10 and 10 K, setting off 20-25 min swings that ran past the plateau.
  - Holds 5, 6 and 7 lasted 2, 6.5 and 4 min.
  - The gas phase is about 6 min with a warm line and 2-2.5 min with a cold one. The dip scales
    with how long cold flow runs after the tree turns (about 8 K/min), not with the liquid the
    probe sees.
  - The probe's dry floor wanders 0.75-0.79 V, so a close target must be 0.80 V or more.
- **Tree thermostat** (`runs/tree_thermo.py`, from 21:33).
  - It opens XV3 when the tree's 60 s mean passes 125.5 K, and closes 0.4 K after the tree peaks.
    Pulses are 100-140 s, about every 8 min, dipping the tree about 4 K and keeping it within
    121.5-127.2 K.
  - It also closes on the probe, a time cap, stale data, a trip or a disarm. Each pulse is logged
    in `runs/ln2_pulses.csv`.
- **Hold 8: about 21:56:40 to at least 22:46:30, 50 min, three phases throughout.** On camera:
  liquid over the disc and solid at the left edge (`runs/tp_refs/hold8_*.npy`).
  - The bottom setpoint changed once, at 22:04 (163.55 → 163.45 K).
  - The heaters stayed mid-range: bottom 33 %, top 54 %, nozzle 23 %.
  - The plateau window for the bottom PID value is 163.5-163.7 K. It freezes through below about
    163.2 and melts through above about 163.75.
- **Calibration (hold 8, 596 readings).**
  - Setra #1 827.29 ± 1.21 mbar (+1.17 %, ×0.98840).
  - Setra #4 790.39 ± 1.18 (−3.34 %, ×1.03455).
  - Bottom RTD (`t_cube_bottom_cal`) 163.19 K (+1.79 K). Bottom PID value 163.48 ± 0.16 K (+2.07 K).
  - This agrees with hold 4 (827.94 / 789.87 mbar, 163.21 / 163.46 K) within 0.7 mbar and 0.05 K.
  - The owner plans to repeat this with krypton for a second point.
- **Gas handling (owner, 22:50).** All manual valves are open except the one to the pump. The
  ballast pneumatic sits next to the ballast bottle, with the PV2 needle between it and the cube.
  - Safe mode means either all valves open (fine at room temperature), or all the xenon in the
    main bottle (50 psi burst disk).
  - Next, the owner will pump some xenon into the ballast for trapping at the triple point. He
    does this by blowing LN2 on the ballast bottle through the needle valve, and closes the valve
    if the xenon freezes.

---

## 2026-10-25 (afternoon) — Triple-point calibration: three phases held on the bottom window

The owner asked for a triple-point calibration with a three-phase puddle at the bottom. He armed
the heaters on the Pi's Control page (aicontrol, rails 150-170 K, later 150-180 K) and did the LN2
fills; the AI set the heater setpoints through aicontrol's MCP endpoint (`runs/aic.py`: setpoints,
ramps and notes only; every write in `runs/aic_writes.log`). A read-only run watcher
(`runs/tp_watch.py`, 5 s, `runs/tp_20261025.csv`) woke the AI on events.
- **Cold spot.** After each fill the xenon sat 15-30 K below the heated zones, on a spot that
  follows the LN2 tree. At 13:54-13:58, with top and nozzle at 170 K, it melted there, out of view:
  a 4-minute plateau at Setra #1 826.7 / Setra #4 786.2 mbar.
- **Onto the bottom.** With the bottom just below the triple point (13:58) the xenon distilled onto
  the bottom window as frost (a ring at the rim, then a film), melted at 14:52 into a clear puddle,
  supercooled about 0.6 K and froze slowly 15:09-15:17 (no pressure jump).
- **Three phases, 15:52-15:59.** Warmed from the solid side, the layer melted with solid on the left
  and liquid in the centre under a flat pressure: Setra #1 828.2 (827.1-829.1), Setra #4 789.2,
  bottom RTD 163.46 K (48 readings, 15:52-15:57).
- **Calibration.** Setra #1 reads +1.2 %, Setra #4 -3.6 % at the triple point (817.7 mbar); the bottom
  RTD reads +2.1 K with three phases on the window. A flat stretch at Setra #1 811 was tested with a
  0.3 K step and was solid below the triple point, not a plateau. The frost sat 0.3-1.9 K below the
  bottom RTD depending on heat flow.
- **Auto-disarm.** At 14:11 the AI's heater arm dropped: the top PID saturated at the AI's 170 K
  setpoint against fresh LN2 (slow-control interlock `pid_saturated/top`). Keep setpoints where the
  heater can hold them. The owner re-armed; top 166 K.
- Report page updated (version 4): claude.ai/artifact/THpyGELWHTP6fuPpeXf5yj. Lab book updated via the
  scribe, with pictures in `runs/labbook_20261025/`.

---

## 2026-10-25 (overnight) — Freeze and thaw watched read-only; a boiling check from the cameras

The owner ran the cryostat, turned AI access off and said not to touch any controls. The AI
watched read-only: camera snapshots, and slow control polled every 10 s by
`runs/overnight_watch.py` into `runs/overnight_20261025.csv`. Images are in
`runs/labbook_20261025/`, and the events went to the lab-book scribe.
- **Freeze 1 (about 02:22).** During an LN2 fill the setpoints sat at 3-4 K, so the heaters
  were off. The bottom pool boiled first, then froze.
- **Thaw (heaters back on).** There was no flat melting plateau, only a kink at 02:39:40-02:40:45:
  the pressure climb slowed from about 28 to 8 mbar/min at Setra #4 785-792 / Setra #1
  827-834 mbar. If that kink is the triple point (817.7 mbar), Setra #1 reads about 1 % high
  and Setra #4 about 4 % low. On top-down the solid layer turned mottled and the ringed
  disc reappeared, 02:40-02:42:40 (20 s snapshots).
- **Missed live.** The AI predicted the melt but let a threshold wake it at the end. The
  owner's rule now: sample faster as a predicted event nears, and watch and record once it
  starts. The watcher gained a time-to-event estimate and a close-watch mode (wake every
  30-60 s).
- **Freeze 2 (last fill, heaters off 02:46, fill 02:48), watched live:**
  - snapshots every 2 s and video in four chunks;
  - boiling began at about **02:51:35**, with the bottom wall 2.8 K above the dew point as read (both
    gauges corrected by the melt kink), so about 1-2 K of superheat once the RTD offset is taken out;
  - the top wall went under the triple point at about 02:53:20 (frost on the top);
  - a **latent-heat pressure bump** at 02:54:40 (+8 mbar in 10 s): supercooled liquid freezing;
  - frozen by 02:55:30.

  Chart: `0242-0258_freeze_chart.png`; strip: `0250-0256_freeze_topdown.jpg`.
- **The rest of the night.** The level probe went dry at about 04:30 and the last LN2 boiled
  off at about 05:08 (tree minimum 90.5 K), so a fill lasts about 2.3 h with the heaters off.
  The top and bottom walls bottomed out at 103.2 K at 05:23 (the nozzle wall at 97.6 K at
  05:13), then warmed about 7.5 K/h.
- **Morning analysis of the night's data** (report: claude.ai/artifact/THpyGELWHTP6fuPpeXf5yj):
  - Freeze 1 on camera: the window froze over between 02:22:11 and 02:22:51, while the
    pressure fall slowed from 26 to 15 mbar/min for 40 s (Setra #1 815-820).
  - Freeze 2: the boiling score stopped (11 to 1 events per pair) in the same 10 s as the
    +8.4 mbar jump at 02:54:40. The pool had supercooled while boiling, then nucleated at once.
  - The frozen layer left the bottom window at 02:59-03:06, while the bottom was the warmest
    wall: it sublimed onto colder surfaces.
  - From then on the pressure put the coldest xenon below every RTD reading. Setra #1 sat at
    its floor from 04:04 to 07:35 although the nozzle RTD reached 117 K (about 11 mbar over
    solid); at 08:44 it gave 118 K against the nozzle's 125.9 K. 10-15 showed the same.
  - Setra #4 reads 20-25 mbar below Setra #1 under 50 mbar and floors at 2.2, so the watcher's
    melt forecast (`runs/overnight_watch.py`) now uses Setra #1. It also wakes at forecast
    marks (3 h down to 10 min) and pressure marks (300-750 mbar).
- **Slow control froze once** (02:00:05-02:16): the Pi's web app lost MQTT and served a
  stale snapshot marked fresh. The DAQ caught it; a direct-read script did not, so it now
  checks `snapshot_age` and `mqtt_connected`.
- **`xsphere_daq/boiling.py` and the `check-boiling` skill** (local:
  `.claude/skills/check-boiling/SKILL.md`):
  - **quick look:** 4 top-down frames 0.3 s apart, events between pairs, recurring ones;
    boiling at 2 or more events per pair;
  - **long watch:** a capture scored every 2 s for onset, peak and an event map;
    `analyze --obs` does the same for an existing capture.
  - **Calibration:** boiling 14-23 events per pair, onset 2-10, quiet 0 in every look; wide and
    scatter showed nothing.
  - Live frames have their coloured overlays masked; the timestamp's changing digits first
    gave a false "possible".
  - Five synthetic tests; 128 passed.
- **Not yet deployed (next panel restart):** drift-corrected activity and a 3 DN point floor in
  `shot.py`. A replay of burst 3 with them would have ended at 5 s instead of 120 s.

---

## 2026-10-25 (AI bench, later) — First AI bursts: liquid confirmed, droplets trapped; watching as it happens

With AI access on, the AI fired its first two bursts (1 s each).
- **burst_20261025_010623** (P 1032 mbar). Dense mist filled the top-down view during
  the burst, and the wide view showed haze entering the trap region. In the close-up,
  about 10 droplets lined up along the middle of the gap; one, about 10-20 um across,
  held its place for at least the 12 s capture.
- **burst_20261025_011413** (P 1056 mbar, 60 s capture). The last droplet shrank (its
  two glints merged) and evaporated 17.5 s after off. By the d^2 law, that puts the
  vapour at the trap within about 0.06-0.25 K of saturation, far closer than the RTDs
  suggest (+1.5 to +4 K). This backs the operator's point that the RTDs read high.

The operator's lesson: the droplet was gone at 17.5 s and the AI kept recording to 60 s.
With a 1 h capture it would have learned that only after an hour. Watch like a person
does: glance every few seconds, decide, end it when it is over; for long runs, snapshots
every ~20 s; be deliberate with video. Built:
- `shot.Sampler` tracks each camera's activity live (median of 3 samples against the
  pre-roll threshold). `shot.run_shot` ends on `until_quiet_s` (`quiet_on`; for a watch
  only after something was seen) or on a `finish` event, publishes a live dict, and
  records `ended`. Finishing during the burst switches the nebulizer off.
- `bench`: bursts end 3 s after quiet by default (`QUIET_S`). `wait=False` runs a capture
  in the background, alongside `finish()`, `live()`, `last_done` and `glance_jpeg()`
  (every camera now, one labelled picture).
- `bench.monitor_*` and `shot.run_monitor`: 3-frame snapshots every `every_s` (20 s),
  no video, no action lock. "Changing" means a haze or point change 3x the camera's
  usual between snapshots. The film format is shared, so filmstrip works; filed in the
  journal.
- HTTP: `/api/live`, `/api/glance.jpg`, `/api/finish`, `/api/monitor` (+ `/stop`), and
  `wait`/`until_quiet_s`/`quiet_on` on burst and watch.
- MCP: `glance`, `finish`, `monitor`. The AI's bursts default to `record=false`. The
  instructions teach glance-and-decide.
- Tests: a fake camera whose "droplet" the test switches on and off. Covered: end on
  quiet, nothing seen, a watch needing an event, background capture with glance and
  finish, finish while on, the monitor seeing a change, HTTP, and the MCP tools.
  120 passed. An in-process check on the dock's simulated cameras: a 1 s burst with a
  60 s maximum ended at 5.5 s, and the monitor stayed quiet on moving sim scenes.
- Deploying needs a panel restart; the new MCP tools need a reconnect.

---

## 2026-10-25 (AI bench) — AI access is one button; first lessons from the operator

The owner began training the AI at the bench, with the cube cold, LN2 just run out, and
xenon in the cube and the main bottle. Lessons, all now in the AI's memory and instructions:
- **The wall RTDs read 1-2 K high.** Liquid was in the cube while the coldest RTD
  showed +0.9 K (Setra #1) / +1.7 K (Setra #4) above the dew point. The 10-24 23:05
  cool-down took P from 1225 to 937 mbar, and it stayed there with the pump and bottle
  closed, so that xenon condensed. The "coldest RTD sits about 2 K above T_sat"
  signature that docs/system-model.md read as a hidden cold spot is more likely the RTDs.
  With liquid present, P is the better thermometer.
- **Look where the puddle is.** Liquid pools on the bottom window, and the top-down camera
  looks straight onto it; closeup and wide look at the trap at mid-height. The AI's
  burst and watch tools now return top-down first.
- **The ballast valve is open,** so the ballast bottle shares the cube's gas volume.
- **An empty LN2 vessel holds the temperatures for 30-60 min.** Mention it, don't alarm.

Two nebulizer pulses (00:17:19 and 00:34:48, each seen in one 5 s history sample) left no
recording: they did not go through the Experiment tab's burst. A 5 s AI watch
(watch_20261025_003759) showed the capture pipeline works after the 23:52 restart.

**AI access, one button.** The owner asked why the AI could not fire the nebulizer.
AI bursts needed arming and a READY rig, and READY fails while thresholds are unset. They
asked for one dashboard button that gives the AI access.
- `POST /experiment/api/access {"on": true}`: needs the operator key. Arms with the bench
  defaults (3 s per burst, 30 s total, 15 s apart, 60 min) and vouches for unset
  thresholds. `{"on": false}` needs no key. `GET` says whether the AI may burst now and why;
  `/api/state` carries the same as `ai_burst`.
- `bench.Bench.vouched/ai_may_fire/ai_verdict`. A vouched AI burst fires only when
  nothing fails: unset thresholds are excused, failing ones (set or built in) never are.
  Operator arming on the Experiment tab vouches too (`"vouch": false` opts out). AI run
  lists use the same rule (`runs.Runner._may_fire`). The record and journal say
  `vouched`, and the Experiment page journal marks such bursts.
- `static/access.js`: a self-contained button any page mounts with `#ai-access` (or
  `[data-ai-access]`) and the script. Mounted on the Experiment tab's header; the
  dashboard session was asked to mount it on the dashboard.
- `agent_mcp.py`: rig_status leads with "YOU MAY BURST NOW" / "You may not burst: why";
  the instructions cover AI access, the RTD offset and the top-down camera.
- Tested in a simulated panel (port 8034): on with the key (401 without), the ON pill,
  one-click off, late mounting, no console errors. The sim refused AI bursts on its
  failing built-in "fresh" check, as intended. Six new tests; 112 passed.
- Deploying needs a panel restart (owner's go-ahead).

---

## 2026-10-25 — Dashboard: one plot column, DAQ inputs in one row

The owner asked for two things: the DAQ card's inputs laid out horizontally, all
eight side by side, and one fixed place for every plot, so the plots line up and
read against one time base.

- **DAQ inputs.** One row of eight cells, each with the input's letter (on / off),
  its range, and the last acquisition's rms (rms, Vpp and mean are in the tooltip).
  A switched-off input keeps its range box, so a range can be set before switching
  it on. A narrow card wraps to two rows of four. The settings take two rows in a
  wide card (rate · length · acquisitions, then name · trigger). The plan fits on
  one line, with its warnings in the tooltip. The scope reported the mixed-range
  warning twice, so it's now shown once.
- **The plot decision.** The cards stack in one column, all the same width, and
  every plot is the last cell of its row at `--plotw` (36%) of the card. That
  covers the gauges, the zones' PV / SET, the valve strips (now inline, not under
  the row) and the turbo frequency. All 15 plots measured at the same x range, on
  the simulator and on the live panel. Every plot draws the same time ticks from
  the shared window: every 15 min over an hour, finer while the record is young.
  The temperature header labels the axis "−N min … now". The default order puts
  CH1 and the DAQ first, then the plotted cards back to back. In a narrow column,
  each plot drops to a full-width line under its row and still lines up.
- **Making one column fit.** Started at 1612 px, against 880 visible at 1707×910.
  - An empty status line takes no room.
  - Locks moved into the card headers.
  - The temperature hint folded into the header and the input tooltips.
  - The LN₂ autofill note moved into the AO / AC tooltips.
  - CH1's apply / revert moved to its header.
  - The spectrum went from 96 to 84 px.

  Now 925–951 px: about 45 px of scroll at 910 high. A 1080-high window shows
  everything.
- Static files only (`dashboard.js`, `dashboard.css`): live on a page reload, no
  restart needed. Verified on the simulators at 1707 and 1000 px wide (no
  sideways overflow; the plot x range is identical across cards), and read-only
  on the live panel. Test DAQ files deleted.
- **The AI access button in the header.** At the AI bench session's request, the
  dashboard header mounts the Experiment tab's switch (`#ai-access` plus
  `../experiment/static/access.js`), left of "arrange". The header's status text
  now shrinks with an ellipsis, so the pill fits at 1000 px. Checked on the
  simulator standalone and inside the panel's tab (pill "AI access off", no
  console errors). The live panel serves `access.js` only after a restart; until
  then the slot stays empty and the dashboard works as before.
- **Restarted at about 00:57** at the owner's request, which also deployed the AI
  bench session's server side. Before the restart the rig was idle: cameras idle,
  DG822 outputs off, scope idle, AI not armed. Test suites passed: panel 112, dock
  129, scope 121. After it, all four cameras, the DG822 (outputs off), the scope
  (JY140/0294) and slow control came back. `/experiment/api/access` answers
  (off), and the dashboard header shows "AI access off" with no console errors.
- **A clipped acquisition drew nothing.** The owner's first DAQ run after the
  restart (run_20261025_010735: F, G, H at ±10 mV, 10 kS/s, 2^16) left the plot
  blank. Every sample sat at a range limit: F and G at +10 mV, H at −10 mV. A
  flat record has an all-zero spectrum, and `drawDaq` returned without a word
  when a log scale had nothing to show. The cells' "10 mV" looked like a reading
  but was the limit itself. The scope's DAQ path doesn't pass the driver's
  over-range flag on, so the card now detects clipping itself (`daqClipped`:
  min / max within 0.5% of the run's range):
  - the cell reads "clipped" (amber, red border), with the limit in its tooltip;
  - the plot says why it is empty;
  - a partly clipped input still draws, with an amber "clipped at ±… : …" note;
    an input with no signal is named too.

  Checked against the live run (read-only) and on the simulator (the simulator's
  generator into A at ±10 mV, with B normal). Test recording deleted. Static
  files only, live on a page reload.
- **Restarted again at 01:51** at the owner's request, relayed by the AI bench
  session, to deploy that session's background captures and its new
  `/experiment/api/live`, `glance.jpg`, `finish` and `monitor` routes. Before
  the restart the rig was idle; AI access was on (2 bursts used) and the restart
  reset it to off, as the owner expected. Suites: panel 120, dock 129, scope 121.
  Afterwards every subsystem came back, the new GET routes answered 200, and the
  dashboard loaded with no console errors.
- **Two DAQ-card patches from the scope session** (17:48), for its scope-mode
  audit fixes, now on disk in picoscope-4824a. Applied after review. Both work
  with the old scope code too.
  - *Epoch:* a restarted panel numbers acquisitions from 1 again, so a card left
    open kept the dead process's file whenever its cursor equalled the new
    newest id. The scope now sends `state.epoch`. On a new epoch the card drops
    what it holds and asks for the latest. Reproduced on the simulator: since=2
    against a fresh process with ids 1–2 returns nothing. The patched card
    picked up the new id-2 file.
  - *Over-range:* `daqClipped` takes the scope's own per-input `overflow` flag
    and the window shifted by any analogue offset (the scope now reports input
    volts). Without them it falls back to the min / max test.

  Checked on the simulator: the generator into A at ±10 mV (flag set, "±10 mV"),
  then a +9 mV offset ("−19 mV to 1 mV"). The live panel (old scope code until
  its next restart) loads with no console errors. Its fallback still flags the
  01:07 run's numbers. Test recordings deleted.

## 2026-10-24 (AI bench) — The top/bottom swap is live on the Pi; the AI's map follows

Before the owner's first training session, the live registers showed the slow-control
service now runs the top/bottom swap (origin/claude/swap-top-bottom, latest 18d9a98; not on
origin/main). The labels and the PID gains confirm the whole chain moved:
- `t_cube_top_cal` = `labjack_cal/rtd/3`, `t_cube_bottom_cal` = `rtd/2`;
- `t_top_clamp` = `plc/rtd/6`, `t_bottom_clamp` = `plc/rtd/5` (still stuck at 200.75 K);
- `pid_top` = "Zone 2 (top)" (PID2, HTR2, NGE ch2), `pid_bottom` = "Zone 1 (bottom)" (PID1,
  HTR1, NGE ch1; Kp 41 / Ki 158 moved with it).

So the register names now match the physical sides. The AI's notes still said "names
probably reversed", which is now wrong. Fixed:
- `xsphere_daq/sensor_map.json`: the top/bottom wall, clamp, raw-RTD, derived-gradient, PID
  and NGE rows rewritten for today's names, with 10-24 health.
- `docs/system-model.md`: §3.1/3.2 tables in today's names (each row says its old name), §3.5
  rewritten (deployed, from a branch; check the `t_cube_top` label after a service restart;
  records up to 10-22 use the old names), §6 and §8 follow.
- `agent_mcp.py` INSTRUCTIONS: the caveat now gives the mapping and the label check.
- `rig.Rig` re-reads `sensor_map.json` when the file changes (a file that fails to parse
  keeps the loaded rows), so later corrections reach the `registers` tool without a panel
  restart. This takes effect from the next panel restart. One new test; 107 passed.

Rig on 10-24: cold, p_xe_cube avg60 1150 mbar (T_sat about 167.2 K), walls by avg60 top
166.78 / bottom 169.47 / nozzle 168.38 K. Zones regulating: top SP 170 at about 50 %,
bottom SP 165 at 0 % (PV about 4 K above SP), nozzle SP 172 at about 40 %; LN2 tree 108 K.

---

## 2026-10-24 — Dashboard: last-hour plots, PV defaults, links to Grafana

The owner asked for:
- a small last-hour plot on every card with a reading that changes in real time;
- smaller temperature inputs, and a **defaults** button that puts the PV sources
  back to rtd3 (top), rtd2 (bottom) and rtd1 (nozzle);
- history on the gas and LN₂ valves;
- whether Grafana could be embedded.

- **Grafana can't be embedded as it is set up.** Read only, from this PC:
  Grafana 13.0.1 at `xbox-pi:3000` redirects to `/login` and sends
  `X-Frame-Options: deny`. Its API answers 401 without a login. InfluxDB 2
  (`influxdb2:8086`, bucket `xsphere`) isn't reachable outside the Pi's Docker
  network. Framing Grafana would need two changes to the Pi's container:
  `GF_SECURITY_ALLOW_EMBEDDING=true`, and an anonymous Viewer role
  (`GF_AUTH_ANONYMOUS_ENABLED=true`, `GF_AUTH_ANONYMOUS_ORG_ROLE=Viewer`), which
  opens read access to anyone on the network. Querying InfluxDB from here would
  need its port exposed and a read token. Both are the owner's call, on the
  slow-control side.
- **What was built instead.** `slowpanel.History` samples 22 readings every 5 s
  from the shared link and keeps 2 h in memory: the five gauges, each zone's PV,
  setpoint and output, the six valves, and the turbo's frequency. A frozen
  snapshot (ok false) is a gap, not a flat line. `GET /slow/api/history` bins the
  last hour into at most 180 points: mean per bin for readings, max for valves so
  a brief opening shows. There are never more bins than samples, and a record
  younger than the window spans the whole plot. The panel's lifespan starts the
  recorder, and so does the first request, as a fallback.
- **Cards.**
  - Each pressure has a sparkline, log scale for the vacuum gauges.
  - Each temperature zone has a PV / SET plot. The inputs are narrower (76 px).
  - **defaults** next to the PV column header sends the three `pv_expr` commands.
    It asks twice, because it moves what each heater regulates on.
  - Each valve has an open/closed strip, and the turbo a frequency sparkline.
  - Each slow-control card has a ↗ to its Grafana panel (`viewPanel=panel-<id>`
    on `xsphere-slowcontrol`; `XSPHERE_GRAFANA_URL` overrides the host).
  - In a narrow column, the temperature table drops SET and output, and the DAQ
    settings go one per row.
- **Wiring.** The PV defaults match the Pi's own labels since the slow-control
  "Swap top/bottom names onto the right hardware" (140b5af): LJ rtd3 = top cube,
  rtd2 = bottom cube, rtd1 = nozzle. The live zones already ran on exactly these.
  The simulator's RTD aliases were swapped to match.
- **Verified** on the simulators.
  - Plots: a step in the top / bottom setpoints, the turbo spinning down and up,
    and the pump and cryostat valve opening all showed.
  - defaults: the first click armed it, the second set rtd3 / rtd2 / rtd1, and a
    single click alone sent nothing.
  - Layout: at 1707 and 1000 px wide, no card overflows sideways.
  - Two bugs found and fixed: sub-sample bins drew nothing, and the narrow-width
    rules were overridden by later rules in the stylesheet.
  - Read only on the live panel, not restarted: the gauges and the defaults button
    are live, and the plots and Grafana links wait for the restart and say so.
  - Tests: 106 passed, 10 skipped.
- **Restarted at the owner's request (23:53).** The two sessions active in this
  checkout (experiment, scope) were told first, and no file changed while the
  suites ran (panel 107, dock 129, scope 121). Before: cameras idle, outputs off,
  scope idle, the AI not armed. Shutdown was clean (port ~4 s, process ~6 s later).
  It was relaunched from the shortcut and was answering after ~2 s. After: 4/4
  cameras, DG822 outputs off, 4824A open, `/experiment` up, `/slow` with its Grafana
  links. The recorder started with the panel, and the dashboard's plots and valve
  strips were filling within a minute.

## 2026-10-22 (evening) — A system model, and the register matrix as the AI's proprioception

The owner restarted the panel through this session. The restart was clean: at
15:20 the cameras were 4/4, the DG822 outputs off and the scope open, and
nothing was recording. They then asked for the AI to understand the rig
itself before any talk of thresholds: the register matrix as its
proprioception, the gas handling, and where the sensors and actuators are. In
their words, after that understanding the AI should be able to predict the
thresholds, as they could.

- **Study** (read-only, 9 agents). Six readers covered the register schema and
  live matrix, the thermal network, the GHS/vacuum/LN2 topology, the procedures
  and the notebooks (via Notion, read-only), the recorded 21 h history, and the
  camera views and optics. A model agent assembled their findings and two
  skeptics checked it against the primary sources. All 32 corrections are folded
  into [docs/system-model.md](system-model.md), which every AI session should
  read first.
- **`xsphere_daq/sensor_map.json`**: what each of the Pi's 179 registers
  physically is, where it sits, the device behind it, known health and what it
  is good for. It is matched by exact id or pattern; an exact id wins.
- **Proprioception.** `GET /experiment/api/registers` returns the whole matrix,
  grouped, with the annotation and any plausibility flag now.
  `GET /experiment/api/system-model?section=` serves the document. The MCP
  tools `registers` and `system_model` read them, and the AI instructions now
  begin with them. The top/bottom-reversal caveat is included.
- **Saturation uses 60 s means** of fresh readings. Single cube-RTD samples
  scatter 0.25-0.85 K, so the "coldest wall" used to flip with noise.
- **Findings worth the owner's attention** (details and evidence are in the model):
  - The register names top/bottom are probably physically reversed (unmerged
    `claude/swap-top-bottom`).
  - The PIDs have been parked on the interlock surrogates since the 10-18
    service restart. Their expressions are not persisted, and they run on
    raw, uncalibrated RTDs.
  - The interlock band is 4-320 K, so the cold leg is effectively off; parked
    PIDs plus LN2 would freeze the xenon.
  - All four TC gradiometers return no data (probably the T7 EF configuration).
    `t_top_clamp` is stuck.
  - XV2 and XV3 auto-open cannot fire on today's inputs.
  - The pump pneumatic valve has been open with xenon on the manifold, so a
    manual valve is the only isolation from the turbo.
  - Setra #1 reads about 4 % high against #2 and #4.
  - The RTD calibration's validity after the June recabling is unconfirmed.
  - Most important: in the 10-14/15 "liquid" runs the coldest cube RTD sat
    1.8-2.4 K above T_sat(P). Something colder than any cube wall may be pinning
    the vapour pressure, which would evaporate mist whatever the gradient.
- **Not authorized:** one reader used the Pi's aicontrol history endpoint
  (`:8089`, backed by InfluxDB with the Pi's token), against the brief. Those
  numbers are tagged `AIH` in the model. Whether the AI may use that endpoint is
  the owner's call.
- **Tests:** 102 passed, 10 skipped. The register view was also checked
  in-process against the real Pi (GET only): 179 of 179 registers annotated.
- **Not done:** the live panel needs another restart to serve the register view.
  Nothing is committed since `539da6c`.

## 2026-10-22 (later) — Readiness gate, operator key, and the bypasses closed

The owner asked whether the AI really understands how to run the experiment, and what
it can read and write. A read-only audit followed: nine agents, every claim checked
three ways, nothing written to the rig. It found the API real but its guards resting on
the AI not using them:
- `by=operator` on `/api/burst` skipped arming.
- Approve, arm and hand-over were open to any caller on the LAN.
- Run-list shots nebulized with no budget.
- Nothing checked that liquid xenon could exist before a burst.
- The saturation summary called a warm, empty cube "undersaturated".
- Interlock placeholder values (PID PV 500 K / SP 3 K, so "error" 497 K) passed as data.

The owner asked for the bypasses closed, a readiness check with thresholds they will
give, an honest warm-cube summary, implausible readings flagged, and a commit.
Reference: [docs/experiment-runs.md](experiment-runs.md).

- **`saturation.py`**: first asks whether liquid can exist (P above the 816 mbar triple
  point, walls below the 289.7 K critical temperature). If not, regime `no_liquid` and
  no dew point or superheat. It also flags walls below 161.4 K as freezing, and guards
  the fit against nonsense wall readings.
- **`readiness.py` (new)**:
  - **Flags.** PID interlock surrogates block. A cube wall or the pressure frozen for
    30 min blocks; other frozen sensors, such as the LN2-vessel RTD with its 0.1 K
    steps, only warn. Out-of-range temperatures are flagged.
  - **Built-in checks.** The slow-control snapshot must be current. Its true age is
    taken from the Pi's own clock, because a frozen snapshot looked fresh. Interlocks
    must be live, no blocking flag, liquid possible, and the generator's CH1 read from
    the instrument and off.
  - **Your thresholds** go in `experiment.json` → `readiness`. They ship **null**, and
    null fails, so the AI cannot burst until you fill them in.
- **Operator key** (`experiment.py`): `X-Operator-Key` is required for arming,
  approving or rejecting, hand-over, operator-sourced run lists and operator bursts,
  and an override needs it too.
  - Without the key, a request is the AI's whatever its `by` says, and a run list's
    author is its verified source.
  - The key lives in `~/.xsphere/operator.key` and is never printed (the console shows
    the path and a fingerprint). Simulated panels keep their own key in `runs-sim/`.
    The file is BOM-tolerant and must be ASCII.
- **Bursts and run lists decide at the instant of firing** (`shot.run_shot(pre_fire=)`).
  The review showed readiness could be checked, then the nebulizer fire up to ~2 min
  later (recorder wait plus pre-roll) with the record saying READY.
  - The AI's budget is spent only when it actually fires. A refusal is journaled.
    `CannotStart` costs nothing, and a stop pressed during the checks is honoured.
  - Run lists may nebulize at most `bench.budget_s` in total. AI run lists need
    arming, spend its budget and wait out its gap. Hand-over no longer arms
    nebulizing.
- **Adversarial review** (25 agents, read-only): 17 confirmed findings, 15 of them
  distinct, all fixed and each pinned by a test. 5 were refuted. 4 more went
  unverified when the verifier pool filled; 3 of those are fixed (history CSV, an older
  panel's state, showing overrides) and 1 was a docstring, corrected.
- **Housekeeping**: a sim panel started during development had created and printed a
  key at `~/.xsphere/operator.key`. The live panel never used it, so it was deleted
  unread; the rig's panel makes a fresh one at its next start. `slowlink.py` (shared with
  the dashboard session) gained the true snapshot age and stamps its cache after
  the fetch.
- **Tests**: `test_experiment.py` 57; the panel suite is 97 passed and 10 skipped.
  Verified through MCP on `daq-sim-ai`: status leads with NOT READY and every reason, a
  burst is refused, and the console shows only a fingerprint. In the browser: the
  readiness card, the key prompt, and a wrong key refused.
- **Not done**:
  - The live panel needs a restart for any of this.
  - The thresholds are the owner's to give.
  - The metrics fix (`shot.py`) is on branch `claude/silly-hermann-780670`, not
    merged.

## 2026-10-22 — First AI-at-the-bench session: rig warm, no burst; a null watch audits the shot metrics

The brief, written from the 15 Oct state (cold cube, 1239 mbar), asked for a first real
nebulizer burst. At 00:10 the cube was at room temperature: walls 299.6–302 K, 210.6 mbar
(dew point 141.85 K, about +158 K superheat on every wall), LN2 vessel base 295.75 K. No
liquid xenon can be at the nebulizer, so no burst was made (bursts weren't armed either).
Instead, a 10 s `watch` with nothing fired (`watch_20261022_001113`) served as a null
baseline for the metrics. A note is in the journal.

- **Camera roles were swapped** (the owner, from live frames). `wide` is zelux-29559, the
  rotated side-on view of the trap, and `topdown` is zelux-35969. Fixed in
  `experiment.json`; it applies at the next panel restart. The earlier "confirmed by the
  owner" mapping in this log was wrong. Records made before the restart, this watch
  included, carry the old labels.
- **The spot threshold false-triggers on a static scene.** The real wide view's spot curve
  crossed baseline + 5σ (1.90 DN) in 2 of 176 samples, peaking at 2.12 DN at 3.5 s, so the
  shot recorded `detected: true` with nothing fired. There are two causes:
  - σ comes from about 20 pre-roll samples that also built the median baseline, so it is
    in-sample and too small (0.13 DN pre-roll vs 0.20 DN after).
  - spot is a max over the frame, a heavy-tailed statistic, so 5σ from a short sample
    does not give a 5σ false-alarm rate.

  Suggested fix: a robust σ (MAD) against a leave-one-out or held-out baseline, and/or
  requiring a few consecutive samples above threshold.
- **The diffuse threshold is the 0.3 DN floor, not 5σ**, on every camera. 5σ is only
  0.002–0.01 DN, because a mean of |I−B| over ~10^5 px is very quiet. The out-of-sample
  bias by itself (post minus pre mean) is +0.02 DN on the real wide view, about 10σ, so
  without the floor diffuse would trigger on every shot. With the floor, a haze has to move
  the whole-frame mean by 0.3 DN: mist covering 5 % of the frame needs about 6 DN locally.
  That is fine for a dense plume and probably blind to faint mist near the trap alone.
- **Region.** Both curves use the whole frame. On the real wide view most of the picture is
  saturated structure and a bright blob at left, whose edges shimmer in |I−B| (visible in
  the diff sheet) and feed spot. The region that matters is around the trap centre and the
  fall path below the nozzle. A per-camera ROI in `experiment.json` that also excludes
  saturated pixels would raise diffuse sensitivity by the area ratio and drop the edge hits.
  Not implemented.
- **`t_clear` can come before the event.** It takes the first 0.5 s under threshold after
  off, even when that is before the peak: this watch has `t_clear` 0.11 s and `t_rise`
  3.51 s. It should search from the peak (or the last crossing). Not fixed.
- **Closeup and scatter can't be judged yet.** Closeup is near-black (mean 2.4 DN) and
  scatter is flat grey (21.8 DN): no illumination or beam was on.
- **Slow-control readings to check:**
  - all three PID errors read exactly 497.0 K at 0 % output, a sentinel rather than an
    error;
  - `t_top_clamp` holds at 200.75 K while everything else is about 300 K;
  - `t_bottom_clamp` reads exactly 298.15 K;
  - `dt_cube_fb`, `dt_cube_lr` and `dt_nipple` stay within ±0.003 K;
  - 4 of 61 `history` rows are empty (slow-control dropouts).

## 2026-10-15 (evening) — Dashboard: the PicoScope as the DAQ; the five pressures

The owner wants the PicoScope on the dashboard as the DAQ, not as a scope, and the
pressures written somewhere.

- **The scope card is now a DAQ card**, over the scope's DAQ-mode API (`daq-plan`,
  `daq-start`, `daq-stop`, `daq-preview`, the calls its own page makes). It keeps the
  card id `scope`, so a saved arrangement carries over.
  - Settings: rate, length 2^N, acquisitions (0 = until stopped), root name,
    trigger (off / auto / normal, with source, edge and level), and which inputs at
    what range (every change sends an input's whole configuration).
  - Each run goes to a new folder under the scope's recordings. Settings are
    remembered per browser.
  - Before a run, `daq-plan` costs it: real rate, per-acquisition length, file size,
    total, free disk, and the scope's own warnings.
  - During a run, the inputs show the run's own settings and lock, the card turns
    red, and it shows acquisition k of N, the capture fraction, files written and
    the folder.
  - After each acquisition, its ASD is drawn log-log, with the run's running average
    dashed, plus rms / Vpp / mean per input. Stop finishes the acquisition in
    progress.
  - When the scope page holds the scope (bench view, streaming, a recording), the
    card says so and start is disabled. The bench-scope controls left the dashboard.
- **Pressures card**, read only: `p_xe_cube`, `p_primary_bottle`, `p_backup_bottle`
  (Setra 225 #1-3) and `vac_ghs`, `vac_outer` (PenningVAC #1-2). The labels come from
  the Pi. All five were added to `slowpanel.SHOWN` and to the simulator. A panel
  started before this passes only the cube, and the card says a restart brings the
  rest.
- **Verified** on the simulators. The plan matched the scope's own (2^15 at 10 kHz:
  3.28 s, 70.5 kB per file). A 3-acquisition run reached "done: 3 files", with the
  spectrum and 3-run average drawn. A 0 = until-stopped run was stopped from the
  card. Starting the bench view on the scope page disabled start, with a note. Test
  files deleted afterwards. Read-only on the live rig: the DAQ card costs a run on
  the real 4824A, and the pressures card shows the cube (1041.9 mbar) and the restart
  hint. Tests: 68 passed, 10 skipped.
- **Restarted at the owner's request (17:31)**, one restart for this work and the
  experiment session's, which was told beforehand. Before: cameras, outputs (both
  off), scope and experiment runs all idle; panel and dock suites green (68 / 129).
  POST /shutdown closed the port in ~4 s and the process exited ~10 s later. It was
  relaunched from the shortcut and answering after ~4 s. After: 4/4 cameras, DG822
  outputs off, 4824A open, `/experiment` up, and all five gauges on the dashboard
  (cube 1237.0, primary 1182.3, backup 71.14, GHS 1.18, outer 1.86e-7 mbar).

## 2026-10-15 (evening) — The AI at the bench: one burst, watch, comment, again

The owner corrected the morning's framing. Run lists that change temperature and
pressure assume the AI can run the experiment, but it can't: there is too much
procedure, e.g. nebulizing for a while puts xenon on the walls, and getting it off
takes a specific procedure. The intended use is an extra pair of eyes. The AI fires
one nebulizer burst, watches the mist form, fall and evaporate, forms an opinion, and
says "give it a try again, I want to see"; the owner changes the conditions their way.
And, in their words, it should be like the AI sitting beside them, with no exporting
of video plus slow-control data plus descriptions. Reference rewritten:
[docs/experiment-runs.md](experiment-runs.md).

- **`bench.py`**: bursts, watches and a journal (`runs/journal.jsonl`). The AI can
  burst only while the operator has **armed** it, with a per-burst maximum, a total
  nebulizing budget, a minimum gap and an expiry, defaulting to 3 s, 30 s, 15 s and
  60 min from `experiment.json` → `bench`. The budget is the guard against walls
  full of xenon. The budget is charged when a burst is attempted, not when it
  succeeds, because a failed burst may still have nebulized. The operator's own
  burst needs no arming. Bursts, watches and run lists share one `action_lock`, so
  they never collide.
- **`shot.py`** now keeps a **film**: every camera at 10 frames/s, 480 px JPEG, in
  `frames/<role>/`. Contact sheets are composed from it (denser just after the
  nebulizer stops), and `filmstrip` composes any window afterwards, as frames or as
  |I − B|. Earlier, only nine moments chosen in advance were kept.
- **MCP**: `nebulize_and_watch` returns, in a single call, the conditions,
  per-camera timings and the wide and close-up sheets. Also new: `watch`,
  `filmstrip`, `note` and `journal`. The instructions now say the operator runs the
  experiment and the AI watches, interprets and suggests. They give xenon anchors:
  heat-conduction-limited evaporation means a 10 µm droplet lives about 1 s per kelvin
  of superheat, and Stokes settling is about 1 cm/s at 10 µm. There is still no tool
  to arm, approve or hand over.
- **The tab is now "Experiment"**: an AI-bursts card (arm/disarm, your own burst,
  watch 10 s, stop), a Journal view (captures with conditions and timings; notes from
  either side; click for sheets) and run lists moved to a second tab. `[hidden]` is
  forced in the CSS because flex rows override it.
- **Verified** on `daq-sim-ai`, via MCP over stdio:
  - an unarmed burst was refused;
  - after arming over HTTP, a 1.5 s burst returned in 11 s with conditions, timings
    and two sheets;
  - the filmstrip, a note, the gap refusal, a watch and the journal read-back all
    worked.

  In the browser: the arm card, the journal and a capture's detail view, with no
  console errors. Tests: `test_experiment.py` has 28; the panel suite is 66 passed
  and 10 skipped.
- **Still not on the rig.** The production panel needs a restart, which waits on the
  owner. The 03:05 close-up timelapse has finished; at 17:20 the cameras were idle and
  both generator outputs were off. CH1 is set to 113 kHz, 10 Vpp, −5 V offset.

## 2026-10-15 (afternoon) — Dashboard: scope card, slow-control cards, CH1 only

The owner asked for compact PicoScope control on the dashboard, and for the slow-control
controls used while running: pneumatic valves, solenoid valves, the chamber turbo and
temperature (setpoint and PV only, no PID gains). Generator CH2 is no longer wanted.

- **Generator: CH1 only** (the nebulizer). CH2 stays on the generator page.
- **Scope card.** A small bench scope over the 4824A's triggered-sweep API, using the
  calls its own page makes: run / single / stop, time/div, trigger source, edge, level
  and mode, and each input's on/off and range. It shows the min/max envelope with Vpp,
  RMS and frequency. `channel-set` resets anything omitted (range to ±5 V, coupling to
  DC), so the card always sends an input's whole configuration. When the scope page is
  streaming, recording or in a DAQ run, the card says so and disables run.
- **Slow control goes through a new proxy, `/slow` (`xsphere_daq/slowpanel.py`).** The
  Pi's web app sends no CORS headers, so the browser cannot call it directly, and a
  remote browser may not reach the lab network anyway. Reads are a trimmed snapshot of
  the states the cards use, plus three raw status payloads: lock times, and whether
  turbo control is allowed at all. A write is `POST /slow/api/set {id, value}`:
  - only ids in `SETTABLE` are accepted, plus the two locks; anything else gets a 403;
  - values are strictly typed: bools, the turbo's `local|on|off`, and expressions made
    only of numbers, `rtd1-6`, `tc1-4`, `DF/DS/C<n>` and operators;
  - empty is refused, because on the Pi an empty expression clears the zone;
  - the topic and payload come from the Pi's own `control` block for that state, as its
    control page builds them;
  - the Pi's locks stay where they are. Pneumatic open/close and turbo on/off act only
    while enabled, and the cards disable those buttons to match.
- **What's deployed was read from the Pi itself** (GET `/api/state` and `/control`, read
  only). The live service has turbo control (`turbo_control_enabled`, `turbo_ghs_mode`
  `local|on|off`, `control_allowed`). That code is not on the slow-control checkout's
  current branch. Lock topics: `xsphere/commands/{pneumatic,turbo}_control/enable`. Only
  the GHS turbo is carried; the outer-vacuum turbo stays on the Pi's page. A setpoint
  set in gradient mode is replaced at the next gradient command: the PLC driver writes
  `repr(value_k)` over the expression. The temperature card says so in gradient mode.
- **One link to slow control.** `panel.py` builds one slow-control link (`_slow_link`)
  from `--slow`, used by everything that talks to slow control. In the working tree, the
  experiment surface takes the same instance as `/slow`: one cache, one `--slow`. `slowlink.HttpSlowLink` passes the raw status through. The simulator
  now models the LN₂ valves and autofill arming, the pneumatic valves behind their lock
  (refusals counted), the turbo behind its lock (spin-up and coast-down), and
  setpoint/PV expressions over `rtd1-3`, with the real state ids and `control` blocks.
- **Cards.** Two to a row in a dense grid; the scope and the temperature table span the
  column. All six fit the owner's 1707×910 pane without scrolling. Each kind of card
  has one poll loop, running only while shown and visible: 0 requests with the pane
  hidden, measured. Commands are confirmed by the next snapshot, not by their reply.
  When the Pi is unreachable, the cards keep the last values and lock their controls.
- **Verified** on the simulators (`daq-sim-dash`, now `--scope sim --slow sim`). Gas
  lock: buttons locked, then enable, pump open (relay energised, normally closed), then
  disable and locked again. LN₂ open and AO armed. Turbo: locked until enabled, then
  off decelerated (706 Hz) and showed "held OFF since". Top setpoint `rtd3+2` gave
  SET 167 = 165 + 2; nozzle PV from `rtd2`. Scope: run, B on, B ±2 V with A unchanged,
  5 ms/div, level 0.5 V, all confirmed via `/scope/api/status`; then stop and single.
  No console errors. Read-only on the live rig (not restarted): the real 4824A card
  showed, and the slow-control cards said "restart the panel" with every control
  disabled. **The slow-control writes have run only against the simulator.** The first
  real use is after the next panel restart.
- `tests/test_slowpanel.py` (25): allowlist, strict values, schema-built payloads, locks
  refusing as on the Pi, the link down, a missing control block, raw passthrough, and
  the panel mounting `/slow` on the shared link. Suite: 58 passed, 10 skipped (38 in
  the committed tree, which does not include the experiment session's tests).
- **Committed with only what it depends on from the experiment session:** `slowlink.py`
  (as that session wrote it, then my changes as a separate commit), `saturation.py`, and
  the `--slow` / `create_panel(slow=)` plumbing in `panel.py`. Still uncommitted: the
  experiment surface itself (`experiment.py`, `rig.py`, `runs.py`, `shot.py`, the MCP
  server, the Runs tab and its `panel.py` / `shell.js` / `.gitignore` / README hunks),
  and the stream session's `?w=` tile change, which needs its own uncommitted dock
  change. Each commit's tree was tested on its own.
- **Restarted the live panel (17:05), at the owner's request.** Before: all four cameras
  idle (no recording, no timelapse), both DG822 outputs off, scope idle. POST /shutdown
  closed the port in ~2 s and the process exited ~10 s later. It was relaunched from the
  xSphere DAQ desktop shortcut and was answering after ~6 s. After: 4/4 cameras at
  30/30/30/14 fps with orientations kept, the physical DG822 (outputs still off) and
  4824A open, and `/slow` reading the Pi (61 states, <1 s old). The dashboard's
  slow-control cards are live: the Pi had gas-valve control enabled with all three
  valves open, and the turbo was held on at 1200 Hz with its lock closed. The panel runs
  the working tree, so this restart also brought up other sessions' uncommitted work for
  the first time on the rig: the dock's real-time ffmpeg recorder, the experiment / Runs
  surface, and the tiles' `?w=` streams (seen in use: w=720, 480 for the portrait
  camera).

## 2026-10-15 — Run lists: the AI plans, the operator approves, the panel executes

The owner asked for an AI that can see the experiment and take data while nebulizing,
to find conditions where the vapour is saturated and a droplet stays trapped. Asked how
much authority the AI should have, the owner chose **run lists**: the AI writes a
script, a person approves it, the DAQ executes it, and handing over is a time-limited
auto-approve. Reference: [docs/experiment-runs.md](experiment-runs.md).

- **New `/experiment` sub-app and Runs tab** (`experiment.py`, `static/runs.*`, last in
  the rail so no Alt+digit moves). It shows conditions, the run queue with approve, reject
  and abort, a hand-over window, results with contact sheets, and a paste box.
- **`experiment.json`** holds the curated surface: camera roles (closeup 32943, wide
  35969, topdown 29559, scatter ids-4103060588, confirmed by the owner from live frames),
  the nebulizer (DG822 CH1, which the owner named), slow-control signals, and the only
  controls a run list may set (gradient base/dv/dl, nebulizer frequency/amplitude), each
  with min/max/max_step. Zone limits are 162–180 K, kept above xenon's triple point.
- **Slow control is read, not integrated** (`slowlink.py`). It is a client of the slow
  control's own `/api/state` and `/api/cmd` at xbox-pi:8088, and nothing on that side
  changed. `--slow auto|sim|off|URL` (the CLI defaults to auto; `create_panel` defaults
  to off, so tests never reach across the network). Commands are sent only by the
  executor, for an approved run list.
- **Saturation** (`saturation.py`) uses the NIST xenon Antoine fit (Michels & Wassenaar,
  161.7–184.7 K), checked against the 165.02 K boiling point and the 161.38 K triple
  point. Read live this morning: 980 mbar gives a dew point of 164.40 K, with walls at
  165.7, 168.3 and 170.7 K, so every wall is 1.3–6.3 K superheated. That is consistent
  with mist that vanishes as it falls.
- **Shot** (`shot.py`): uses the dock's recorder with a server-side limit, the
  generator's timed output (so a dead executor cannot leave the nebulizer on), and
  20 Hz in-process sampling. Each camera gives diffuse and spot curves with t_rise,
  t_peak, t_decay_1e, t_clear and a persisting flag. Contact sheets are raw plus
  |I − B|.
- **AI side** (`agent_mcp.py`, `.mcp.json`): a stdio MCP server, stdlib only, with
  status, look, history, manifest, check, submit, results, shot images and abort. It has
  no approve tool.
- **Verified** on simulators (`daq-sim-ai`, :8034): through MCP over stdio, submit led
  to pending, then the Runs tab approved it, then set (read back −2.000), settle (6 s),
  shot (metrics and sheets), all done. A run submitted under hand-over started at once;
  `abort_run` stopped it and skipped the rest; after take-back, submissions waited
  again. In the browser, approving found a bug: the detail pane repainted every 2 s and
  replaced the button under the pointer. It now repaints only when the record changes.
  The sim cryostat also caught a wrong summary: walls at −0.0 and +5 K from the dew point
  read "near saturation". It now says the warm side is undersaturated.
  `tests/test_experiment.py` has 20 tests; the panel suite is 33 passed and 10 skipped
  (the opt-in loopback).
- **Not yet run on the rig.** The production panel predates this and needs a restart to
  serve `/experiment`. A restart switches the generator outputs off, so it waits on the
  owner. The shot metrics have not met real mist yet.

## 2026-10-15 — Dashboard tiles ask for a frame their own size (`?w=`)

Each dashboard tile streamed the full 1440×1080 frame and drew it at 224–700 px. That meant
four full-resolution JPEG encodes on the acquisition machine and full bandwidth to a remote
browser. The dock's stream route now takes `w` = max width in px and shrinks the frame before
encoding (dock log, same date). The default stream is byte-for-byte unchanged, so the camera
page, Home grid and recordings are unaffected.
- **`dashboard.js` `streamWidth()`**: the image's drawn width (`min(view width, view height ×
  aspect)`) × `devicePixelRatio`, rounded up to a bucket of **480 / 720 / 960 / 1440**.
  `syncStream` re-arms only when the bucket changes. A request past 1440, or a bucket at least
  as wide as the frame (an ROI), takes the plain stream with no `w`. Growing re-arms at once;
  shrinking waits until the picture is under 90 % of the smaller bucket, so a resize at a
  bucket edge doesn't flap. No stream starts until `layout()` has placed the tile, which avoids
  a connect-then-reconnect for new tiles.
- **Verified on `daq-sim-dash` (8033)**, in the browser pane. At 1024×768 the 1+3 layout gave
  the 689 px tile `w=720` and the 224 px tiles `w=480`, all on their first connect. Focus mode
  moved sim-2 from 480 to 720 with one reconnect, and Esc moved it back. At 1700×950 the 2+2
  layout put all four at 590 px → `w=720`. Six connections to the host before and after the
  re-arms (4 streams + 2 polls), so a changed `src` drops the old MJPEG. Bucket and
  hysteresis edge cases were checked against fake tiles (portrait, ROI-narrow frames, grow and
  shrink across 480/720/1440).
- **CPU with the dashboard open** (2+2, four tiles at 590 px): the panel ran at 513 % of a core
  with the old full streams (emulated by emptying the bucket list) and 409 % with `w=720`, about
  one core saved. Bandwidth and per-frame figures are in the dock log. At 720 a frame is 31 % of
  the full frame's bytes, at 480 it is 21 %.
- Overlays: the status line, REC label and timestamp are now drawn after the shrink, so they
  are readable in a tile. Before, they were drawn on the full frame and shrunk 3–6× with it.

---

## 2026-10-15 — Dashboard: every camera and the generator on one screen

The owner ran the experiment from four hand-tiled windows: the shell showing one
camera, two popped-out camera pages and the Rigol page. Most of each window was empty,
since a camera page is a stream plus a tall control column, and the Rigol cards are tall.
New dashboard page (rail entry **Dashboard**, under Home) is the running view. It is
client-side only, built on the APIs the subsystem pages already use.
- **Where it lives.** `xsphere_daq/static/dashboard.html`, served by the existing
  `/static/{fname}` route, with `/dashboard` and `/dashboard/` as redirect aliases.
  It is static on purpose. The panel reads static files from disk per request, so the
  page reaches a panel that was already running. A restart to add a route would also
  switch the generator outputs off. The aliases themselves need the next restart.

- **Packing.** Justified rows. `pack()` tries every split of the operator's tile
  order into consecutive rows (2^(n-1), 8 for four cameras) and fits each to the stage.
  Each tile's width follows its own aspect ratio, so the rig's portrait camera
  (zelux-29559, rotated 90°, 1080×1440) sits beside the 4:3 Zelux cameras and the 5:4
  DCx with no letterbox bars. Measured on the sim: view aspect matches image aspect to
  ≤0.003. The score is the sum of √area. An earlier sum-of-log-area score favoured
  evenness so strongly that three cameras went into one short row, leaving half the
  height empty. Unused width goes to the controls column (320–720 px). When the
  cameras are width-limited and a band under them buys ≥8% more score, the controls
  move there and hug the cameras. For the real rig at 1920 wide in the shell the result
  is 2+2 with a ~710 px column, both channel cards side by side.
- **Camera tiles.** A slim bar shows state, fps and RECORDING, with ● rec, ⚙ and ↗.
  Controls are built from `capabilities`, as on the camera page, and float over the
  image on hover or when pinned. Exposure is entered in ms and gain in dB, both
  converted to native units. Auto-exposure and snapshot are there too. Double-click
  focuses one camera, and Esc returns.
- **Generator cards.** Same contract as `rigol.js`: polls never overwrite a focused or
  unapplied field, Enter applies one field via `/set`, *apply* sends the whole card,
  and the card is disabled until the instrument answers. Only the field Enter sent is
  marked clean, which avoids the `adopt()` bug the Rigol review flagged. Frequency
  uses the same arithmetic parser, and other numbers parse strictly, so "5V" is
  refused rather than read as 5. Noise and DC omit frequency and phase.
- **Streams and connections.** The shell now calls `paneSuspend()`/`paneResume()` on a
  pane that exports them, so a hidden dashboard drops its streams and stops polling the
  generator. Verified: Home → four `src`s removed, back → fresh epochs. A window hidden
  for over 5 s drops its streams too, so a quick alt-tab doesn't cycle them.
  Browsers cap HTTP/1.1 at **six connections per host**, and each MJPEG holds one, so
  four tiles plus the owner's two pop-outs would starve every poll and button.
  `shell.js` exposes `shellPopped(id)`, and the dashboard does not stream a camera the
  shell has popped out. That tile shows a "show that window" button instead. A page
  opened by URL rather than popped out from this shell is not detectable, and the
  README says so.
- Rail order: Dashboard sits right under Home, so **each camera's Alt+digit moved down
  by one**.
- Verified in the browser against `sim sim:2 sim:3 sim:4 --rigol sim` (new
  launch config `daq-sim-dash`, port 8033), with sim-2 rotated to portrait: typed and
  slider control writes read back correctly (12.5 ms → 12500 µs; 20 dB → index 200);
  apply / output / Enter-one-field / revert on the sim DG822 with CH2 untouched; record
  start → encoding → idle (72 frames; test files deleted); disconnect → connect from
  the tile; arrange hide/reorder/restore persisted; focus; collapse; phone width with no
  horizontal scroll; no console errors.
- **Checked read-only on the live rig** (port 8000, no restart, nothing clicked) at the
  owner's 1707×910 pane size: 4/4 cameras packed 2+2, view aspect = image aspect for all
  four (zelux-32943 1.455, zelux-29559 0.752/0.750, zelux-35969 1.332/1.333, DCx
  1.249/1.250), controls column 681 px, and the DG822 cards matching the instrument
  (both outputs off, CH1 113 kHz / 10 Vpp). The writing paths (controls, record,
  generator) were exercised only on the simulators.
- `tests/test_panel_dashboard.py` (6): route, uncached, assets, trailing-slash
  redirect, and the shell↔dashboard hooks.

## 2026-10-14 (later) — Hardware loopback test: Rigol CH2 -> PicoScope E

New `tests/test_hw_loopback.py`, from a closed-loop check of the generator and scope
through the running panel. **Opt-in** (`XSPHERE_HW_LOOPBACK=1`), so `pytest tests/` stays
hardware-free; it skips without a real DG822 and 4824A, and skips if the scope is
streaming, sweeping, recording or in a DAQ run rather than drive into an acquisition.

- **Why it exists.** The first closed-loop run found commanded 1 Vpp arriving as ~600 µVpp
  — ~2000x down, below one ADC count on the ±1 V range, and intermittent. Frequency still
  landed exactly on the commanded bin, so a frequency check alone would have passed a dead
  cable. Enabling all eight inputs showed the tone on E at only ~10x the others: right
  input, barely connected. The BNC was not fully seated; after reseating, 1 Vpp read
  0.9966 Vpp at 101 dB SNR.
- **What it checks**, each threshold clear of both the healthy run and that fault: the tone
  is on the expected input and ≥40 dB above all others (healthy 67 dB, limited by H; the
  bad cable 20 dB, and the failure names where the tone actually is); frequency on the
  commanded bin; amplitude ±3% at 1 Vpp (−0.34%); SNR ≥80 dB (101); THD ≤0.5% (0.02%);
  linearity ±3% over 0.1–10 Vpp; flatness ±1 dB 100 Hz–5 MHz (±0.2); on→off ≥60 dB (95).
- **Restores** the generator channel's waveform, load and output state and all eight scope
  inputs, and asserts every other generator channel unchanged — CH1 drives the experiment.
  Sets the driven channel to high-Z first: the scope is 1 MΩ, and a 50 Ω load setting
  would double the output.
- **Amplitudes use a flat-top window.** Hann scalloping costs up to 1.4 dB (15%) between
  bins, half the amplitude tolerance; Hann is kept for frequency and SNR.
- **Two mistakes in the exploratory scripts, not the rig**, now designed out: driving
  5 Vpp into the ±1 V range read the ADC's clipping (2.476 Vpp, exactly the hard-clip
  fundamental) — linearity now sets the range before the amplitude; and a ±300 Hz
  harmonic window reported 173% THD at 100 Hz by finding the fundamental — harmonics now
  use ±6 bins.
- Verified both ways: 10/10 on the rig (47 s), and 8/10 failing when pointed at an empty
  input, with the first failure naming E as where the tone really is. Restore held
  through all eight failures.

## 2026-10-14 (later) — The Thorlabs DCx joins the panel's camera roster

The dock gained an IDS uEye / Thorlabs DCx driver (`ids`, `dcc`) for the older DCx camera,
C1285R12M s/n 4103060588. Design and hardware verification are in the dock's log. This
repo's side:

- `launch_daq.bat`: CAMERAS gains `ids:4103060588`; the comment names the `ids` token and
  lists the DCx serial beside the Zelux ones. `panel.py`'s `cameras` help shows the token.
- **Verified through the panel**, not only the dock: a side panel on :8032 with
  `ids:4103060588 --rigol off --scope off` (the `daq-ids` launch config) brought the camera up
  in the Home grid as `ids-4103060588`, 1280×1024 at 14.0 fps, no acquisition errors,
  snapshot served. The frame was a flat grey, consistent with a capped or unaimed lens.
- The production panel's roster is fixed at startup, so the camera appears there only after
  a restart. Before restarting, the live panel was read: Zelux all idle, scope idle, Rigol
  CH2 **on** (100 kHz sine, 5 Vpp). A restart switches outputs off, so the owner was asked,
  and approved a restart with CH2 switched back on afterwards.
- **CH2 was not switched back on.** Read again just before shutdown, CH2 was already off
  and at 1 kHz. Someone changed it on the instrument in the interim, and the reconnected
  session read 1 kHz back from the DG822 itself. "Restore its settings" no longer meant
  100 kHz, so both outputs were left off for the owner to decide. The owner then asked for
  100 kHz / 5 Vpp, but by then CH2 had been switched on again at 1 kHz / 1 Vpp and was
  driving. Someone was using it, so it was left as it was, at the owner's direction.
- **Restarted** with POST /shutdown (clean exit in ~10 s, nothing to finalize), then
  `launch_daq.bat`. The new panel (15:00) reports 4/4 cameras: three Zelux at ~28–30 fps
  with their orientations kept, plus `ids-4103060588` at 14.0 fps with no errors. The
  physical DG822 is connected with outputs off, and the physical 4824A is open.
- README Status names the DCx.


## 2026-10-14 — The scope gains a DAQ mode in the usphere file format

The PicoScope subsystem can now record the way `Moore-Lab/usphere-DAQ` records, and read
back what it wrote. Design and verification are in the scope repo's log. This repo's side:

- `tests/test_panel_scope.py` — the pinned command count moves **34 → 42** deliberately
  (five `daq-*`, three for the recordings library).
- README: the subsystem and pane tables describe DAQ mode and the file viewer.

**Why it matters here:** the files are interchangeable with the NI card's, so a run taken on
this rig drops straight into the usphere analysis, and that project's own viewer opens it.
The scope is no longer only an instrument panel — it is a second way to take the same data.


## 2026-09-16 — Scope mode lands in the panel; the live rig's scope was probed

The PicoScope subsystem gained a bench-scope view with auto / normal / single triggering.
The design and verification are in the scope repo's log. This repo's side:

- **Probing the live rig.** The production panel (`launch_daq.bat`, `--scope auto`) was
  running and holding the real 4824A, idle: not streaming, not recording. Its existing API
  was used to measure trigger behaviour before designing around it. First a read-only
  status, then `trigger-set` and `capture` on channel A. These are input-only, the signal
  generator was not touched, and the trigger configuration was read first and restored
  exactly (verified equal afterwards). Nothing else on the rig was touched, and the panel
  was not restarted.
- `tests/test_panel_scope.py` — the pinned command count moves **29 → 34** deliberately (the
  five `sweep-*` commands). New test: the panel's teardown releases a scope that is parked
  in a normal-mode wait for a trigger that will never come. No timeout ends that wait, so
  the teardown has to, and the test asserts it takes under 3 s.
- README: the subsystem and pane tables describe the triggered view, and the Status no
  longer claims the scope has never met the physical unit. Block capture and triggering
  have; the sweep view has not.

**Next:** restart the panel so scope mode runs on the real 4824A, which also picks up the
wall-clock capture timeout. It needs a restart window, because the panel also runs the three
Zelux cameras.


## 2026-09-09 (later) — Dock pushed; the plot verified in pixels; README and tests

Closing out the reproducibility work, then the three things the scope wiring had left
undone.

- **The dock's 6 unpushed commits are pushed**, so `70d77bf` resolves. A real
  `clone --recurse-submodules` of the pushed repo now checks out **all five** submodules
  (both nested camera repos included) and *runs*: the panel builds from that clone with all
  four subsystems mounted, opens the simulated scope, streams 198k samples and releases the
  handle. Reproducibility is verified from what was pushed, not from this working tree.
- **The live plot's pixels, finally — and they found a bug.** The pane is never composited
  in this environment, so `document.hidden` stays true and the 700 ms draw tick is skipped
  by design. Driving `drawPlot` directly against a forced layout box produces a real bitmap,
  and reading it showed the envelope band painting **flat opaque grey**. `COLORS` held
  3-digit hex and the band fill is built as `color + '38'` for 22% alpha — `'#5cf38'` is a
  5-digit hex, not a valid CSS colour, and an invalid `fillStyle` is a **silent no-op** in
  Canvas2D, so the band inherited `'#666'` from the axis labels. It hid the grid, and with
  several channels every band was the same grey, so later channels obscured earlier ones
  instead of blending. All eight colours were affected. Fixed in the scope repo
  (`181d370`); the band now reads `rgba(87,205,255,56)`, two channels composite to alpha
  100 as two 22% layers should, and the grid shows through.
- **Panel test suite** — `tests/`, six tests over the seam this repo owns: mounting must not
  narrow the scope's command surface (all 29 registry routes reachable through `/scope`),
  and the lifespan must open and, above all, release the device — including the case that
  actually happens, shutdown *while a stream is running*. Plus the two defensive paths
  (`--scope off` mounts a 503 stub, not a 404; a scope that will not open leaves a tab, not
  a dead panel). Hardware-free by construction — simulator, stub, or a forced-failing
  `open()`; nothing loads the native driver — so it is safe to run while the rig is live.
  Confirmed the tests can fail: neutering `_scope_safe_stop` fails exactly the two release
  assertions.
- **READMEs.** The scope repo had none; it has one now. This repo's was stale in three
  places — the submodule table listed only the dock, the pane table stopped at Analysis, and
  nothing mentioned the tests — all corrected, plus a note that shutdown drops the generator
  outputs and releases the scope driver.

**Still not done:** the scope has never been exercised against the **physical 4824A** —
everything here is the simulator. Deliberate: the rig is unattended and a real `open()`
could disturb a live acquisition or meet a device still held by an earlier zombie.

## 2026-09-09 — Rigol DG822 mounted as the third subsystem

**Context.** `xsphere-rigol-dg822` joins the panel alongside the camera dock and droplet
analysis: a signal generator is fast control, and the operator drives it from the same
window as the cameras. The submodule work, the CLI and the control page are logged in
[that repo's session log](../xsphere-rigol-dg822/docs/session-log.md) — this entry covers
the parent only.

- **Submodule registered.** `xsphere-rigol-dg822`, pointing at
  `Moore-Lab/RIGOLDG822_controller` over HTTPS, matching how `xsphere-camera-dock` is
  wired. The directory name and the repo name deliberately differ: the repo predates this
  project and other work references it under its own name.
- **`/rigol` mounted in `xsphere_daq/panel.py`**, the same shape as `/analysis`: the
  subsystem is built defensively, so a missing pyvisa, an absent VISA runtime or an
  unplugged instrument becomes a tab that explains itself rather than a panel that will not
  start. `--rigol` selects what it opens with — `auto` (discover on the USB bus), `sim`, a
  VISA resource string, or `off`. `launch_daq.bat` carries a `RIGOL=auto` line and explains
  each value.
- **The panel owns the lifecycle**, as it does for the cameras: the generator is opened on
  startup and, on shutdown, put in its safe state before the VISA session is released.

**Safe here means outputs off, and that is a choice.** The two failure modes point opposite
ways — an output left driving after the last process that could switch it off has exited is
a hazard on a rig that is often unattended, while cutting an output mid-measurement destroys
the run. Outputs-off wins because the graceful path (`POST /shutdown`) finalizes recordings
first, so the measurement is already over by the time this runs, and because a lost run can
be repeated whereas a hazard with no owner left to clear it cannot. Waveform, frequency,
amplitude and phase are deliberately left alone: they are the operator's setup, harmless
with the outputs off, and resetting would make every restart begin by re-entering the run.
`launch_daq.bat` tells the operator outputs drop at shutdown so it is never a surprise.

**One defect found and fixed here.** The panel was passing a `DG822Controller` where
`create_app()` expects a `DG822Session`, so **every `/rigol/api/state` poll returned 503** —
the page loaded, the static assets served, and nothing else worked. The session is what owns
the instrument lock, the timed-output timers and the values the DG822 has no getter for, so
the panel was also hand-rolling a shutdown that never cancelled a pending timer: a live
`threading.Timer` outliving the server and firing at a closed session. Both helpers now
delegate to `webapp.start` / `webapp.stop`, which already carry the correct teardown order
(outputs off *before* the resource is released — release first and there is no route to the
outputs at all).

Worth recording as a review lesson rather than a one-off: this was a plain type mismatch
between two components built against a contract that drifted, invisible to code review
because both objects are plausible arguments and Python checks neither. It surfaced in
seconds by starting the panel and opening the page. Two adversarial review passes over the
same code had missed it.

**Verified on the simulator, end to end through the mounted panel** (`--rigol sim`; this
machine has no VISA implementation): `/rigol/api/state` 200 with both channels · write and
read-back · an arbitrary upload reporting USER / 4096 points / 8.192 MSa/s · a bad channel
404 · shutdown with two outputs driving and a live timer leaving both off and the timer
cancelled.

**Not tested against hardware.** No DG822 is reachable from this machine, and the review
that followed found four defects that existed *because* the simulator was the only oracle.
A bench pass is the next step for the subsystem.

**Housekeeping.** `requirements.txt` includes the submodule's requirements (the generator's
deps are not a prerequisite for bringing the cameras up — without them the tab still loads
and explains itself). `.claude/launch.json` gained a `--rigol sim` argument on `daq-sim`;
that file is machine-local and untracked, and it was **deleted during this session** by one
of the review agents, which had write access it did not need. Restored. Worth knowing it is
not recoverable from git if it happens again.

## 2026-09-09 — Mount the PicoScope 4824A in the panel (`--scope`)

**Context.** The scope subsystem itself was built in the preceding session at
`picoscope-4824a/` (driver, controller, CLI, web app, simulator, CLI/GUI parity test); it
is still an untracked, commit-less repo. This session wired it into the panel, following
the `--rigol` arrangement as the template.

- **`panel.py`** — `_scope_app` / `_scope_connect` / `_scope_safe_stop` alongside the Rigol
  trio, mounted at **`/scope`**, and a **`--scope SPEC`** flag taking a unit serial, `sim`,
  `auto` (default) or `off`. Same never-sink-the-panel contract: no PicoSDK, no scope, or a
  serial that will not open leaves a tab that explains itself. `off` mounts a 503 stub
  rather than leaving the prefix unmounted, because the rail lists the entry
  unconditionally and a bare 404 in the pane reads as a broken panel.
- **Teardown is the part that matters.** `_scope_safe_stop` drops the AWG output, then calls
  `ScopeController.shutdown` (stops the recorder, which finalizes the HDF5; stops the
  stream; closes the unit). A process that exits while `ps4000a.dll` is mid-transfer can
  leave a thread spinning inside the DLL that survives `taskkill /F` and holds the device
  until it is physically re-plugged — so the graceful path has to release the handle.
  Ordering is load-bearing: siggen-off needs an open handle, so it precedes the close.
- **`shell.js`** — `SCOPE_URL` + a rail entry, **last** in Subsystems: `Alt`+digit follows
  visual order, so inserting above the Rigol would silently renumber a learnt shortcut.
  Icon is a square pulse (U+238D ⎍), one stroke like the sine beside it; checked in-browser
  that it renders rather than tofu at the collapsed rail's 12 px.
- **`launch_daq.bat`** — a `SCOPE=auto` line with its own doc block, passed through to the
  panel, plus a note that the shutdown button releases the PicoScope driver cleanly. Also
  corrected the subsystem blurb, which still described "tabs across the top" after the left
  rail landed.
- **`requirements.txt`** — created `picoscope-4824a/requirements.txt` (numpy hard; h5py for
  recording, imported late; PicoSDK is a native install, not pip) and referenced it from
  the top level, matching how the dock and generator are pulled in.
- **`.claude/launch.json`** — added `daq-sim-scope` (:8031, `--rigol sim --scope sim`): a
  fully hardware-free panel for front-end work.

**Validated against the simulator, no hardware touched.** All five mounts answer
(`/scope/`, `/rigol/`, `/analysis/`, `/cameras/cameras`, `/`); `/scope/describe` exposes
**29 routes through the mount**, matching the CLI's 29, so mounting does not narrow the
command surface; streaming through the mount at 500 kS/s moved 499,296 samples in 1 s.
Drove the panel's real lifespan in-process: constructing the panel opens nothing, startup
opens the scope, and shutdown **with a stream still running** stops the stream and releases
the handle. The defensive paths too: `--scope off` answers 503 with its reason, and an
unopenable serial still starts and stops the panel with the scope left closed, not
half-open. Rail entry renders last, with a popout, `aria-controls=pane-scope`, and
activates an iframe onto `/scope/`.

**Not verified:** the live plot's *pixels*. The trace payload is numerically right (±1.5 V
envelope + the simulator's 10 mV noise, per-bin mean ≈ 0, 2000 internal 5 ms bins
decimated 2:1 envelope-preserving for transport, x-axis driven by `window_s` so the
decimation cannot compress it) and the renderer re-derives its canvas size every 700 ms
tick — but the browser pane was never displayed this session, so `document.hidden` stayed
true, the tick was skipped by design and the canvas kept a zero-width backing store.
Display the pane and it draws within one tick.

**Committed and pushed.** The scope subsystem got its initial commit (`6c8463b`, branch
renamed `master` → `main`) and is registered as a submodule at that commit, with its git dir
absorbed into `.git/modules/` to match the dock — left unabsorbed, a later `submodule deinit`
or re-checkout can take the history with it. Top level pushed as `156726c`.

**Published.** `github.com/Moore-Lab/picoscope-4824a` created public, matching its three
siblings, and both commits pushed (`070a116`). Scanned the tree before publishing: no
credentials, no absolute user paths, no addresses. The `gh` CLI turned out to be installed
all along at `C:\Program Files\GitHub CLI` — just not on the shell's PATH, which an earlier
too-narrow search reported as absent.

**The scope submodule now resolves from a clean clone** — verified by actually cloning the
pushed repo with `--recurse-submodules`: `picoscope-4824a` checks out `070a116`. The rigol
gap closed in parallel (`9e10efb`) and is also sound: its pointer records `198ac4f`, which
does contain the `rigol_dg822` package and is pushed.

**But `clone --recurse-submodules` still fails, on the dock.** This repo references
`xsphere-camera-dock` at `70d77bf`, which is not on the dock's remote — the dock has **6
unpushed commits** (droplab, the recording lifecycle, the process-owned TSI SDK, timelapse
stills). Git aborts with `upload-pack: not our ref`, which also stops it before it reaches
the rigol, so a fresh clone currently lands only `picoscope-4824a`. This is the same class
of gap that the scope commit just closed, it predates this session, and it is one
`git -C xsphere-camera-dock push origin main` from fixed. Left to the dock's owner: those
commits were held back deliberately or not at all, and that is not this repo's call.

## 2026-08-02 — The DAQ becomes the entry point; front-end review

**Context.** The panel and droplab landed earlier the same day (see
[HANDOVER-panel-and-analysis.md](HANDOVER-panel-and-analysis.md)). This session made the
DAQ the thing you actually start, and reviewed the whole front end before developing it.

- **One desktop entry point.** `launch_dock.bat` → `launch_daq.bat` (`git mv`; it already
  ran `xsphere_daq.panel`, so the DAQ-starts-the-dock behaviour was in place). Hardened it:
  a **port guard** that refuses a second instance and opens the running panel instead — a
  second panel cannot acquire the Zelux (per-process SDK singleton), so the camera would
  read as unavailable and the hardware would take the blame; **conda-base-first** Python
  discovery (a bare `python` on PATH is usually dependency-free — and there is none on this
  machine, so the old order worked by luck); and the browser now opens when the panel
  *answers* (polls `/` for up to 45 s) instead of after a fixed 6 s sleep.
- **Desktop shortcuts consolidated** to a single "xSphere DAQ" → `launch_daq.bat`, with the
  experiment icon. The two old ones ("Camera Dock", "xSphere Camera Dock") went to the
  Recycle Bin. The dock's own `launch_dock.bat` stays in the submodule for standalone
  camera work — both want port 8000, so don't run both.
- **`.claude/launch.json`** added here (`daq-sim` :8030, `daq-zelux` :8000) so front-end
  work has a dev loop that doesn't touch the operator's port.
- **Front-end review** (9-agent survey + 3 UX lenses + synthesis, cross-checked by hand
  against the source). Verdict: the shell is well built — the `MutationObserver` stream
  suspension, `refreshSeq` out-of-order discard, the "cannot restore → don't touch" guard,
  the pop-out registry that outlives its tab, and subsystem failure isolation are all
  correct and should be extended, not rebuilt. Three defects it found cost data and were
  fixed in the dock this session (see that repo's log). Front-end issues worth recording:
  a camera pane stacks **three** headers (shell + tab bar + the dock's own, whose
  "← all cameras" link navigates the *pane* into a second camera grid nested inside a tab);
  the base CSS block is copy-pasted across `shell.css`, `dock.css` and `droplab.css`, so any
  restyle costs three edits across two repos; `t.offline` is read at `shell.js:110` and
  assigned nowhere, so every tab dot is permanently green; Home opens a full-resolution
  MJPEG per camera and downscales to 340 px in CSS, so the "one stream, not N" invariant
  holds everywhere except the default landing tab.

**Decided:** navigation moves to a **left nav rail** (RIG / CAMERAS / SUBSYSTEMS) rather
than hardening the tab bar — the rig is expected to grow more cameras and subsystems.

### The rail (same session)

`shell.{html,css,js}` rewritten from a top tab bar to a left rail. What changed beyond
layout:

- **The rail lists the configured roster, not what happens to be connected.** Camera
  entries are created once and never removed. The tab bar destroyed a camera's tab — and
  its iframe — the moment it reported `!ok`, teleporting the operator to Home and losing
  typed ROI, recording limits, timelapse folder and preset name on a *transient* hiccup.
  A dropped camera now keeps its place, its pane and everything in it, and goes grey.
  The `suppressed` set (hand-closed tabs) is gone — entries can no longer be closed.
- **A never-reachable camera gets a native placeholder** with the server's own error text
  and a connect button, instead of an iframe onto a page that cannot work. Previously such
  a camera was completely unreachable (`open` and `pop out` both disabled).
- **Global recording state**, driven by the existing `/cameras` poll: a red `REC <name>`
  header pill with **stop all**, an amber `finalizing <name>…` during encoding (stop-all
  hidden — there is nothing to stop, and the frames are safe but the file is not closed
  yet), plus `document.title`, a pulsing rail dot and a red border on the Home card. It
  used to be grey text on a Home card, the same colour as the frame rate, invisible from
  every other pane and from a backgrounded window.
- **Dead-stream re-arm.** `resumeCamStream` no longer tests "only if the img has no src" —
  a stalled MJPEG keeps its src, so that guard never fired for the one case it was for.
- **`visibilitychange`** suspends Home thumbnails, so a minimised browser stops driving N
  JPEG encodes on the machine that is acquiring and recording.
- **The `t.offline` flag that was read but never assigned** (so every dot was permanently
  green) is gone; dots are now driven by `e.info` — grey disconnected, red unavailable,
  pulsing red recording.
- Keyboard + ARIA: roving tabindex, Arrow/Home/End, **Alt**+1..9 (not Ctrl — that is the
  browser's tab switcher), `\` toggles the rail; `order()` reads the DOM so keyboard order
  follows *visual* order, since cameras are created after the first poll but sit above
  Subsystems. Rail collapse persists per origin; `.pinned` stops the 900px media query
  overriding an explicit choice.
- **Embedded chrome** (dock side): `cam.html` adds `.embedded` when `window.parent !==
  window`, and `dock.css` hides `#rootlink` and `#title` only. The "← all cameras" link was
  driving the *pane* into a second, nested camera grid; the live status line and disconnect
  button stay, since the rail does not duplicate them. Standalone is unaffected.

**Two bugs found by looking at the rendered page, not the code:**

- `.recpill { display:flex }` and the UA's `[hidden] { display:none }` have **equal
  specificity**, and author styles win — so `el.hidden = true` never actually hid the
  recording pill. It sat there showing stale `REC <camera>` after the recording had
  finished. Every JS assertion passed, because they checked the `hidden` *property*; only
  a screenshot showed the truth. Fixed with an explicit `.recpill[hidden]{display:none}`,
  and re-verified on **computed style**. Audited the shell for other `[hidden]` elements
  with an author `display` rule — none.
- **The panel served its statics cached**, so the CSS fix above appeared not to work. The
  dock has had `Cache-Control: no-cache` since 2026-08-02 for exactly this reason; the
  panel never did. Added `_page()` in `panel.py` to match.

### Shutdown: instant kill + a button for the graceful path

Owner's decision: Ctrl+C should be an instant kill — the rig must always come down
promptly — and finishing a recording should be deliberate. So:

- `POST /shutdown` on the panel finalizes every running recording (encoding them), then
  asks uvicorn to exit. It returns immediately and does the work on a background thread,
  because encoding can take minutes and the browser must not hold the request open.
- `serve()` now builds a `uvicorn.Server` explicitly instead of calling `uvicorn.run()`,
  so the endpoint can set `server.should_exit` — `os.kill(SIGINT)` is not reliable on
  Windows.
- The rail grew a footer with a **shut down** button (confirm names the cameras being
  finalized), and a full-screen veil while it happens: *"finalizing sim, sim-2… do not
  close this window until it finishes"*. Losing contact after that is expected, so the
  shell shows `server stopped` rather than the `⚠ no contact` alarm.
- Collapse state moved from `nav#rail` to a new `#railwrap` so the footer collapses with
  the rail it belongs to.

**Security note worth revisiting:** `/shutdown` is unauthenticated like every other
mutating endpoint, and `launch_daq.bat` binds `0.0.0.0` — anyone who can reach port 8000
can stop the rig. Consistent with the existing threat model (record/stop, ROI, disconnect
are all already open), but shutdown raises the stakes.

**Adversarial review of the rail** (4 lenses, 2 skeptics per finding, 55 agents): 25
findings, 16 survived, 11 distinct after merging duplicates. Fixed:

- **A stalled camera painted green at its last good fps** — the worst of them. `ok` is
  written only by connect/disconnect; the acquisition thread has no watchdog, so a wedged
  grab leaves `ok:true` and freezes `acquisition_fps`. `acquisition_errors` was already in
  the payload and **read by nothing**. Now: a rising error count (or a non-empty `error`
  alongside `ok:true`, which `paintEntry` was discarding) gives an amber dot and
  `no frames — N errors`, and the pill reads `REC sim — NO FRAMES` instead of asserting a
  healthy capture. Note the server-side blindness is older than the rail; what the rail
  changed is that its always-visible dot/fps/pill became the primary at-a-glance signal.
- **A failed poll latched every indicator on its last value** — including the blinking REC
  pill and tab title, indefinitely. Fixed *additively*: after 3 consecutive failures a
  `stale` class stops all animation, desaturates, appends `— no contact`, hides stop-all
  (its POST cannot land) and sets `⚠ no contact — xsphere-daq`. **State is never cleared** —
  "I cannot see the dock" is not evidence a file closed, and under-reporting REC is the
  dangerous direction.
- Home's rail row rendered a pop-out that opened `/null` (a 404) — `.pop` is now emitted
  only for entries with a URL, and `popOut` guards on it.
- Non-camera rows were blank in the collapsed rail (the `⌂` was inside the hidden `.txt`) —
  they now get a real icon in the dot's slot.
- At ≤900px un-pinned, the rail *looked* collapsed but had no `.collapsed` class, so the
  first toggle click was a dead no-op. Seeded from `matchMedia` at boot.
- `Alt+1..9` matched `ev.key`, so it was dead on macOS (Option composes `¡™£¢`) and AZERTY.
  Now matches `ev.code` against `Digit`/`Numpad`, with the `inField` guard it was missing.
- Keyboard selection now moves focus (`aria-selected` used to move without it).

**Deliberately not "fixed"** — the review flagged six obvious-looking fixes that would each
be regressions. Recorded so nobody re-introduces them:

- `activate()` is not idempotent, and that is on purpose: re-arming the stream is the
  operator's recovery gesture for a stalled MJPEG. A blanket `if (id === activeId) return`
  would delete it. Only the *keyboard* paths skip a self-activation now; clicking a row
  still reconnects.
- Do not clear state on a failed poll (see above).
- Do not reload the iframe or reach into `cam.js`'s `loadCaps`/`adoptCaps` to refresh a
  reconnected camera — that destroys exactly the typed state the rail exists to preserve,
  and can wipe a control mid-drag. **Open item, filed against the dock:** after a
  disconnect+reconnect `start()` re-applies defaults (exposure → 5000 µs), so a mounted
  pane shows pre-disconnect values; `pollInfo` only reconciles on an ROI change, and
  controlless cameras emit no ROI at all. Fix belongs in `cam.js pollInfo`.
- Do not inject the shell's keydown handler into pane documents (collides with droplab's
  own handler at `lab.js:186`). The `(\)` hint was removed from the toggle's tooltip
  instead, since the key cannot fire from inside a pane.
- Do not "repair" `.railgroup:empty` into `:not(:has(.railitem))` — it would make the
  CAMERAS heading pop in on the first poll and shift rows under the cursor.
- Do not naively suspend/resume on `visibilitychange` for camera panes: it would cycle the
  operator's primary view's HTTP stream on every alt-tab, during a recording.

**Still uncommitted at time of writing:** `xsphere_daq/static/` (the entire panel front
end) is untracked while `panel.py` serves `shell.html` unconditionally, so a fresh clone
launches to a 500 at `/`; the dock's whole `analysis/` tree is untracked too.

## 2026-06-29 — Desktop launcher for the camera dock

- Added `launch_dock.bat` (repo root): finds the conda Python (`where python`, then
  `%USERPROFILE%`/`%LOCALAPPDATA%\anaconda3`), `cd`s to the repo, opens the dashboard in
  the browser after a short delay, and runs `python -m xsphere_daq.panel basler zelux
  hayear --host 0.0.0.0 --port 8000` in the foreground (window shows the log; Ctrl+C
  stops). Camera list + port are editable at the top of the file.
- Created a **"Camera Dock" desktop shortcut** (`%Desktop%\Camera Dock.lnk`) pointing at
  the .bat (machine-local, not committed).
- Reminder for fresh terminals: `python` is not on PATH; use the conda env (the .bat
  handles this). No virtualenv needed — deps live in the anaconda base env.

**Validated:** running the .bat starts the server (Uvicorn on 0.0.0.0:8000) and auto-opens
the dashboard.

## 2026-06-12 — Top-level fast-control panel (xsphere_daq.panel)

Promoted the camera dock into the top-level control surface (README direction step 2:
"centralize"). New `xsphere_daq` package:

- `xsphere_daq/panel.py` — a parent FastAPI app with a fast-control **dashboard at `/`**
  that mounts the camera dock (`camera_dock.webapp`) at **`/cameras`** as the first
  subsystem. The parent owns the lifecycle (brings the cameras up on startup, down on
  shutdown via `webapp.start_all`/`stop_all`; the camera app is built with
  `manage_lifecycle=False`). Future fast-control subsystems mount alongside.
- `python -m xsphere_daq.panel basler zelux --host 0.0.0.0 --port 8000`.
- Added a top-level `requirements.txt` (`-r xsphere-camera-dock/requirements.txt`) and a
  "Running the fast-control panel" section to the README.

**Validated on hardware (Basler + Zelux):** dashboard at `/`; cameras at `/cameras/`
with all links correctly prefixed; mounted info/controls/stream work; both cameras
brought up by the parent lifecycle. (Required a webapp mountability fix — see the dock
log.)

## 2026-06-12 — Reframe README: this is the fast control system

User clarified the architecture: the experiment has two **separate** control systems —
**slow control** (sibling repo `xsphere-slow-control`) and **fast control**. `xsphere-daq`
**is the fast control system**; cameras are its starting point, with more fast-control
subsystems to follow. The two systems are **not** integrated (corrects an earlier wrong
assumption that slow-control was an integration target).

- Reframed the top-level README intro accordingly; clarified the slow-control repo is a
  separate, non-integrated system (was listed as a "sibling project").
- Refreshed the stale Status section to reflect current state (both cameras validated;
  shared engine + recorder; multi-camera web app with controls + presets; Hayear
  scaffolded). Recorded in memory `fast-vs-slow-control-architecture`.

## 2026-06-11 — Per-repo session logs established

**Context.** First logged session. Reviewed the README hierarchy and code to baseline the
project, then set up development tracking.

- Added `docs/session-log.md` to **each** repo (`xsphere-daq`, `xsphere-camera-dock`,
  `basler-acA1440`, `zelux-cs165mu`). Convention: write to the log of the repo being
  modified. Lower-level camera repos will stop accruing entries once their drivers are
  done; activity then moves up to the dock and top level.
- Linked each log from its repo's README Status section.

**Top-level state.** Scaffolding: repo + nested submodule structure in place
(`xsphere-camera-dock` → `basler-acA1440`, `zelux-cs165mu`). No top-level DAQ control
panel or web app yet.

**Next (top-level):** nothing actionable here until the dock matures — the centralized
control panel / web app (README direction steps 2–3) comes after the dock's integration
layer exists.
