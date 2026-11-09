# Where the material lives

All paths are relative to the repo root, `C:\Users\xbox\Desktop\xsphere-daq`.

## Facts

- **`docs/session-log.md`**: the main fact source. Newest first, one entry per rig day, with results, pitfalls and file lists. The control session writes it. It tells you what to ask for when a day has no lab-book entry yet.
- **`docs/system-model.md`**: the rig, covering every sensor, heater, gauge and valve, the calibrations and the operating states. Use it to get names right:
  - top, bottom and nozzle;
  - Setra #1, #2 and #4;
  - XV1-3, the bottle and ballast pneumatics.
- **`runs/*_prediction.md`**: predictions the AI wrote before an outcome, with verdicts added after (`settle_20261026_prediction.md`, `pool_20261027_prediction.md`). Good for "what we expected against what happened".
- **`runs/journal.jsonl`**: the panel's journal. It lists every burst, watch and glance with its conditions, metrics and the AI's note, one JSON object per line. The control session reads the same data with the xsphere `journal` tool.
- **`docs/experiment-runs.md`**: how the Experiment tab and the AI at the bench work (background, not daily facts).

## Logs (CSV, one row per sample, `iso` column = EDT time)

| File | What |
|---|---|
| `runs/overnight_20261025.csv` | night of 10/24-25, slow control every 10 s |
| `runs/tp_20261025.csv` | 10/25 10:13 to 10/26 03:49: raw `p1`/`p4`, walls, PID values, setpoints, outputs, LN2 (the triple-point day and the night after) |
| `runs/spot_20261025.csv` | trapped-particle position at 1 s, 10/25 night |
| `runs/ln2_pulses.csv` | every AI LN2 pulse on XV3 |
| `runs/settle_20261026.csv` | 10/26 11:04-16:45 at 10 s; has `p1_true` and `p4_true`; gap 14:02-16:03 |
| `runs/cryopump_20261026.csv`, `runs/cryopump_20261027.csv` | every register, raw (`p_xe_cube` is Setra #1 raw, `p4` is Setra #4 raw), PID values, setpoints and outputs, valves |
| `runs/pool_20261027.csv` | 10/27 thin-pool watch |
| `runs/tree_thermo_20261027.log` | the LN2 loop's own log, 10/27 |

**The DAQ history** (`/experiment/api/history`, 5 s samples) has the nebulizer on/off times. The xsphere `history` tool returns only about the last hour, so ask the control session for older stretches.

**Save the panel's records at once** when you document something recent; both are on the panel at `http://127.0.0.1:8000`:
- `/experiment/api/history?minutes=360`: 5 s rows (Setra #1 raw as `p_mbar`, calibrated walls, `nebulizer_on`), kept 24 h.
- `/slow/api/history?minutes=120&points=1440`: the dashboard's 5 s slow-control record with every valve and pneumatic,
  kept in memory for only 2 h (a panel restart empties it). On 10/29 it was the only record of XV1 opening.

**Lucas's own recordings** from the dashboard have no `runs/obs/` folder: they are only in
`xsphere-camera-dock/recordings/` (an `.mp4` with a `.json` sidecar and per-frame timestamps). To size a sphere in one,
use `runs/labbook_20261029/size_recording.py`, which runs `runs/sphere_size.py` on a bare recording.

**The QPD** is recorded by the scope (PicoScope 4824A, channels F, G, H) to
`picoscope-4824a/recordings/<name>/<name>_0.h5`; read a channel with `picoscope_4824a.usphere_h5.read_channel(h5, "ai6")`
(F ai5, G ai6, H ai7). The 10/29 camera-vs-QPD analysis is in `runs/vibration_20261029/`. **In a run written as
back-to-back files** (`pumpdown_*`), each file's `Time` attribute marks the END of its block: subtract the block
length, n_samples / Fsamp, about 6.55 s at 10 kHz, before comparing with the cameras.

## Pictures and clips

- **`runs/labbook_YYYYMMDD/`**: material the control session prepared for the lab book, each with a `manifest.md` giving caption, time and source per file. The folder date is when it was made, not the day it shows: `labbook_20261026` holds 10/25 night material too.
  - `labbook_20261025/`: 10/25 night and afternoon pictures and charts.
  - `labbook_20261026/`:
    - the night's clips (`clip0*.mp4`) and figures (`fig0*`);
    - `holds/`: one chart per triple-point hold, plus `make_hold_charts.py` and `make_overview.py`;
    - `toggles/`: the per-toggle charts, `make_toggle_charts.py` and `collect_lifetimes.py`;
    - `film/`: 10/26 afternoon, with `make_morning_chart.py`.
  - `labbook_20261027/`: the 10/27 package, with `manifest.md` holding the full text in the page's layout, six figures and `make_figures.py`. This is the format to ask for.
- **`runs/obs/<id>/`**: each burst, watch, glance and monitor, with frames and metadata. Ids look like `burst_20261026_164531`, `watch_20261025_230540` and `monitor_20261025_231630`.
- **`runs/boiling/long_watch_*.jpg`**: boiling maps from the camera boiling check.
- **`runs/tp_refs/*.npy`**: reference top-down frames from the triple-point holds.
- **`xsphere-camera-dock/recordings/`**: full-rate camera recordings, the raw source of the clips.

## When you need a new chart

Ask the control session first: it knows the data and keeps the chart scripts next to the pictures.

If you make one yourself:
- **Match its style:** matplotlib, stacked panels sharing a time axis, never two y-scales on one panel.
- **Use its colours:**
  - bottom wall orange, top blue, nozzle grey;
  - Setra #1 black;
  - LN2 valve open as green bars.
- **Check the data first.** Make sure it covers the window you need: the 10/26 settle log has a two-hour gap.
