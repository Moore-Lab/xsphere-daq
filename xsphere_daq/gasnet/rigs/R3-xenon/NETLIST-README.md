# Xenon gas handling system: netlist and drawings

Moore Lab. **Rev B, 2026-12-20.** 79 components, 69 pipes, 6 signals, 6 thermal couplings.

| file | what it is |
|---|---|
| `xenon-netlist.psch` | **the netlist, and the source of truth.** Plain text; edit this one |
| `xenon-netlist.json` | the same netlist as JSON, plus every port's position, kind and flow role under `nodes` |
| `drawings/xenon-detail.pdf` | everything, including fittings, tubes and plugs |
| `drawings/xenon-basic.pdf` | the same system without the fittings, tubes and plugs. `CF-1` stays because the line type changes there |
| `drawings/xenon-connections.pdf` | the detail view with the connection hardware in red |
| `original-sheets/P&ID-1..3.pdf` | the hand-made sheets this started from (rev A, 2025-03-01) |

**The original sheets are rev A and older.** They do not show the science chamber, the
LN2 system, xenon supply 3, the pneumatic valves or `PI-4`. They also show a cap at
`VCR-4`, where supply 3 now connects, and an arrow above `VCR-9` that rev B removed on
purpose. The three new drawings share one title block, so tell them apart by file name.

This folder is a copy. The master is `designs/R3-xenon/R3.psch` in the `flow-suite`
repository, where the fuller notes are (`designs/R3-xenon/NOTES.md`). Editing the copy
here leaves the JSON and the PDFs out of date; they are rebuilt from the master with
`python -m flowsuite.cli.main build designs/R3-xenon/R3.ppro`.

## Reading the netlist

- A connection is `TAG.port -> TAG.port`. Lines only branch at a real part, a `tee`
  or `cross`.
- `[pipes]` carry fluid. **The arrow is not a flow direction.** It is the order the
  line was written in. Only the burst disks, the pumps and the regulator are one-way; in the JSON their
  ports have `role` `in` or `out`, and everything else is `any`.
- `[signals]` are instrument leads. `[thermal]` is heat only: no fluid crosses it,
  and its arrow means nothing.
- `[placement]` and `[routes]` are where things sit on the page (y grows downward).
  They carry no engineering meaning; ignore them for simulation or a parts list.
- A port in the JSON with `connected: false` is **not specified**: neither capped nor
  open. These are the four LN2 vents, the solenoid coils, the air lines of
  the pneumatic valves, the heater leads, and the base and wall of `XB-3`.
- `gap=12` on one pipe is a drawing hint, not a dimension.
- A dotted key such as `sim.volume=1.50` may be added to any entry. The tool that
  reads this format carries it through untouched.

Tags: `XB` xenon bottle, `SC` science chamber, `DW` LN2 dewar, `JK` LN2 jacket,
`CR` cryostat, `XV` hand valve, `PV` needle valve, `AV` pneumatic valve, `SV` solenoid valve, `RG` regulator, `BD` burst
disk, `G` getter, `VP` vacuum pump, `HTR` heater, `PI`/`TI`/`LI`/`AI` pressure,
temperature, level and analyser indicators, `VCR`/`CF` fittings (some of them tees or
crosses: go by the type), `TE` tube, `MNPT` plug, `ATM` atmosphere.
Not from the original sheets: every `ATM`, `SC`, `TI`, `HTR`, `DW`, `SV`, `AV`, `RG`,
`JK`, `CR` and `LI` tag, plus `XV-9/10/11`, `XB-3`, `PI-4`, `T-9`, `T-10` and `X-4`.

## Confirmed by Lucas

`CF-1` is the VCR-to-ConFlat adapter. `SC-1` has three temperature sensors and three
heaters. The sheets not included here (4 and 5 of 5) are more detail views of the same
system.

## Open questions. Do not treat these as settled

1. **No boil-off vent or relief is drawn** on `DW-1`, `JK-1`, `JK-2` or `CR-1`, and
   `SC-1` is heated with no relief on its side of `XV-9`. None was described. Do not
   read that as "none is needed".
2. **The `VCR-3` cross has no relief of its own.** `RG-1` feeds it from `XB-3`; with
   `XV-1` shut and `XV-2` or `AV-3` shut, no burst disk can see it.
3. **All line sizes are invented.** VCR, ConFlat and NPT follow the sheets' tags;
   the `-4`, `2.75` and `1/4` do not appear on them. A pipe with no spec (LN2, the
   chamber branch, most of the supply 3 leg, the pump exhaust) has no known line type.
4. Nothing says what drives `SV-1/2/3` and `AV-1/2/3`, or whether they fail open or
   closed.
5. `VCR-9` is a tee on the sheets. With the arrow above it removed it has two
   connections and is typed as a plain fitting.
6. `AV-1` and `AV-3` are each in series with a tube (`TE-5`, `TE-2`); which side of the
   tube they sit on was not given.
7. `XV-9`, `XV-10` and `XV-11` are assumed to be hand valves.
8. "Both also have a level sensor" was read as both LN2 jackets (`LI-1`, `LI-2`).
9. `PV-1/2` (needle valves), `VP-1` (diaphragm pump), `VP-2` (turbo pump), `G-1`
   (getter) and `BD-*` (burst disks) are identified from their symbols and tags. The
   sheets do not say so in words.
10. No fittings are listed on the parts added in rev B, because none were described.

No volumes, pressures, temperatures or flow rates are in the netlist.

## Components

| tag | type | label |
| --- | --- | --- |
| ATM-3 | atmosphere | Atmosphere |
| VCR-12 | vcr_fitting |  |
| BD-3 | burst_disk |  |
| VCR-11 | tee |  |
| TE-6 | welded_tube |  |
| XB-2 | gas_bottle | Xe supply 2 |
| MNPT-2 | mnpt_thread |  |
| TE-5 | tube |  |
| AV-1 | pneumatic_valve |  |
| PV-2 | needle_valve |  |
| XV-7 | manual_valve |  |
| VCR-8 | cross |  |
| XV-5 | manual_valve |  |
| T-10 | tee |  |
| PI-4 | pressure_indicator |  |
| T-9 | tee |  |
| VCR-9 | vcr_fitting |  |
| BD-2 | burst_disk |  |
| VCR-10 | vcr_fitting |  |
| ATM-2 | atmosphere | Atmosphere |
| XV-9 | manual_valve |  |
| SC-1 | chamber | Science chamber |
| TI-1 | temperature_indicator |  |
| TI-2 | temperature_indicator |  |
| TI-3 | temperature_indicator |  |
| HTR-1 | heater |  |
| HTR-2 | heater |  |
| HTR-3 | heater |  |
| XV-6 | manual_valve |  |
| VCR-5 | tee |  |
| TE-2 | tube |  |
| AV-3 | pneumatic_valve |  |
| XV-2 | manual_valve |  |
| VCR-3 | cross |  |
| PI-1 | pressure_indicator |  |
| VCR-4 | vcr_fitting |  |
| XV-10 | manual_valve |  |
| RG-1 | regulator |  |
| XV-11 | manual_valve |  |
| XB-3 | gas_bottle | Xe supply 3 |
| XV-1 | manual_valve |  |
| VCR-1 | tee |  |
| BD-1 | burst_disk |  |
| VCR-2 | vcr_fitting |  |
| ATM-1 | atmosphere | Atmosphere |
| TE-1 | welded_tube |  |
| XB-1 | gas_bottle | Xe supply 1 |
| MNPT-1 | mnpt_thread |  |
| VCR-6 | vcr_fitting |  |
| PV-1 | needle_valve |  |
| XV-3 | manual_valve |  |
| G-1 | gas_purifier | Getter |
| XV-4 | manual_valve |  |
| TE-3 | welded_tube |  |
| TE-4 | welded_tube |  |
| AV-2 | pneumatic_valve |  |
| VCR-7 | cross |  |
| PI-2 | pressure_indicator |  |
| CF-1 | vcr_cf_adapter |  |
| CF-2 | tee |  |
| PI-3 | pressure_indicator |  |
| CF-3 | tee |  |
| AI-3 | analyser_indicator |  |
| XV-8 | manual_valve |  |
| CF-4 | cf_flange |  |
| VP-2 | turbo_pump | Turbo |
| VP-1 | diaphragm_pump | Backing |
| ATM-4 | atmosphere | Atmosphere |
| DW-1 | dewar | LN2 dewar |
| X-4 | cross |  |
| SV-1 | solenoid_valve | LN2 to Xe supply 1 |
| SV-2 | solenoid_valve | LN2 to Xe supply 2 |
| SV-3 | solenoid_valve | LN2 to cryostat |
| JK-1 | cryo_vessel | LN2 jacket |
| LI-1 | level_indicator |  |
| JK-2 | cryo_vessel | LN2 jacket |
| LI-2 | level_indicator |  |
| CR-1 | cryo_vessel | Cryostat |
| LI-3 | level_indicator |  |

## Pipes (fluid)

| from | to | line spec |
| --- | --- | --- |
| VCR-11.a | BD-3.in | VCR-4 |
| BD-3.out | VCR-12.a | VCR-4 |
| VCR-12.b | ATM-3.a | VCR-4 |
| VCR-11.c | TE-6.a | VCR-4 |
| TE-6.b | XB-2.out | VCR-4 |
| XB-2.base | MNPT-2.a | 1/4-npt |
| VCR-11.b | TE-5.a | VCR-4 |
| TE-5.b | AV-1.a | VCR-4 |
| AV-1.b | PV-2.b | VCR-4 |
| PV-2.a | XV-7.a | VCR-4 |
| XV-7.b | VCR-8.a | VCR-4 |
| VCR-8.d | XV-5.a | VCR-4 |
| XV-5.b | T-10.a | VCR-4 |
| T-10.c | PI-4.p | VCR-4 |
| T-10.b | T-9.b | VCR-4 |
| T-9.a | VCR-9.a | VCR-4 |
| VCR-9.b | BD-2.in | VCR-4 |
| BD-2.out | VCR-10.a | VCR-4 |
| VCR-10.b | ATM-2.a | VCR-4 |
| T-9.c | XV-9.a | not given |
| XV-9.b | SC-1.in | not given |
| VCR-8.b | XV-6.a | VCR-4 |
| XV-6.b | VCR-5.a | VCR-4 |
| VCR-5.b | TE-2.a | VCR-4 |
| TE-2.b | AV-3.a | VCR-4 |
| AV-3.b | XV-2.a | VCR-4 |
| XV-2.b | VCR-3.a | VCR-4 |
| VCR-3.d | PI-1.p | VCR-4 |
| XB-3.out | XV-11.b | not given |
| XV-11.a | RG-1.in | not given |
| RG-1.out | XV-10.b | not given |
| XV-10.a | VCR-4.b | VCR-4 |
| VCR-4.a | VCR-3.b | VCR-4 |
| VCR-3.c | XV-1.a | VCR-4 |
| XV-1.b | VCR-1.b | VCR-4 |
| VCR-1.c | BD-1.in | VCR-4 |
| BD-1.out | VCR-2.a | VCR-4 |
| VCR-2.b | ATM-1.a | VCR-4 |
| VCR-1.a | TE-1.a | VCR-4 |
| TE-1.b | XB-1.out | VCR-4 |
| XB-1.base | MNPT-1.a | 1/4-npt |
| VCR-5.c | VCR-6.a | VCR-4 |
| VCR-6.b | PV-1.a | VCR-4 |
| PV-1.b | XV-3.a | VCR-4 |
| XV-3.b | G-1.a | VCR-4 |
| G-1.b | XV-4.a | VCR-4 |
| XV-4.b | TE-3.a | VCR-4 |
| TE-3.b | VCR-7.b | VCR-4 |
| VCR-8.c | TE-4.a | VCR-4 |
| TE-4.b | AV-2.a | VCR-4 |
| AV-2.b | VCR-7.d | VCR-4 |
| VCR-7.c | PI-2.p | VCR-4 |
| VCR-7.a | CF-1.vcr | VCR-4 |
| CF-1.cf | CF-2.b | CF2.75 |
| CF-2.c | PI-3.p | CF2.75 |
| CF-2.a | CF-3.b | CF2.75 |
| CF-3.c | AI-3.p | CF2.75 |
| CF-3.a | XV-8.b | CF2.75 |
| XV-8.a | CF-4.b | CF2.75 |
| CF-4.a | VP-2.in | CF2.75 |
| VP-2.out | VP-1.in | not given |
| VP-1.out | ATM-4.a | not given |
| DW-1.out | X-4.b | not given |
| X-4.c | SV-1.a | not given |
| X-4.d | SV-2.a | not given |
| X-4.a | SV-3.a | not given |
| SV-1.b | JK-1.in | not given |
| SV-2.b | JK-2.in | not given |
| SV-3.b | CR-1.in | not given |

## Signals (instrument leads)

| from | to |
| --- | --- |
| SC-1.t1 | TI-1.p |
| SC-1.t2 | TI-2.p |
| SC-1.t3 | TI-3.p |
| JK-1.level | LI-1.p |
| JK-2.level | LI-2.p |
| CR-1.level | LI-3.p |

## Thermal couplings (heat only, no fluid path)

| from | to |
| --- | --- |
| HTR-1.heat | SC-1.h1 |
| HTR-2.heat | SC-1.h2 |
| HTR-3.heat | SC-1.h3 |
| SC-1.cold | CR-1.cold |
| XB-1.wall | JK-1.cold |
| XB-2.wall | JK-2.cold |
