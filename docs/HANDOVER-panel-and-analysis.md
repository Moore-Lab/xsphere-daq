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
