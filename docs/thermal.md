# thermal: the cryostat's thermal model, and the Thermal page

Built 2026-12-20/21 on Lucas's requests: a thermal model of the cryostat from the CAD, without FEA, and a page in the web app that shows all the thermals, allows control and has a Demo. Since 2026-12-26 the code is **thermal-suite**, a submodule of its own that other projects can use, and this repo uses it.

| where | what |
|---|---|
| `thermal-suite/src/thermalnet/` | the general package: networks, voxel parts, simulator, live twin, fit, page, command line. Nothing about this rig |
| `thermal-suite/projects/xsphere_cryostat/` | our cryostat: CAD, network, the adopted fit (`params.json`), the drawing, the presets, `docs/REPORT.md` with the results, the figures and the open questions |
| `xsphere_daq/thermal/` | what ties them to this panel: the register matrix in, the page out at `/thermal` |

Change the model or the page **in the submodule**, commit and push there, then commit the new submodule commit here. Something another experiment could use belongs in `src/thermalnet`; something about our cryostat belongs in the project. How the pieces fit: `thermal-suite/docs/NEW_PROJECT.md`. What is solved, and its limits: `thermal-suite/docs/METHOD.md`.

The repo is private. A clone of xsphere-daq without access to it runs, and its Thermal page says what is missing.

## Commands

```
python -m xsphere_daq.thermal steady --sink 130 --hold top=168.3 --hold bottom=167.4 --hold nozzle=169.2   # true K
python -m xsphere_daq.thermal gains | step | ff --sinks 110:166:4 | run krypton --hours 3
python -m xsphere_daq.thermal serve --port 8021          # the page beside a running panel, read-only
python -m xsphere_daq.thermal do geometry | mesh | fit | figures
python -m pytest tests/test_thermal.py                   # this panel's side
python -m pytest thermal-suite                           # the model
```

```python
import thermalnet
from xsphere_daq import thermal
sy = thermal.system()
s = thermalnet.from_preset(sy, "xenon_held")     # or xenon_sawtooth, krypton, step, cooldown, warmup
thermalnet.act(s, "sp:bottom", 168.7)            # raw K, as the PLC takes it
rows = s.run(4 * 3600, every=60)                 # T:<sensor>, W:<zone>, out:<zone>, sp:<zone>, level_L
```

## The page

One drawing, two modes, as on the Gas handling page.

- **The drawing** is the CAD in 3D, painted with the model's temperatures: relative to the bottom wall (blue colder, red warmer) or absolute. Short labels such as `RTD3:302.6K`; click one to shrink it to a dot, and again to bring it back. The View panel holds the views, colours, parts and labels. Click a part for its temperatures.
- **Read states**: the RTDs against the model, the zones, the LN2 probe and XV3, where the cryostat settles for the present setpoints, 8 h of history, the heat budget. Every 5 s the model advances with each heater's measured watts (the NGE channel's, or the PID output × 28.9 W) and RTD4. It starts from the steady state that matches the walls, and again after a 10 min gap or on Re-sync.
- **Control**: type setpoints (raw K), *Preview* (nothing is sent), *Send to slow control* (asks twice); XV3 open (asks twice) and close. They go through the panel's `/slow/api/set`, which the Instrument gate keeps for signed-in people. The AI drives slow control through the Pi's aicontrol, not here.
- **Demo**: a simulator per page, from a preset or from the rig as it reads now, at 1× to 3600×.

The trap and the bottom flange have no sensor: their temperatures are the model's word. What else is assumed is on the page ("what the model is, and what it does not know") and in the report.

API (JSON, under `/thermal`): GET `api/layout`, `api/mesh.bin`, `api/live?since`, `api/presets`, `api/demo/{sid}`; POST `api/resync`, `api/settle {sp}`, `api/forecast {actions, horizon_min, sink}`, `api/demo {preset, speed}`, `api/demo/{sid}/act {ref, value}`, `.../clock`, `.../settle`, `.../forecast`. Action refs: `sp:<zone>` (raw K), `sp_true:<zone>`, `mode:<zone>`, `out:<zone>`, `heaters_off`, `sink` (or `tree`), `room`, `valve` (or `xv3`), `autofill`, `thermostat`, `pour` (or `ln2_L`).

## When the cryostat changes

`thermal-suite/projects/xsphere_cryostat/README.md`: `do import_cad`, `do geometry`, `do mesh`, refit, adopt.

## Next

- An AI tool (`thermal_state` / `thermal_forecast`, as `gas_state` / `gas_forecast`) on the same API.
- Fit the LN2 side on the sawtooth logs, and the PI gains properly (the PLC's PV span and reset units).
- The report's open questions: the trap's post, the clamp's contact, where the pills and heater bores are.
