# thermal: the cryostat's thermal model, and the Thermal page

Built 2026-12-20 on Lucas's requests: first a thermal model of the cryostat from the CAD, "ideally without FEA",
to understand how the RTDs and the heaters relate; then (12-21) a page in the web app that shows all the thermals,
allows control, and has a Demo to test the system, "like the Gas handling tab, only here we would want to
visualize the simulations and the CAD". Code: `xsphere_daq/thermal/`. Tests: `tests/test_thermal.py`. The
analysis behind the model (fits, figures, open questions) is `runs/thermal_20261220/REPORT.md` (not in git);
the package is the maintained copy the panel runs.

## Quick start

```
python -m xsphere_daq.thermal steady --tree 130 --top 168.3 --bottom 167.4 --nozzle 169.2   # true K
python -m xsphere_daq.thermal serve --port 8021        # the page beside a panel that lacks /thermal (read-only)
python -m xsphere_daq.thermal mesh                     # rebuild cad/mesh.* from the BREPs (needs OCP)
python -m xsphere_daq.thermal geometry                 # rebuild geometry.json from the BREPs (needs OCP)
```

```python
from xsphere_daq.thermal import sim as S
s = S.from_preset("xenon_held")          # or xenon_sawtooth, krypton, step, cooldown, warmup
S.act(s, "sp:bottom", 168.7)             # raw K, as the PLC takes it
rows = s.run(4 * 3600, every=60)         # records: T:<sensor>, W:<zone>, out:<zone>, sp:<zone>, LN2:L
S.settle(s, {"top": 168.8, "bottom": 168.7, "nozzle": 169.6})   # steady state, tree held where it is
```

## The model

- 87 nodes built from `Desktop\000Assembly.step`, `Magnetic Trap Assembly V3.step` and `nozzle_clamp.step`, with the
  parts the CAD session changed taken from its as-built (`model.py`, `geometry.json`). Conduction through NIST k(T) integrals, bolted joints h·A·(T/100 K)^n,
  grey-body radiation to the 295 K chamber. The parts whose shape matters (the cube, both cold fingers, the
  nozzle clamp, the viewport flanges, the trap post) are voxel superelements reduced to their ports
  (Harpole et al. 2024, sec. V.C); there is no FEA of the assembly.
- Fitted on 117 two-hour steady windows of the hold logs (10-29 to 12-05) and checked open loop on three 5-hour
  stretches: walls 0.5-1.5 K rms. Adopted parameters: `params.json` (its `note` says what is fitted, fixed or
  assumed).
- Heaters: 24 V / 36 W cartridges (Lucas 12-20) = 16 Ω, so 28.9 W each at the NGE's 21.5 V, linear in PWM %.
- The trap stands on the cube's **bottom** flange (Lucas 12-21): its CF blank replaces the bottom viewport and is the
  cube's floor, where the liquid pools. Its front (not the holder) faces the front viewport, its post with the
  holder faces the tree (Lucas 12-21 ~14:10). Placement from the CAD session's as-built (`Desktop\CAD\asbuilt`,
  docs/cad.md). Which way it faces does not enter the network (its radiation is shared among the windows, its
  contact with the blank is symmetric), so the fit stands; only the drawing turned. In steady state the trap sits
  about 0.5 K below RTD2 (0.6 K before the plates were screwed on: see below); its lower poles reach 63 % of a step
  in ~9 min, the upper in ~22 min.
- The nozzle clamp's four braids land on the tree's **root** (its top plate, under the vessel): two pairs from
  screws in the root's underside beside the clamp (Lucas's photos 12-21 ~17:50; until then the model had them on
  the bottom plate). Refitted 12-21 evening: steady χ² 71.6 (74.3 with them on the bottom plate, 92 with the trap on
  −y); the nozzle flange now follows its logs within 0.6-1.3 K rms, and talks to the cube zones only 0.14-0.16 K/W.
- The cold fingers are **screwed to the cube** (Lucas 12-21 evening: the cube is tapped, the plates have through
  holes), four brass 1/4-20 screws each, and there are **no threaded rods** between them: the fingers meet only
  through the cube. The cube, the plates (no front ears) and the eight screws come from the as-built's change
  `cube-screwed-plates` (`geometry.ASBUILT_CHANGES`); each screw is its own node, from its seat on the plate into its
  own tapped hole. Refitted 12-21 ~22:20: steady χ² 80.8 (71.6 with the rods; a fitted link between the fingers goes
  to 0.011 W/K and does not win it back), time series unchanged within 0.1 K, watts and feed-forward within 1 %.
  The trap's offset from RTD2 falls 0.64 → 0.50 K because the assumed RTD2 pill now has a tapped hole 6.5 mm behind
  it, so that number rests on where the pill really is.
- Unconfirmed: the trap's aluminium post on washers; the nozzle clamp touching the root (0.033 W/K, fitted; the data
  cannot tell it from braids 28 % better than the catalogue); the heater bores and the cube RTD pills' positions; the
  plate screws' size and length (¼-20 × ¾", read from the photos).

## The simulator (`sim.py`)

- Backward Euler with a Newton correction on the network's own Jacobian: a step may be a minute and stay stable.
  The controllers run every 10 s. One simulated hour takes about 0.6 s.
- **The PID zones** are the PLC's PI loops on the raw RTDs: a setpoint holds the true wall about 0.51 K (top),
  0.26 K (bottom) and 0.38 K (nozzle) below it. Gains: the PLC's Kp 35 / 41 / 14 and Ki 311 / 158 / 565, scaled
  by factors read off the hold logs on 12-20 (0.53 % of output per K of error per unit of Kp; an integral time of
  1.7 s per unit of Ki; the three zones agree within ~10 %). Approximate: the CLICK's PV span and reset units are
  not documented. A setpoint under 50 K (the parked 3 K) is treated as off.
- **The tree** is either held (a boundary, as the model was fitted) or free with the LN2 vessel modelled: the
  bath-to-tree resistance of the krypton regime (0.79 K/W), a 4 L vessel (a guess, as the gas model's CR-1), fills
  of 0.5 L/min once the transfer line is cold (about a minute: 45 s pulses deliver nothing, as on 10-29), LN2
  boiling off at the heat reaching it (161 kJ/L). Fill logic: by hand, autofill (30-90 %), or the thermostat of the
  10-30 "A" loop (open above a tree temperature, close when the tree turns, 4 min apart, 6 min at most). The LN2
  side is not fitted on transients; the sawtooth comes out at 144-148 K and 0.26 K/min dry warming (seen: 143-147 K,
  ~0.35 K/min).
- **Presets** (the Demo's list): xenon hold on a held 130 K tree (as fitted); xenon hold on the LN2 thermostat;
  krypton with LN2 kept in the vessel; a +1 K step on all zones; a cool-down from room temperature; a warm-up with
  the LN2 gone and the heaters parked.
- `settle()` finds the steady state for given setpoints with the tree held where it is. A zone that would need more
  than its heater gives (or less than nothing) is pinned at 100 % (or 0), one zone at a time.

## The model beside the rig (`live.py`)

Every 5 s it reads the register matrix (the same `rig.registers()` the gas page and the AI read) and advances its
own model with what the rig measured: each heater's watts (the NGE channel's measured power, 60 s mean, or the PID
output × 28.9 W when the supply has no reading) and the tree root at RTD4. It starts from the steady state that
matches the calibrated walls it first reads, and again after a gap of 10 min or on Re-sync. The page sets its walls
and clamp against the RTDs (model − RTD over 10 min) and shows what has no sensor: the trap's poles and the bottom
flange (the trap's blank, the cube's floor). A what-if copies it, switches its zones to the PLC emulation at the registers' gains, setpoints and outputs
(bumpless), and runs ahead with the tree held, on its last half hour's trend, or at a given value.

## The Thermal page

The panel serves it at `/thermal` (a Thermal tab under Subsystems, Kelvin-sign icon). Like the Gas handling page it
has one drawing and two modes:

- **The drawing** is the CAD in 3D (WebGL, no library): 90 parts, 164k triangles (`cad/mesh.json`, and the binary it names,
  `mesh-<hash>.bin`, 2.8 MB). Every part is painted from the model's node temperatures. A superelement part takes its own steady
  conduction field between its ports (each vertex has the harmonic weights of its nearest voxel); straps, braids,
  the Xe tube and the hangers run linearly between their ends. Colour: relative to the bottom wall (RTD2), blue
  colder and red warmer on a grey midpoint (± 0.5 to 50 K), which shows the cold spots; or temperature, one blue
  ramp. The cube and the viewports are see-through by default, so the trap shows inside. Short labels
  (`RTD3:302.6K`, `HTR1:165.3K` = the heater block's model temperature, `TrapL`, `LN2:0%`; watts, the model value and
  notes on hover). Clicking a label shrinks it to a small box on its spot, clicking the box opens it again (open all /
  minimise all in the View panel; remembered per browser; RTD5, stuck, starts minimised). The View panel (view,
  colour, paint, parts, labels) folds to one button and starts folded. Paint "the model now", "where it settles" or
  "the end of the what-if". Click a part for its node temperatures.
- **Read states**: RTDs (calibrated) against the model, with their drift; the zones (mode, setpoint raw and as a
  wall, output, watts and where the watts came from); LN2 probe and XV3; where the cryostat settles for the
  present setpoints; 8 h of history (RTDs solid, model dashed); the heat budget.
  **Control**: type setpoints (raw K), *Preview* (where it settles and a what-if over 1-24 h; nothing is sent),
  *Send to slow control* (asks twice). It writes `pid_<zone>_setpoint_expr` through the panel's
  `/slow/api/set`, the dashboard's own door to slow control, which the Instrument gate keeps for signed-in people
  (the AI drives slow control through the Pi's aicontrol, not here). XV3 open (asks twice) and close go the same
  way. Notes on the page say when slow control is in gradient mode (a gradient change overwrites the setpoints),
  when the PIDs are parked, and when a zone has no PV expression (its PID reads a frozen PV). Served on its own
  (`serve --port 8021`) the page reads the panel's registers but cannot send.
- **Demo**: a simulator per page from a preset or "the rig as it reads now", on a clock (1× to 3600×): each
  zone's mode (auto / manual / off), setpoint or manual output; the held tree's temperature, or the LN2 vessel
  (XV3, pour, fill logic, thermostat temperature); the chamber's temperature; *Heaters off*; *Where it settles*;
  *What if: run ahead* (a copy, leaving the demo as it is); charts in model time; events.

API (JSON, under /thermal): GET `api/layout`, `api/mesh.bin`, `api/live?since=<epoch>`, `api/presets`,
`api/demo/{sid}?since_t&since_ev`; POST `api/resync`, `api/settle {sp}`, `api/forecast {actions, horizon_min,
tree}`, `api/demo {preset, speed}`, `api/demo/{sid}/act {ref, value}`, `api/demo/{sid}/clock {speed, running,
step_s}`, `api/demo/{sid}/settle`, `api/demo/{sid}/forecast`. Action refs: `sp:<zone>` (raw K), `sp_true:<zone>`,
`mode:<zone>`, `out:<zone>`, `heaters_off`, `xv3`, `autofill`, `thermostat`, `ln2_L`, `tree`, `room`.

## Rebuilding

- `geometry.json` and `cad/mesh.*` come from the per-part BREPs in `runs/thermal_20261220/cad_parts` (taken out of
  the STEP files on 12-20; 85 MB, not in git) or `XSPHERE_THERMAL_PARTS`. The mesh takes the trap's placement and
  the nozzle braids from the CAD session's as-built (`Desktop\CAD\asbuilt`, or `XSPHERE_CAD_ASBUILT`); its binary is
  named by its content (`mesh-<hash>.bin`, named in `mesh.json`), so a running page never pairs new offsets with old
  bytes. `python -m xsphere_daq.thermal mesh`
  takes about two minutes (it voxelises the superelement parts again for their weights).
- A new fit goes in `params.json` (`{"params": {...}}`); `runs/thermal_20261220/calibrate.py` makes one.

## Next

- An AI tool (`thermal_state` / `thermal_forecast`, as `gas_state` / `gas_forecast`) on the same API.
- Fit the LN2 side on the sawtooth logs (fill delay, vessel coupling), and the PI gains properly (the PLC's PV
  span and reset units).
- Answers to REPORT.md's open questions move the trap, the clamp contact and the pills; the drawing follows
  `cadmesh.py`.
