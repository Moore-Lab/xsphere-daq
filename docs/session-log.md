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
- `xsphere-camera-dock/basler-acA1440/docs/session-log.md`
- `xsphere-camera-dock/zelux-cs165mu/docs/session-log.md`

Newest entries first. Keep entries short and factual; convert relative dates to absolute.
See the [README](../README.md) for project vision.

---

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
