# API and tools reference: monitoring and controlling the xsphere rig

For a Claude session taking over AI control of the xsphere xenon-microsphere rig. It covers
every interface the AI reads from or acts through, and who has to allow each action.
Checked against the code and the live services on 2026-10-28.

There are two control systems, and the AI talks to both:

| System | Where | What the AI does with it | How |
|---|---|---|---|
| **DAQ panel** (fast control: cameras, nebulizer, scope) | this PC, `http://127.0.0.1:8000` | watch the cameras; nebulizer bursts when the operator arms them | the `xsphere` MCP server (§2), or HTTP (§3) |
| **Slow control** (cryostat: temperatures, pressures, LN2, valves) | the Pi, `http://xbox-pi:8088` | read every register | `GET /api/state` (§4) |
| **aicontrol** (the AI's only write path to the cryostat) | the Pi, `http://xbox-pi:8089/mcp` | heater setpoints, XV3, the bottle pneumatic, when the owner arms them | `runs/aic.py` (§5) |
| **Helper scripts** | `runs/*.py` | LN2 thermostat, read-only watchers | §6 |

---

## 1. Safety and etiquette

- **The operator (Lucas, the owner) owns arming and procedures.** The AI acts only inside what is
  armed *and* what he asked for. If something is armed but not asked for, ask first. See
  `../memory/ai-control-working-agreement.md`.
- **A refusal is final.** Report it, quote the reason, and say what he would have to change. Don't
  retry with variations, and don't look for another route. The one exception is
  "another AI write is in progress": aicontrol never queues writes, so resend after a few seconds.
- **`reason` is at most 200 characters** on every aicontrol write. One honest sentence; Lucas reads it in
  the audit.
- **Never call `query_history`** on aicontrol, and never `GET /api/v1/history` on 8089. Both use the
  Pi's InfluxDB token.
- **Check freshness before trusting any value** (§4.2). A frozen snapshot can show every register as
  "fresh".
- **Never obtain or use the operator key.** The panel's operator-only actions need an `X-Operator-Key`
  header. The key is Lucas's. It sits **on this PC** in `C:\Users\xbox\.xsphere\operator.key` (or wherever
  `XSPHERE_OPERATOR_KEY_FILE` points), readable by any session under this Windows user. **Never open, print, copy or
  send that file or its contents.** The AI has no tool for those actions on purpose.
- **Never write through a side door.** Don't use `POST http://xbox-pi:8088/api/cmd` (an unauthenticated relay of any command)
  or the panel's `POST /slow/api/set` (the dashboard's valve buttons). Neither checks the AI arms. Don't drive
  `/rigol`, `/cameras`, `/scope` or `/chopper` directly, and never `POST /shutdown`.
- **Wrap-up order.** Stop the AI's loops and confirm XV3 (`valve_cryostat`) is closed. Put any pneumatic the AI
  touched back as Lucas wants it: normally open is the safe mode. Then ask Lucas to disarm. Once ln2 is disarmed, the
  AI's close of XV3 is refused.

---

## 2. The `xsphere` MCP server (the DAQ panel's AI interface)

**Setup.** The repo's `.mcp.json` registers it for Claude Code opened in `C:\Users\xbox\Desktop\xsphere-daq`:
stdio, `python xsphere_daq/agent_mcp.py`, env `XSPHERE_PANEL_URL` (default `http://127.0.0.1:8000`).
It is a thin client: every limit and safety decision lives in the panel. **The panel must be running.**
Lucas starts it with `launch_daq.bat` (port 8000, all cameras, Rigol and scope on auto). `.claude/launch.json`
has `daq-zelux` (port 8000, Zelux only) and simulated panels (`daq-sim-ai` on 8034 is the full AI setup
with no hardware; it writes to `runs-sim/`). If a tool says "cannot reach the DAQ panel", ask Lucas to start it.
Don't start or restart the real panel yourself while he is working.

In Claude Code the tools appear as `mcp__xsphere__<name>`. The server's instructions, sent at
`initialize`, are the bench playbook: read them.

### 2.1 Tools

| Tool | Arguments (default) | Returns | Gate |
|---|---|---|---|
| `rig_status` | none | READINESS verdict and reasons, "YOU MAY BURST NOW" or why not, implausible readings, saturation (P, dew point, per-wall superheat), gradients, LN2, nebulizer, cameras, AI-access budget, runs, every curated signal | read |
| `system_model` | `section` (number 1-8 or a title word; omit for all) | `docs/system-model.md` | read |
| `registers` | `group` (pressure, temperature, pid, level, valve, pneumatic, ...), `brief` | every slow-control register: value, avg60, freshness, flags, physical meaning; Setra #4 raw under "extra" | read |
| `look` | `roles` (all), `width` (640) | current frame per camera, as images | read |
| `glance` | `width` (400) | one picture of every camera labelled ACTIVE/quiet, running capture's phase and time, last capture, monitor | read |
| `history` | `minutes` (60, ≤ 1440), `max_rows` (240) | CSV of conditions every 5 s | read |
| `manifest` | none | camera roles, curated signals, run-list controls and limits, bench defaults, readiness config | read |
| `journal` | `limit` (30) | bursts, watches and notes with conditions and mist timings, oldest first | read |
| `filmstrip` | `obs_id`*, `role`*, `t_from` (-0.5), `t_to` (3.0), `frames` (12, 1-30), `rel` off/on/start, `diff`, `tile_width` (320), `columns` (4) | frames of a capture at chosen times, one image | read |
| `list_runs`, `get_run`, `shot_images` | `limit`; `run_id`*; `run_id`*, `step`*, `roles`, `kind` sheet/diff/both | run-list records and their contact sheets | read |
| `check_run_list` | `run_list`* | validation: errors, warnings, trajectory, minimum duration. Changes nothing | read |
| `nebulize_and_watch` | `nebulize_s`*, `pre_s` (1.5), `post_s` (12, the most it runs), `cameras`, `show`, `record` (false), `note`, `wait` (true), `until_quiet_s` (3; null runs to post_s), `quiet_on` | one burst while every camera is sampled: conditions, per-camera timings, contact sheets (topdown first), budget left | **AI access on + READY** |
| `watch` | `seconds` (10, 2-120), `cameras`, `show`, `record` (false), `note`, `wait`, `until_quiet_s`, `quiet_on` | the same capture with nothing fired | open |
| `finish` | none | ends the running burst/watch now and files it | open |
| `monitor` | `action` start/stop/status, `minutes` (30, ≤ 720), `every_s` (20, 1-600), `cameras`, `note` | snapshots of every camera, no video, for runs of minutes or more | open |
| `note` | `text`*, `obs_id` | a line in the journal, filed as `ai` | open |
| `submit_run_list` | `run_list`* | queued as pending until Lucas approves it on the Runs tab (or runs at once during his hand-over) | **operator approval** |
| `abort_run` | `run_id` (omit: whatever is running) | stops the capture or run list, nebulizer off; setpoints stay | open (stopping is always allowed) |

`*` = required. Call shapes:

```
rig_status {}
nebulize_and_watch {"nebulize_s": 1.5, "note": "first look at the pool after the LN2 pulse"}
watch {"seconds": 60, "wait": false}      then glance {} every few s, then finish {}
monitor {"action": "start", "minutes": 45, "every_s": 20, "note": "cool-down"}
filmstrip {"obs_id": "burst_20261027_221500", "role": "topdown", "t_from": -1, "t_to": 2, "frames": 16, "diff": true}
```

Every capture (burst, watch, run-list shot) shares the rig's action lock: one at a time, and a long
watch blocks Lucas's own burst while it runs. Monitor only reads frames and runs beside bursts.
Use `record: true` only for a burst worth keeping as full-rate video (the 10 Hz film is always kept;
`runs/droplet_tracks.py` needs the video). Note the HTTP default is `record: true`, the MCP default false.

### 2.2 Arming ("AI access"), budget, max burst, min gap, vouching (`xsphere_daq/bench.py`)

- **AI access is the operator's switch.** It is one button on the dashboard and on the Experiment tab
  (`POST /experiment/api/access {"on": true}` with his key). It arms AI bursts with the defaults from
  `experiment.json` → `bench`: **60 min, max burst 3 s, budget 30 s, min gap 15 s**. On the Experiment tab
  he can instead arm with his own limits (`POST /api/arm`): minutes ≤ 720, max burst ≤ 30 s (the
  nebulizer's `max_seconds`), budget between the max burst and 3600 s, gap 0-3600 s.
- **Budget** is the total nebulizing time for the whole arming. It matters most, because nebulizing long
  enough puts xenon on the walls and takes a procedure to undo. It is spent only at the instant of
  firing, so a refused burst costs nothing. AI run lists draw on the same budget.
- **Max burst** is the longest single burst. **Min gap** is the wait from one burst's end to the next.
- **Expiry.** The arming ends by itself after its minutes. Anyone may turn it off (`{"on": false}`), the safe
  direction. Leave that to Lucas unless he asks.
- **Vouching.** When he turns access on (the button always vouches; `/api/arm` vouches unless `"vouch": false`),
  readiness thresholds he has **not set** stop blocking AI bursts. Thresholds he set still bind, and so does
  every built-in check. A check that fails is never vouched for. A burst fired on his vouching is marked in the journal.
- **No arming needed** for `watch`, `monitor`, `glance`, `look`, `note`, `finish`, `abort_run`.

Burst refusals: `403 NOT ALLOWED` (not armed, over the max burst or the budget left, inside the gap),
`409 NOT READY` (with the readiness items) or `409 BUSY`, `422 REFUSED` (bad arguments), `503 FAILED`.

### 2.3 The readiness gate (`xsphere_daq/readiness.py`, `experiment.json` → `readiness`)

The panel answers "is the rig fit to nebulize?" before any AI burst or run-list shot. It checks twice:
when the request arrives, and again at the instant of firing.

| Item | Kind | Passes when |
|---|---|---|
| `slow` | built in | slow control answering |
| `fresh` | built in | the pressure, wall and LN2-vessel readings fresh (`max_age_s` 15) |
| `interlocks` | built in | `interlocks_ok` true and the PV interlock not tripped |
| `plausible` | built in | no blocking flag: PID surrogates (PV 500 K / SP 3 K), a reading stuck for 30 min, a temperature outside 3-400 K |
| `liquid` | built in | liquid xenon physically possible: P above the 816 mbar triple point, walls below 289.7 K |
| `generator` | built in | DG822 connected, nebulizer output off |
| `pressure`, `walls`, `dew_point`, `spread`, `ln2` | operator thresholds | inside Lucas's windows. A `null` threshold gives `ok: null` ("not set"), which blocks unless he vouches |

On 2026-10-28 all five operator thresholds were `null`, so the AI can burst only while AI access is on with
vouching. `GET /experiment/api/readiness` returns `{ready, configured, unset, failing, items[], summary}`.

**Caveat.** The panel's saturation and dew point (`rig_status`, readiness) use **Setra #1** (`p_xe_cube`,
raw), set in `experiment.json` → `saturation.pressure`. Lucas says Setra #4 is the chamber gauge (§4.3).
When the chamber valve is shut, the panel's dew point is computed from the lines' pressure.

Long version, with the bench workflow and what a burst records: `docs/experiment-runs.md`.

---

## 3. The panel's HTTP API

All under `http://127.0.0.1:8000/experiment/api` (from `xsphere_daq/experiment.py`). The MCP tools above call
these. Use HTTP directly in scripts, or when the MCP server is not loaded.

```bash
curl -s http://127.0.0.1:8000/experiment/api/readiness
curl -s "http://127.0.0.1:8000/experiment/api/look/topdown?width=640" -o topdown.jpg
```

### 3.1 Reads (GET, open)

| Endpoint | Returns |
|---|---|
| `/state` | conditions now: slow signals, `saturation`, `readiness`, `flags`, nebulizer, cameras, run, queue, pending, handover, `bench` (arming, capturing), `ai_burst` {allowed, why} |
| `/readiness` | the readiness verdict alone |
| `/access`, `/arm` | arming: armed, minutes_left, max_burst_s, budget_s, budget_left_s, min_gap_s, next_burst_in_s, vouch, defaults (`/access` adds `ai_burst`) |
| `/registers?group=` | the register matrix with physical meaning (`sensor_map.json`), flags, counts, snapshot age; `extra` holds Setra #4 raw |
| `/system-model?section=3` | `docs/system-model.md`, whole or one section (markdown) |
| `/history?minutes=60&every=1` | rows every 5 s × every (24 h kept in memory; a panel restart empties it) |
| `/look/{role}?width=800` | one labelled JPEG (roles: closeup, wide, topdown, scatter) |
| `/live` | the running capture (phase, elapsed, each camera's activity, quiet_for_s), the last one, the monitor |
| `/glance.jpg?width=400` | every camera in one labelled JPEG |
| `/monitor` | monitor running? latest snapshot, or the last one's summary |
| `/journal?limit=50` | journal entries, oldest first (file: `runs/journal.jsonl`) |
| `/obs/{id}`, `/obs/{id}/files/{path}`, `/obs/{id}/filmstrip?role=&t_from=&t_to=&n=&diff=&rel=` | one observation's record, its files, frames at chosen times |
| `/manifest`, `/runs?limit=`, `/runs/{id}`, `/runs/{id}/files/{path}`, `/handover` | run-list configuration and records |

Also on the panel: `GET /slow/api/state` and `/slow/api/history` (the dashboard's trimmed proxy of the Pi).

### 3.2 Writes (POST)

| Endpoint | Body | Who |
|---|---|---|
| `/burst` | `{nebulize_s, pre_s, post_s, cameras, record, note, wait, until_quiet_s, quiet_on}` | **AI: armed + READY.** With the operator key it is his own burst (no arming, may override readiness) |
| `/watch` | `{seconds, cameras, record, note, wait, until_quiet_s, quiet_on}` | open |
| `/finish` | `{}` | open |
| `/monitor` | `{minutes, every_s, cameras, note}` (defaults 30, 20, all, "") | open |
| `/monitor/stop`, `/stop` | `{}` | open (`/stop` ends any capture or run, nebulizer off) |
| `/journal` | `{text, obs}` | open; filed as `ai` without the key, whatever `by` says |
| `/validate` | a run list | open; changes nothing |
| `/runs?source=ai` | a run list | open; becomes **pending** until approved |
| `/runs/{id}/abort` | none | open |
| `/access` | `{"on": false}` | anyone (turns AI access off) |
| `/access {"on": true}`, `/arm`, `/handover`, `/runs/{id}/approve`, `/runs/{id}/reject` | | **operator key only** |

`POST /experiment/api/finish` ends a capture early (the `finish` MCP tool): use it the moment a sphere is gone
(`procedures.md` §O).

### 3.3 The laser and the scope (added 2026-11-03)

**The laser changed on 11-03.** A Rigol **DG1022Z** replaced the DG822 on the Mephisto's current-modulation input
(MOD IN). Its page is `/wfg` (DC, sine, comb of sines, band-limited noise), and the dashboard's Laser power card drives
the same CH1 in amps: **0.1 A/V added to the 1.000 A front-panel dial** (1.5 A → +5.00 V, 1.75 A → +7.50 V; −10 V is
dark). Read `docs/session-log.md` ("The laser's generator is now a DG1022Z" and "CH1 is reserved before the laser goes
back on MOD IN") and `xsphere-rigol-dg1022z/docs/session-log.md` before driving it.

| Endpoint (under `http://127.0.0.1:8000`) | What |
|---|---|
| `GET /wfg/api/laser` | the laser view's state (enabled, present and target current, ramp, limits) |
| `POST /wfg/api/laser/enable`, `/disable` | the enable lock (the dashboard's gas-valve-style lock) |
| `POST /wfg/api/laser/current {"amps": A}` | ramp to a current; needs the controls enabled |
| `POST /wfg/api/laser/off` | ramp to −10 V (dark); gated by nothing |
| `POST /wfg/api/laser/config` | dial reading, slew rate, guard rails (Lucas's) |
| `GET /wfg/api/state`, `POST /wfg/api/apply`, `/preview`, `/output`, `/park`, `/recover` | the waveform page's own API |

- **Nothing gates these endpoints** (`xsphere-rigol-dg1022z/rigol_dg1022z/webapp.py`): `enable`, `disable`,
  `current`, `off` and `config` take no operator key and check no AI access, unlike the DG822's `/laser` (key for
  enable, rails and slew; AI access for current). **Rule:** the control AI never calls `enable` or `config`; Lucas
  enables and sets the rails. It commands `current` only when Lucas has asked for laser steps and his AI access is
  on, and calls `disable` when done. Reported to Lucas as a DAQ-side gap (11-03).
- A level outside the reserved envelope is refused at the driver: **HTTP 409**, with text that says what to change.
  The envelope lives in the instrument session under both doors (`/wfg` and the laser view).
- Ramps are slew-limited (about 14-16 V/s now). On the old DG822, a step landed on the QPD about 2.3-2.6 s after the
  POST was sent, and each POST took about 2 s to return: time steps from the QPD sum F, not from the command log.
  Re-measure this on the DG1022Z before relying on it.
- **`/laser` is the old DG822, now absent.** It reports stale state (1.95 A, locked). Don't use it.
  `runs/impulse_cycles.py` still calls `/laser/api/*` and must be ported first.
- **At the handover the laser is not cabled to the DG1022Z**: its CH1 goes to PicoScope input D. Lucas moves the cable.
- Sending a large waveform as ASCII text wedges the DG1022Z (every later command times out); a VISA device clear
  (`/wfg/api/recover`) brings it back. The driver uploads only in binary.

**The PicoScope 4824A** (`/scope/api/*`): QPD sum on **F** (±2 V), positions on **G** and **H** (±0.5 V), the chopper's
REF OUT on **E**, A off. At the handover CH1 of the DG1022Z is on **D**.
- **Use DAQ mode only.** `stream-start` crashed the driver inside the panel on 11-03 00:04 (an access violation, then
  `PICO_NOT_FOUND`); only a panel restart brought the scope back.
- DAQ files: `picoscope-4824a/recordings/<name>_<date>[_<time>]/<name>_N.h5`, `beads/data/pos_data` (rows = the
  `channel_ai` numbers; volts = counts × (voltage_max − voltage_min) / 65536). 2^17 samples at 10 kHz is 13.1 s per
  file (2^16 is 6.55 s), with about 40-60 ms gaps.
- **`pos_data`'s `Time` attribute is when the file was written: the END of its capture.** Start = Time − samples/Fs.
  Reading it as the start puts everything 6.5-13 s off.

---

## 4. Slow control, read side: `GET http://xbox-pi:8088/api/state`

The Pi's web app. Read-only GET; it polls nothing on the hardware. The same data, digested, comes through the
panel's `registers` and `rig_status`, which already check freshness. Prefer those when the panel is up.

### 4.1 Structure

```
{ "now": <Pi unix time>,
  "mqtt_connected": true,
  "snapshot_age": <s since the web app received the snapshot message>,
  "snapshot": { "generated_at": <Pi unix time>, "counts": {fresh, stale, invalid},
                "states": { "<register>": { value, unit, label, group, freshness, ts, age_s,
                                            source (MQTT topic), avg: {avg_60s}, kind, seq } } },
  "state": { "<raw MQTT topic>": { "payload": {...}, "ts": <Pi receive time> } } }
```

About 185 registers in `snapshot.states` and about 59 raw topics in `state`. Some topics are only raw, not
registers: Setra #4, `xsphere/status/ai_control`, its `/audit`, sequencer, trackers, calibration, NGE detail.

### 4.2 Freshness first

1. `mqtt_connected` must be true.
2. Compute the snapshot's real age as `now − snapshot.generated_at` (both on the Pi's clock). It is
   normally under 1 s; treat more than about 10 s as stale. `snapshot_age` alone is not enough: it restarts
   when the web app reconnects and is handed the retained, possibly old, snapshot (`xsphere_daq/slowlink.py`).
3. A register's true age is `age_s + (now − generated_at)`. A raw topic's age is `now − state[topic].ts`.
4. "fresh" only means a message arrived. Interlock placeholders, stuck sensors and retained status topics
   all show as fresh. Identical values for minutes are the tell of a frozen feed.

On 2026-10-25 the web app lost MQTT mid-fill and served a 15-minute-old snapshot with every row "fresh"
(`../memory/slow-control-frozen-snapshot.md`). GHS ESP32 sensors (the Setras, bottle levels) drop out for
9-36 s several times every 15 min, so hold the last good value for up to about 40 s.

### 4.3 Pressures

| Gauge | Where to read it | True mbar | Notes |
|---|---|---|---|
| **Setra #4, the chamber gauge** | raw topic `xsphere/sensors/pressure/ghs/setra/4` → `payload.value` | raw × **1.03455** | The one to watch for the cube (Lucas, 2026-10-27). Not a register. Useless below about 30 mbar. |
| Setra #1 | register `p_xe_cube` | raw × **0.9884** | On Cross A on the GHS cart. Reads the cube only while the chamber valve is open; otherwise it reads the lines. Despite its name, not a reliable cube gauge. With the valve open the two agree to about 10 mbar true. |
| Setra #2 | register `p_primary_bottle` | (no factor established) | Bottle side (VCR3 cross); reads XB1 only when the paths to it are open. |

Both factors come from the triple-point hold on 10-25 (true 817.7 mbar). Read Setra #4 like this:

```python
import json, urllib.request
s = json.load(urllib.request.urlopen("http://xbox-pi:8088/api/state", timeout=8))
assert s["mqtt_connected"] and s["now"] - s["snapshot"]["generated_at"] < 10, "slow control stale"
e4 = s["state"]["xsphere/sensors/pressure/ghs/setra/4"]
p4_true, p4_age = e4["payload"]["value"] * 1.03455, s["now"] - e4["ts"]
p1_true = s["snapshot"]["states"]["p_xe_cube"]["value"] * 0.9884
```

### 4.4 The aicontrol status, as slow control sees it

`state["xsphere/status/ai_control"].payload` holds `arms` {heaters, ln2, pneumatic: armed, since_utc,
expires_utc, by, last_disarm}, `armed_*` (0/1), `may_now` (one line per group), `rails` (as saved),
`rails_stale_zones`, `rails_error`, `interlock` {min_k, max_k, tripped}, `ln2_timers`, `ramps`,
`last_action`, `last_refused`, `last_note`, counters, `started_utc`, `version`. It does **not** carry
`rails_in_force`; for that call `get_ai_control` (§5.3). The loop scripts read arms and the trip from here.

### 4.5 The registers that matter most

What each one physically is: `docs/system-model.md` §3 (thermal network), §4 (gas handling, vacuum, LN2),
§6 (reading the register matrix, dead sensors) and §7 (operating states and their signatures).

| Register | What it is | Read it as |
|---|---|---|
| `p_xe_cube` | Setra #1 (see §4.3) | lines pressure when the chamber valve is shut |
| `p_primary_bottle` | Setra #2, bottle side | |
| `t_cube_top_cal`, `t_cube_bottom_cal`, `t_cube_nozzle_cal` | the three cube walls: LJ RTD3 / RTD2 / RTD1, calibrated | Use `avg.avg_60s`. They read 1-2 K above the liquid next to them, so pressure is the better thermometer. Label check: `t_cube_top` must say "LJ RTD3" (the top/bottom swap is live). |
| `pid_{top,bottom,nozzle}_pv`, `_setpoint`, `_output`, `_mode`, `_pv_expr` | the PLC PID per zone (top = Zone 2/HTR2, bottom = Zone 1/HTR1, nozzle = Zone 3) | PV 500 K / SP 3 K = parked by the PV interlock, not temperatures. Output ≥ 99 % for over 300 s disarms the heaters (§5.4). |
| `t_lnvessel_base` | PLC RTD4 at the LN2 vessel base: **"the tree"** | the LN2 thermostat's input. It lags the real temperatures. |
| `t_top_clamp` | PLC RTD6, top clamp | uncalibrated, 0.1 K steps |
| `t_bottom_clamp` | PLC RTD5 | **stuck at 200.75 K**: never use |
| `level_cryostat_probe` | cryostat LN2 level, USB probe (V) | about 0.75-0.9 V empty, about 2.3 V full. `level_cryostat` reads 0 by design. |
| `valve_cryostat`, `valve_primary_xe`, `valve_ballast` | LN2 solenoids **XV3** cryostat, **XV2** primary bottle, **XV1** ballast | True = open. `_auto_open`, `_auto_close` are the PLC ladder flags. |
| `pneumatic_ballast`, `pneumatic_bottle`, `pneumatic_pump` | pneumatic gas valves | True = open (valve terms). Ballast and bottle are normally open; **pump is normally closed**. Relay readback only. |
| `pneumatic_control_enabled` | the PLC's pneumatic gate (Control page) | must be on for any pneumatic command |
| `vac_ghs` | PenningVAC #1 on the manifold | only an "Xe on manifold" flag: about 1.1 with Xe, about 1e-7 evacuated |
| `vac_outer` | OVC vacuum | about 1e-7 cold; a rise during a fill is a leak warning |
| `ghs_esp32_alive` | GHS ESP32 heartbeat | the Setras and bottle levels come through it |
| `interlocks_ok` | slow control's alert watchdog | alert-only; turning not-ok disarms the AI's heaters |
| `pv_interlock_tripped` | PV interlock: heaters forced to 0 | heater writes refused while true |
| `service_alive` | slow-control heartbeat | |
| `gradient_mode` | the gradient controller's mode | |

Don't use `pid_*_error` or `dt_*_meas`; compute differences from the `*_cal` 60 s means.

### 4.6 The Control page

`http://xbox-pi:8088/control` is Lucas's. Its "AI control" card is where he arms the three groups, edits the
limits and reads the AI audit; the pneumatic gate is there too. The AI never operates it. The register GUI at
`http://xbox-pi:8088/` is fine to read.

---

## 5. Slow control, write side: aicontrol (`http://xbox-pi:8089/mcp`)

MCP over HTTP (JSON-RPC 2.0, `POST /mcp`, one JSON object per request, no sessions). There is no auth
token; the owner's arms gate it. The Pi runs aicontrol 1.0.0 (`instance: production`, started
2026-10-25 14:04Z) from an unmerged slow-control branch, not `main`. The closest local source, whose tool
list matches the live one, is `C:\Users\xbox\Desktop\xsphere-slow-control\.claude\worktrees\pid-windup-fix\aicontrol\`
(`tools.py`, `actions.py`, `arms.py`, `README.md`). It also serves a REST API under `/api/v1` with the
same tools: don't use it. The service's own guide is the best manual: `get_guide` (topics: safety, heaters, ln2, pneumatic).

### 5.1 `runs/aic.py`, the AI's helper

Use this rather than registering aicontrol as an MCP server; registering it would expose every write tool.
It narrows the service to what Lucas has granted so far:

- `ALLOWED` = reads `get_overview`, `get_ai_control`, `get_states`, `get_guide`, `list_states`, plus
  writes `set_heater_setpoints`, `start_heater_ramp`, `stop_heater_ramp`, `add_note`, `set_ln2_valve`,
  `set_pneumatic_valve`. Anything else exits with "not allowed from this helper".
- `set_ln2_valve` for `vessel: "cryostat"` (XV3) only. `set_pneumatic_valve` for `valve: "bottle"` only
  (Lucas, 2026-10-26, supervised).
- A `reason` over 200 characters is stopped locally (the service would refuse it).
- Every call in `WRITES` is appended to `runs/aic_writes.log` (JSON lines: local time, tool, args,
  is_error, error, text).

```bash
export PYTHONIOENCODING=utf-8            # Windows: otherwise a "≤" in a reply crashes the print
python runs/aic.py overview              # get_overview: one-page status
python runs/aic.py control               # get_ai_control: arms, limits, may_now, audit
python runs/aic.py set   '{"bottom": 163.8}' "reason"                        # set_heater_setpoints
python runs/aic.py ramp  '{"top": 167, "nozzle": 167}' 0.5 "reason"          # start_heater_ramp, K/min
python runs/aic.py stop  "reason" [zone ...]                                 # stop_heater_ramp
python runs/aic.py note  "text"                                              # add_note
python -c "import sys; sys.path.insert(0,'runs'); import aic; print(aic.call('set_ln2_valve', {'vessel':'cryostat','open':False,'reason':'Close XV3 after stopping the thermostat'})[1])"
python -c "import sys; sys.path.insert(0,'runs'); import aic; print(aic.call('get_states', {'ids':['valve_cryostat','pid_bottom_output']})[1])"
```

Run these from Git Bash (single quotes keep the JSON intact). The printed text is the service's JSON result.

### 5.2 The service's tools (live `tools/list`, 2026-10-28)

| Tool | Arguments (`*` required) | Arm group | Through `aic.py`? |
|---|---|---|---|
| `get_overview` | `format` | read | `overview` |
| `get_ai_control` | none | read | `control` |
| `get_guide` | `topic` | read | `call()` |
| `list_states` | `group`, `query`, `limit` | read | `call()` |
| `get_states` | `ids`* (≤ 40) | read | `call()` |
| `query_history` | | read | **never** (InfluxDB token) |
| `set_heater_setpoints` | `setpoints`* {zone: K}, `replace_expression`, `reason`* | heaters | `set` |
| `start_heater_ramp` | `targets`*, `rate_k_per_min`*, `reason`* | heaters | `ramp` |
| `stop_heater_ramp` | `zones`, `reason`* | none (stopping is always allowed) | `stop` |
| `add_note` | `text`* (≤ 6 a minute) | none | `note` |
| `set_ln2_valve` | `vessel`*, `open`*, `reason`* | ln2 | `call()`, cryostat only |
| `set_pneumatic_valve` | `valve`*, `open`*, `reason`* | pneumatic (+ the PLC gate) | `call()`, bottle only |
| `set_heater_gradient`, `set_heater_auto`, `set_pv_source`, `set_heater_supply` | | heaters | not exposed |
| `set_ln2_auto` | | ln2 | not exposed |

### 5.3 Arms, limits, `may_now`, `rails_in_force`

- **Arms**, one per group (heaters, ln2, pneumatic). Lucas sets them on the Control page. They are off at
  every service start, never saved, and expire after `general.arm_hours` (**8 h**). Disarming moves no hardware.
- **Limits** (the code calls them **rails**), per item, set only by Lucas. Writes are denied by default: an
  unset min/max pair, or a permission left false, makes the item unwritable.
  - Heaters, per zone: `setpoint_min_k` and `setpoint_max_k` (both needed), `max_step_k`, `max_rate_k_per_min`,
    `pv_sources`. AI setpoints must also sit at least 5 K inside the PV interlock band (`interlock.min_k/max_k`,
    4-320 K). Raising a setpoint needs a live PV source agreeing within 5 K.
  - LN2, per vessel: `may_operate`, `max_open_minutes` (needed to open), `may_set_auto_open`, `may_disarm_auto_close`.
  - Pneumatic, per valve: `may_open`, `may_close`; group `forbid_open_together`, `min_interval_s`.
  - On 2026-10-28: zones 150-180 K with no step or rate limit; cryostat may operate, 20 min max open;
    bottle pneumatic may open/close, 2 s min interval; everything else off.
- **`may_now`** says, per group, what the AI may do right now (arm × limits × the PLC gates). Read it first.
- **`rails` vs `rails_in_force`.** `rails` is the document as Lucas saved it; `rails_in_force` is what writes
  are actually checked against. A zone saved under a different zone-to-sensor mapping counts as unset
  (`rails_stale_zones`). **Saves have failed silently several times**: after Lucas says he has set the limits,
  read `get_ai_control` → `rails_in_force` (and `last_rails_result`) before acting, and tell him if it does
  not show them.
- **Audit.** Every action, refusal, disarm, auto-disarm, auto-close and note is in `get_ai_control` → `audit`
  (newest first; also the raw topic `xsphere/status/ai_control/audit`) and on the Control page card. Lucas
  reads it. `last_action` and `last_refused` give the latest of each.

### 5.4 Automatic disarms

The service disarms by itself (never arms) and records each as `auto_disarm` with the reason in the group's
`last_disarm`:

- **All groups:** the arm expires; the service reconnects to the MQTT broker; slow control restarts
  (heartbeat uptime goes down, or `service_alive` comes back); the snapshot is over 30 s old.
- **Heaters:** the PV interlock trips, or `xsphere/status/interlocks` turns not-ok. That watchdog
  (`slowcontrol/controllers/interlocks.py`, every 15 s, rules in `OPERATIONS.md` "Interlock alerts") goes not-ok on:
  - `pid_saturated/{zone}`: output **≥ 99 % continuously for more than 300 s**. Any dip below 99 % restarts
    the clock. With a fresh LN2 fill a zone can't hold even about 172 K at 100 %: set it just under its PV to unload it.
  - `level_stale/{vessel}`: no level update for 60 s, e.g. when the GHS ESP32 drops out.
  - `temperature_stale/{ch}` (30 s) and `temperature_range/{ch}` (outside 50-400 K).

  Any of these disarms the **heaters** group only, not ln2. If the heaters arm drops, `runs/tree_thermo.py`
  stops too (its guard requires both arms).
- **LN2 auto-close:** see §5.6.

### 5.5 How writes behave

- **Writes are never queued.** One AI write runs at a time. A second is refused with "another AI write is in
  progress — try again in a few seconds (writes are never queued)". This happens when a loop (the thermostat)
  writes at the same moment. Resend after a few seconds. This is the only refusal you retry.
- **Every other refusal is final.** The service doesn't label them "POLICY". A refusal is a result
  `{"ok": false, "refused": "<sentence>"}`; a failure (e.g. a publish failed) uses `"error"`; bad arguments add
  `"invalid_arguments": true`. Quote the sentence to Lucas.
- **Writes are also refused** when the group is not armed; the item is outside `rails_in_force`; the snapshot is over 5 s
  old; the heartbeat is stale; the Sequencer is running or a tracker is enabled; the PV interlock is tripped (heaters);
  there are more than 20 write calls a minute; or the PLC pneumatic gate is off. An XV3 open also needs auto-close on,
  a fresh probe level, the valve closed, and at least 10 s since the last command to it.
- **Read the result.** `published` lists the MQTT commands sent; `confirmed: false` means the status never
  showed the change: read `get_overview` and report before doing anything else. `readback` shows the state after.
- **Thermal lag.** The RTDs lag, with hysteresis. After a setpoint change, wait for the pressure to settle
  before judging or stepping again (`../memory/wait-for-thermal-lag.md`).

### 5.6 The service's own LN2 auto-close

When the AI opens a fill valve, the service stores a deadline `max_open_minutes` later (it survives a service restart).
At the deadline, if a live status still shows the valve open, the service turns auto-open off, closes the valve,
audits it and **disarms ln2**. It does this even when ln2 is disarmed. It never acts on an unknown state. This is a
backstop, not the plan: the AI's loops close XV3 long before it.

---

## 6. Helper scripts in `runs/`

**The full index, with what each script is for and how it is called, is `runs/README-scripts.md` (11-03).** The list
below is the 10-28 core.

Run long ones in the background and wake on their printed lines. All read `http://xbox-pi:8088/api/state`
unless noted.

| Script | Purpose | Usage | Safety notes |
|---|---|---|---|
| `aic.py` | aicontrol client (§5.1) | `overview`, `control`, `set`, `ramp`, `stop`, `note` | writes logged to `aic_writes.log` |
| `ln2_pulse.py` | one probe-closed XV3 top-up; also the library the loop uses: `read()`, `fresh()`, `valve(open, reason)` | `--rise 0.15 --at-least 0.80 --max-min 7 [--dry-run]` | **writes XV3** (ln2 arm). Refuses to start on stale data or XV3 already open. Closes on rise, time cap, stale readings or any error. Logs `ln2_pulses.csv`. |
| `tree_thermo.py` | **the LN2 thermostat**: small XV3 pulses that hold the tree near a temperature. Opens when the tree's 60 s mean is above `--hi`; closes when the tree turns `--drop` below its peak, the probe rises, or after `--max-open` | e.g. `--hi 147 --drop 0.4 --gap 4 --max-open 6 --pulses 20 --minutes 150`. Defaults: hi 125, drop 0.4, gap 4, max-open 4.5, pulses 6, minutes 40, `--first-wait 0`. **`--dry-run`** never touches the valve | **Writes XV3.** Stops on stale readings, PV trip, heaters or ln2 disarmed, XV3 opened by someone else. **Pressure guard on Setra #4**, true mbar, default `--p-lo 1000 --p-hi 1400`, `--p-max-age 45` s on the Pi's clock. For a triple-point hold pass a narrow window, e.g. `--p-lo 790 --p-hi 860`. **A hard kill (TaskStop, closing its window) skips its close-on-exit: after stopping it, always read `valve_cryostat` and close XV3 explicitly.** |
| `pool_watch.py` | read-only, for a thin pool with every valve open: STATUS, ARRIVE, SAT (heater ≥ 90 % for 2 min), DROP/RISE (Setra #1), VALVE, STALE lines | `--minutes 30 --step 5 --status 5` | Appends to the fixed `pool_20261027.csv`. Its docstring's "drops the arm at ~20 min" is outdated: it is 300 s. Its DROP/RISE use Setra #1. |
| `cryopump_log.py` | read-only logger while the operator moves xenon (2 s): Setra #1/#4/#2, walls, PIDs, tree, valves; prints valve changes, pressure steps, triple-point crossings | `--minutes 30 --step 4 --status 5 --csv cryopump_YYYYMMDD.csv` | Pass `--csv`; the default appends to the 10-26 file. |
| `window_watch.py` | read-only: watches the topdown view of the bottom window for liquid arriving (panel `/look/topdown` + Pi) | `--minutes 30 --every 20 --thr 6 --status 5` | Needs the panel. A lamp change by the operator also triggers it. Saves frames to `window_watch_20261027/`. |
| `settle_watch.py` | read-only, every 10 s: exits with one line on SETTLED (dP/dt flat), KINK, STALE, or the time limit | `--minutes 180 --flat 0.3 --win 10 --hold 10 [--kink-exit]` | Appends to the fixed `settle_20261026.csv`. |
| `droplet_tracks.py` | droplet lifetimes from a burst or watch: tracks bright dots in the trap gap on the closeup video | `OBS_ID --min-s 2 --every 3 --thr 14` | Needs a capture taken with `record: true`. Offline. |

Others in `runs/` (`gas_watch.py`, `tp_watch.py`, `overnight_watch.py`, `spot_log.py`, `tp_solid.py`, `make_clip.py`)
are read-only watchers and tools from earlier runs; read their docstrings before reuse.

**The `check-boiling` skill** (`.claude/skills/check-boiling/SKILL.md`) tells from the topdown camera whether the
liquid is boiling. `python -m xsphere_daq.boiling quick` (4 frames, about 1 s, read-only) gives a verdict and a picture;
`long --seconds 20 [--record]` starts a panel *watch* capture (fires nothing, but takes the capture lock) and scores it
every 2 s; `analyze --obs <id>` scores an existing capture.

---

## 7. The lab book

The Notion lab book is the scribe's job. See `docs/ai-handoff/scribe/`.

---

## 8. Sources

- DAQ: `xsphere_daq/agent_mcp.py`, `bench.py`, `readiness.py`, `experiment.py`, `experiment.json`, `slowlink.py`,
  `slowpanel.py`, `.mcp.json`, `.claude/launch.json`, `launch_daq.bat`, `docs/experiment-runs.md`, `docs/system-model.md`.
- Slow control (`C:\Users\xbox\Desktop\xsphere-slow-control`): `webcontrol/app.py` (`/api/state`), the
  `pid-windup-fix` worktree's `aicontrol/` and `slowcontrol/controllers/interlocks.py`, `OPERATIONS.md`.
- Live: `get_ai_control`, `get_guide` and `tools/list` on 8089; `/api/state` on 8088 (2026-10-28). The panel
  was not running then, so §2-3 are from the code.
