# The Experiment tab, and the AI at the bench

*Added 2026-10-15. Code: `xsphere_daq/{experiment,bench,shot,rig,runs,saturation,slowlink,agent_mcp}.py`,
`xsphere_daq/experiment.json`, `xsphere_daq/static/{runs,bench}.*`, `tests/test_experiment.py`.*

The open problem is keeping droplets: nebulized xenon mist falls and evaporates
almost at once. The aim is pressure, temperature and gradients where the vapour
around the trap is saturated, so a droplet survives.

**How the AI takes part.** It is an extra pair of eyes sitting beside the operator,
not an autonomous experimenter. The operator runs the experiment: sets temperatures
and pressure, and does the procedures only a person at the rig knows (getting xenon
back off the walls after nebulizing, for one). The AI fires one short nebulizer
burst while every camera is sampled. It looks at how the mist forms, falls and
evaporates, says what it sees and what that suggests, and asks to see it again,
under these conditions or the next ones. Nothing is exported: each burst is filed
with the conditions it was taken at.

```
  operator                      the panel (/experiment)              AI (Claude, via MCP)
  ────────                      ───────────────────────              ────────────────────
  arms AI bursts ─────────────▶ limits: per burst, total, gap
                                                                ◀─── rig_status, look
                                burst: nebulizer on (timer) ◀─────── nebulize_and_watch(1.5 s)
                                cameras sampled, film kept ────────▶ timings + contact sheets
                                                                ◀─── filmstrip (look closer)
  reads the AI's note ◀──────── journal ◀─────────────────────────── note: "it falls as a
                                                                      plume in 0.4 s…"
  changes the nozzle zone,
  notes it ───────────────────▶ journal
                                                                ◀─── "give it another go"
```

## Before any burst: is there anything to nebulize?

The nebulizer makes mist only with liquid xenon on it. On 2026-10-22 an AI session got
as far as preparing a burst into a cube at room temperature and 210 mbar, where no
liquid can exist, and the operator had to point that out. So the panel now answers the
question itself (`readiness.py`), and the **Ready to nebulize?** card on the tab and
the first lines of the AI's `rig_status` show the verdict and every reason.

Always checked:
- slow control answering, and the pressure, wall and LN2-vessel readings fresh;
- interlocks ok and not tripped;
- **no implausible reading**: PID zones showing the PV interlock's placeholders (PV
  500 K, setpoint 3 K, so a PID "error" of 497 K), a measured value that has not changed
  for 30 min (e.g. `t_top_clamp` at 200.75 K), a temperature outside 3–400 K;
- **liquid physically possible**: pressure above xenon's 816 mbar triple point and walls
  below its 289.7 K critical temperature;
- the generator connected, with the nebulizer output off.

Your thresholds, in `experiment.json` → `readiness`, **left empty until you fill them
in**: the cube pressure window, the wall-temperature window, how close the coldest wall
must be to the dew point, the largest wall spread, and the LN2-vessel temperature that
means cooling is on. An empty threshold fails its item, so the AI cannot burst at all
until you have said what ready means. Restart the panel after editing.

The AI may burst only when you have given it access (armed it) **and** the rig passes
the checks. Your own burst needs no arming: when the rig is not ready, the page lists
why and asks before firing, and an override is filed in the journal with the burst.

**AI access: one button (2026-10-25).** The **AI access** button (on the Experiment
tab's header; the dashboard mounts the same button) arms the AI with the default limits
for 60 min. Turning it on takes the operator key; anyone can turn it off with one
click, and it expires by itself. While it is on, **you vouch for the readiness
thresholds you have not set**: they stop blocking the AI's bursts. Thresholds you did
set still bind, and so do the built-in checks (slow control answering, readings fresh
and believable, interlocks, liquid physically possible, generator ready). Arming on the
Experiment tab with your own limits vouches the same way (`POST /api/arm` with
`"vouch": false` arms without vouching). A burst fired on your vouching is marked in
the journal. Slow control stays read-only either way. Any page can mount the button:
`<span id="ai-access"></span>` plus `<script src="/experiment/static/access.js" defer>`
(a page that builds its header later calls `xsAiAccess.mount()`).

## A session at the bench

1. Open the **Experiment** tab. **Arm** AI bursts: for how long, the longest single
   burst, the total nebulizing budget, and the pause between bursts (defaults in
   `experiment.json` → `bench`: 60 min, 3 s, 30 s, 15 s). Nebulizing for long enough
   puts xenon on the walls, so the budget is the limit that matters. **Disarm** at
   any time; the arming also expires by itself. The first operator action asks for the
   **operator key** (see below).
2. In Claude Code (this repo's `.mcp.json` registers the tools), ask it to look. It
   reads `rig_status`, which starts with the readiness verdict. If the rig is not ready
   it says why and stops. Otherwise it looks at the cameras, fires `nebulize_and_watch`,
   and gets back the conditions, per-camera mist timings and contact sheets. `filmstrip`
   lets it look closer, e.g. the wide view from 0 to 2 s after the nebulizer stops,
   every 0.1 s.
3. It files its reading with `note`, next to the burst, and suggests what to try.
   You change the conditions your way and say so (in the chat, or in the journal's
   note box), and it bursts again.
4. **Your own bursts:** the **burst** button fires one (no arming needed; it asks before
   overriding a failed readiness check) and files it the same way, so the AI can read it too. **watch 10 s** captures without firing,
   for a burst by hand. **stop** ends any capture or run and switches the nebulizer off.

The **journal** (left column) is the shared record: every burst and watch with its
conditions and timings, and every note, yours and the AI's. Click a capture to see
its conditions, timings, notes and contact sheets. In a new conversation the AI calls
`journal` to catch up.

## Watching as it happens (2026-10-25)

The operator's rule: look over for a few seconds, decide whether it needs more attention
or less, and end it when it is over. Never commit to a long capture and look only at
the end. (A trapped droplet that evaporated 17 s after the burst cost a 60 s capture;
an hour-long one would have cost an hour.)

- **A burst ends by itself** `until_quiet_s` (default 3 s) after every camera in
  `quiet_on` (default all) has shown nothing above its pre-roll threshold. That is
  measured from off at the earliest. `post_s` is only the most it runs, and the record
  says how it ended: `quiet`, `observer`, `full`, `aborted` or `refused`. A watch ends
  on quiet only if asked, and only after something was seen, because a watch usually
  waits for a hand burst.
- **Background captures:** `"wait": false` starts a burst or watch and returns its id at
  once.
  - `GET /api/live` gives the phase, elapsed time, each camera's activity now and how
    long all have been quiet.
  - `GET /api/glance.jpg` gives every camera now in one labelled picture.
  - `POST /api/finish` ends the capture and files it normally.
- **The AI's tools:** `glance`, `finish`, `monitor`, plus `wait` / `until_quiet_s` /
  `quiet_on` on `nebulize_and_watch` and `watch`.
- **Long runs: the monitor.** `POST /api/monitor {"minutes", "every_s": 20}` takes a
  3-frame snapshot of every camera every 20 s, with no video. Each snapshot is compared
  with the first and with the previous one. A camera counts as "changing" when its haze
  or its brightest point changed 3x more than it usually does between snapshots, so drift
  and a moving scene do not count. Snapshots share the film format, so `filmstrip`
  works on a monitor (`rel="start"`). It only reads frames, so bursts can be fired while
  it runs. It ends on `POST /api/monitor/stop`, on `stop`, or at its `minutes`, and is
  filed in the journal.
- **Videos are deliberate.** The AI's bursts no longer record full-rate video unless
  asked; the 10 Hz film is always kept. A recording ends with its capture: at most about
  2 min, and usually seconds now that captures end on quiet. Long runs use the monitor,
  not video.
- **A camera whose picture changed for good** (the beam halo after a burst, say) keeps a
  capture "active" to its maximum. Glance and finish it, or pass `quiet_on` with the
  cameras that matter (e.g. `["closeup"]`).

## What a burst records (`shot.py`)

```
t = 0 … pre_s        pre-roll (default 1.5 s): baseline B = per-pixel median of these frames
     … +nebulize_s   nebulizer ON (DG822 CH1, switched off by the generator's own timer)
     … +post_s       nebulizer OFF (default 12 s after); the mist forms, falls, evaporates
```

Under `runs/obs/<id>/`:

- **the film**: every camera at 10 frames/s, 480 px, 8-bit JPEG, in `frames/<role>/`.
  That is what `filmstrip` and the contact sheets are drawn from, so any moment can be
  looked at afterwards;
- **contact sheets** per camera: frames at pre, on +0.25 s, off, off +0.25/0.5/0.75/1/
  1.5/2/3/5/8 s and end (`<role>_sheet.jpg`), and the same as |I − B| so faint mist
  stands out (`<role>_diff.jpg`);
- **curves** in `<role>_timeseries.csv`, from 320 px frames. *Diffuse* = mean |I − B|
  (haze: the wide and top-down views). *Spot* = brightest new point (a droplet in the
  beam on the scatter camera);
- **timings** from each curve, in `shot.json`: `t_rise` and `t_peak` from on;
  `t_decay_1e` (to baseline + peak/e) and `t_clear` (back under threshold for 0.5 s)
  from off; `persisting` if something was still there in the last second. The
  threshold is baseline + max(5σ of the pre-roll, 0.3 DN);
- the **conditions before and after**, and the nebulizer's settings;
- with `record` (default on for bursts), the dock's full-rate videos too, for droplab.

*Not yet measured on real mist.* The timings are tested on synthetic curves with a known
lifetime, and the capture on simulated cameras. Which curve reads the mist best on each
view, and its real contrast, still need a first real burst.

## The saturation picture (`saturation.py`)

Read from slow control over its own web API (`--slow`, default `http://xbox-pi:8088`;
slow control stays a separate system and nothing on its side changed).

First, whether liquid can exist at all. Below 816 mbar, or with every wall above
289.7 K, the panel says so: "no liquid xenon can exist … the cube is warm". In that case
it gives no dew point or superheat, because they would describe a liquid that cannot be
there. (Until 2026-10-22 it extrapolated one and called a warm, empty cube
"undersaturated".) When liquid is possible:

- the dew point `T_sat(P)` of the cube's pressure (xenon, NIST / Michels & Wassenaar
  fit, checked against the boiling and triple points);
- each wall's **superheat** `T_wall − T_sat`: positive means droplets evaporate there;
- the wall spread, and `P/P_sat` at the warmest wall.

A closed cell is pinned to `P_sat` of its coldest wall, so saturated everywhere means
near-isothermal at `T_sat`. On 2026-10-15 the cube read 980 mbar (dew point 164.40 K)
with walls at 165.7, 168.3 and 170.7 K: all 1.3–6.3 K superheated, which is consistent
with mist that vanishes as it falls. `dP_sat/dT ≈ 57 mbar/K`, so read a superheat within
about ±0.5 K as "close", not as a verdict.

## The AI's tools (`agent_mcp.py`)

A stdio MCP server, standard library only, talking to the panel over HTTP. `.mcp.json`
registers it as `xsphere` for Claude Code opened in this folder. Elsewhere:

```bash
claude mcp add xsphere -e XSPHERE_PANEL_URL=http://<daq-host>:8000 -- python xsphere_daq/agent_mcp.py
```

| tool | |
|------|--|
| `rig_status` | first the readiness verdict with every reason and any implausible reading; then the saturation picture, gradients, LN2, nebulizer, cameras, whether AI bursts are armed and the budget left |
| `look` | the current frame from each camera |
| `nebulize_and_watch` | one burst, only when READY and armed, within the limits; returns conditions, timings and contact sheets, or the reasons it was refused |
| `watch` | the same capture with nothing fired |
| `filmstrip` | any moments of a capture, as one image, raw or as |I − B| |
| `note`, `journal` | write a reading into the journal; read the session so far |
| `history`, `manifest` | conditions every 5 s (24 h); roles, signals, limits |
| run-list tools | `check_run_list`, `submit_run_list`, `list_runs`, `get_run`, `shot_images`, for scripted sequences when you ask for one |
| `abort_run` | stop whatever is capturing or running; nebulizer off |

There is no tool to arm bursts, approve a run list or hand over. Those are yours, on
the Experiment tab, and the panel enforces it with the **operator key**:

- Arming, approving or rejecting run lists, hand-over, submitting a run list as yourself,
  and your own burst (which skips arming and may override readiness) need an
  `X-Operator-Key` header.
- The key is a random string kept in `%USERPROFILE%\.xsphere\operator.key`, made on the
  panel's first start. It is never printed or served: the panel's console names the
  file and shows a six-digit fingerprint of the key. The tab asks for it once and keeps
  it in the browser. Simulated panels (`--slow sim`) keep their own key in `runs-sim/`.
- Without it a caller is the AI, whatever it claims. Until 2026-10-22 a request saying
  `by: operator` skipped arming. Journal notes are filed as `operator` only with the key.

What the key does not do: stop a program on this PC that deliberately reads the file.
The AI's tools never read it, and its instructions say it must not. The other
subsystems' routes (`/rigol`, `/cameras`, `/scope`, `/slow`) and the slow-control Pi
remain unauthenticated.

## Run lists (secondary)

For a scripted sequence you ask for, e.g. "five bursts a minute apart": a JSON list of
`set` / `settle` / `wait` / `shot` / `snapshot` / `note` steps. It runs only after you
approve it on the tab's **Run lists** view (or during a time-limited hand-over).
Nebulizing obeys the burst rules:
- a run list may nebulize at most `bench.budget_s` in total;
- each nebulizing shot runs only if the rig is READY at that moment;
- for a run list from the AI, AI bursts must also be armed, and the shot spends that
  budget. Hand-over approves an AI run list but does not arm its nebulizing.
Every step stays inside `experiment.json`'s limits: the gradient setpoints'
min/max/max_step, zone setpoints 162–180 K (above xenon's triple point), and gradient
mode only. Validation replays the trajectory from the live readbacks at submit, again
at approval, and again as each step runs. A failed step stops the run; abort stops it
at once; the nebulizer goes off either way; a panel restart never resumes one. Bursts,
watches and run lists share one lock, so they never collide. `runs.py` has the full
step reference.

## HTTP API (`/experiment`)

Bench: `GET /api/readiness`, `GET /api/operator` (is this browser's key valid),
`GET|POST /api/access` (the AI-access button; `GET` also says whether the AI may burst
now and why), `GET /api/live`, `GET /api/glance.jpg`, `POST /api/finish`,
`GET|POST /api/monitor`, `POST /api/monitor/stop`, `GET|POST /api/arm`, `POST /api/burst`, `POST /api/watch`, `POST /api/stop`,
`GET|POST /api/journal`, `GET /api/obs/{id}`, `/api/obs/{id}/files/{path}`,
`/api/obs/{id}/filmstrip`. Status: `GET /api/state`, `/api/manifest`, `/api/history`,
`/api/look/{role}`. Run lists: `POST /api/validate`, `GET|POST /api/runs`,
`GET /api/runs/{id}`, `POST /api/runs/{id}/approve|reject|abort`, `GET|POST /api/handover`.
The docstring of `experiment.py` has the details.

## Without hardware

```bash
python -m xsphere_daq.panel sim sim:2 sim:3 sim:4 --port 8034 --rigol sim --scope off \
    --slow sim --roles closeup=sim,wide=sim-2,topdown=sim-3,scatter=sim-4
```

(`daq-sim-ai` in `.claude/launch.json`.) The simulated cryostat settles in seconds, and
everything goes to `runs-sim/`, never into the real `runs/`.
