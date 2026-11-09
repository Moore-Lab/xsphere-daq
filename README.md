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
| `xsphere-rigol-dg822` | Rigol DG822 signal generator: waveforms, arbitrary synthesis, outputs | [Moore-Lab/RIGOLDG822_controller](https://github.com/Moore-Lab/RIGOLDG822_controller) |
| `picoscope-4824a` | PicoScope 4824A oscilloscope: triggered scope view, usphere-format DAQ runs, streaming, capture to HDF5 | [Moore-Lab/picoscope-4824a](https://github.com/Moore-Lab/picoscope-4824a) |
| `thorlabs-mc2000b` | Thorlabs MC2000B optical chopper: driver, simulator, CLI and page | [Moore-Lab/thorlabs-mc2000b](https://github.com/Moore-Lab/thorlabs-mc2000b) |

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
python -m xsphere_daq.panel sim --rigol sim --scope sim --chopper sim   # every subsystem simulated
```

Each instrument subsystem takes `auto` (find one at startup, the default), `sim`, `off`,
or an address — a VISA resource for `--rigol`, a unit serial for `--scope`, a COM port for
`--chopper`. One that does
not answer still gets a pane, marked unavailable; it never stops the panel starting.

Open `http://<host>:8000/`. `--host 0.0.0.0` exposes it for remote operation.
On Windows, `launch_daq.bat` (or the **xSphere DAQ** desktop shortcut) does the same
and opens a browser once the panel answers. It is the single entry point: starting the
DAQ starts the camera dock inside it. The dock's own `launch_dock.bat` still exists in
the submodule for standalone camera work — don't run both, they share port 8000.

The panel is a **tabbed shell** over every subsystem, all in one process:

| Tab | Mounted at | What it is |
|-----|-----------|------------|
| Home | `/` | camera grid — live thumbnails, connect / disconnect, open, pop out — plus **all-camera timelapse** |
| Dashboard | `/static/dashboard.html` (alias `/dashboard`) | the running view: **every camera, plus compact controls for the nebulizer (DG822 CH1), the PicoScope and slow control**, packed to fit the window (see below) |
| *camera* | `/cameras/cam/<name>` | full camera control: exposure / gain / ROI / auto-exposure, recording, timelapse, presets |
| Analysis | `/analysis` | droplet analysis over the dock's recordings (detect · track · distributions · longitudinal) |
| Rigol DG822 | `/rigol` | signal generator: per-channel waveform, frequency, amplitude, arbitrary waveforms, output enable |
| PicoScope 4824A | `/scope` | oscilloscope: a bench-scope view with auto / normal / single triggering and draggable level; a DAQ mode recording [usphere-DAQ](https://github.com/Moore-Lab/usphere-DAQ)-format HDF5 runs with waveform and ASD after each acquisition; a viewer for those files; and a streaming view with a live min/max envelope |
| Chopper MC2000B | `/chopper` | the optical chopper: run / stop, frequency and phase, reference mode (its own synthesizer, or locked to **generator CH2**, which this tab sets up as a 0-5 V square into High-Z), what each ring of the blade chops at, and REF OUT, which goes to scope input E |
| Experiment | `/experiment` | whether the rig is **ready to nebulize** (liquid xenon possible, readings believable, your thresholds met), the cube's saturation picture from slow control, and a **journal** of nebulizer bursts: each captured on every camera, filed with its conditions and mist timings. The AI fires bursts too, only when ready and while you have armed it. Also run lists, for scripted sequences you approve. See [the Experiment tab and the AI](docs/experiment-runs.md) |

A left rail lists the configured camera roster (a camera that drops keeps its
place and its pane rather than vanishing), plus every mounted subsystem. Panes
keep their state while you switch between them, any pane can be popped out into
its own window, and only the visible pane streams video — so a multi-camera rig
costs one stream, not N. Future fast-control subsystems mount alongside.

**Dashboard.** The full pages are for setting a subsystem up. The dashboard is for
running the experiment: every camera and the controls used while running, in one
window with no dead space. Cameras are packed in justified rows: tiles in a row share a
height and take widths from their own aspect ratio, so a camera rotated to portrait
sits beside landscape ones without letterbox bars. The width the cameras cannot use
goes to the controls column. When the cameras are width-limited, the controls move
to a band underneath instead. Hover a tile for exposure, gain and the camera's other
controls, plus auto-exposure and snapshot; ⚙ keeps them open. ● rec records with no
limit, ↗ opens the camera's full page, and double-click fills the screen with one
camera (Esc returns).

The side column holds compact cards:
- **Generator CH1** (the nebulizer): waveform, frequency (arithmetic accepted, as on
  the generator page), amplitude, offset, phase and output on/off. Enter applies one
  field and *apply* sends the whole card. CH2 is the chopper's reference (below).
- **Chopper**: run / stop, its frequency, the reference mode, REF OUT, and — in an
  external mode — generator CH2 as the reference it locks to. The reference mode
  changes only with the blade stopped (the MC2000B's rule); the rest is on its page.
- **PicoScope DAQ**: runs of N acquisitions of 2^N samples, written as
  usphere-format HDF5 files, a new folder per run. Set the rate, the length, how
  many acquisitions (0 = until stopped), the root name, an optional trigger, and
  which inputs to record at what range: all eight inputs side by side, each its
  letter (on / off), its range and its last rms. Before a run it shows the real rate,
  length, file size, total time and free disk. During a run it shows progress,
  and the last acquisition's amplitude spectrum with the run's average dashed
  over it. Stop finishes the acquisition in progress. Settings are remembered
  per browser. The bench scope, streaming and the file viewer stay on the scope
  page, and the card says when that page has the scope.
- **Pressures**: the five gauges, read only, each with a last-hour sparkline
  (log scale for the vacuum gauges). Xe cube, primary bottle and backup bottle
  are Setra manometers; gas-handling and outer vacuum are PenningVAC gauges.
- **Slow control**: four cards through the panel's proxy to the Pi (`/slow`, see
  `xsphere_daq/slowpanel.py`).
  - **Temperature**: PV, SET and output per zone, with a last-hour plot of PV
    (solid) and setpoint (dashed). Type a setpoint or PV expression (`165`,
    `rtd3+3`, `rtd2`) and press Enter. In gradient mode, a gradient change
    overwrites zone setpoints. **defaults** (click twice) puts the PV sources
    back to the wiring: top rtd3, bottom rtd2, nozzle rtd1.
  - **Gas valves**: the pneumatic valves, open and close behind the Pi's own
    lock (enable / disable).
  - **LN₂ valves**: open and close, plus the PLC autofill arming (AO / AC).
  - **Chamber turbo**: the GHS pump, on / off / release behind its lock, with a
    last-hour plot of its rotor frequency.

  Under each valve, a strip shows when it was open over the last hour.

  The locks stay on the Pi, so a valve or the pump moves only while that control
  is enabled, whoever asks. Only these controls can be written through `/slow`.
  PID gains, interlocks, trackers, the heater supply and the sequencer stay on the
  Pi's own page.

  Every last-hour plot sits in the same place: the cards stack in one column
  and each plot takes the right-hand third of its row, with the same time ticks
  on every plot. So the pressures, zones, valves and turbo read against one time
  base down the column, and the cards with plots come one after another under
  CH1 and the DAQ. In a narrow column each plot drops to a full-width line under
  its row, still lined up.

  The last-hour plots come from the panel's own record: it samples these
  readings every 5 s from slow control and keeps 2 h in memory, so it starts
  empty after a restart. The long record is InfluxDB on the Pi, which Grafana
  plots. Each card's ↗ opens its Grafana panel. Grafana can't be framed inside
  the dashboard as it is set up: it requires a login and sends
  `X-Frame-Options: deny`. InfluxDB itself is only reachable inside the Pi's
  Docker network.

**arrange** hides and
reorders tiles, saved per browser. For a whole monitor, pop it out (⧉ on its rail
row) and press F11. Browsers allow six open connections to the panel, and each live
camera holds one. The dashboard therefore does not stream a camera that is already
popped out on its own, but don't keep other separately opened camera pages open
beside it.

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

Use the button for the instruments' sake too. Shutdown switches the generator outputs
**off** — an output left driving the experiment with nothing left to stop it is a hazard —
and releases the PicoScope driver cleanly, which matters because a process killed
mid-transfer can leave the scope held until it is physically unplugged. It also **stops
the chopper's blade** (its settings stay on the chopper): CH2, its reference, has just
been switched off, and a spinning blade with nothing watching it is a hazard of its own.

**Generator CH2 is cabled to the chopper's EXT REF IN** (TTL 0-5 V into 200 Ω; over- or
under-voltage damages it), so the panel reserves CH2 to 0-5 V into High-Z: the
generator page cannot switch CH2 on, or change its levels while it is on, outside that,
and the panel switches it off if it ever finds it there. The generator's default — a sine
about 0 V — is refused. REF OUT goes to scope input E: record it on **±10 V**, DC.

## The Experiment tab, and the AI at the bench

The **Experiment** tab is where the experiment is run rather than set up. It shows the
cube's saturation picture: pressure, dew point, and how far each wall sits above it.
That comes from the slow control system, read over its own web API (`--slow`, default
`http://xbox-pi:8088`; it stays a separate system). Below it is a **journal** of
nebulizer bursts. Each burst is captured on every camera, filed with the conditions
it was taken at, and reduced to how long the mist lived (`t_decay_1e`, `t_clear`,
*persisting*), with contact sheets.

An AI joins as an extra pair of eyes, through an MCP server (`xsphere_daq/agent_mcp.py`,
registered for Claude Code by the repo's `.mcp.json`). You run the experiment and its
procedures. The AI fires a short burst, watches the mist, says what it sees, and asks
to see it again. It can nebulize only when the panel judges the rig **ready** and you
have **armed** it, within the per-burst maximum and total budget you choose.
- **Ready** means liquid xenon is physically possible, the readings are believable
  (interlock placeholders and stuck sensors are flagged), and your thresholds in
  `experiment.json` → `readiness` are met. Until you fill those in, the AI cannot burst.
- **Arming**, approvals and your own bursts need the **operator key**, kept in
  `%USERPROFILE%\.xsphere\operator.key` (made on the panel's first start; the console
  names the file but never shows the key).

The AI writes its readings into the journal next to the bursts, so there is nothing to
export afterwards. Scripted *run lists* also exist, for sequences you ask for, and run
only once you approve them. Details: [docs/experiment-runs.md](docs/experiment-runs.md).

## Tests

```bash
python -m pytest tests/ -q                       # the panel's own seam
python -m pytest picoscope-4824a/tests/ -q       # the scope: parity, triggering, capture
python -m pytest thorlabs-mc2000b/tests/ -q      # the chopper: protocol, simulator, driver, page
```

Both are hardware-free: they run against simulators, so they are safe to run while the
rig is live.

One test is not, and is skipped unless asked for: a **hardware loopback** that drives the
DG822 and reads the result on the 4824A through the running panel — frequency, amplitude,
SNR, distortion, linearity, bandwidth and on/off control. **It now refuses to run on this
rig's wiring**: generator CH2 and scope input E belong to the chopper, and its ±5 V sines
would damage the chopper's input. To run it, unplug the chopper's EXT REF IN from CH2,
cable CH2 to a free scope input other than E, and say so (`XSPHERE_LOOP_REWIRED=1`, with
the channels named; the test's docstring has the details):

```powershell
$env:XSPHERE_HW_LOOPBACK = "1"
python -m pytest tests/test_hw_loopback.py -v -rs   # ~50 s
```

It restores everything it touches and asserts the other generator channel was never
touched. `XSPHERE_LOOP_RIGOL_CH`, `XSPHERE_LOOP_SCOPE_CH` and `XSPHERE_PANEL_URL` change
the wiring and the panel it talks to. If it fails, the first test's message names the
input the tone actually arrived on — that is how an unseated BNC was found.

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
settings presets. Two older Thorlabs DCx (IDS uEye hardware, driver token `ids`) run on
the rig beside the three Zelux. A Hayear (ToupTek-OEM) camera driver is scaffolded,
pending hardware.

Beyond cameras, three instrument subsystems are mounted in the panel: the **Rigol DG822**
signal generator, the **Thorlabs MC2000B** optical chopper (added 11-02; read-only on the
chopper on COM9 so far, everything else on its simulator), and the **PicoScope 4824A**
oscilloscope (a triggered bench-scope view,
streaming with a live min/max envelope, and DAQ runs written in the usphere-DAQ file
format, interchangeable with the ones the NI card writes). Both have simulators, so the
whole panel runs end to end with no hardware attached. On the rig, the panel opens the
physical 4824A, and its block capture and triggering have been run against it; the
triggered-sweep view itself has so far run only on the simulator.

Development is tracked per repo in `docs/session-log.md` (this repo's:
[`docs/session-log.md`](docs/session-log.md)) — write to the log of the repo being
modified.
