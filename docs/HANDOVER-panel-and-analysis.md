# Handover — tabbed DAQ panel + droplet analysis

*2026-08-02. Written by the session that built these; read this before touching
`xsphere_daq/` or `xsphere-camera-dock/analysis/`.*

## TL;DR

Two things landed, in two repos:

1. **`xsphere_daq.panel` is now a tabbed shell**, not a link page. One process
   serves the shell at `/`, the camera dock at `/cameras`, and a new droplet
   analysis app at `/analysis`.
2. **`xsphere-camera-dock/analysis/droplab/`** is a new browser app that runs the
   lab's [count-droplets](https://github.com/Moore-Lab/count-droplets) pipeline
   over the dock's recordings — so a recording can be analyzed while the rig
   keeps recording.

Run the whole thing the way you always did:

```bash
python -m xsphere_daq.panel zelux --host 0.0.0.0 --port 8000   # or launch_dock.bat
python -m xsphere_daq.panel sim sim:2 basler --port 8030       # hardware-free
```

The dock's standalone eval server (`python -m camera_dock.webapp …`) is
untouched and still works.

## What the shell does

Tab bar across the top, always visible:

| Tab | Content |
|-----|---------|
| ⌂ Home | camera grid — live thumbnails, connect/disconnect, open, pop out |
| *camera* | the dock's own `/cam/{name}` page in an iframe |
| Analysis | droplab in an iframe |

- A camera tab is **created when that camera connects** and closed when it
  disconnects; closing one by hand suppresses it until the camera reconnects.
- Panes are iframes created lazily and then **kept in the DOM**, so switching
  tabs preserves subsystem state.
- **Only the visible pane streams.** Hiding a pane suspends its MJPEG; showing
  it resumes. With N cameras you pay for one stream set, not N.
- Any tab **pops out** into its own window (⧉). The pane becomes a placeholder
  with *focus window* / *bring back here*; a popped-out window is re-adopted if
  its tab closes and comes back, so a camera is never streamed twice.
- Hash routing: `#home`, `#analysis`, `#cam/<name>` — deep links survive reload.
- Home also carries an **all-camera timelapse** (added 2026-08-12, see below).

## File map

```
xsphere-daq/                          (parent repo)
  xsphere_daq/panel.py                shell routes + both mounts + lifecycle
  xsphere_daq/static/shell.{html,css,js}   the tab shell (vanilla JS, dock styling)
  launch_dock.bat                     wording only; same filename, same shortcut
  README.md                           "Running the fast-control panel" rewritten

xsphere-camera-dock/                  (submodule — otherwise untouched by this work)
  analysis/droplab/                   the analysis app (see its README)
  requirements.txt                    + scipy, matplotlib
```

Nothing under `camera_dock/` was modified. That was deliberate — you were editing
it in parallel.

## Contracts the shell leans on

These are load-bearing. If you change one, the shell degrades in the way noted.

| Thing | Where | If it changes |
|-------|-------|---------------|
| `resetStream()` as a top-level function in `cam.js` | dock | shell can't resume a suspended stream, so it **stops suspending** (guarded: `typeof w.resetStream !== "function"` → leave it alone). Streams keep running in hidden panes; nothing breaks. |
| `<img id="stream">` in `cam.html` | dock | same as above |
| `GET /cameras` list shape (`name, ok, error, model, serial, width, height, acquisition_fps, rec_state, timelapse_running`) | dock | Home grid and the whole tab lifecycle read this |
| Pages derive their API base from `window.location` (DESIGN.md §1) | dock + droplab | mounting under `/cameras` and `/analysis` breaks |
| `create_app(sessions, manage_lifecycle=False)`, `start_all`, `stop_all`, `CameraSession`, `make_camera` | dock | panel won't build — the documented parent contract, still honored |
| `app.state.shutdown_hooks` on the droplab app | droplab | panel can't clean it up: **Starlette does not run a mounted sub-app's lifespan** |
| `POST/GET /cam/{n}/timelapse/{start,stop,status}` and its `already_running` / `taken` / `missed` / `stale` / `next_in_s` / `dir` / `saved_size` fields | dock | Home's all-camera timelapse is a thin fan-out over these |
| `timeout_graceful_shutdown=5` in `panel.serve()` | parent | Ctrl+C hangs forever whenever a browser holds a stream (see below) |

Two non-obvious ones worth keeping:

- **Ctrl+C with a stream open.** uvicorn drains connections *before* running
  lifespan shutdown, and the MJPEG generator only ends when its camera goes
  away — which is what lifespan shutdown does. Without the timeout it deadlocks,
  and the second Ctrl+C force-exits, skipping `stop_all()` (no
  `camera.disconnect()`, no SDK dispose). Don't remove it.
- **The shell reaches into the camera iframe** (same origin) to suspend/resume
  the stream. That's the one place the shell knows anything about the dock's
  internals; it is fully guarded and documented in `shell.js`.

## Timelapse, all cameras (Home)

*Added 2026-08-12. Mostly `shell.html` / `shell.css` / `shell.js`; two small,
backwards-compatible additions to `camera_dock/webapp.py` (`scale` and
`resolution` on the timelapse) — see below. Those are the **only** dock changes
from this work. Called "stop-motion" for about an hour on 2026-08-12; the run
folder prefix moved `captures/stopmotion_*` → `captures/timelapse_*` with it, so
one earlier run still carries the old prefix.*

One rate, every connected camera, one run folder — for long unattended runs
(a frame a minute for a week). It is a **fan-out over the dock's existing
per-camera timelapse**, deliberately not a second capture path: that engine
already schedules against `t0 + k*interval` so cadence never drifts, samples the
acquisition engine's latest frame (costs the camera nothing, coexists with
streaming *and* with a normal recording), counts missed/stale ticks, and runs
server-side so closing the browser does not stop it.

The shell owns only what the dock has no concept of — that these N timelapses
are **one** acquisition sharing a rate and a folder
(`captures/timelapse_<stamp>/<camera>/`). That definition lives in
`localStorage` (`xsphere.acq.run`) so a reload can still describe and stop the
run; **live truth always comes from the poll**, never from that record.

Behaviours worth not regressing:

- **Rejoin, but only after a real dropout, and only for a run proved live.**
  A camera that goes `ok:false` *after this page has watched it capturing*
  (`acqSeen`) is remembered, and restarted into the same folder with the
  *remaining* duration when it returns. A timelapse the operator stopped by
  hand is left stopped — the shell does not fight the operator.
  Two guards make this safe for an indefinite run, and both are load-bearing:
  a restored `localStorage` record must be confirmed by the first poll
  (`acqAdopt` — if none of its cameras is actually capturing, the run is over
  and the record is retired), and the shutdown button clears the record. Without
  them, a Friday run + Monday reboot with one camera slow to enumerate had the
  shell "rejoining" it into the finished Friday folder, indefinitely, seconds
  after the operator reconnected it.
- **The card states the RUN's settings, not the page's defaults.** While
  capturing, the frozen controls and the frames/day hint are driven from
  `/timelapse/status` (`interval_s`/`fmt`/`scale`/`resolution`/`duration_s`), and
  the rate and folder fall back to the server's values when this browser holds
  no record. Otherwise a reload — or the control-room laptop — renders a
  confident, wrong "1440 frames/day" over a run that is really 17280.
  If cameras in one run disagree, the line says so instead of picking one.
- **A camera that fails at start stays in the run.** It keeps a visible row and
  is retried by the rejoin machinery, and the headline reads "capturing on N of
  M cameras" in red. The button says *all cameras*; a camera lost to a two-second
  race against the poll must not vanish from a multi-day dataset behind a 3.5 s
  toast.
- **`already_running` is reported, not absorbed.** A camera already running its
  own timelapse keeps its settings and folder and is excluded from the run,
  because folding it in would misreport its rate.
- **Frame-count planning is exact.** The dock fires at both `t=0` and
  `t=duration`, so 24 h at 1/min is 1441 frames, not 1440. That number sizes the
  disk; keep the `+1`.
- **The dock refuses to disconnect a camera mid-timelapse** (409 "stop the
  timelapse before disconnecting"). That guard is what stops a stray click from
  ending an overnight run; the Home card surfaces the message as-is.
- Start is disabled while any capture is running (a second run would scatter one
  acquisition across two folders at two rates), and the header pill shows the run
  from every pane — green, yielding to a real REC.

Not done, deliberately: no assembly of the stills into a video (they are the
timelapse source; droplab and `measure.html` both read folders of frames), and
no disk-space estimate — that needs a per-format byte size the camera list does
not carry, and a wrong number is worse than none.

### Saved-still scaling (the one dock change)

Reported as "the timelapse frames are much darker than the stream, the gain
must be different". It was not gain. The Zelux is a **10-bit sensor delivered in
a uint16 container**, and the two paths scaled it differently:

- stream → `_to_8bit(10)` = `f >> 2`, so 0–1023 fills 0–255;
- timelapse → `imaging.save_snapshot(frame.data, …)`, i.e. the raw array, so
  0–1023 sits in the bottom 1/64 of a 16-bit TIFF. Measured on the operator's
  own run: max 1022 of 65535. Every viewer renders that **~64× too dark**.

`Timelapse` now takes a `scale`, exposed as
`POST /cam/{n}/timelapse/start?scale=raw|view|align` and echoed in
`/timelapse/status` (`_scale_frame` in `webapp.py`):

| scale | what it writes | why |
|-------|----------------|-----|
| `raw` | native values, untouched | **the default — existing behaviour is unchanged**, so anything already reading these files still works |
| `view` | the session's own `to8(data)`, 8-bit | pixel-identical to the live stream by construction; half the file size |
| `align` | same bits shifted up to fill uint16 (10-bit → MSB-aligned) | full precision *and* correct brightness; exactly reversible with `>> 6` |

Only the Home card passes a scale, and it defaults to `view` — so the dock's own
per-camera timelapse behaves exactly as before unless asked otherwise. Measured
against the live stream on a 10-bit camera: `view` 2.37 %, `align` 2.50 %,
stream 2.54 %, `raw` 0.04 % (65× dark).

Worth considering next: the same raw-vs-view question applies to
`POST /cam/{n}/snapshot/save`, which still writes raw only — a single snapshot of
a 10-bit camera lands just as dark. Left alone here because nothing asked for it
and it is squarely your surface.

### Saved-still resolution (the other dock change)

`…/timelapse/start?resolution=full|half|quarter` (`_resize_frame`), so a run
that is only a *monitor* need not store sensor-resolution frames. Integer
downscale by 1/2/4 with `cv2.INTER_AREA` — pixel averaging, the correct filter
for shrinking; plain sampling would alias small features away. Applied **before**
the bit-depth scaling so the average is taken at full precision, and reported
back as `resolution` plus the real `saved_size` in `/timelapse/status` (the Home
card shows that, so "medium" reads as `720×540` rather than a word).

Default is `full`, so the dock's own timelapse is unchanged. Measured on a
1440×1080 10-bit camera, `scale=view`, tiff: full 566 kB, half (720×540) 95 kB
= 0.17×, quarter (360×270) 16 kB = 0.03×. Better than the ¼ and 1/16 the pixel
counts suggest, because a downscaled frame compresses better — but that gain is
scene-dependent (real sensor noise compresses worse than the sim's synthetic
scene), so size the disk from the pixel ratios, not those numbers.

## droplab in one paragraph

Detection is a **native port** of `analyze_droplets.py` (in `detect.py` +
`store.py`) because the web UI needs per-frame preview, progress and cancel;
its outputs are byte-compatible with upstream. Tracking, distributions,
track-analysis and longitudinal call the **vendored lab scripts verbatim**
(`analysis/droplab/vendor/`, pinned at commit `43e0d998`) through
`vendor_api.py`. Outputs land in `analysis/{data,logs,plots}/` in exactly the
count-droplets layout, so upstream scripts can be pointed at `analysis/` as
their project root. See `analysis/droplab/README.md` for the UI walkthrough.

Keep these two properties: `vendor_api` is imported **lazily** (matplotlib +
scipy cost ~130 MB and would tax every panel launch), and all pyplot use is
behind `_MPL_LOCK` (the job pool has 2 workers and pyplot is global state).

## Next steps / integration points

1. ~~**Wire your calibration into droplab.**~~ **Done 2026-08-02.**
   `video.sidecar_pixels_per_um()` implements `pixels_per_um = 1 / (um_per_px *
   binning[0])` — `um_per_px` is per **sensor** pixel, droplab measures **image**
   pixels, ROI is a crop and does not enter. `probe()` returns it, `video_info()`
   prefers it over the `0.1878` default, and the lab page labels which one it
   used (green = this recording's calibration, amber = borrowed default) so a
   constant from another rig can never masquerade as a measurement. **The binning
   convention was still your call and is now assumed** — only `binning[0]` is
   used; if bx and by can ever differ on your hardware, that assumption needs
   revisiting.
2. **Decide what `measure.html` and droplab's lab page each own.** Both now open
   a recording in the browser. Obvious split: offline-measure keeps
   annotation/measurement, droplab keeps detection/statistics — and the lab page
   could reuse `measure.js` rather than growing its own tools.
3. **Analysis tab could go beyond one recording** — batch/compare across runs is
   the natural next feature, and the longitudinal stage is already there.
4. **More subsystems** mount the same way: `app.mount("/x", sub_app)` in
   `panel.py` plus a tile in `shell.html`; the tab machinery is generic.

## Status

Verified live against a running panel (sim cameras + a real Zelux recording):
home grid connect/disconnect, tab auto-create on connect and auto-close on
disconnect, hand-close suppression, deep links, pop-out and bring-back, the
one-live-stream-set invariant with two cameras, droplab fully functional under
the `/analysis` mount (frame previews, ROI, detection, tracking, distributions,
track analysis, longitudinal, plots), and graceful shutdown with a stream open.

Both pieces went through an adversarial multi-agent review (17 real defects in
droplab, 9 in the shell) — all confirmed findings are fixed and re-verified.
Known limitation: pop-out can't be exercised inside the Claude Code browser
pane (it redirects `window.open` into the current tab); it works in a real
browser, and its state machine was verified with a stubbed window.

Ports in dev: dock 8000/8010, droplab standalone 8020, panel 8030
(`.claude/launch.json` in the dock repo has entries for all of them). The panel
and a standalone dock both want 8000 — don't run both.
