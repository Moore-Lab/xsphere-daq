# xsphere-daq

The **fast control system** for the xsphere experiment: data acquisition and real-time
control for droplets of liquid xenon and krypton levitated in a magnetic trap. It is one
**web app** ("the panel") that runs the cameras, generators, oscilloscope, laser, mirror and
gas analyzer from a browser, together with the models of the rig (gas handling, cryostat,
trap) and the tools an AI uses at the bench.

The experiment's **slow control** (cryostat, valves, pumps, pressure gauges) is a separate
project, [xsphere-slow-control](https://github.com/Moore-Lab/xsphere-slow-control), running on
a Raspberry Pi. The panel reads it over its web API and can write a short list of controls
through it, always behind the Pi's own locks. The panel also runs without it.

Each instrument is its own repository, included here as a git submodule, so it can be
developed, tested and reused on its own.

## Submodules

| Path | Purpose | Repo |
|------|---------|------|
| `xsphere-camera-dock` | Connect to and combine the experiment's cameras | [Moore-Lab/xsphere-camera-dock](https://github.com/Moore-Lab/xsphere-camera-dock) |
| `xsphere-rigol-dg822` | Rigol DG822 signal generator: waveforms, arbitrary synthesis, outputs | [Moore-Lab/RIGOLDG822_controller](https://github.com/Moore-Lab/RIGOLDG822_controller) |
| `picoscope-4824a` | PicoScope 4824A oscilloscope: triggered scope view, usphere-format DAQ runs, streaming, capture to HDF5 | [Moore-Lab/picoscope-4824a](https://github.com/Moore-Lab/picoscope-4824a) |
| `thorlabs-mc2000b` | Thorlabs MC2000B optical chopper: driver, simulator, CLI and page | [Moore-Lab/thorlabs-mc2000b](https://github.com/Moore-Lab/thorlabs-mc2000b) |
| `xsphere-rigol-dg1022z` | Rigol DG1022Z generator: arbitrary waveforms, and the laser's current modulation | [Moore-Lab/xsphere-rigol-dg1022z](https://github.com/Moore-Lab/xsphere-rigol-dg1022z) |
| `thorlabs-kpa101` | Thorlabs KPA101 K-Cube beam position aligners (quadrant photodiodes) | [Moore-Lab/thorlabs-kpa101](https://github.com/Moore-Lab/thorlabs-kpa101) |
| `thorlabs-kdc101` | Thorlabs KDC101 K-Cube servo: the motorized waveplate that sets the IR power | [Moore-Lab/thorlabs-kdc101](https://github.com/Moore-Lab/thorlabs-kdc101) |
| `thorlabs-mdt693a` | Thorlabs MDT693A piezo controller: the tip-tilt mirror's DC levels | [Moore-Lab/thorlabs-mdt693a](https://github.com/Moore-Lab/thorlabs-mdt693a) |
| `pololu-a4988` | Lens Z stage: two steppers on Pololu A4988 drivers and an Arduino Mega, firmware included | [Moore-Lab/pololu-a4988](https://github.com/Moore-Lab/pololu-a4988) |
| `flow-suite` | Gas systems as text netlists: the P&ID drawing, rule checks, and the simulator behind the Gas handling page (private repo) | [eldarro/flow-suite](https://github.com/eldarro/flow-suite) |
| `optics-suite` | Optical tables as text netlists: symbols, rule checks, the power on every beam, the push on a small sphere, and the interactive drawing behind the Optics page (private repo) | [eldarro/optics-suite](https://github.com/eldarro/optics-suite) |
| `thermal-suite` | Cryostats as thermal networks from the CAD, without FEA: the solver, the fit, the live model and the page behind the Thermal page, with this cryostat as its first project (private repo) | [eldarro/thermal-suite](https://github.com/eldarro/thermal-suite) |
| `magnetism-suite` | Magnetic fields of dipoles, magnets and saturating iron, and what a levitated drop does in them; the 3D page for arranging dipoles; the calculation behind the trap model (private repo) | [eldarro/magnetism-suite](https://github.com/eldarro/magnetism-suite) |
| `srs-rga` | SRS RGA200 residual gas analyzer: driver, simulator, scans, leak check and page | [Moore-Lab/srs-rga](https://github.com/Moore-Lab/srs-rga) |

The camera dock in turn nests one submodule per camera brand
(`basler-acA1440`, `zelux-cs165mu`), each an independent driver/API + test GUI.

## Cloning

```bash
git clone --recurse-submodules https://github.com/Moore-Lab/xsphere-daq.git
# or, after a plain clone:
git submodule update --init --recursive
# the suites are private and skipped above (their pages then say so); with access to them:
git submodule update --init --checkout flow-suite optics-suite thermal-suite magnetism-suite
```

## Running the fast-control panel

```bash
pip install -r requirements.txt          # + each camera SDK (see submodule READMEs)
python -m xsphere_daq.panel zelux --host 0.0.0.0 --port 8000

# everything simulated: no hardware is opened, no slow control is needed
python -m xsphere_daq.panel sim --rigol sim --scope sim --chopper sim --laser sim --wfg sim \
    --kcube sim --tiptilt sim --waveplate sim --lens sim --rga sim --slow sim
```

`requirements.txt` covers the panel, the cameras, the DG822, the PicoScope and the chopper.
The other instruments need `pyvisa` (DG1022Z, MDT693A) and `ftd2xx` (the K-Cubes);
`thermal` and `trapmodel` need `scipy` (`numba` makes the trap model faster), and rebuilding
the CAD meshes needs OpenCascade's Python bindings (`OCP`). A page whose package is missing
still loads and says what it needs.

**Subsystem options.** Each takes `auto`, `sim`, `off`, or an address (a VISA resource, a
serial, or a COM port). An instrument that does not answer still gets its page, marked
unavailable; it never stops the panel starting. `python -m xsphere_daq.panel --help` has the
details.

| Option | Instrument | Default |
|--------|-----------|---------|
| `--rigol` | DG822 generator (the nebulizer on CH1, the chopper's reference on CH2) | `auto` |
| `--scope` | PicoScope 4824A | `auto` |
| `--chopper` | MC2000B chopper | `auto` |
| `--wfg` | DG1022Z generator (the laser's current modulation on CH1) | **`off`** |
| `--laser` | the older DG822 route to the laser's current modulation | **`off`** |
| `--kcube` | KPA101 beam position aligners | `auto` |
| `--tiptilt` | tip-tilt mirror: MDT693A and a second DG822 | `auto` |
| `--waveplate` | IR waveplate on the KDC101 | `auto` |
| `--lens` | lens Z stage | `auto` |
| `--rga` | RGA200 | `auto` |
| `--slow` | slow control's web API | `auto` |
| `--instrument` | Instrument On/Off with accounts | `auto` |

The two laser options default to `off` because they command the laser's pump current and must
be asked for. `--roster FILE` keeps the camera list in a file, `--roles` points the
experiment's camera roles at other cameras, and `--stream-ports` adds ports for camera
streams (below).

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
| Laser power | `/laserpower` | the laser's pump current and the IR waveplate together, with the IR power they give |
| Waveplate KDC101 | `/laserpower/waveplate` | the waveplate's rotation mount on its own. Nothing turns it except a command; **homing sweeps through full power** |
| Waveforms DG1022Z | `/wfg` | DC, sine, Dirac combs and band-limited noise on the DG1022Z; CH1 is the laser's current modulation |
| AWG noise | `/awgnoise` | build band-limited white noise, look at it, and upload it to a generator channel |
| Tip-tilt & lens | `/tiptilt` | the mirror that steers the IR beam (DC levels and X/Y/Z modulation) and the lens Z stage (API at `/lens`) |
| Rigol DG822 #2, Piezo MDT693A | `/rigol2`, `/piezo` | the tip-tilt mirror's generator and piezo controller on their own pages |
| K-Cube KPA101 | `/kcube` | the quadrant photodiodes' position aligners, one card per cube |
| Experiment | `/experiment` | whether the rig is **ready to nebulize** (liquid xenon possible, readings believable, your thresholds met), the cube's saturation picture from slow control, and a **journal** of nebulizer bursts: each captured on every camera, filed with its conditions and mist timings. The AI fires bursts too, only when the rig is ready and the instrument is on. Also run lists, for scripted sequences you approve. See [the Experiment tab and the AI](docs/experiment-runs.md) |
| Timelapse & archive | from the rail | one frame from every camera at a shared rate, and the always-on 1 Hz camera archive |
| Gas handling | `/gasnet` | the P&ID with the rig's live states on it, and a demo that simulates where the gas goes when a valve, pump or LN₂ changes. See [docs/gasnet.md](docs/gasnet.md) |
| Thermal | `/thermal` | the cryostat's thermal model on its CAD: live temperatures, predictions and a demo. See [docs/thermal.md](docs/thermal.md) |
| Optics | `/optics` | the laser table drawn from its netlist: what the laser, waveplate, mirror and QPDs read against what the settings should give, and a demo of the light and the push on a droplet. See [docs/optics.md](docs/optics.md) |
| *trap model* | `/trap` (no rail entry) | the magnetic trap's dipole model: where a xenon drop of a given size rests and its three frequencies, or the size from measured frequencies. `/trap/builder` is the trap in 3D, its tips to be moved by hand. See [docs/trapmodel.md](docs/trapmodel.md) |
| RGA200 | `/rga` | residual gas analyzer: scans, trends, single masses and a leak check, interlocked on the gas-handling vacuum gauge |
| Instrument On/Off | `/instrument` | accounts, sign-in, and the switch and tick boxes that decide what the AI may change. See [docs/instrument.md](docs/instrument.md) |

Two more pieces have no page of their own: `/acquire` ("record all": every camera and the
PicoScope into one named folder, from the dashboard) and `/controls` (one holder of the
experiment's controls at a time, so an AI and a person never drive at once).

A left rail lists the configured camera roster (a camera that drops keeps its
place and its pane rather than vanishing), plus every mounted subsystem. Panes
keep their state while you switch between them, any pane can be popped out into
its own window, and only the visible pane streams video — so a multi-camera rig
costs one stream, not N.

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
row) and press F11. Browsers allow six open connections per host and port, and each live
camera holds one, so six streams would block the rest of the page. When the panel listens
beyond this PC it therefore also serves on the next eight ports (8001-8008), and the page
spreads the streams over them; `--stream-ports` changes that.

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

Use the button for the instruments' sake too. What shutdown does to each:

| Instrument | At shutdown |
|------------|-------------|
| Nebulizer generator (`--rigol`) | both outputs switched **off** |
| **Laser current modulation** (`--wfg` CH1, `--laser`) | parked at **−10 V with the output still driving**. This is the opposite of the others on purpose: MOD IN adds to the laser's front-panel dial, so an output that *stops* leaves the dial's current and turns the laser **on**. The laser's own OFF button and interlock are the real off |
| Tip-tilt modulation | switched off; each piezo stays at its DC level |
| Chopper | blade stopped; its settings stay on the chopper |
| PicoScope | driver released cleanly: a process killed mid-transfer can leave the scope held until it is unplugged |
| RGA200 | the scan stops and the port is released; **the filament is left as it is** |
| Waveplate, lens stage, K-Cubes | released; nothing moves |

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
to see it again. It can nebulize only when the panel judges the rig **ready** and a
signed-in person has turned the **instrument on** with *Nebulizer bursts* ticked, within a
longest burst, a gap and a daily budget. Every other box on the Instrument page works the
same way: with the instrument off, or a box unticked, the AI can only look
([docs/instrument.md](docs/instrument.md)).
- **Ready** means liquid xenon is physically possible, the readings are believable
  (interlock placeholders and stuck sensors are flagged), and your thresholds in
  `experiment.json` → `readiness` are met. Until you fill those in, the AI cannot burst.
- **People** sign in on the Instrument page to drive by hand and to turn the instrument on.
  Making an account needs the **operator key**, kept in
  `%USERPROFILE%\.xsphere\operator.key` (made on the panel's first start; the console
  names the file but never shows the key). A browser that is not signed in can only look.
- With `--instrument off`, the older arming with the operator key applies instead.

Besides watching, the same server lets the AI ask the models what a change would do before
suggesting it: the gas handling, the cryostat and the trap.

The AI writes its readings into the journal next to the bursts, so there is nothing to
export afterwards. Scripted *run lists* also exist, for sequences you ask for, and run
only once you approve them. Details: [docs/experiment-runs.md](docs/experiment-runs.md).

## Tests

```bash
python -m pytest tests/ -q                       # the panel's own seam
python -m pytest picoscope-4824a/tests/ -q       # the scope: parity, triggering, capture
python -m pytest thorlabs-mc2000b/tests/ -q      # the chopper: protocol, simulator, driver, page
python -m pytest srs-rga/tests/ -q               # the RGA; the other submodules have a tests/ too
```

These are hardware-free: they run against simulators, so they are safe to run while the
rig is live. **Always name the `tests/` folder.** A bare `pytest` at the repo root also
collects `xsphere-rigol-dg822/tools/test_e2e.py`, which is a hardware script: it connects to
a DG822 and uploads a waveform.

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

## Where things are

| Path | What it holds |
|------|---------------|
| `xsphere_daq/panel.py` | the panel: command line, subsystems, startup and shutdown |
| `xsphere_daq/static/` | the shell, the dashboard and the pages that live here |
| `xsphere_daq/{experiment,bench,shot,runs,rig,saturation,readiness}.py` | the Experiment tab: readiness, bursts, the journal, run lists |
| `xsphere_daq/agent_mcp.py` | the AI's MCP server |
| `xsphere_daq/{instrument,accounts,notify,controls}.py` | who may change what: the On/Off switch, accounts, status emails, the controls lock |
| `xsphere_daq/{slowlink,slowpanel}.py` | reading slow control, and the short list of writes through it |
| `xsphere_daq/{laserpower,laserpanel,laser_link,tiptilt,lens,awgnoise,chopper_link,acquire}.py` | glue between the instrument submodules and the rig's wiring |
| `xsphere_daq/gasnet/` | the gas handling: flow-suite's simulator on this rig's netlist (`rigs/R3-xenon/`), with its live registers, actuators and page |
| `xsphere_daq/thermal/` | the Thermal page: thermal-suite's cryostat model on this panel's registers |
| `xsphere_daq/trapmodel/` | the magnetic trap as 1,940 point dipoles: magnetism-suite with this trap's fitted data, API and page |
| `xsphere_daq/optics/` | the laser table: optics-suite on this rig's netlist (`rig/`), with its calibration, live readings and page |
| `xsphere_daq/cad/` | the cryostat as built: the Fusion export plus a list of changes (command line only) |
| `xsphere_daq/{xecell,nebcheck,boiling}.py` | the xenon cell as one model, and scoring what a burst did |
| `xsphere_daq/{dropbox_sync,dropbox_app,archive_reduce,dataindex}.py` | backing up, thinning and indexing the recorded data |

**Written for one rig.** Before using this elsewhere, look at `launch_daq.bat` (camera
serials and instrument choices), `xsphere_daq/experiment.json` (camera roles, limits,
readiness thresholds), `xsphere_daq/cell_conditions.json` (the cell's measured numbers),
`gasnet/rigs/R3-xenon/` (the piping), and the default serials in the glue modules above.

**Not in this repo:** recorded data, the analysis scripts and reports (`runs/`, kept on the
rig PC; some documents point into it), the CAD files, and slow control.

## Documents

| Document | What it covers |
|----------|----------------|
| [system-model.md](docs/system-model.md) | the whole rig: thermal, gas, vacuum, registers, operating states. A snapshot, corrected as things change |
| [experiment-runs.md](docs/experiment-runs.md) | the Experiment tab, the journal and the AI at the bench |
| [instrument.md](docs/instrument.md) | Instrument On/Off, accounts, tick boxes, emails |
| [cell-model.md](docs/cell-model.md) | the physics of the xenon cell: films, the triple point, growing drops |
| [gasnet.md](docs/gasnet.md), [thermal.md](docs/thermal.md), [optics.md](docs/optics.md), [trapmodel.md](docs/trapmodel.md), [cad.md](docs/cad.md) | the models |
| [dropbox-backup.md](docs/dropbox-backup.md) | the hourly backup, and setting it up on another machine |
| [HANDOVER-panel-and-analysis.md](docs/HANDOVER-panel-and-analysis.md) | how the panel and the droplet analysis were first built (August) |
| [ai-handoff/](docs/ai-handoff/README.md) | what a new AI session needs to take over |
| [session-log.md](docs/session-log.md) | the running log, about 13,000 lines: search it rather than read it |

## Status

*As of 26 December 2026.* The panel runs the experiment. The rig has six cameras (four
Thorlabs Zelux, each in its own process so one that hangs is cut off alone, and two IDS), and
every instrument in the tables above. All of them have simulators, so the whole panel runs
with no hardware attached. A Hayear (ToupTek-OEM) camera driver is scaffolded, pending
hardware.

Development is tracked per repo in `docs/session-log.md` (this repo's:
[`docs/session-log.md`](docs/session-log.md)): write to the log of the repo being modified.
