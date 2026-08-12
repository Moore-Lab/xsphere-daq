# xsphere-daq

The **fast control system** for the xsphere experiment — data acquisition and real-time
control. **Cameras are the starting point**; further fast-control subsystems will follow
under this repo.

This is distinct from the experiment's **slow control** system, which is a separate
project ([xsphere-slow-control](https://github.com/Moore-Lab/xsphere-slow-control)) — the
two are independent and are **not** integrated.

The long-term vision is a single control surface for the fast-control subsystems —
preferably a **web app**, so the rig can be driven and monitored remotely (e.g. camera
feeds streaming into an embedded window). Subsystems are organized as git submodules so
each can be developed and tested independently before being composed here.

## Submodules

| Path | Purpose | Repo |
|------|---------|------|
| `xsphere-camera-dock` | Connect to and combine the experiment's cameras | [Moore-Lab/xsphere-camera-dock](https://github.com/Moore-Lab/xsphere-camera-dock) |

The camera dock in turn nests one submodule per camera brand
(`basler-acA1440`, `zelux-cs165mu`), each an independent driver/API + test GUI.

## Cloning

```bash
git clone --recurse-submodules https://github.com/Moore-Lab/xsphere-daq.git
# or, after a plain clone:
git submodule update --init --recursive
```

## Running the fast-control panel

```bash
pip install -r requirements.txt          # + each camera SDK (see submodule READMEs)
python -m xsphere_daq.panel zelux --host 0.0.0.0 --port 8000
python -m xsphere_daq.panel sim --port 8000        # hardware-free smoke test
```

Open `http://<host>:8000/`. `--host 0.0.0.0` exposes it for remote operation.
On Windows, `launch_daq.bat` (or the **xSphere DAQ** desktop shortcut) does the same
and opens a browser once the panel answers. It is the single entry point: starting the
DAQ starts the camera dock inside it. The dock's own `launch_dock.bat` still exists in
the submodule for standalone camera work — don't run both, they share port 8000.

The panel is a **tabbed shell** over every subsystem, all in one process:

| Tab | Mounted at | What it is |
|-----|-----------|------------|
| Home | `/` | camera grid — live thumbnails, connect / disconnect, open, pop out — plus **all-camera timelapse** |
| *camera* | `/cameras/cam/<name>` | full camera control: exposure / gain / ROI / auto-exposure, recording, timelapse, presets |
| Analysis | `/analysis` | droplet analysis over the dock's recordings (detect · track · distributions · longitudinal) |

A left rail lists the configured camera roster (a camera that drops keeps its
place and its pane rather than vanishing), plus every mounted subsystem. Panes
keep their state while you switch between them, any pane can be popped out into
its own window, and only the visible pane streams video — so a multi-camera rig
costs one stream, not N. Future fast-control subsystems mount alongside.

**Long acquisitions.** Home's *timelapse* card captures one frame
from **every connected camera at one shared rate** — a frame a minute for a week,
say — into a single run folder,
`xsphere-camera-dock/captures/timelapse_<time>/<camera>/`. Set the rate ("one
frame every 1 minute"), optionally a duration (blank = until stopped), press
start. It reports the resulting cadence up front (1 frame/min = 1441 frames/day
per camera) so the disk can be sized before the run, and it costs the cameras
nothing extra: each frame is sampled from the live stream, so recording and
streaming carry on alongside. Saved frames match the live view by default —
a 10-bit sensor written raw into a 16-bit file looks ~64× too dark, so choose
*as shown live* (8-bit) or *full depth* (16-bit, brightness-corrected and
losslessly reversible) rather than *raw sensor values*. Resolution is a choice
too — *high* keeps sensor resolution, *medium* and *low* halve and quarter each
side (a quarter and a sixteenth of the pixels) for runs that only need to be
watched, not analyzed. The run lives on the server — closing the browser
does not stop it — and a camera that drops out rejoins the same folder when it
comes back.

**Stopping it:** use the rail's **shut down** button. That finishes any recording
in progress — encoding the file — before releasing the cameras. Ctrl+C in the
server window is an *instant kill*: the rig always comes down promptly, but a
recording in progress is discarded (it says so, loudly, naming the frame count).

## Direction

1. **Cameras first** — get each camera working in isolation (driver + test GUI), then
   combine their feeds in `xsphere-camera-dock`. Priority features: frame rate, exposure,
   snapshots, recording.
2. **Centralize** — promote the dock into the top-level DAQ control panel.
3. **Remote** — expose everything as a web app for remote operation and monitoring.

## Status

Camera fast-control is well underway. Both cameras (`basler-acA1440`, `zelux-cs165mu`)
have hardware-validated drivers behind a shared `CameraBase` interface, with a shared
acquisition engine + hybrid recorder (records at full data rate) and per-camera test
GUIs. The dock web app (`camera_dock.webapp`) streams and controls **multiple cameras**
at once — live exposure/gain/ROI/auto-exposure, timestamped recording, and reproducible
settings presets. A Hayear (ToupTek-OEM) camera driver is scaffolded, pending hardware.

Development is tracked per repo in `docs/session-log.md` (this repo's:
[`docs/session-log.md`](docs/session-log.md)) — write to the log of the repo being
modified.
