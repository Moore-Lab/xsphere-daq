# gasnet: where the gas goes in the gas-handling system

Built 2026-12-20 from Lucas' R3 netlist (rev B; rev C adds the outer vacuum; rev D, 12-21, moves PI-2 to the
ballast and swaps XV-3 and PV-1; rev E, 12-21, puts the RGA AI-3 between XV-8 and the turbo) and P&ID. Code: `xsphere_daq/gasnet/`. Tests: `tests/test_gasnet.py`,
`tests/test_gasnet_web.py`. The gas page (the P&ID with the rig's states on it, and a demo) is described under
[The gas page](#the-gas-page); the AI's tools under [The AI's tools](#the-ais-tools).

Give it a P&ID netlist, a state for every valve, and where the gas is. It works out how the gas moves when valves,
LN2 solenoids, flow controllers and pumps change; where it condenses; what every gauge, thermometer and level sensor
would read; and what each closed-off region would reach if it warmed to room temperature. It is meant to become
the AI's working model of the gas handling, for planning and for checking a move before making it.

**Where the code is.** Since 2026-12-26 the simulator itself is in [flow-suite](https://github.com/eldarro/flow-suite)
(the submodule `flow-suite/`, package `flowsuite.sim`; its guide is `flow-suite/docs/SIMULATION.md`), so another
project can use it. `xsphere_daq/gasnet/` keeps what is about this rig:

| here | what |
|---|---|
| `rigs/R3-xenon/` | the netlist, the params (volumes, ratings, registers, this rig's rules for the AI), the demo presets |
| `scenarios/`, `scenario.py` | runs on this rig, and the plot |
| `live.py` | the live registers and hand-set states on the model, which gauge gives which volume, forecasts |
| `actuate.py`, `web.py`, `static/` | the actuators for signed-in people, and the page |
| `teach.py` | how the page learns each part's state, for the AI's tools |

A change to the physics goes into flow-suite, with a test there; a change to this rig goes here.

## Quick start

```
python -m xsphere_daq.gasnet show                      # R3 with everything shut and empty
python -m xsphere_daq.gasnet run xsphere_daq/gasnet/scenarios/02-cryopump-and-seal.json --png out.png --csv out.csv
python -m xsphere_daq.gasnet valves --state mystate.json
python -m xsphere_daq.gasnet volumes --state mystate.json  # every volume by zone, S = sum V/T in mL/K
python -m xsphere_daq.gasnet curve 77.3 140 161.4 165     # vapour pressure over condensed xenon
cd flow-suite && python -m flowsuite.cli.main sim explain designs/sim-demo/DEMO.ppro --gas xenon   # any other netlist
```

```python
from xsphere_daq.gasnet import load_rig
sim = load_rig()                                    # R3 netlist + R3 params
sim.set_valves({"XV-1": "open", "XV-2": "open", "AV-3": "open"}, others="closed")
sim.set_temperature("SC-1", 165)                    # or heaters + LN2 in CR-1
sim.add_gas("XB-1", mmol=143)                       # or sim.set_pressure("XB-1", 2832)
sim.open("SV-1"); sim.run(600)                      # LN2 onto the main bottle's flask
print(sim.report())                                 # valves, zones, condensate, LN2, sensors, warm-up check
sim.snapshot()                                      # the same as plain data
```

## The model

**1. Open paths are instant.** Pipes, fittings and open on/off valves (`manual_valve`, `pneumatic_valve`,
`solenoid_valve`) merge into *zones*. A zone has one pressure and one gas composition, and equalises at once when a
valve opens. Line impedance is not modelled: on this rig's time scale a 1 bar bottle opening into vacuum through a
1/4" line might as well be instant. The opening is logged with the pressures on both sides, so a gust shows.

**2. Flow-limiting parts set the pace.** These move gas between zones at a finite rate:
- needle valves: flow = k x pressure difference;
- MFCs: their setpoint, while the inlet is above the outlet;
- the regulator: up to its setpoint, one way;
- pumps: speed x inlet density;
- burst disks once ruptured, and relief valves while lifted.

No step overshoots: a move is never larger than what equalises the two zones, or what brings the regulator's
outlet to its setpoint.

**3. Each zone sits on the phase boundary of its coldest spot.** If a zone's gas could push the pressure above
P_sat(T_coldest), the excess condenses at that spot and the pressure is P_sat(T_coldest). The condensed moles are
booked to that volume. Close a valve and they are trapped there; warm the volume and they come back as gas.
Evaporation and recondensation inside a zone are instant: a colder spot pulls everything to itself at once.
- Liquid above the triple point (161.4 K); solid below it, at 2.2e-3 mbar at 77.3 K.
- Nothing condenses above the critical point (289.7 K), so a warm bottle is gas at any pressure.
- Curves: flow-suite's `sim/substances.py` has xenon, krypton and argon. Xenon uses the same curves as `xecell.py`. Krypton at 77 K
  holds ~2.4 mbar, so an LN2-cooled bottle cannot pump it out.

**4. LN2 sets the temperatures.**
- An open solenoid feeds its flask from the dewar.
- A flask first spends `cooldown_l` cooling itself, then collects liquid up to `capacity_l`, then boils off.
- Its level sensor reads liquid or empty. Whatever it is thermally coupled to sits at 77.3 K while it holds
  liquid, and at room temperature while dry (optionally with a lag `tau_s`).
- The science chamber: while the cryostat holds LN2, each TI sits at its paired heater's setpoint (HTR-n with
  TI-n), or at `base_k` with the heater off. Dry, it goes to room temperature. Any TI can be pinned to a value,
  for example a live reading.
- The gas in the chamber is at the mean TI. Xenon condenses at the **coldest** TI (minus `cold_offset_k`, 0 by
  default).

**5. A turbo at speed is damaged by more than 1 mbar at its inlet** (Lucas, 2026-12-20). Open a valve onto a running
turbo with gas behind it, or let its inlet rise any other way, and it is damaged: it stops, gas passes through it
(so its backing pump takes whatever reaches it), and it stays broken until it is replaced (`set VP-2 replaced`;
switching it on before that is refused). The event names the valve or pump moved in the minute before. A turbo
switched on against more than 1 mbar is only *starting*: it pumps throttled and reaches speed once its inlet is
below the limit, as when it is started behind a backing pump. The limit is `damage_inlet_mbar` (turbos 1 mbar;
other pumps never). `GasNet.turbo_guards()` lists the closed valves whose opening would do it: each is opened on
a copy of the model, so the pressure it gives is the model's own (cold spots and all).

**Other gases.** Each volume also carries air, which never condenses. Air comes in through a ruptured disk or from
the atmosphere, and the analyser (AI-3) shows the split. Diffusion is not modelled: air goes only where bulk flow
takes it.

**Real gas.** The working gas has a second virial coefficient (Pitzer). It gives Z = 0.72 for xenon at 51 bar and
296 K and 0.97 at 165 K and 1 bar. It is rough at the 51 bar bottle: 11.5 mol in the 4 L, where a better equation
of state gave ~14.

## Netlists and parameters

The netlist is flow-suite's `.psch` (or its JSON export). The simulator knows these types; anything else is
treated as a plain junction and reported in `sim.notes`.

| kind | types | parameters (in the params file or as `sim.<key>=` in the netlist) |
|---|---|---|
| on/off valve | manual_valve, pneumatic_valve, solenoid_valve, ball/gate/angle_valve | `state` open/closed, `normally` (for power_fail), `register` |
| needle | needle_valve, metering_valve, orifice, flow_restrictor | `flow_sccm_at_1bar` (100), `opening` 0-1 (1) |
| MFC | mass_flow_controller, mfc | `setpoint_sccm` (0), `full_scale_sccm` (100) |
| regulator | regulator | `setpoint_mbar` abs (2000), `max_sccm` (20000) |
| burst disk | burst_disk | `burst_psig` (50) or `burst_mbar`, `state` intact/ruptured |
| relief / check | relief_valve, check_valve | `set_psig`, `reseat_psig` / `crack_mbar`, `flow_sccm_at_1bar` |
| pump | turbo_pump, diaphragm_pump, scroll/rotary_pump | `speed_lps`, `ultimate_mbar`, `max_inlet_mbar`, `max_foreline_mbar`, `open_when_off` (a stopped turbo passes gas: true), `damage_inlet_mbar` (turbo 1, others never), `state` (on/off/damaged) |
| volume | gas_bottle, chamber, and every fitting and pipe | `volume` L, `temperature` K, `thermal` "<tag>" (share that part's temperature) |
| chamber | chamber | `base_k` (77.3), `cold_offset_k` (0), `tau_s` (0) |
| LN2 | dewar, cryo_vessel | `ln2_l`; `capacity_l`, `level_l`, `fill_lpm`, `boiloff_lph`, `cooldown_l`, `rewarm_s` |
| reservoir | atmosphere | `pressure_mbar` (1013.25) |
| sensors | pressure/analyser/temperature/level_indicator | `range_mbar` (a gauge's full scale), `register` |

The LN2 circuit is whatever is piped to a dewar; the simulator keeps it apart from the gas. Thermal links tie a
flask to what it cools, and a heater to a chamber port. Signal links tie each TI to a chamber sensor port and each
LI to a flask.

R3's numbers are in `xsphere_daq/gasnet/rigs/R3-xenon/R3-xenon.params.json`, each with its source. Measured:
- the bottles: 1, 1 and 4 L;
- the cube's cold 0.44 L and warm 0.05 L;
- the 27 mL regulator inlet;
- the disk ratings, the regulator's 230 mbar and the gauge ranges.

Guessed: needle conductances, pump speeds, every LN2 number, and the volumes of fittings and pipes.
`python -m xsphere_daq.gasnet volumes` marks the defaults.

## Scenarios

A scenario is a starting state plus timed actions. The format is in the docstring of flow-suite's `sim/scenario.py`: valves (with
`others` for every valve not named), set, temperature, ln2, add_gas, pressure, settle, power_fail, note, report,
and `expect` (a check). The four bundled ones all pass (`tests/test_gasnet.py` runs them):

| file | what it shows |
|---|---|
| `01-bottle-into-vacuum` | XB-1 at 2.83 bar opened step by step: instant equalisation; into the cold cube, liquid forms and the pressure follows P_sat of the coldest TI (165 K: 1015 mbar; 163 K: 903 mbar) |
| `02-cryopump-and-seal` | 143 mmol at film conditions, LN2 onto XB-1: the cube empties at once, the ballast drains through PV-2 with a ~9 min time constant. XB-1 sealed with 142.5 mmol and its flask dries after ~4 h: 3.41 bar, under BD-1 |
| `03-ballast-1105-replay` | ~90 mmol cryopumped into the ballast and AV-1 shut: warm, 2.15 bar, and BD-3 (15 psig guessed) ruptures. 47.6 mmol is lost; after the let-in, air comes in through the needle |
| `04-regulator-1206-replay` | The cell freezes to 140 K (136 mbar), and the regulator feeds its 86 mmol in below 230 mbar. The re-warm follows P_sat and BD-2 goes at 2.23 bar; the gauges then read the barometer |

A fifth, a mass-flow controller filling an LN2-cooled bottle, is flow-suite's own demo (`flow-suite/designs/sim-demo/`).

## What the R3 model says now (check these)

- **Sealed-bottle limits**, warm at 296 K: XB-1 holds up to **179 mmol** before BD-1 (47 psig) and XB-2 up to
  **85 mmol** before BD-3 (if 15 psig). The 11-05 ballast held 84-94 mmol: over.
- **143 mmol warm in XB-1 and the cube alone (ballast, getter leg and pump line shut) is 2.24 bar**, over BD-2's
  15 psig. With the ballast and the lines open too it is 1.28 bar. The warm-up check prints this for any valve
  state.
- **Setra #1 (PI-2) and the PTR90 (PI-3) share the pump-line cross VCR-7.** It reaches Cross A only through AV-2,
  or the getter leg through PV-1. With AV-2 shut, PI-2 does not read the cell.
- **The volumes disagree with the measured S.** With every gas valve open (AV-2 too, XV-8 shut) at 168.5 K the
  model has S = 11.4 mL/K; the cell model measured 9.54. The difference is ~0.5 L at room temperature, mostly
  my guessed 2.75" CF pump line (0.42 L: tees, RGA, gauge, the XV-8 body). Either AV-2 was shut during the
  11-01/02 warm-ups, or those parts are much smaller, or the bottles are under 1 L.

## Limits

- No line impedance or transit time inside a zone. No heat-flow limit on evaporation: a cold spot takes a
  zone's condensate at once. Put a needle valve or MFC in the netlist where the real limit matters.
- The temperature rule is Lucas' simple one (LN2 present: 77 K; dry: room), with an optional lag. The cube's
  temperatures come from heater setpoints or pinned TIs; the cryostat's heat balance is not modelled.
- Sensors read the true zone pressure, clipped at their full scale. The calibrations are not applied (Setra #1
  reads +1.17 %, Setra #4 -3.3 %), and the PTR90's "1.1 mbar whenever xenon is present" is not modelled.
- The getter is a plain volume (it does not take up air). Nitrogen in air does not condense at 77 K.
- The PLC's LN2 ladders (auto-open, auto-close on level, timers) are not modelled: a solenoid stays as set.
- The outer vacuum is a plain 30 L of air at room temperature (a guess): no leaks, no outgassing, and no
  cryopumping onto the LN2-cold parts inside it, so it pumps down to the turbo's 1e-8 mbar ultimate.
- A turbo stops the moment it is switched off or damaged; a real one spins down for minutes, and is still at risk
  while it does. A slow rise above 1 mbar damages it as surely as a valve opening, where a real drive may only slow
  down and trip.

## Netlist tags and slow-control registers (inferred, to confirm)

| netlist | slow control | basis |
|---|---|---|
| SV-1 (LN2 to Xe supply 1) | XV2-LN2, `valve_primary_xe` | XB-1 is the primary bottle (BD-1, XV-1, Cross B) |
| SV-2 (LN2 to Xe supply 2) | XV1-LN2, `valve_ballast` | XB-2 is the ballast (BD-3, PV-2, XV-7) |
| SV-3 (LN2 to cryostat) | XV3-LN2, `valve_cryostat` | |
| AV-1 | pneumatic "ballast", NO | next to the ballast, PV-2 between it and the cube (owner 10-25) |
| AV-2 | pneumatic "pump", NC | on the pump line |
| AV-3 | pneumatic "bottle", NO | on the way to Cross B and XB-1 |
| PI-1 / PI-2 / PI-3 / PI-4 | Setra #2 `p_primary_bottle` / Setra #1 `p_xe_cube` / PTR90 #1 `vac_ghs` / Setra #4 `p_chamber_setra4` | positions on the sheets. Since rev D (12-21) PI-2 is on the ballast cross (VCR-11, by AV-1 and BD-3), so `p_xe_cube` reads the ballast XB-2 |
| LI-1 / LI-2 / LI-3 | `level_primary_xe` / `level_ballast` / `level_cryostat_probe` | |
| TI-1 / TI-2 / TI-3 | `t_cube_bottom_cal` / `t_cube_top_cal` / `t_cube_nozzle_cal` | TI-n is the sensor zone n's heater is paired with |
| HTR-1 / HTR-2 / HTR-3 | `pid_bottom_*`, NGE ch1 / `pid_top_*`, ch2 / `pid_nozzle_*`, ch3 | the sensor map's HTR1/2/3 |
| VP-2 | `turbo_ghs_*` | the gas-handling turbo |
| VP-4 / VP-3 | `turbo_outer_*` / none (assumed on while VP-4 runs) | the OVC turbo (TURBOVAC 90 i) and its diaphragm backing pump (rev C) |
| XV-12 | none (hand) | the OVC turbo's manual gate valve |
| AI-3 | none: the RGA (SRS RGA200, /rga) | between XV-8 and the turbo VP-2 (rev E, Lucas 12-21), so with XV-8 shut it sees the turbo's inlet, not the manifold, and PI-3 (`vac_ghs`) is on the other side of XV-8 |
| PI-5 | `vac_outer` | PTR90 #2 on the OVC side of XV-12. Dead since 11-18 (0 V, 4.8e-12 mbar): below `dead_below_mbar` (1e-9) it is no reading, so the OVC's pressure is what you set (`gas:OVC-1`) or assumed empty |
| OVC-1 | - | the outer vacuum: `volume` 30 L (guess), `contents: air` (the live page fills it with air) |
| DW-1 | `scale_ln_kg` (and `scale_gross_*`, `scale_tare_*`, `scale_live_*`, `scale_samples`, `scale_connected`, `scale_stable`) | the platform scale under the LN2 dewar (slow control, 12-21): LN2 = the minute's median gross minus the tare a person enters; litres = kg / 0.807. Only a fresh `scale_ln_kg` counts: none until a tare is set, stale while someone stands on the platform. Without one, what a person set (litres), else `ln2_l` (a guess) |

**Note the name clash:** the netlist's XV-1/2/3 are hand valves on the gas side. The slow control's XV1/2/3 are
the LN2 solenoids SV-2/SV-1/SV-3.

These are in the params file as `register` and `normally`. The NO/NC states answer part of the netlist's open
question 4, from the PLC code; `power_fail()` uses them. Setra #3 (the 4 L regulator gauge) is not on the
netlist.

## The gas page

`xsphere_daq/gasnet/web.py` and `static/gasnet.{html,js}`. The panel mounts it at **/gasnet** (the "Gas handling" tab;
a panel started before 12-20 has no tab until it restarts). Until then it runs on its own beside the panel and reads
the panel's registers, read-only:

```
python -m xsphere_daq.gasnet serve --port 8020          # http://localhost:8020, registers from :8000
```

The drawing comes from the netlist itself (`rigs/R3-xenon/R3-xenon.json`, flow-suite's JSON export with every port's
position; a test pins it to the `.psch`). Pipes are coloured by their zone's pressure, LN2 lines blue while they
hold liquid. Open valves are filled with the gas colour; shut ones are black. **Nothing on the page writes to the
rig**, in either mode (a test pins that the page only posts to its own model API), so neither the controls lock nor
Instrument gates it.

**Read states.** Every register on its tag: the five gauges (PI-5, the OVC's, shows "dead"), the three TIs, the
three level sensors, the LN2 solenoids and pneumatics (read and commanded, with relay and auto-open/close), both
turbos (the gas-handling VP-2, and the OVC turbo VP-4 in its own circuit above the cryostat: OVC, PI-5, gate valve
XV-12, VP-4, its backing pump VP-3), the heaters (setpoint, output, power), and Setra #3 and the barometer in the
table. A backing pump nobody reads is taken as on while the turbo it backs runs. What nobody reads is set by clicking it: hand valves,
needle openings, burst disks, the backing pump, the regulator's knob, a dead level sensor (LI-2), the gas in a
volume no gauge sees, the condensate where a gauge only sees the vapour pressure. These are kept in
`D:\xsphere-data\gasnet\hand_states.json` (a sim panel keeps its own beside its runs), every change logged in
`hand_states.log.jsonl`. Anything neither read nor set is **assumed** (hand valves shut, disks intact, needles shut)
and drawn dashed with a "?".

From those, `live.LiveModel` builds the model: valves from the registers or the hand, LN2 from the level sensors
(liquid or not), the chamber's TIs pinned to their live readings, heaters on only at a plausible setpoint (the 3 K
interlock placeholder means off), the room from the GHS cart's air, and each zone's gas from a gauge, else the
hand-set pressure, else empty.

**Which gauge gives a volume its pressure** (Lucas 12-21). First by range, then by nearness:
- **Range.** The Setras are manometers for positive pressure: they bottom out around 1 mbar (`floor_mbar`, default
  1; Setra #4 3, since it reads 2.2 mbar at vacuum). The CCG (PI-3, the PTR 90) reads below 1 mbar and tops out at
  ~1 mbar with xenon (`ceiling_mbar`). So below 1 mbar the CCG gives the pressure, above it a Setra.
- **Nearness.** A volume takes its own gauges first, then those through the fewest open needles, then the fewest
  parts away. An open needle does not stop a gauge reading the other side: once the flow through it settles, the
  pressures match. So with AV-1, PV-2, XV-7 and AV-2 open, the CCG on the pump line reads the ballast; and above
  1 mbar the ballast's Setra (PI-2) gives the ballast and the bottle's (PI-1) the bottle, even with every valve open.
- In one volume, a CCG in range wins over a Setra (a Setra near 1 mbar is reading its offset).
- With no gauge in range, the nearest gauge's reading is used, and the page says it is at its floor or ceiling.

The page and `gas_state` name the gauge for every volume, the needles it reads through, and why. A Setra below its
floor shows as "< 1 mbar" on the drawing. `xecell now` follows the same rule for the ballast: below Setra #1's floor
it gives the CCG's reading.

**Checks** compare the gauges with the valve states: two gauges in one volume that disagree (beyond 0.5 % of the
larger Setra's full scale) mean a valve set open is really shut, or a gauge is wrong; a gauge above the
vapour pressure of its volume's coldest spot means the same, or a cold reading is wrong. A PTR 90 at its ~1 mbar
xenon ceiling only says "at least". A turbo the registers say is running, with more than 1 mbar at its inlet in the
model, is a check too: a valve set open is shut, or the turbo is in trouble.

**Don't open.** For each turbo running at speed, the closed valves next to its inlet whose opening would put more
than 1 mbar on it, with the pressure it would see. They are outlined amber on the drawing and named in their
tooltips; `gas_state` lists them as DON'T OPEN.

**The LN2 dewar's scale** (Lucas, 12-21). The dewar on the drawing shows the scale's LN2 (kg, and litres at
0.807 kg/L), and the model's DW-1 holds that much. Click it for the scale: LN2, gross (the minute's median and how
many stable readings), the tare in force as entered, the live reading, and whether the last tare was accepted.
**Setting the tare** is a person's job: the form (value and unit, as printed on the dewar) shows only to someone
signed in on the Instrument page. `POST /gasnet/api/scale/tare` refuses anyone else with 403, so the AI and a stray
browser can't, and the AI has no tool for it. It checks the slow control's rules first: a finite number >= 0, at
most 1000 kg in either unit, the unit required (kg, lb or lbs). Then it sends `xsphere/commands/scale/ln_dewar/tare`
through the panel's slow-control link. `/api/cmd`'s ok only means relayed, so the page waits up to ~8 s for the
scale's own status (`last_tare`) to say accepted or refused, and shows which. Each tare is logged with who set it
in `scale_tare.log.jsonl` beside the hand-set states. The standalone page (:8020) only reads. The tare is not in
the /slow app's settable states, because that route is open to any client.

**Actuators** (Lucas, 12-21: "if I am signed in, I want to be able to click on actuators to toggle them").
In Read states, clicking a part that slow control commands opens a **Control** section in its popover:
- SV-1/2/3: the LN2 solenoid, and the PLC's auto-open and auto-close;
- AV-1/2/3: the pneumatic, and the Pi's pneumatic-control lock;
- VP-2 and VP-4: the turbo's mode (on, off, local), and the turbo-control lock;
- HTR-1/2/3: the PID setpoint (kelvin or an expression), its mode, the manual output and the power-supply
  channel.

Which states a part commands is the params file's `controls` block. Each command is built from the Pi's own
control block for that state (`slowpanel.build_payload`, its kind checked first), and the two locks use the
Pi's enable topics. The interlock limits and the gradient stay on the slow-control page.

- **Only a signed-in person** can use them: `POST /gasnet/api/actuate` refuses anyone else with 403, so the AI
  and a stray browser cannot. Without a sign-in the buttons are greyed out, beside a Sign in button.
- **The model checks each move first** (`actuate.py`): it runs the move from the live state for 30 minutes.
  A valve on "Don't open", a turbo it would damage, a burst disk it would rupture or a relief valve it would
  lift holds the move. So does stopping the OVC turbo (the cube warms 4-5x faster, 12-06), which the model
  cannot see. The page shows why, and sends only on "Do it anyway". Otherwise it sends and shows what the model
  expects.
- **Then it reads the state back** from slow control (up to ~6 s; `/api/cmd`'s ok means only relayed) and says
  whether it took. A lock or an interlock on the Pi may refuse a move.
- Every move is logged with who made it, in `actuate.log.jsonl` beside the hand-set states.

**What if.** Click a part, pick "what if", give the times; the model runs from the live state (the same code as the
AI's forecast tool) and says what changes (with lows and highs and when), the events (LN2 arriving, a dewar running
dry, a disk rupturing, a turbo damaged), what would burst if it all warmed, the charts, and everything it assumed. A change to the
cryostat's cooling (SV-3, CR-1, a heater) releases the chamber's TIs from their live readings, so they follow the
model from then on.

**Demo.** A model of its own, on a clock (1x to 1800x), from a preset in `rigs/R3-xenon/R3-xenon.demos.json`
(film conditions; all warm with the xenon in XB-1; empty and pumped; the OVC vented with its turbo running behind
the shut gate valve) or a copy of the live state. Click anything:
open SV-1 and JK-1 fills, the JK-1 to XB-1 link goes blue, XB-1 drops to 77 K and its gauge to the vapour pressure
of solid xenon, and the history charts show it; close it and the flask boils dry hours later and the xenon comes
back. Power failure, adding xenon or air, pinning a TI, rupturing a disk: all there. Open AV-2 in the film preset
and VP-2 is damaged by the cube's 1 bar: a red cross, the backing pump then takes the cube's xenon to the room, and
"Replace it" in its popover fits a new one. Demos live in the server's
memory and end after an hour idle.

API (JSON, under /gasnet): `GET api/layout`, `api/live`, `api/presets`, `api/demo/{sid}`; `POST api/hand`
`{key, value}` (`value: null` forgets), `api/forecast` `{actions: [{ref, value, at_min}], horizon_min}`,
`api/demo` `{preset, speed}`, `api/demo/{sid}/act` `{ref, value}`, `api/demo/{sid}/clock`
`{speed, running, step_s}`, `api/forecast` and `api/demo/run` with `expect` (below). For the AI: `GET api/netlist`
`[?part=<tag>&hops=n]` and `POST api/demo/run` `{preset, initial, actions, horizon_min, expect}`. An action's
`ref` is a tag, `power_fail`, or `add_gas:<tag>` / `add_air:<tag>` / `pressure:<tag>`.

## The AI's tools

Lucas, 2026-12-20: what matters is that the AI control session understands the model: it should use the
netlist to predict what will happen, and test its understanding on the demo. `teach.py` serves that, and
`agent_mcp.py` has four tools after `registers`. The server's instructions tell the AI to use them before
anything on the gas side moves, and whenever someone asks "what happens if".

- **gas_netlist** `{part?, hops?}`: the netlist as the model sees it. The model's rules (ten, short). LINES,
  the fittings and tubes that always share one pressure, with their volumes and the parts on them by port.
  Every part with its lines, how its state is known (a register; nobody reads it, so set by hand or
  assumed), and its parameters. What LN2 cools and what heats what. The demo presets, and the keys `expect`
  takes. `part=` with `hops=` gives one corner, with the reason behind each parameter.
- **gas_state**: the rig now, through the model: every valve, pump, disk and heater with its state and
  where it came from, the live sensors (the dewar scale's LN2 among them; no tool sets its tare), where the xenon is, the checks, DON'T OPEN, what would burst if it
  warmed, and everything assumed.
- **gas_forecast** `{actions, horizon_min, expect?}`: the what-if from the live state.
- **gas_demo** `{preset, initial?, actions, horizon_min, expect?}`: the same on a case of the AI's own,
  kept nowhere: a preset (film, bottle, empty, ovc), `blank` (every valve shut, pumps off, nothing inside)
  or `live`. `initial` is a scenario block applied on top (valves/others, set, ln2, add_gas, add_air,
  pressure, pressure_air, temperature, settle).

**Predictions.** `expect` is the AI's prediction, written before the run: `{key: [low, high] | true/false |
number}`, scored at the end, each PASS or FAIL beside what happened ("YOUR PREDICTIONS: 3 of 4 right").
Keys: any series key (PI-n, TI-n, LI-n, P:/T:/cond: of a bottle or chamber, lost, LN2:<dewar>), `max:`/`min:`
of one over the run, `P:<any tag>` (its zone's pressure), `cond:<any tag>`, and `damaged:<pump>`,
`ruptured:<disk>`, `on:<pump>`, `open:<valve>`, `liquid:<flask>`, `event:<kind>` as true/false. A mistyped
key is refused before the run, with the list. A FAIL is either the AI's misunderstanding or a limit of the
model, and the instructions ask it to say which. One example, from the live rig on 12-20: "SV-1 opens, so
PI-1 falls" fails, because XV-1, between XB-1 and PI-1, is a hand valve nobody had set, so the model took it
as shut.

They talk to `XSPHERE_GASNET_URL` (default the panel's /gasnet, live since the 2026-12-20 14:38 restart). To
use a standalone page instead: `XSPHERE_GASNET_URL=http://127.0.0.1:8020`.

## Next

- Track the state between reads instead of rebuilding it each time, so a sealed bottle's contents follow from
  when it was last open to a gauge.
- Optional heat-limited evaporation per volume, a lag on the walls, and the PLC's LN2 ladders (auto-open and
  auto-close, the 920 s timer).
