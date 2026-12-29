# xsphere rig: system model for the bench-side AI

Assembled 2026-10-22 by a read-only study: six reader reports covering registers, thermal, gas, operations, history and DAQ, plus one live check at 15:45:54 EDT. Two skeptics then checked it against the primary sources, and their 32 corrections are folded in. All times are EDT (UTC−4) unless marked Z. Values are a snapshot of that day; re-read the registers before relying on any of them.

You are the extra pair of eyes at the bench. The operator owns the conditions and the procedures. You read; you nebulize only through an armed burst on a READY rig (docs/experiment-runs.md); you change nothing else.

**Basis tags:**
- [doc] means a document or notebook says so.
- [code] means the deployed code says so.
- [live] means a live or recorded value.
- [inf] means my inference. Check it before relying on it.

**Evidence keys** (slow-control files are on `origin/main` 2d20373, read with `git show`):

| Key | Source |
|---|---|
| `SY` | slowcontrol/state.yaml |
| `CF` | slowcontrol/config.yaml |
| `PLC` | slowcontrol/drivers/plc.py |
| `STORE` | slowcontrol/state/store.py |
| `GRAD` | controllers/gradient.py |
| `ILK` | controllers/interlocks.py |
| `CAL` | slowcontrol/calibration/rtd_calibration.json (+ extras/RTD_Calibration_Report.md) |
| `SA` | SYSTEM_ARCHITECTURE.md. Dated 2026-04-12 and stale on sensors. |
| `OPS` | OPERATIONS.md |
| `WEB`, `GUI` | webcontrol/app.py and templates/index.html |
| `LP` | drivers/levelprobe.py |
| `FW` | GHS ESP32 firmware main.cpp@4dc3290, the submodule pin, read through gh api |
| `FW+` | GHS commit c829f02 (2026-10-14). This is what is deployed; it adds Setra #4. |
| `MPR` | level-board firmware main.cpp@3923f5d |
| `P&ID` | GHS repo P&ID-1/2.png, Rev A, 2025-03-01 |
| `SWAP` | origin/claude/swap-top-bottom 140b5af (Lucas, 2026-10-15; latest 18d9a98, 2026-10-23). Deployed on the Pi by 2026-10-24; not on origin/main. |
| `AIC` | unmerged origin/claude/ai-control-api, aicontrol/README.md and zones.py. Running on the Pi anyway. |
| `PERS` | unmerged claude/pid-state-persistence 467d2ab |
| `EJ`, `SAT`, `RDY` | DAQ repo: xsphere_daq/experiment.json, saturation.py, readiness.py |
| `DSL` | DAQ docs/session-log.md |
| `MCT` | thorlabs-mc2000b/docs/transcripts/fw-4.16.md: the chopper's replies, measured byte for byte on 11-02 |
| `XR` | DAQ docs/experiment-runs.md |
| `L@hh:mm` | GET http://xbox-pi:8088/api/state at that time |
| `D@hh:mm` | GET of the DAQ panel at 127.0.0.1:8000 at that time |
| `SNAP` | saved Pi snapshots from 00:32, 00:44 and 11:47 |
| `HIST` | history_pre_restart_20261022.json: DAQ 5 s rows from 10-21 18:14:57 to 10-22 15:20:19 |
| `AIH` | GET http://xbox-pi:8089/api/v1/history (the aicontrol service running on the Pi from the unmerged `claude/ai-control-api` branch). It reads InfluxDB with the Pi's token. One reader used it although the study's brief said not to use InfluxDB without the operator's OK; the operator has not yet said whether the bench AI may. Treat AIH numbers as reported, not re-verified. |
| `N:S26`, `N:S25`, `N:L25`, `N:L26` | Notion notebooks: Siddhant 2026/2025, Lucas 2025/2026 (entry date given) |
| `N:XFR` | Notion 'Xe Fill and Recovery' |
| `N:GHS` | Notion 'Gas Handling System' BOM |
| `N:TNM` | Notion 'Thermal Network Model' |
| `N:SC` | Notion 'Slow Control' |
| `N:CT` | Notion 'Cryostat Tests' |
| `N:XDM` | Notion 'Xenon droplet mechanisms' |
| `N:SFC` | Notion 'Sketchy Fill Calculation' |
| `N:LWD` | Notion 'Long Working Distance Imaging System' |
| `N:OPT` | Notion 'Optics' |

---

## 1. What the rig is, and the goal

xsphere makes, and tries to trap, micro-droplets of liquid xenon (LXe).

**The cube.** A 2.75" CF stainless cube with 5 viewports and 1 nipple hangs inside an outer vacuum chamber (OVC). Its internal volume is about 0.44 L including the nipple, tube and feedthrough [doc N:SFC].

**Cooling.** An LN2 vessel cools an aluminium "tree" under it. From the tree, copper braids run to:
- two CF clamps on the cube's top and bottom flanges;
- one clamp on the Xe-tube flange (the "nozzle" zone).

Each of the three clamps carries a cartridge heater on a CLICK PLC PID loop, powered by an R&S NGE103 [doc SA:22-51, N:S26 4/13-17; code PLC:241-280].

**Xenon.** Xenon from a 1 L bottle on the gas-handling cart (GHS) flows down a tube and through a sintered brass nozzle into the cube [doc SA:46-50, N:XDM]. At about 165 K and about 1 bar it condenses and pools on the bottom window [doc N:S26 5/29/2026].

**Mist and trap.**
- A nebulizer driven by Rigol DG822 CH1 (sine 113 kHz, 10 Vpp, −5 V offset, high-Z) turns liquid into mist [live D@15:46; EJ:17-21].
- At cube centre sit a diamagnetic pole-piece trap and a vertical green trapping beam [live camera frames; doc N:S26].
- Four cameras watch.

**The open problem** is that mist falls and evaporates almost at once. The goal is vapour around the trap that is saturated. That means:
- liquid is present in the cube;
- the coldest surface in the gas volume is a cube wall;
- the walls are near-isothermal at T_sat(P).

Scale [inf, conduction-limited evaporation, consistent with the MCP physics anchors]:
- a 10 µm drop lives about 1 s per K of superheat (scales as d²/ΔT);
- it settles at about 1 cm/s.

**Ownership.** The slow control on the Pi (xbox-pi) owns temperatures, LN2, GHS valves and turbos. The DAQ panel on this PC owns the cameras, the generator, the scope and (from its next restart) the optical chopper, and only reads slow control over HTTP GET [code WEB:124-146; DAQ slowlink.py:89-123].

## 2. Physical layout

The diagram is a side view, not to scale. Camera faces are mostly unknown.

```
        GHS cart --[Valve B]--bellows--[Valve A] + chamber burst disk   (room T, cryostat top;
                                                     burst disk here since 8/17/2025, N:L25)
                                           |  Xe tube (SS, weak thermal link) down a feedthrough
 ===================== OUTER VACUUM CHAMBER  (vac_outer, PTR90 #2; mylar) =====================
 ||  XV3 (LN2) ==> [ LN2 VESSEL ]  level probe inside (MPR121)   |                           ||
 ||                     | bolted base (joint material unknown)   |                           ||
 ||                [ Al TREE ]  <- PLC RTD4 = "t_lnvessel_base"  |                           ||
 ||               //    ||   \\========= Cu braids (doubled 6/2026) ======\\                ||
 ||       braids //     || braids                     [Xe-tube flange clamp: HTR3 + LJ RTD1] ||
 ||             //      ||                                        | sintered brass nozzle    ||
 ||  [clamp, physical TOP flange]  HTR2 + PLC RTD6 (*)            | Xe tee                   ||
 ||             |          +------ top viewport -------+          |                          ||
 ||             +--------->|                           |<== nipple (back face) =============||
 ||  side viewports        |   Xe CUBE 2.75" CF         |                                    ||
 ||  (front faces nozzle,  |   trap at centre           |   LJ RTD2 / RTD3 pills in walls    ||
 ||   left, right) -> OVC  |                           |                                    ||
 ||   windows -> cameras   +---- bottom viewport -------+   (LXe pools on this window)       ||
 ||  [clamp, physical BOTTOM flange] HTR1 + PLC RTD5 (*) (RTD5 stuck)   <== braids from tree ||
 ||                               ^ green beam up from a mirror under the OVC                 ||
 =============================================================================================
 (*) physical side per the 2026-10-15 test (SWAP). Since the swap deploy (by 2026-10-24)
     the software names match: HTR1 / RTD5 / LJ-RTD2 is "bottom", HTR2 / RTD6 / LJ-RTD3 is
     "top". Before it, the software called them the other way round (§3.5).
```

**OVC.** Insulation vacuum around the vessel, tree, cube and nozzle. It has 2.75" Thorlabs windows in line with the cube viewports. Their clear aperture is 38.1 mm at 83.5 mm from the trap, so imaging NA is at most about 0.22 [doc N:LWD, N:SCH]. The mylar was replaced on 6/25/2026 [doc N:S26].

**LN2 vessel and tree.**
- The vessel is the only heat sink. No thermometer sits in the LN2 itself [doc SA; code SY:114-118].
- The tree has Al walls plus top and bottom pieces, about 1370 J/K in total [doc N:TNM].
- Thermal grease replaced indium at the tree's internal joints (walls to top and bottom pieces) on 6/25/2026. The vessel-to-tree joint material is not described [doc N:S26 6/25, 1/19].
- The tree has 14 straps per cold finger, about 0.73 K/W in total. The nozzle-clamp braids were doubled on 6/25/2026 because the nozzle lagged [doc N:TNM, N:S26 6/25].

**Clamps.** Two CF clamps on the cube's vertical flanges carry HTR1 and HTR2 and the PLC RTD5 and RTD6 pills [code SY:119-128, PLC:254-256]. Clamp contact has been a recurring problem [doc N:S26 3/31, 6/17, 6/25]:
- loose screws in 3/2026;
- bending braids that offset the clamps vertically;
- loose RTD pills in 6/2026.

Face clamps (G10, then printed resin since 6/23/2026) are thermally negligible: about 1600 K/W in the model [doc N:CT 09/08/2025, N:TNM].

**Cube.**
- A new cube was installed 3/31 to 4/24/2026 [doc N:S26].
- Volumes: cube 0.172 L, viewports 0.046 L, nipple 0.125 L, tube and feedthroughs about 0.09 L [doc N:SFC].
- Heat capacity about 625 J/K [doc N:TNM].
- Viewports [doc SA:46, N:S26 2/4-2/5, 3/31]:
  - top and bottom windows have been AR-coated for 532 and 1064 nm since 3/31/2026;
  - three side viewports: "front" faces along the nozzle axis, plus left and right;
  - the nipple is on the back face.

**Xe path.** The Xe tube comes down from a top feedthrough. Its flange carries LJ RTD1 and the HTR3 clamp with braids. Then come the nozzle, the Xe tee and the cube [doc N:S26 4/24, SA:46-50]. Thermal resistances: Xe tube 4262 K/W, tee 38 K/W, so the nozzle flange is set by its own braids and heater, not by the cube [doc N:TNM].

**Nozzle.** A capped cylinder of sintered brass spheres: 7/8" OD × 1.5", about 2 mm wall, about 300 µm spheres, 40 µm rating. It is fed by a 0.42" ID × 1 m tube through a bellows [doc N:XDM].

**Trap.** Four lapped Hiperco-50 pole tips converge in an X at cube centre [live wide frame D@15:25]. The bench assembly on 5/27/2026 had a top gap of about 125 µm, a bottom gap of about 250 µm and about 470 µm between them [doc N:S26 5/27]. A 2026-09-02 warmup capture shows frost on all four tips, so the trap is in the cold cube [inf]. Notion (last edited about 2026-07-03) records it only as a bench device [doc].

## 3. Thermal network

**Thermal model and page (2026-12-20/21).** A 105-node network of the cryostat built from the CAD (no FEA), fitted on the hold logs, is `thermal-suite/projects/xsphere_cryostat/` (its docs/REPORT.md; the page: docs/thermal.md). Heaters are 24 V / 36 W cartridges (Lucas 12-20): 28.9 W each at 21.5 V. The panel's **Thermal** tab (/thermal; standalone: `python -m xsphere_daq.thermal serve --port 8021`) paints the CAD with the model's temperatures, keeps a model beside the rig driven by the measured heater watts and RTD4 (its walls against the RTDs, and the trap, which has no sensor), shows where the walls settle for given setpoints with what-ifs, sends setpoints and XV3 through /slow/api/set (signed-in people only), and has a Demo with presets (xenon on a held tree or on the LN2 thermostat, krypton, a step, cool-down, warm-up).

### 3.1 Temperature sensors

Live values are from L@15:46 on 10-22 and are fresh unless noted. Rows use today's names (the swap was deployed after that, §3.5); a 10-22 value belongs to the hardware channel in its row, which then had the other name.

| Register(s) | Physical location | Device / channel | Health now | Basis / evidence |
|---|---|---|---|---|
| `t_cube_top_cal` (`t_cube_top`, `r_cube_top(_cal)`) | Cube wall pill (green), **the physical TOP wall**. Called "bottom" before the swap deploy. | LabJack T7 AIN4/5, alias `rtd3`, DF212. Gain 0.997531, offset −0.065161 Ω. Reference for TC1 and TC4. | 10-22: 264.73 K (avg60 264.01); 10-24: avg60 166.78 K. Noisiest: 0.7-0.87 K per sample. Raw +0.76 K at 264 K, about +0.5 K at 165 K. | live; CF:198; CAL; SWAP |
| `t_cube_bottom_cal` (+ raw, r) | Cube wall pill (blue Lakeshore PT100), **the physical BOTTOM wall**, under the trap where LXe pools. Called "top" before the swap deploy. | LabJack T7 AIN2/3, 4-wire, 200 µA, EF index 40. Alias `rtd2`, mirrored to PLC DF211. Calibration gain 1.000501, offset −0.134148 Ω. | 10-22: 265.17 K (avg60 264.93); 10-24: avg60 169.47 K. Noise 0.5-0.6 K per sample. Raw reads +0.2 K high at 264 K, +0.26 K at 165 K. **Triple point (10-25, holds 4 and 8, three phases on the window):** `t_cube_bottom_cal` reads 163.19-163.21 K, so it is **+1.79 K** high at 161.405 K. The bottom PID value (`rtd2`) reads 163.46-163.48 K (+2.06 K). Part of this is the wall-to-liquid gradient with the heater on, not only sensor error. | live; code CF:196-198, SY:48-52; CAL; SWAP; AIH 10-25 |
| `t_cube_nozzle_cal` (+ raw, r) | White pill on the **Xe-tube flange**, beside the nozzle clamp and HTR3. **Not on the cube.** | AIN0/1, alias `rtd1`, DF210. Gain 1.000857, offset −0.201785 Ω. Reference for TC3. | 264.25 K (avg60 264.41). Quietest: 0.23-0.28 K. Raw about +0.38 K at 165 K. | live; doc N:S26 4/13-17, 4/24 |
| `t_lnvessel_base` | Old 3-wire PT100 pill **on the Al tree** under the vessel base | CLICK C0-04RTD ch1 (DF1) → `plc/rtd/4`, alias `rtd4`. Uncalibrated, 0.1 K steps, about 0.03 K noise. | 259.15 K, warming about 1.8 K/h. 295.85 at 00:32, 283.75 at 00:44 (filling), 251.25 at 11:47. | live, SNAP; code PLC:125-142; doc N:S26 5/4 table |
| `t_top_clamp` | Clamp on the physical TOP flange (HTR2). Called "bottom" before the swap deploy. | C0-04RTD ch3 (DF3) → `plc/rtd/6` | 10-22: 263.75 K; 10-24: avg60 165.15 K. Tracks the cube within about 1-2 K. Read about 3-4 K below the LJ RTDs when warm. Uncalibrated. | live; code PLC:131-135 |
| `t_bottom_clamp` | Clamp on the physical BOTTOM flange (HTR1). Called "top" before the swap deploy. | C0-04RTD ch2 (DF2) → `plc/rtd/5`, re-read every 1 s, so the frozen value comes from the RTD module input, not the Pi | **STUCK at 200.75 K (−72.4 °C)** in every sample from 10-22 00:11 to now (still on 10-24), while the cube went 302 → 236 → 265 → 167 K; earlier onset unknown. Shows "fresh". If it was already stuck on 10-15, SWAP's test could not have paired RTD5 with HTR1 (§3.5). | live, SNAP; runs/journal.jsonl |
| `dt_cube_lr` / `dt_cube_fb` | Type-K differential gradiometers TC1 and TC4 across cube faces. Face labels conflict (§8). | AIN6/7 and AIN12/13, EF 22, both referenced to rtd3 | **NO DATA.** emf_mv 0.0 and cjc_k 0.0 in every payload. cjc comes from the T7's own cold-junction reading (≈295 K whatever is attached), so both being 0 on all four channels points to the type-K AIN_EF not being active on the T7 (a configuration or readout fault, possibly recoverable in software), not four failed thermocouples. The ±0.01 K is polynomial residue; lr equals fb sample for sample. Exclude from all use. | live raw `labjack/tc/1,4`; LJ controller.py:236-269 [inf] |
| `dt_nipple` | TC3 along the nipple | AIN10/11, referenced to rtd1 | **NO DATA** (emf 0, cjc 0) | live |
| `dt_lnvessel_base` | TC2 between LN2 vessel and tree | AIN8/9, referenced to rtd4 | **NO DATA.** A placeholder (−0.003 to −0.047 K) that tracks the rtd4 reference; TC2 was also noted "not working" on 5/4/2026. | live, SNAP; doc N:S26 5/4 |
| `t_omega_tc_1..4`, `t_omega_rtd_1..2` | Nothing attached | Omega RDXL6SD over USB Modbus | **INVALID** (never seen). Last read 2026-08-08. CF:37 says the logger is "no longer in use". | live; code CF:37-62 |
| `dt_vertical_meas`, `dt_longitudinal_meas` (derived) | `t_cube_bottom − t_cube_top` and `t_cube_nozzle − t_cube_top`: since the swap deploy, physical bottom − top (rtd2 − rtd3) and nozzle − top (rtd1 − rtd3) | StateStore expressions on **raw** RTDs | Biased: vertical about −0.25 K at 165 K and −0.56 K at 264 K (10-24: 2.04 K raw against 2.29 K calibrated); longitudinal about −0.1 K at 165 K. Before the deploy (rtd3 − rtd2) the vertical bias had the opposite sign. | code SY:1087-1103; inf from CAL |

### 3.2 Heaters and PID zones

| Zone | PID block (PLC regs) | PWM coil → SSR | NGE103 ch | Heater | Physical place | Normal PV expr | Live (10-24) |
|---|---|---|---|---|---|---|---|
| `top`, "Zone 2 (top)" | PID2 DF125-149 (pv_raw DF136); mode DF177/178 | Y003 | ch2 | HTR2 | clamp on the physical **TOP** flange | `rtd3` | Regulating: SP 170, output about 50 %. Kp 35 / Ki 311. Called "bottom" before the swap deploy. |
| `bottom`, "Zone 1 (bottom)" | PID1 DF100-124 (SP DF100, OUT DF108, pv_raw DF111, PV DF112); mode DF175/176 | Y004 | ch1 | HTR1 cartridge | clamp on the physical **BOTTOM** flange | `rtd2` | SP 165, output 0 % with PV about 4 K above SP. Kp 41 / Ki 158. Called "top" before the swap deploy. |
| `nozzle` | PID3 DF150-174 (pv_raw DF161); mode DF179/180. **SP register unresolved:** the code uses DF150, while plc.py's own header, comment and SA say DF151 ("verify on live system"). | Y002 | ch3 | HTR3 (moved from the cold-finger base in 4/2026) | Xe-tube flange clamp | `rtd1` | Regulating: SP 172, output about 40 %. Kp 14 / Ki 565. |

All three blocks run **PI** (controller_type "pi", C107/C147/C187 = 0), so the Kd values (PID1 26, PID2 51, PID3 94) are unused. Gain provenance is unknown; Notion records an HTR3 autotune on 5/20/2026.

Evidence: code PLC:9, 236-280, 342-346, 1361-1384; SY:639-794; SA:591-603; live; doc N:S26 5/19-20; PERS (normal expressions as of 2026-10-12).

**Heater power.**
- Documents say 36 W. The 2025 order was for 24 V 40 W ¼" cartridges, and 8-15 Ω was measured on 3/3/2026 [doc SA:93-99, N:L25, N:S26 3/3].
- The NGE is set to 21.5 V with a 1.5 A limit and a 33.6 W per-channel cap (current limit ≤ 33.6/V) [live; code CF:68-86].
- An SSR that is on therefore delivers min(V²/R, I²R): about 18 W (8 Ω, current-limited) to about 31 W (15 Ω) over the measured 8-15 Ω [inf; SA:95].
- `nge_chN_output = true` means only that the rail is up. Heat flows only while the PLC PWMs the SSR (PWM period undocumented). Read heat from `pid_*_output` and `nge_chN_power` avg60 [code SY:796-803].

**How the PID gets its PV.** Each poll, the Pi writes the block's pv_raw from `pid_*_pv_expr` and re-asserts the setpoint from `pid_*_setpoint_expr` [code PLC:400-413, 1282-1384].
- Valid identifiers: `rtd1-6`, `tc1-4`, DF/DS/C registers.
- **`rtd1-3` resolve to the RAW LabJack readings**, not the `*_cal` values (as do the DF210-212 mirrors and the PV interlock). Setpoints are therefore in raw-RTD units: near 165 K the calibrated wall sits about 0.26 K (rtd2), 0.51 K (rtd3) and 0.38 K (rtd1) below a setpoint [code PLC:1080-1103; CAL inverted through CVD].
- No ladder rung copies the LabJack mirror DF210-212 into pv_raw, at least not now: PV has read exactly 500 K for days while the un-tripped driver writes ~265 K into the mirror every poll [live + inf; the code itself says "possibly by a ladder rung", PLC:690-694].
- With empty expressions, the PV freezes at whatever was last written.
- Expressions live only in driver memory on main; persistence is on the unmerged PERS branch.

### 3.3 How heat flows

1. LN2 at 77 K → bolted base → Al tree → braids (about 0.73 K/W per cold finger) → clamps → cube walls by clamp contact. The Xe-tube flange is cooled by its own braids [doc N:TNM, SA:29-49].
2. **Heat in:** 300 K radiation onto walls and windows (at most about 0.84 W at 77 K in the model), plus the heaters [doc N:TNM].
3. **Base temperature with no heat** is about 115 K for the chamber and 150 K for the nozzle (5/15/2026, before the nozzle braids were doubled). It was about 120 K in 2025 [doc N:S26 5/15, N:L25 09/23/2025].
   - Holding 165 K therefore needs the heaters running continuously.
   - If the PIDs park while LN2 is present, the cube drifts below 161.4 K and **xenon freezes** [inf].
4. **Lags.** For a 10 K step the cube's time constant is about 45-51 min, the clamps' 11-23 min (measured on the old cube) [doc N:S26 2/18/2026].
   - Suggested ramp: ≤ 0.4 K/min.
   - Sweeps have used 2.5 K steps with 40 min dwell [doc N:S26 5/27]; OPERATIONS suggests −5 K steps with 600 s dwell [doc OPS:306-315].
   - **The trap lags the bottom RTD.** The trap is mounted on washers, a standoff from its flange, so it responds slowly to temperature changes read by the bottom RTD. Its time constant is unmeasured. The vapour at the sphere therefore keeps the old conditions for a while after a setpoint change [Lucas, 10-29].
5. **Observed on 10-22** [live HIST]:
   - The nozzle RTD cools first and fastest: peak 10-min rate −83 K/h against about −64 K/h for the cube walls.
   - While warming, the tree runs 4-6 K below the cube [SNAP; live].
   - Passive warm-up runs at about 3 K/h, falling to about 2 K/h, which implies a net leak of order 0.5-1 W [inf].
6. **Cold spots outside the cube RTDs' view** are a known failure mode:
   - xenon has cryopumped onto the Xe tube or tee through thermal touches, and the cryostat was reopened in 6/2026 to fix them [doc N:S25 10/7/2025, N:S26 6/17, 6/25];
   - on 10-15, during warm-up, P tracked a vapour curve about 7 K below the coldest cube RTD [live AIH];
   - on 10-25, after a freeze with the heaters off, the solid left the bottom window within 10 min (02:59-03:06, the bottom being the warmest wall). Then Setra #1 sat at its floor (below 1 mbar) from 04:04 to 07:35 although the nozzle RTD reached 117 K (about 11 mbar over solid). At 08:44 P put the coldest xenon at 118 K against the nozzle's 125.9 K. So either a cold spot holds the xenon, or the RTDs read several K high at 100-130 K. Read the pressure, not the walls or a clear top-down window, for where the xenon is and when it will melt [live AIH].

### 3.4 PV interlock and its surrogates

**Mechanism** [code PLC:685-805, CF:24-35; live].
- `PlcDriver._write_labjack_to_plc` watches the **raw** LabJack RTD1-3 (not the clamps, not the calibrated values).
- If any channel is stale for more than 10 s, or outside [min_k, max_k], **all three** zones get pv_raw 500 K, SP 3 K and OUT 0 on every poll; DF210-212 get 226.85 °C and the TC mirrors are zeroed.
- Trip and clear are published retained on edge (and with force at connect and on limit changes).
- **On clear, any active pv_expr / setpoint_expr is re-applied on the next poll**, so a trip inside a running service recovers by itself. After a service restart the expressions are empty, so nothing is restored: that is the current parked state [code PLC:530-534, 776-785, 1361-1384; PERS].
- The config default band is 77-310 K. The live, persisted band is **4-320 K**, so the cold leg is effectively off.

**Why it was parked on 10-22** [code PLC:746-784; live; PERS]. By 10-24 all three zones had expressions again and were regulating.
- Every service start trips the interlock before the first LabJack sample arrives.
- The trip then clears, but `pv_expr` and `setpoint_expr` start empty.
- So since the restart at 2026-10-18 06:15Z, all zones have sat at **PV 500 K / SP 3 K / output 0 %**.
- Meanwhile `pv_interlock_tripped = false` and `gradient_base` = 3.0 (the controller adopts the PLC setpoints).

**Surrogate signature:**
- `pid_*_pv = 500`, `pid_*_setpoint = 3`;
- `pid_*_error = 497` (shown as "fresh");
- `gradient_base/dv/dl = 3/0/0`.

**A zone is really regulating only when all of these hold** [code; AIC guide]:
- `pid_*_pv_expr` is non-empty;
- `pv_expr_value` is fresh and within about 1 K of `pid_*_pv`;
- `0 < output < 100 %`;
- `nge_chN_power` avg60 is above 0.

**Restart hazard:** after a restart with LN2 present, the heaters stop until the operator re-enters the expressions [inf].

### 3.5 Top/bottom naming: the swap is deployed

**Since the Pi took the swap (by 2026-10-24), the register names match the physical sides** [live 10-24]:
- `t_cube_top_cal` = `labjack_cal/rtd/3`, labelled "Xe cube top (LJ RTD3, calibrated)"; `t_cube_bottom_cal` = `rtd/2`;
- `t_top_clamp` = `plc/rtd/6`; `t_bottom_clamp` = `plc/rtd/5` (stuck);
- `pid_top` = "Zone 2 (top)" (PID2, HTR2, NGE ch2 "heater 2, top"); `pid_bottom` = "Zone 1 (bottom)" (PID1, HTR1, NGE ch1 "heater 1, bottom").

The PID gains moved with their blocks (Kp 41 / Ki 158 now sit under `pid_bottom`), so the whole chain was renamed, not only the labels.

- **It came from a branch.** origin/claude/swap-top-bottom (latest 18d9a98, 2026-10-23) and claude/ai-control-plus-swap carry it; origin/main (2d20373) still has the old names, so a redeploy from main would flip them back. **Check the label after any service restart**: `t_cube_top` says "LJ RTD3" under the swap and "LJ RTD2" under the old naming.
- **Older records use the old names.** In everything up to 2026-10-22 (the L@15:46 values here, the DAQ journal and history, the notebook and AIH notes), "top" means LJ RTD2 / PLC RTD5 / PID1 / HTR1 / NGE ch1, the physical bottom. The tables above use today's names and say what each row was called before.

**How the physical sides were settled.** Read the evidence by date: only the 5/14-5/15/2026 notes and SWAP describe the current hardware generation (new cube 3/31-4/24, heaters swapped 5/14).

- **Before 5/14** (pulse test): top = LJ RTD2 + PLC RTD6 + HTR2; bottom = LJ RTD3 + PLC RTD5 + HTR1. The 2/19 and 2/26 notes ("htr 1 is bottom"), the 5/4 table ("HTR1 - Bottom Cube") and the Notion 'Slow Control' page (last edited 3/18) belong here and say nothing about today.
- **After the 5/14 swap** ("swapping htr 1 and 2 so 1 is top"): top = LJ RTD2 + RTD5 + HTR1; bottom = LJ RTD3 + RTD6 + HTR2; the 5/15 entry has "rtd2 (top cube)". This was the naming on origin/main until the deploy.
- **SWAP 140b5af** (Lucas, 2026-10-15, the most recent direct check): the SAME chains, LJ RTD2 + RTD5 + HTR1 + NGE ch1, are physically the **bottom**. AIC zones.py records this as a "HARDWARE FACT". This is what the Pi now runs.

So the disagreement was one whole-chain flip, not a re-pairing. LJ RTD2 was not moved on 5/14, so SWAP needs the wiring to have changed later, and the notebook records exactly that kind of change: on 6/23 the RTD cables were replaced with network-cable wire; on 6/25 the feedthrough connection points were rearranged ("on the airside connections to the labjack i had to account for this", "need to clarify cable colors since network cable colors dont match rtd") and the old pill RTDs were re-installed with grease [doc N:S26 5/14, 6/23, 6/25]. The NGE was added on 10-11.

SWAP rests on the operator's 10-15 test; nothing I can read checks it independently (the gradiometers give no data, RTD5 is stuck). How that test was done is still open (§8).

## 4. Gas handling, vacuum and LN2

**Netlist and simulator (2026-12-20).** The owner's R3 netlist (rev B), with the science chamber, the LN2 system, XB-3 and the pneumatics, is `xsphere_daq/gasnet/rigs/R3-xenon/`. The simulator built on it is `python -m xsphere_daq.gasnet` (docs/gasnet.md). Use it to ask where xenon goes for a valve state and what a sealed region reaches when warm. Its netlist-tag to register map is inferred, so confirm it before relying on it. Note the clash: the netlist's XV-1/2/3 are gas hand valves, while slow control's XV1/2/3 are the LN2 solenoids SV-2/SV-1/SV-3. The panel's **Gas handling** tab (/gasnet, live since the 2026-12-20 14:38 restart; standalone: `python -m xsphere_daq.gasnet serve --port 8020`) draws the netlist with every register on it, keeps what people set for the hand valves (D:\xsphere-data\gasnet), checks the gauges against the valve states, lists the closed valves whose opening would damage a running turbo (more than 1 mbar on its inlet at speed damages it, Lucas 12-20), and runs what-ifs from the live state. Since rev C the netlist also has the outer vacuum as its own circuit (OVC-1, PI-5 = `vac_outer`, gate valve XV-12, OVC turbo VP-4 = `turbo_outer`, backing VP-3); the AI's `gas_state` and `gas_forecast` tools read the same. The LN2 dewar DW-1 holds what its platform scale says (`scale_ln_kg`, litres at 0.807 kg/L; the tare is a signed-in person's to set, on the dewar's popover). A signed-in person can also command the solenoids, pneumatics, turbos and heaters from their popovers, each move checked on the gas model first (docs/gasnet.md "Actuators"); the AI cannot. To understand the model, the AI reads `gas_netlist` (lines, parts, how each is known, the rules) and tests its predictions with `expect` on `gas_forecast` or `gas_demo` (a preset, a blank rig or a setup of its own; docs/gasnet.md "The AI's tools").

**Rev D of the netlist (2026-12-21, Lucas).** (1) The tee between the ballast pneumatic AV-1 and BD3 is now a cross. The gauge that sat by the pump pneumatic and the cold cathode gauge, Setra #1 = `p_xe_cube` (netlist PI-2), is on it. **`p_xe_cube` now reads the ballast XB-2**, not Cross A or the pump line, though the register keeps its name. Updated the same day for it: `xecell` reports the ballast (and warns when the ballast is counted open but reads apart from the cube), and never stands Setra #1 in for a stale Setra #4; `nebcheck` finds the film band on Setra #4 true (in every burst record since 11-25), never on Setra #1 from 12-21; the status email says "Ballast (Setra #1)"; the thermal model takes the cube from Setra #4 only (its session, 13:48). Setra #4 (`p_chamber_setra4`) is still the cube. (2) On the getter leg the hand valve XV-3 now stands between the manifold and the needle PV-1, so the needle's leak no longer reaches the manifold.

**Rev E (2026-12-21, Lucas).** The RGA (netlist AI-3) sits between the hand valve XV8 and the GHS turbo, not on the system side of XV8 as drawn before. It is a correction of the drawing; nothing moved at the rig. PTR90 #1 (`vac_ghs`) stays on the system side, so with XV8 shut it does not read the RGA's pressure (5.10).

**Which gauge reads a volume (Lucas 2026-12-21).** First by range, then by nearness. The Setras are manometers for positive pressure and bottom out around 1 mbar (Setra #4 at 2.2 mbar); PTR90 #1 (`vac_ghs`) reads below 1 mbar and tops out at ~1 mbar with xenon. So below 1 mbar `vac_ghs` gives the pressure of every volume it sees, and above it each volume takes its nearest Setra: the ballast's (`p_xe_cube`) the ballast and the main bottle's (`p_primary_bottle`) the bottle, even with every valve open. An open needle (PV-2 between the ballast and Cross A) does not stop a gauge reading the other side once the flow settles: with AV-1, PV-2, XV7 and AV-2 open, `vac_ghs` reads the ballast. The gas model's live view (`gas_state`) and `xecell` follow this.

### 4.1 GHS topology

Sources: P&ID Rev A 2025-03-01, SA:122-175 and N:XFR. Positions of the pneumatic valves within their branches are **not documented**, except one point from the owner (10-25): the ballast pneumatic sits next to the ballast bottle, with the PV2 needle between it and the cube. P&ID Rev A predates the chamber burst disk's move to the cryostat top (it draws BD2 on the VCR9/VCR10 tee at XV5 on the cart; whether a disk remains there is unknown), and its BOM gauge ranges are superseded (9/18/2025: the 3000 psia unit was replaced by a 100 psia manometer for PI1, and is now Setra #3 on the 4 L line) [doc P&ID; N:L25 08/17/2025, 09/18/2025; N:S26 1/19/2026].

```
 CUBE <-nipple/tee- nozzle <- Xe tube <- [Valve A]--BD2 chamber burst disk  (cryostat top)
                                           | convoluted bellows (since 4/2/2026)
                                        [Valve B]   (= XV5 "to chamber" in P&ID Rev A [inf])
                                           |
 ================================= CROSS A (GHS cart, room T) =================================
  |-- Setra #1 -> p_xe_cube (0-25 psia)      [Setra #4 "chamber (new)", 0-100 psi: on the CUBE side of the chamber valve (owner + data, 10-27); exact port unknown]
  |-- TE4/VCR7 -- PTR90 #1 -> vac_ghs -- [XV8 2.75"CF angle, manual] -- RGA (SRS RGA200, COM10, /rga; 5.10)
  |        -- (pneumatic "pump", NC, Y106; position?) -- TURBOVAC 90 i (GHS) -- backing diaphragm -- atm
  |-- [XV4] -- SAES MC1-903F getter G1 -- [XV3] -- [PV1 metering] --+
  |-- [XV6 bypass] -------------------------------------------------+-- [XV2] -- CROSS B
  |-- [XV7] -- [PV2 needle] -- (pneumatic "ballast", NO, Y105; position?) -- XB2 ballast 1 L + BD3
  |                                                     (no gauge; in LN2 cryoflask fed by XV1-LN2)
 CROSS B -- Setra #2 -> p_primary_bottle (0-100 psia)
  |-- [XV1] -- BD1 47 psig -- XB1 primary 1 L (Swagelok 304L-HDF4-1000)
  |            (pneumatic "bottle", NO, Y107; position?)   (in LN2 cryoflask fed by XV2-LN2)
  |-- [valve] -- Setra #3 -> p_backup_bottle (0-3000 psia) -- regulator -- 4 L backup bottle (~empty)
 OVC -- PTR90 #2 -> vac_outer ; [manual gate valve] -- TURBOVAC 90 i (outer) -- backing
```

Notes [doc SA:154-175, N:XFR; inf]:
- A closed regulator does **not** isolate the 4 L bottle during cryopumping [doc N:S26 1/19/2026].
- The ballast and bottle pneumatic valves are normally open. Together with open manual paths they form the "walk-away-safe" buffer if cooling is lost [doc SA:171-175; code PLC:309-339].
- **Safe mode** (owner, 10-25) is a configuration the system can sit in with no power and no burst disk blowing. It is either:
  - every valve open: the pressure with all valves open is fine at room temperature; or
  - all the xenon in the main bottle XB1, whose burst disk is 50 psi.
- The owner suggests finding the triple point with all valves open, because that is a convenient operating point.
- Sizing check [inf]: about 0.125 mol warm over about 2.6 L gives about 1.2 bar. Confined to the cube side it gives about 2.4 bar abs with the inferred ~1.3 L cube-side volume (§4.4), or about 5.1 bar with the 2025 figure of 0.6 L. Either exceeds the chamber burst disk's rating: 15 psig ≈ 2.0 bar abs (N:S26 1/19/2026) or about 1.5 barg ≈ 2.5 bar abs (N:L26 3/7/2026); use the lower.

### 4.2 Gauges

| Register | Gauge | Where it measures | Range / scaling | Health (L@15:46) | Basis / evidence |
|---|---|---|---|---|---|
| `p_xe_cube` | Setra 225 #1 (Node-RED "Fill Line"; procedure PI2 "chamber") | Cross A at room T. It reads the cube only through open Valve A and Valve B. Evidently open: it tracked the cube overnight. | 0-25 psia: 2.5 psi/V × 68.9476, I2C-AI416 divider 180.1/36, ADS1115 0x48 CH0. LSB 0.054 mbar, spec ±4.3 mbar. Evacuated zero +0.75-0.86 mbar. | 200.82 mbar (avg60 200.83). Noise 0.06 mbar. **Reads 4.1 % above Setra #2 and #4.** Stale about 4 % of the time in ESP32 gaps of 9-36 s. | live; code FW:55-61,161-166, SY:234-239; doc N:L25 9/18/2025; AIH |
| none (raw `xsphere/sensors/pressure/ghs/setra/4`) | Setra 225 #4, "chamber (new)", added 10-14 | The cube-side volume (it tracks `p_xe_cube`, not either bottle); exact port unknown | 0-100 psi (10 psi/V), ADS1115 0x49 CH3, ±17 mbar (0.25 % FS) | 192.95 mbar. Not in the register matrix. At 200 mbar its 7.5 mbar difference from Setra #1 is inside its own spec, so the ~4 % span claim rests on the 10-15 comparison near 1.2 bar. On 10-25 it read 20-25 mbar below Setra #1 under 50 mbar, with a floor of 2.2 mbar: **useless below about 30 mbar**. **Triple-point calibration, 10-25 (true 817.7 mbar).** Hold 8 (21:56:40-22:46:30) was 50 min with three phases on the bottom window throughout, 596 readings. Setra #4 read 790.39 ± 1.18 mbar, so it reads **3.34 % low** (multiply by 1.03455). Setra #1 read 827.29 ± 1.21, so it reads **1.17 % high** (multiply by 0.98840). Hold 4 (18:54-19:12) agrees within 0.7 mbar (827.94 / 789.87). The afternoon plateaus (826.7 / 786.2, a cold spot; 828.2 / 789.2) are consistent. This is one point only: krypton (triple point near 0.73 bar) is planned as the second. | live; FW+; AIH 10-25 |
| `p_primary_bottle` | Setra #2 (PI1 "bottle") | The VCR3 cross between XV2 and XV1. It reads XB1 only if XV1 is open (the end-of-day procedure leaves it open "to monitor the bottle pressure") and the closed bottle pneumatic is not between it and XB1. | 0-100 psia, 0.216 mbar/LSB, ±17 mbar. Zero +2.8 mbar. | 2832.4 mbar: about 0.115 mol (15 g) at 296 K, if it is reading XB1 | live; FW:59,168-172; P&ID; N:XFR; inf |
| `p_backup_bottle` | Setra #3 (the original 3000 psia unit) | 4 L bottle line, behind the regulator | 0-3000 psia, steps of **6.47 mbar**, ±517 mbar | 77.61 mbar constant, with single-sample glitches of ±6.47. Can only tell full from empty: empty since 1/2026. | live; FW:193-197; doc N:S26 1/19-20 |
| `vac_ghs` | PenningVAC PTR 90 #1 (PI3) | Pump-line tee on the system side of XV8, sharing the Xe-filled manifold | p = 10^(1.667 V − 11.33) mbar, ADS1115 0x48 CH2 (signal split to the TURBOLAB). Spec ±30 % for N2. | **Flat 1.103 mbar for 15 h.** About 1.1 whenever Xe is on the manifold (149-900 mbar), about 2.5e-7 when evacuated: an "Xe present" flag, not a pressure. | live; FW:63-65,174-179; AIH; inf |
| `vac_outer` | PTR 90 #2 | OVC | same | 2.73e-6 mbar (1.9e-7 cold on 10-15) | live; DSL:178 |

### 4.3 Valves

| Name(s) across documents | What it isolates | Remote / manual | Normal state | Registers | Live / notes |
|---|---|---|---|---|---|
| Valve A (top VCR at the cryostat) | cube ↔ bellows | manual | – | none | Open (owner, 10-25 22:50: every manual valve is open except the one to the pump). P tracks the cube. Once left partly open, leaving air in the chamber (1/15/2026). [inf; doc N:S26] |
| Valve B (cart end of the bellows; probably P&ID XV5) | bellows ↔ Cross A | manual | – | none | Open (owner, 10-25 22:50) |
| XV8 (2.75" CF angle, LDS MRV-CF275) | Cross A pump line ↔ turbo | manual | close before Xe is admitted | none | The pump pneumatic is open, Xe is on the manifold and the turbo idles at 12.6 W, so **some valve between PI3 and the GHS turbo (XV8 or the stand's manual gate valve, SA:205) must be closed now**. The owner confirmed on 10-25 that the valve to the pump is the one manual valve closed. That manual valve is the only thing between the xenon and the running turbo. [inf; doc N:XFR, N:S26 1/15] |
| pneumatic "pump" | line to the GHS turbo (exact position unknown) | remote: DS152 → Y106, relay readback only | **NC** (energise = open) | `pneumatic_pump`, `_desired`, `_relay` | OPEN, nearly continuously since about 10-13 [live; AIH] |
| XV4, XV3 (gas), PV1 metering | purifier path | manual | – | none | Filling through the purifier is slower [doc N:S26 2/18] |
| XV6 | purifier bypass | manual | – | none | Opened for recovery |
| XV2 (gas) | purifier/bypass tee ↔ Cross B | manual | – | none | **Name collides with the LN2 solenoid XV2** |
| XV1 (gas) | Cross B ↔ XB1 | manual | – | none | **Name collides with the LN2 solenoid XV1** |
| pneumatic "bottle" | primary-bottle branch (position unknown) | DS153 → Y107 | **NO** (energise = close) | `pneumatic_bottle*` | CLOSED since 10-21 18:16:15 [live; AIH] |
| XV7 + PV2 needle | Cross A ↔ ballast | manual | – | none | Used to lower chamber pressure, watching PI2 [doc N:XFR]. The owner's way to remove xenon slowly: its high impedance avoids freezing the puddle (see §4.5) |
| pneumatic "ballast" | ballast branch (position unknown) | DS151 → Y105 | **NO** (energise = close) | `pneumatic_ballast*` | CLOSED since 10-21 18:16:15 [live] |
| `pneumatic_control_enabled` | software gate for the three pneumatics | Control page only | shut at every service start | `pneumatic_control_enabled` | Enabled since 10-21 18:16:13 [live] |
| 4 L bottle valve + regulator | Cross B ↔ 4 L bottle | manual | – | none | The regulator does not isolate during cryopumping |
| OVC turbo gate valve | OVC ↔ outer turbo | manual | – | none | – |
| **XV1-LN2** | manifold → ballast cryoflask | remote, Y101 (DS1001/1002, auto DS1101/1102) | closed | `valve_ballast*` | Closed, auto_close on, auto_open off |
| **XV2-LN2** | manifold → primary-bottle cryoflask | Y102 (DS1003/1004, 1103/1104) | closed | `valve_primary_xe*` | Closed, auto_close on |
| **XV3-LN2** | manifold → cryostat LN2 vessel | Y103 (DS1005/1006, 1105/1106) | closed | `valve_cryostat*` | Closed, auto_close on, auto_open off. Opened between 00:32 and 00:44 last night, closed by about 01:00 [live SNAP; AIH] |

Evidence for the table: code SY:518-637, PLC:284-339, SA:520-561; doc P&ID, N:GHS, N:XFR.

The LN2 solenoid numbering is authoritative in SA §6b and the code: XV1 = ballast, XV2 = primary, XV3 = cryostat. SA §2.4 has it reversed (§8).

### 4.4 LN2 manifold and level sensors

**Supply.** A portable dewar, with no instrumentation, feeds a brass-cross manifold with three solenoids. The solenoids open at about 17 V DC [doc SA:104-106, N:S26 5/11, N:L25]. **Running out of LN2 shows up only as fills that do not cool.**

**Cryostat level, probe** (`level_cryostat_probe`, `_count`) [code LP, MPR:14-19,106-108; live; AIH].
- An MPR121 ESP32 on the Pi's USB reports a count and a PWM value about every 3.5 s.
- Voltage = pwm/255 × 3.3 V, and the Pi writes it to PLC DF333.
- Calibration: about 782 counts empty, about 705 full (0.82 / 2.47 V).
- Observed: empty 0.75-0.93 V (count 776-785); full 2.30-2.36 V (count about 710).
- Now: 0.88 V, count 779, so **empty**.

**Cryostat level, analog** (`level_cryostat`): DF203 → ladder EMA → DF303. **Reads 0 by design:** on 2026-10-11 the probe's ESP32 was moved to the Pi's USB (commit 6f7838b); its PWM output "used to be wired to a CLICK analog input", so DF203 has no source. `level_cryostat_probe` (DF333) is the only cryostat level [code LP:1-20].

**XV3 ladder** [doc SA:490, 530, 559-561; code PLC:173-176; inf].
- Auto-close above 2.5; auto-open while 0.25 < level < 0.8; 920 s timer with a safety shut-off if it expires while the level is still empty.
- SA:530 names **DF303** as XV3's level input (possibly stale documentation). Only the fill-status rungs (DS3: set above 2.3, cleared below 1.0) were extended to DF333.
- With DF303 at 0 (below the 0.25 floor), and the probe's empty reading 0.82-0.93 V and full reading 2.30-2.36 V (never 2.5), **XV3 auto-open and auto-close-on-level are effectively inoperative**: fills end on the 920 s timer or by hand.
- The Pi's AI guide adds that auto-open works only with auto-close armed, and that the XV3 ladder can clear auto-open by itself after a timed-out fill. So `valve_cryostat_auto_open = false` is not evidence of operator intent [AIC reads.py _guide_ln2].

**Bottle cryoflasks** (`level_primary_xe`, `level_ballast`) [code FW:67-70,188-190,220-232, PLC:144-168; live; AIH].
- MPR121 PWM → GHS ADS1115 0x49 CH1 / CH0 → DF252 / DF251 → EMA DF352 / DF351.
- Units are **volts, not pF or "0-10"**.
- Primary: 1.085 V is its empty baseline (1.03-1.09). It reached 2.66 V when filled on 10-13, with brief 0.006 V dropouts.
- Ballast: **dead at 0.005 V for at least 30 days.** If XV1 auto-open (opens below 0.5) were armed, it would fill until the 600 s timer.

**XV1/XV2 ladder:** auto-close above 2.5, auto-open below 0.5, 600 s timer [doc SA:559-560]. The primary cryoflask's empty baseline (~1.08 V) is above 0.5, so **XV2 auto-open can never trigger**; recovery fills are manual or timed. Note that `level_primary_xe` and `level_ballast` are the ESP32 raw values; the ladder decides on the α = 0.01 EMA in DF351/DF352 [code PLC:640-645; FW+:191-241].

**What the tree RTD means for LN2** [live AIH; HIST].
- In cold operation on 10-13/14, manual 15-30 min fills every 1.5-3 h gave a saw-tooth of about 108-160 K (best 91.7 K).
- Last night's single fill took it only to 203.9 K, and the probe never saw liquid (max 0.93 V). XV3 opened between 00:32 and 00:44 and closed by about 01:00: consistent with one 920 s timer window with the level still empty, which is probably too short to cool a room-temperature vessel and collect liquid [inf].

**Hazards** [doc N:L25 08/12, 09/23, 09/29/2025; N:S25].
- Frozen LN2 supply valves or KF50 O-rings have leaked into the OVC, sending it to about 1e-2 mbar.
- Water condenses on the outside of the viewports, near 120 K and also in normal 165 K operation: on 6/10-11/2026 it blurred the camera videos and had to be air-dusted. **Check the views for haze before reading a blurred picture as mist** [doc N:S26 6/10].

**Inventory** [live; inf].
- About 0.115 mol in XB1 and about 0.01 mol on the cube side.
- The ballast holds an unknown amount (no gauge); the 4 L bottle is about empty.
- Fully condensed, about 0.125 mol is about 16 g, about 5.6 cm³ of LXe: a puddle, not a fill.
- The vapour alone at 165 K and 1 bar takes about 0.07 mol of the cube-side volume (about 0.44 L cold plus about 0.85 L warm).
- So **liquid in the cube requires adding most of the bottle's xenon**, cryopumped or let in, and valving the bottle off.
- **Superseded 2026-11-05:** since the 11-04 refill the inventory is 143 +/- 6 mmol with every valve open. It gives about 8.7 mbar per mmol of liquid and a misting film at Setra #4 true ~1118-1130. The live accounting, the film band and the what-ifs (less xenon, a bottle shut) are in `docs/cell-model.md` and `python -m xsphere_daq.xecell now | plan`.

### 4.5 Moving xenon (the owner's procedures, 10-25)

- **Removing xenon slowly into the ballast.** With the ballast path open (pneumatic at the bottle, PV2 needle toward the cube), the owner blows LN2 onto the ballast bottle by hand, watching the pressure and the top-down camera.
  - The cold bottle cryopumps xenon through the high-impedance needle, so the cube loses xenon slowly.
  - If the xenon in the cube starts to freeze, he closes the ballast valve and stops the LN2.
- **Why avoid freezing.** Frozen xenon loses its good thermal contact with the walls and is hard to heat back. The aim is to boil the liquid in thermal equilibrium: the heaters replace, from the walls, the heat that the evaporation takes.
  - Signs during a removal at the triple point:
    - the bottom heater's output rises: that is the latent heat being supplied;
    - Setra #1 falls below the plateau band (825-831): the evaporating surface is cooling below the triple point, so solid is forming;
    - grain spreads across the window on camera.
- **Why remove xenon.** To trap a sphere at the triple point, the puddle must be thin, because the nebulizer drums under a deep layer (§7).
- **Correction, 2026-12-21 (Lucas):** Setra #1 (`p_xe_cube`, the procedure's PI2) no longer reads Cross A or the line. It moved to a new cross between the ballast pneumatic and BD3, so since 12-21 **it reads the ballast (XB-2)**. The register keeps its old name. What follows describes it before the move.
- **What the gauges show during a transfer.** Setra #1 sits on Cross A, the cube side of the needle. During a flow it reads the line, not the cube; it reads the cube again once the needle is shut and the chamber valve is open.
  - **Correction, 2026-10-27:** Setra #4 is **not** on Cross A. It is on the cube side of the chamber valve; the owner calls it the chamber gauge. Evidence: with the chamber valve shut and the cold ballast pumping Cross A, Setra #1 fell from 1220 to about 62 mbar while Setra #4 held at 1167.
  - So Setra #4 reads the cube during a transfer and whenever the chamber valve is shut, and Setra #1 does not. Earlier notes treating both as Cross A gauges (e.g. 10-25) are wrong for Setra #4.
- **Gusts.** Opening a valve across a pressure difference makes a gust through the cube. On 10-26 at 23:26 a ballast still warmer than the cube blew in +60 mbar and knocked a trapped pair out.
- **The owner's plan:** a gauge on each bottle's side of its isolation valve, so the pressures can be matched before opening.
- **AI pneumatic control.** The AI can pulse only the bottle valve, under supervision. The Control page's minimum interval is 2 s, so the shortest pulse is about 2–4 s. On 10-26, at a 920/826 mbar difference, one pulse added about +20 mbar to the cube side, relaxing over a minute or two as it condensed.

### 4.6 Droplet lifetime in the trap (10-26 measurements)

- The vapour pressure is set by the coldest condensed xenon (the puddle). A droplet in warmer surroundings evaporates, and the rate is limited by heat flow. A droplet of radius 10 µm lasts about 4 s ÷ ΔT in K, where ΔT is how much warmer the trap is than the puddle. Surface tension is negligible (about 0.004 K at 5 µm).
- Measured lifetimes were 1–17 s at nominally similar setpoints, with very large scatter from burst to burst.
- Clearest lever: an over-supply of vapour. A bottle pulse or a refill gave 9–30 s, but it fades in 1–2 min.
- A smaller top-to-bottom gap helped sometimes. The heater loops wander ±0.2–0.4 K as LN2 pulses land, and the nozzle loop is slow (Kp 14 / Ki 565, about 5–10× slower than top and bottom), so set gaps are not the true gaps. Calibrate the top and nozzle RTDs first.
- **Pressure changes reach the droplet within about 2 min** (10-29, `runs/wobble_check.py`).
  - Over every sphere sized on 10-28 and 10-29, b = −14 − 1.5 D µm²/s (r = −0.97). D is how far the chamber pressure
    sits below its own 2-min running mean, in mbar. −1.5 is the heat-flow slope: 100 µm²/s per K at 65 mbar/K.
  - So the LN2 cycle's pressure swings add ±3-6 µm²/s, and a pump-down far more.
  - A static part of about −14 µm²/s (≈ 0.14 K) remains.
  - `runs/shrink_meter.py` reports b and b0 = b + 1.5 D live, from the close-up.
- Method: `runs/droplet_tracks.py` on a burst's full-rate closeup. The brightness fall rate (counts/s) is proportional to ΔT if brightness scales with r², so it does not depend on droplet size.

## 5. DAQ side

### 5.1 Cameras

Roles are as of the 15:20 DAQ restart. **Before that the wide and topdown labels were swapped**, so older records (for example watch_20261022_001113) carry the old labels [live D@15:23; EJ:10-15; DSL:97-101].

| Role | Camera, serial | Optics / scale | What it sees now | Viewport |
|---|---|---|---|---|
| closeup | Thorlabs Zelux CS165MU, s/n 32943. 1440×1080, 10-bit, rotated 180°. | About 4.4× zoom microscope. **0.790755 µm/px is valid**: calibration "maxzoom" 9/21, matching 0.786 on 5/5/2026. Field about 1.14 × 0.85 mm. | Unlit (mean about 2.4 DN). A horizontal pole gap about 128-146 µm tall between lapped surfaces, backlit on 10-15. | A side viewport, which one unknown. In 2/2026 the microscope sat on the right face when facing the nozzle. [live; doc N:S26 5/5, 2/5] |
| wide | Zelux 29559. ROI 540×496, rotated 90° clockwise. | **No calibration.** droplab falls back to 0.1878 px/µm. | The four pole tips in an X. A saturated backlight blob at left gives false "spot" triggers. | Side-on, face unknown [live; DSL:116-123] |
| topdown | Zelux 35969. 1440×1080, rotated 180°. | **Stored 0.781836 µm/px is stale.** The view now spans a whole CF bore; true scale is about 40 µm/px [inf]. | A dim CF bore with a rectangular block and crossing lines | Top viewport, by the role label [inf] |
| scatter | IDS uEye C1285R12M, s/n 4103060588. 1280×1024, 14 fps. | Bare die, 5.2 µm/px, no lens | Flat grey (about 22 DN), no beam | Placement unknown [live; DSL:481-505] |

All four were OK and idle at L@15:46 [live D@15:46].

### 5.2 Trap and lasers

**Magnetic trap** (diamagnetic Hiperco-50 pole pieces, §2) [doc N:S26 5/22-6/17; N:S26-Sylvie 6/1-6/4; inf].
- On the bench it trapped water and pyrolytic graphite in air.
- LXe needs about 2× water's B·∇B: ρ/|χ| is about 2.3e8 against 1.1e8.

**Optical trap** [doc N:S26 2/6, 2/11, 3/31, 5/21, 6/10; N:L25 11/25, 12/5, 12/8, 12/19, 12/20].
- One green laser (532 nm inferred, model unknown). 0.5-3 W total has been used (3 W on 3/10/2026); about 1 W was typical in May-June 2026, with about 175 mW measured in the trapping beam before the PBS at 1 W (3/7/2026).
- Split by HWP → PBS into a power-adjustable **trap arm** and a constant, collimated **imaging arm**, recombined on a PBS.
- An f = 100 mm lens (LA1509-A) and a mirror under the OVC send the beam **up through the bottom viewport**. It focuses at cube centre with a waist of about 6-10 µm and exits through the top.
- LXe on the bottom window refracts and clips the beam and makes it shake [doc N:S26 6/2]. Condensation on that window destroyed trapping in the 2025 water tests [doc N:L25 12/5].
- The 980 and 1064 nm IR diodes were put away on 1/13/2026 [doc N:OPT, N:S26].
- **No register or DAQ signal shows laser state.**

**Illumination.** A backlight behind the trap (seen in the wide view) has an unknown source and is not logged [live; inf].

### 5.3 Nebulizer, DG822 and PicoScope

**Nebulizer** [doc DSL:184-185, 227; N:S26 3/6/2026; N:L25 10/13/2025].
- Driven by DG822 CH1: sine 113 kHz, 10 Vpp, −5 V offset, high-Z, so 0 to −10 V open-circuit. It is OFF now.
- **Type, mount, position relative to the trap, liquid feed and any amplifier are undocumented.** 113 kHz suggests a piezo mesh [inf]. The only documented plan (3/6/2026) is "piezo in liquid at bottom or nebulizer idea" and aligning a feedthrough on the tee for the nebulizer; on 3/13/2026 a bare piezo failed to mist water from a pool. No installation entry was found [doc N:S26].
- It mists only with LXe on it. A room-temperature mesh nebulizer misted only when tilted so liquid reached the mesh.
- **What a burst says about the liquid** [operator 2026-10-25]:
  - It mists with a thin layer, or even a trace barely visible at the bottom, held at the edges by surface tension. A pulse is therefore more sensitive to a little liquid than the top-down camera.
  - If it is completely submerged it does not mist: the liquid only shakes in drum modes. On 10-25 at 16:54 a 1 s burst showed flicker over the central disc and no mist, with a deep puddle on the bottom window.
  - No liquid on it, or solid, gives nothing.
- Nebulizing too long puts xenon on the walls; the operator owns the procedure that removes it.

**Burst limits** [code EJ:17-21, 92-110; XR:36; README:136-139].
- Run lists: 100-130 kHz, 1-10 Vpp, at most 30 s per run.
- Bench defaults: 3 s per burst, 30 s budget, 15 s gap.
- Bursts are switched off by the generator's own timer, and panel shutdown turns both outputs off.

**DG822** (USB0::0x1AB1::0x0643::DG8A262801366). **CH2 drives the optical chopper's EXT REF IN** (section 5.4) [operator 2026-11-02]. Until a panel with the chopper is running it sits off as a 1 kHz, 5 Vpp sine about 0 V, which must never be switched on as it is: it would put about -2 V on the chopper's input every cycle. The CH2 → scope E loopback test is retired: tests/test_hw_loopback.py now refuses CH2 and E [live D@17:02; code].

**PicoScope 4824A** (JY140/0294). **Input E carries the chopper's REF OUT** (TTL 0-5 V; record it on ±10 V, DC: ±5 V clips the high level). On 11-02 C (±5 V), F (±2 V), G (±500 mV) and H (±200 mV) were enabled and E was off. **What is on A-D and F-H is otherwise undocumented** [operator 2026-11-02; live D@15:25].

### 5.4 Optical chopper (Thorlabs MC2000B)

**Chopper** (Thorlabs MC2000B, firmware 4.16; FTDI FT232R 0403:6001, s/n 1904305195-05, COM9 on this PC; 115200 8N1) [live MCT; operator 2026-11-02]. Driven by `thorlabs-mc2000b` (package `mc2000b`), mounted at `/chopper` from the panel's next restart.
- Blade index 6, the MC1F10HP: a 10-slot inner ring that chops at 20-1000 Hz and a 100-slot outer ring (200-10000 Hz) the PLL can lock to. The rings turn together, so the outer always runs at 10x the inner [doc user guide 3.2, 6.5; MCT].
- **Which ring the beam passes through is not recorded.** Ask the operator before reading a chopping frequency off the state.
- Wiring [operator 2026-11-02]:
  - EXT REF IN (TTL/CMOS 0-5 V, 200 Ω input; sustained over- or under-voltage damages it) ← DG822 **CH2**. CH1 stays the nebulizer; nothing chopper-related touches it.
  - REF OUT (TTL 0-5 V, 200 Ω source, min load 500 Ω) → PicoScope **input E**.
- **CH2 is reserved to 0-5 V into High-Z** by the panel (xsphere_daq/chopper_link.py): the generator refuses to switch CH2 on, or to change its levels while it is on, unless its open-circuit level stays inside 0-5 V, and switches CH2 off if it finds it outside. With the DG822's 50 Ω source, 0-5 V into High-Z is about 0-4 V at the 200 Ω input [code].
- Reference modes: INT-INNER / INT-OUTER (its own synthesizer locked to that ring), EXT-INNER / EXT-OUTER (that ring locked to CH2 × N/D, N and D 1-15). **The MC2000B changes the reference, REF OUT, N, D and the blade only in standby**; frequency and phase change while it runs [doc user guide 5.2].
- As found on 11-02: INT-INNER at 258 Hz, phase 0, N/D 1/1, REF OUT on the inner ring, blade stopped. **CH2 does nothing until the reference is switched to an EXT mode** [live MCT].
- `locked?` and `input?` latch: after a stop they keep reading the last run's values (1, 258 Hz on 11-02). Trust them only while the blade runs [live MCT; inf].
- **A stopped blade sits where it coasted to, which may be across the beam.** There is **no position command** in firmware 4.16 — no jog, no move-to-angle, no readout of where the blade is; `phase` only shifts REF OUT's timing while it runs. The chopper page's **nudge** button runs the motor briefly instead, with *how long* and *how hard* (the speed it aims for; the configured frequency is always put back). The floor is 150 ms, the firmware's deaf window, and even at the slowest 2 rev/s that is far longer than the 25 ms an 18° move would take at speed — so travel is set by spin-up and coast, not arithmetic. On this blade one slot is 36° and blocked-to-clear is **18°**. An angle is available only after one nudge has been *measured*: REF OUT (input E) pulses once per slot, so counting edges gives 36°/edge on the inner ring, 3.6° on the outer; feed that to `POST /chopper/api/nudge/calibrate` and the page's "18°" button appears. **Not yet calibrated** [code 2026-11-02].
- Panel shutdown stops the blade; its settings stay on the chopper. Every shot and run record, `rig_status`, and every PicoScope DAQ file (a `Chopper` module) carry its state [code].
- It is for the light test: chopping the beam to watch the sphere's equilibrium [DSL 11-02]. **Where it sits in the beam path is not recorded.**

### 5.5a Rigol DG1022Z — the laser's generator since 2026-11-03

**A DG1022Z** (`USB0::0x1AB1::**0x0642**::DG1ZA262302976`, firmware 03.01.12) replaced the second DG822 as the Mephisto's generator [operator 2026-11-03]. Note the PID: the DG800 series is 0x0643. Mounted at `/wfg` (`xsphere-rigol-dg1022z`), started with `--wfg auto|sim|<serial>|off` (default **off**).

- **Currently CH1 goes to PicoScope input D, not to the laser.** That is what made the closed-loop verification possible and means nothing here can reach the laser right now.
- Capabilities, all verified against input D: **DC −10…+10 V** (max error 6–8 mV across runs, slope 1.0004); **sine** at arbitrary amplitude/frequency (RMS within 0.13%, frequency within 5 ppm); **Dirac combs** — sums of sinusoids on a harmonic grid with Monte-Carlo phases (tones on 100…1000 Hz to 0.004 Hz, RMS 100.1% of predicted); **band-limited white noise** (band edge 2002 Hz against a 2000 Hz cutoff, 59 dB stop-band rejection). Figure: `xsphere-rigol-dg1022z/docs/closed-loop-verification.png`.
- **`:SOURce<n>:FREQuency` is wrong for arbitrary playback on this instrument.** In the default `FREQ` arb mode it derives the sample rate from a **fixed 10,000-point buffer** whatever length was uploaded, so an 8192-point waveform plays 1.22× fast (measured: 976/488/244/122 Hz for 1024/2048/4096/8192 points all commanded at 100 Hz — a constant implied length of ~10,000). Drive `:FUNCtion:ARBitrary:MODE SRATE` and `:FUNCtion:ARBitrary:SRATe = points × repeat_hz` instead; then it is exact to the timebase (5 ppm). `SRATe` spans 1 µSa/s–60 MSa/s and clamps silently above [measured 2026-11-03].
- **C1/C2 continuity across the buffer wrap is structural, not optimised**: every tone is snapped onto an integer harmonic of the buffer fundamental, which makes *every* derivative match at the join exactly. The Monte Carlo is for **crest factor** — full scale is fixed by the DAC, so minimising peak-to-RMS maximises output power (10 tones: crest 3.397 → 1.641, RMS ×1.887).
- Instrument facts that bite [measured 2026-11-03]: the arbitrary buffer holds **8192 points**; **ASCII waveform upload wedges the instrument** at 16384 (binary `:TRAC:DATA:DAC16` only); a **VISA device clear** is the way back; **levels clamp silently** (10.1 V is accepted and held as 10); a **function change costs ~0.35 s** and a query sent sooner times out; for ramps **`:VOLT:OFFS` is 13.9× faster** than `:APPL:DC` (25 ms vs 351 ms).
- The laser-power view (amps, slew, enable lock) is the same physics as 5.5 below and feeds the dashboard's **Laser power** card. Ramp measured 13.8–15.1 V/s; the card reports that achievable rate rather than the 20 V/s setting.
- **CH1 is reserved in the instrument session** [2026-11-03], the DG822's guard (§5.5) ported and tightened. The laser view is policy and binds only its own callers; the envelope binds every path through the driver, `/wfg`'s Apply included. Taken out at bring-up (`owner="the laser's MOD IN"`, `dc_level=True`, `on_violation="restore_dc"`), re-taken whenever a guard rail changes, so a ceiling typed on the page becomes an instrument bound — 1.5 A moves `vmax` to +5 V. Out-of-envelope levels are refused **whether the output is on or off** (stricter than the DG822, which allowed staging while off); `set_dc_level` is the one live path and is clamped, not refused, so a ramp that overshoots by rounding stops at the edge. Refusals surface as **409** with text saying what to change. Measured: a 20 Vpp buffer, an 18 Vpp sine, DC +8 V and a 50 Ω load setting all refused with the instrument still reading DC 0.000 V; a raw `:APPL:SIN 18 Vpp` forced past the guard was restored to DC −10 V with the output still driving by the next state poll.
- **`park()` has an exception for this channel, and it is load-bearing.** The ordinary park (output OFF, DC 0 V) is how the laser comes *on*, because a stopped MOD IN reads 0 V = the dial current. Before 2026-11-03 the panel's teardown ramped the laser dark and then stopped the output one call later. A `restore_dc` channel is now landed on its envelope floor with the output driving; verified end to end through `_wfg_safe_stop` (**DC −10.000 V, output ON**). A *killed* process runs no teardown and leaves the channel holding whatever it held — which is the right failure for a laser, but means closing the window is not how to turn it off.
- `prepare()` **adopts** a channel already driving DC inside the envelope instead of cycling the output, so restarting the panel under a running laser does not pulse MOD IN to the dial current on the way through [2026-11-03].
- **`:APPLy` does NOT switch the output on by itself** on this instrument [measured 2026-11-03: `:APPLy:DC`, `:APPLy:SIN`, `:VOLTage:OFFSet` and `:FUNCtion` all leave a stopped channel stopped]. The simulator claimed otherwise and said it was measured; corrected. It matters because "refuse writes while the output is on" would be worthless if applying a waveform started it.

- **Range-relay blanks (measured 2026-12-04 on scope D).** CH1 sits at 0 V, the dial current, for 23–43 ms whenever its level crosses about ±2 V on MOD IN, and whenever an amplitude changes range (somewhere in 0.01–0.6 Vpp).
  - This happens in the laser card's ordinary DC ramps too: through ≈0.8 A and ≈1.2 A on a 1.0 A dial. Once it undershot to ≤ −10 V for ~20 ms.
  - So a 0.85 ↔ 2 A ramp dips to 1.0 A for ~40 ms on the way.
  - **The range hold is NOT a fix** (`:SOUR1:VOLT:RANG:AUTO OFF`, scope 12-04 12:18).
    - Held on the range picked at −2.5 V, CH1 clamps at about −1.94 V: ramps to 0.9 and 2.0 A stall while the laser view believes them done.
    - Live sine and buffer switches under the hold drove MOD IN to −12.5…−13.3 V for ~260 ms.
    - Undone (auto range, 12:20). The laser view never holds now (`laser.RANGE_HOLD_AUTO = False`), and its bring-up undoes a hold it finds.
    - Laser noise stays blocked.

### 5.5b AWG noise: band-limited white noise for both generators — since 2026-12-03

`/awgnoise` (`xsphere_daq/awgnoise.py`, rail entry "AWG noise") builds a flat band of lines (f_lo..f_hi, one period in an 8192-point buffer) and uploads it to DG1022Z CH1 (laser MOD IN) or CH2 (tip-tilt Z), or DG822 #2 CH1 (X) or CH2 (Y). It goes through the `/wfg` and `/rigol2` sessions.

- "optimized" phases (Schroeder start, then clip-and-restore) give a crest of ~1.2–1.8, against ~3–4.5 for random phases, so ~2.3× the RMS in a given window.
- **An upload goes only to a channel whose output is off, and leaves it off.** "Output on" is offered on the piezo channels only, after re-checking the levels and the window.
- **CH1 is never uploaded to or switched.** Since 2026-12-04 a build is instead **played on the laser** (`POST /api/laser {on, id, rms_v}`) through the laser view's `modulate_noise`, about the level the laser holds:
  - the walk-in is DC → a 0.01 Vpp live sine → the buffer at 0.01 Vpp (`start_arb_live`), then the amplitude is stepped ≤ 0.5 V (50 mA) a write;
  - stop, laser off, park and shutdown wind it down to DC first;
  - it needs the laser card enabled, and a band top ≤ 5 kHz.
  - The DG1022Z holds each point, so MOD IN sees a staircase: a step above 0.5 V (50 mA) between held samples is refused (`LASER_MAX_STEP_V`), and DAC images inside 5 kHz are warned about.
  - **BLOCKED since 2026-12-04 02:04** (`rigol_dg1022z.laser.LIVE_NOISE_BLOCKED`). The dark scope check (`xsphere-rigol-dg1022z/tools/live_noise_scope_check.py`) found the DG1022Z blanking CH1 to 0 V, which is the dial current, for 43 ms each time it enters or leaves the arbitrary function.
    - The laser stepped 0.5 → 1.0 A twice. The DC ↔ sine switch is clean.
    - Since 03:16 the walk switches only at 0 V on MOD IN (`device.ARB_SWITCH_V`), where a blank changes nothing.
      - The laser goes to the dial current (1.0 A), switches there, then the buffer's offset is walked to the level in USER (`set_arb_offset_live`), and back the same way.
      - It is unmeasured, so the block stays on by default. `POST /awgnoise/api/laser {unblock|block}` lifts or restores it per run.
    - **03:32: that version failed too.** The blanks are the DG1022Z's auto-ranging output relay, not the function switch. See §5.5a, 'Range-relay blanks'.
- Windows, in generator volts:
  - piezo: 0..+10 V, the MDT693A output inside 0..75 V at the present DC level, and the band ≤ 1 kHz;
  - laser: ±2 V (0.2 A) about its present level, inside the reservation, the card's rails and 0..2 A.
- Each upload is saved under `<data root>/awg/waveforms/<day>/` (samples, phases, levels) and logged in `awg/<day>.jsonl`. Acquisition manifests carry `awg`.
- **The DG822 reads DAC16 points as signed 16-bit**, whatever its guide says (0..0x3FFF). Fixed 2026-12-04 in `rigol_dg822.waveform.DAC16_FULL_SCALE`: before that, every DG822 arbitrary upload played at ¼ amplitude, Vpp/8 high. Checked on scope E: slope 1.00 for both signs, and the line spacing right (the `:FREQ` repeat rate is fine at 8192 points).
- API:
  - `GET /api/state`
  - `POST /api/build {f_lo, f_hi, target?, points?, line_hz?, oversample?, phases?, seed?}`
  - `POST /api/upload {id, target, rms_v, offset_v}`
  - `POST /api/output {target, on}`
  - `POST /api/laser {on: true, id, rms_v}` / `{on: false}`

### 5.5 Mephisto laser pump current (second DG822) — SUPERSEDED 2026-11-03

> The DG822 described below (DG8A253704064) is **off the bench**; its generator was replaced by the DG1022Z in §5.5a. The physics of the modulation input — 0.1 A/V, added to the front-panel dial, 0 V ≠ off — is unchanged and still governs. The `/laser` page remains mounted in case that generator returns, but the dashboard card now reads the DG1022Z.

**A second DG822** (USB0::0x1AB1::0x0643::**DG8A253704064**), distinct from the nebulizer's DG8A262801366, drives the InnoLight Mephisto's pump-diode current [operator 2026-11-02]. Mounted at `/laser` (`xsphere_daq/laserpanel.py`), policy in `xsphere_daq/laser_link.py`.

- Wiring: DG822 #2 **CH1** → Mephisto rear panel **"Current Laser Diode" MOD IN**. ±10 V, **0.1 A/V**, response bandwidth ~5 kHz [doc Mephisto user's manual §5.2]. The modulation **adds to** the front-panel 10-turn Injection Current dial.
- With the dial at **1.000 A**: `I = 1.000 A + 0.1 A/V × V`, so −10 V = 0 A (off), 0 V = 1.0 A, +10 V = 2.0 A. 2.0 A is the software cap.
- **Zero volts is not off — it is half power.** An output that stops (switched off, generator rebooted, USB pulled, process killed) puts MOD IN at 0 V, which is the dial: the laser *comes on* at 1.0 A. The only generator state meaning "laser off" is **output enabled, holding −10 V**. Consequences in code: CH1 is reserved with `on_violation="restore_dc"` so the watchdog restores the level instead of switching off; panel shutdown **parks at −10 V and leaves the output driving** (`_laser_safe_stop`), the opposite of the nebulizer generator's `_rigol_safe_stop`. **The laser's own OFF button and its safety interlock remain the only true off.**
- **The dial is not readable** — a potentiometer with no readback. Every current the panel shows is "commanded volts + a number the operator typed". The manual's diagnostics connector **pin 2 reports actual injection current at 1 V/A** (pin 1, the current limit, likewise): that, read on the PicoScope, is the only independent check. Not yet cabled.
- Current is **ramped, never stepped**: the manual's own soft-start exists because "a rapid increase of the injection current has to be avoided" (limited heat conductivity in the diode heatsink) [doc §3.3]. Default **20 V/s = 2 A/s**, agreed with the operator 2026-11-02; no single step exceeds 0.5 V (50 mA), so a slow SCPI write lengthens the ramp rather than turning it into a step. Measured: writes land ~25 ms apart on hardware, so ~20 V/s is also about the fastest this generator sustains smoothly.
- **Startup is graceful: the panel takes the channel over at 0 V and changes nothing.** With the output off MOD IN already reads 0 V, so switching on is not a step and the laser stays wherever the dial has it; starting or restarting the DAQ never disturbs a running laser. (Applying −10 V *before* switching on would make switch-on a 1 A step down.)
- **Control is locked until enabled**, the twin of the PLC's `pneumatic_control_enabled` behind the gas-valve card: an Enable button on the laser page and on the dashboard card. While locked, no level can be commanded. Enabling takes the **operator key**; it does not expire, and it starts off on every panel start. Locking again never moves the laser.
- **Operator-settable guard rails** (laser page): a min/max in amps. The ceiling is pushed into the channel reservation's `vmax`, so the instrument session enforces it too — it refuses to switch the channel on above it and its watchdog catches a drift above it. A ceiling set below the present level ramps the laser down at once. The floor is software-only and is **not** a reservation bound, because a floor that reached the reservation would clamp the off level away.
- **`Laser OFF` is gated by nothing at all** — not the lock, not the rails, not AI arming, not the operator key.
- **The AI cannot touch the laser unless the operator has armed AI access**, and it is the *same single arm* that covers the nebulizer (`bench.arming()`, the dashboard's one AI access button). The laser's mutating routes judge operator-vs-AI by the operator key, exactly as the Experiment tab's routes do (`experiment.app.state.is_operator`). Arming lets the AI **use** a laser the operator has enabled; it can never enable one, widen a rail, change the slew rate or state the dial reading — all four are operator-key-only.
- The laser has an internal current limit that lights the **Clamp LED** rather than letting MOD IN exceed it [doc §3.3] — a fault indication, not a working margin.
- **`--rigol auto` can no longer pick by discovery**: two identical DG822s are on the bus, and a nebulizer burst on a pump-current input is unrecoverable. `auto` takes DG8A262801366 by serial, and refuses rather than falling back to the laser's (`panel._pick_generator`).
- Not started by default: the panel needs `--laser sim|auto|<serial>`; the default is `off`.

### 5.6 Tip-tilt mirror (KC1-PZ on an MDT693A) — since 2026-11-17

A piezo tip-tilt mirror steers the IR before it joins the green, so it can push the sphere [operator 2026-11-17].
Mounted at `/tiptilt` (`xsphere_daq/tiptilt.py`, `--tiptilt auto|sim|COMx|off`, default auto).

- **Hardware:**
  - The MDT693A piezo controller is on COM3; its range switch is at 75 V, so the modulation-input gain is 7.5 V/V.
  - Modulation inputs: X ← DG822 DG8A253704064 CH1, Y ← its CH2, Z ← DG1022Z CH2.
  - The pickoff QPD before the trap is K-Cube **69254645**.
- **Each axis's output = setpoint + front knob + modulation input × 7.5.**
  - The setpoint is the level written over serial.
  - The MDT693A reads back only the output, never the setpoint.
  - Knobs measured 2026-11-18: X +0.4, Y +2.4, Z +0.2 V.
  - The panel remembers the setpoint it wrote. After a restart it recovers the setpoint from `D:\xsphere-data\tiptilt\<day>.jsonl`, but only if the output still reads what it read after that write; otherwise the setpoint is unknown until one level is set.
  - The modulation inputs follow only positive voltages (clamped near −0.7 V).
- **Every control is in the HTTP API.** The Tip-tilt tab and the dashboard card use only this API:
  - `GET /tiptilt/api/state`: per axis `setpoint`, `read` (the output), `knob`, `drive` (the modulation, in piezo volts), `span`; also `range_v`, `limits`.
  - `POST /tiptilt/api/step {axis, volts}`: move the setpoint BY `volts`, ramped.
    - These are the jog arrows. |volts| ≤ 20.
    - The output moves by exactly `volts`.
    - 409 if the setpoint is unknown or the move would leave 0–75 V.
  - `POST /tiptilt/api/bias {axis, volts}`: move the setpoint TO `volts`, ramped at 20 V/s in ≤1 V steps. Do not send the read-back here: it includes the knob.
  - `POST /tiptilt/api/drive {axis, mode: "sine"|"dc", amplitude (Vpp), offset, frequency, phase}`: modulation in piezo volts. Anything that would clip, or that would need a negative generator voltage, is refused.
  - `POST /tiptilt/api/stop {axis?}`: modulation off; the piezo returns to its setpoint plus knob.
  - `GET /tiptilt/api/qpd?since=<t>`: the QPD's sum, x_diff and y_diff, and a trace.
- **On the QPD, per piezo volt** [measured 2026-11-17]:
  - X moves QPD y by 0.0023.
  - Y moves QPD x by 0.0042.
  - Z moves both, diagonally, by 0.0038.
- Every write and refusal is logged in `D:\xsphere-data\tiptilt\<day>.jsonl`.
- **Moving the mirror moves the IR on the trap, and that can push or lose a sphere.** The operator says when the AI may move it.
- **Two QPD pictures on the dashboard** (`static/qpdplot.js`, since 2026-11-27):
  - The tip-tilt card shows this IR pickoff QPD with a **red** marker tagged "IR".
  - The **Imaging QPD** card shows the green imaging (readout) beam's quadrant diode, K-Cube **69254669**, with a **green** marker tagged "imaging". Its outputs are scope F/G/H.
  - The imaging card is read-only. It polls `GET /kcube/api/state?since=<t>` and its ↗ button opens the K-Cube page. A beam off the plotted square is pinned to the edge as a hollow ring.

### 5.6a Lens Z stage (steppers on an Arduino Mega) — since 2026-11-24

A lens on the beam path moves along the beam on Newport 423 stages driven through their SM micrometers (0.5 mm per turn) by PK243M-02BA steppers on Pololu A4988 carriers, from an Arduino Mega 2560 running the `lens_z` firmware (submodule `pololu-a4988`). Z1 is wired; Z2 (a second motor on the same lens, for tilt) is not yet, and the firmware reports `axes 1` until it is [operator 2026-11-24]. Which lens, and what its position does to the beam, are not recorded here yet: ask.
- Mounted at `/lens` (`xsphere_daq/lens.py`, `--lens auto|sim|COMx|off`, default auto: the Mega by USB ID 2341:0042). Its controls are a card on the Tip-tilt tab.
- **Positions are mm from the MIN limit switch.** Homing zeroes each axis where MIN trips on a slow approach and parks at 0.5 mm, the lowest a move may go; + runs toward MAX. 6400 microsteps per mm (0.156 µm each). Before homing there is no position and the board refuses moves.
- **Range: Z1's MAX switch trips at 11.2725 mm** [operator 2026-11-25, stepping up until a move stopped on it]. The panel allows 0.5 to 10.7725 mm (0.5 mm short of each switch); `move {z: "min"|"max"}` goes to those ends. A `travel` measurement replaces the range and is kept in `D:\xsphere-data\lens\travel.json`. The board itself assumes 25 mm until `travel` runs, so only the panel and the MAX switch stop a move past 10.7725.
- A move that runs into MIN or MAX stops, then backs off it until the switch has stayed released for 0.05 mm (1 mm at most): `ERR limit z1max at POS <trip> released POS <now>` (lens_z 1.4, 2026-11-25). Homing from on (or at the edge of) MAX crawls clear of it first; 1.3 failed such homes as `wrong_direction`.
- Connecting does not reset the board (DTR held low) and moves nothing, so a panel restart keeps the homing; a USB or power cycle loses it. A move stops on any switch in its way.
- API: `GET /lens/api/state`; `POST /lens/api/move {z}`, `/step {axis, mm}` (|mm| ≤ 5), `/home`, `/travel`, `/stop`, `/speed {mm_s}`, `/release` (before reflashing), `/reconnect`. Log: `D:\xsphere-data\lens\<day>.jsonl`; each acquisition's manifest records the position.
- The first homing (11-24) tripped MIN 6.5 mm apart on its fast and slow passes, unexplained: check the zero against the micrometer before trusting absolute positions.

### 5.7 Laser power: the current and the IR waveplate — since 2026-11-21

Two knobs set the light at the trap, and the panel's **Laser power** tab (`/laserpower`, `xsphere_daq/laserpower.py`) has both:
- **Laser current:** the DG1022Z's CH1 into the Mephisto's MOD IN (§5.5a). It sets the green **and** the IR together. The tab drives it through the same `/wfg/api/laser/*` routes as the dashboard's Laser power card.
- **IR waveplate:** a half-wave plate in a Thorlabs **PRM1-Z8** motorized rotation mount, in the IR beam before a **PBS** that dumps the rest. It is driven by **KDC101 K-Cube 27006288** on USB (FTDI D2XX, package `thorlabs-kdc101`). It sets the IR **alone**.
  - Through the PBS: T(θ) = T_min + (1 − T_min)·cos²(2(θ − θ_max)), with a period of 90°.
  - θ_max (the angle of most IR) and T_min are a calibration the operator sets on the tab. They are stored in `D:\xsphere-data\waveplate\calibration.json`.
  - **Not calibrated yet** (11-21). Until θ_max is set, the tab has no IR percentage.

The cube, read on 11-21:
- It holds Kinesis's PRM1-Z8 settings: 10°/s and 10°/s², 1° backlash, PID 850/150/2720/50.
- Homing turns CCW onto the home switch at 10°/s, then backs 4° off it to the zero.
- 1919.64 encoder counts per degree; travel 0–360°.
- At power-up it is **not homed**: the counter starts at 0 wherever the stage stands. Absolute angles, θ_max and IR percentages all need it homed first. Relative steps work either way.

What the panel does with it:
- Connecting only reads it. It never writes settings, never homes by itself, and never moves it on connect, reconnect or shutdown (shutdown only lets the USB handle go).
- A move or home sent while the stage is turning is refused (409). Stop is never refused.
- Every command and refusal is logged to `D:\xsphere-data\waveplate\<day>.jsonl`.
- Each acquisition's `acquisition.json` records the waveplate (`waveplate`: angle, homed, IR fraction, calibration) next to the laser's state.
- Kinesis cannot open the cube while the panel holds it: "release (for Kinesis)" on the tab lets it go.

API (also used by the tab and the dashboard card's waveplate row, `static/waveplate.js`):
- `GET /laserpower/api/state` returns `{laser, waveplate: {position, homed, moving, enabled, ir_fraction, settings, mismatch, ...}, calibration}`.
- `POST /laserpower/waveplate/api/step {deg}` turns BY deg, at most 360.
- `POST /laserpower/waveplate/api/move {deg}` turns TO deg, homed only, 0–360.
- `POST /laserpower/waveplate/api/home {confirm: true}` homes it.
- `POST /laserpower/waveplate/api/stop` stops it.
- `POST /laserpower/waveplate/api/enable` and `.../disable` switch the motor channel.
- `POST /laserpower/api/ir {fraction | percent}` turns to the nearest angle giving that IR. It needs the stage homed and θ_max set.
- `POST /laserpower/api/calibration {max_deg | here: true, min_fraction}` sets the calibration.

Cautions:
- **Turning the waveplate changes the IR on the trap, and that can push or lose a sphere.**
- Homing turns up to a full revolution (~36 s). On the way the IR swings through full power four times.
- Moves between distant angles also pass through the maxima in between.
- The operator says when the AI may turn it.

### 5.8 The controls: one holder at a time — since 2026-11-26

The operator asked for "a controls button, where only one person can have them at a time" (`xsphere_daq/controls.py`).

Who holds the controls:
- **`ai`** (the default): the AI's scripts may drive the instruments, each still behind its own gate (AI access for bursts and the laser).
- **`operator`**: the operator pressed **Controls** in the shell's header. The AI's writes to the covered instruments get **409**. Reads, notes and the journal stay open. The AI may still send stops (`…/stop`, `…-stop`, `/wfg/api/laser/unmodulate`, `/scope/api/siggen-off`), so a drive it started is never left running.
- **Returning them** hands them straight back to the AI. That happens when the operator presses Return, or after 30 min with no control action from them unless they locked them (the 🔒 next to Return).
  - The operator, after the first real hold on 2026-11-26: "if I gave back controls that means resume."
  - The AI documents what they did from the log; it does not ask before driving again.
  - The first design's held `returned` state, which waited for `POST /controls/api/resume`, is still in the code (`Controls(resume_on_return=False)`) but is off.

The operator's own clicks always work, whoever holds the controls. The lock only holds back the AI.

Covered (every POST under):
- `/experiment/api/burst` and `/rigol` (the nebulizer);
- `/wfg` and `/laser` (the laser current);
- `/laserpower` (the waveplate);
- `/tiptilt`, `/piezo` and `/rigol2` (the tip-tilt mirror);
- `/lens`, `/chopper`, `/scope`;
- `/cameras` (crop, fps, exposure, recordings; snapshots saved for the record are not covered);
- `/acquire`.

In-process AI bursts, run lists and recording watches are held by the same gate (`bench.controls_gate`). Not covered: slow control (on the Pi), the K-Cubes, analysis.

Who is the operator:
- a request with the operator key (`X-Operator-Key`), or with the `xsphere_controls` cookie;
- the panel sets that cookie in the operator's browser when they take the controls with the key;
- the cookie's value is derived from the key, not the key itself;
- anything else is the AI's.

Telling the AI sessions:
- `python -m xsphere_daq.controls watch` prints one line per change of holder, and the operator's control actions (batched every 5 s) while they hold them.
- The AI control session and the Scribe attach it as a Monitor.
- `rig_status` (MCP) also says who holds them.
- Scripts call `xsphere_daq.controls.wait_for_ai()` (or `python -m xsphere_daq.controls wait`) to wait instead of failing. It returns as soon as the controls are returned.

Logs and state:
- The log is `D:\xsphere-data\controls\<day>.jsonl`. It records:
  - changes of holder, with the operator's note of what they are about to do;
  - the operator's control actions (repeats within 3 s are counted);
  - the AI's refusals, and its stops during a hold.
- The holder survives a panel restart (`state.json` there).
- Sim and test panels keep their state beside their runs, or nowhere.

### 5.9 Instrument On / Instrument Off — built 2026-12-20, live at the next panel restart

Accounts (name, email, phone; each needs the operator key) and one switch, on the Instrument page (`/instrument/`, `xsphere_daq/instrument.py`). Full description: `docs/instrument.md`.

- **ON:** the AI may use exactly the boxes ticked there, with no expiry. That means the DAQ boxes (nebulizer, laser, waveplate, tip-tilt, AWG noise, lens, chopper, scope, cameras) and, once aicontrol reads the signed grant, the slow-control groups. Every signed-in person gets a status email when it turns on, every 12 h, and when it turns off.
- **OFF:** the AI changes nothing (stops and offs pass). Nothing moves when it turns off.
- **Who turns it on:** a signed-in person. It stays on across restarts until someone turns it off or the last person signs out.
- **People drive by hand either way.** A signed-in browser counts as the operator everywhere the key does. Anything unrecognised is treated as the AI.
- **It replaces the AI-access arm:** bursts follow the nebulizer box, with 10 % of any 24 h as the budget.
- **The dashboard's slow-control writes (`/slow/api/set`) are now for people only.**
- **The log:** `D:\xsphere-data\instrument\<day>.jsonl`. **Watcher:** `python -m xsphere_daq.instrument watch`.

### 5.10 Residual gas analyzer (SRS RGA200) — built 2026-12-20, live at the next panel restart

**RGA** (SRS RGA200, ID `SRSRGA200VER0.24SN18377`: masses to 200 amu, firmware 0.24; earlier notes here called it an RGA100). It sits between the hand valve XV8 and the GHS turbo (Lucas 2026-12-21; earlier notes put it on the system side of XV8, beside PTR90 #1). PTR90 #1 (`vac_ghs`) is on the system side of XV8, so the interlock's gauge reads the RGA's pressure only while XV8 is open (4.1). It is on **COM10** through a Prolific PL2303 USB-RS232 adapter, at 28800 8N1 with RTS/CTS. Driven by `srs-rga` (package `srsrga`), mounted at `/rga` (rail entry "RGA200").
- **Every command of the set** is on the page: scans (analog and histogram, one, n or repeating, saved), trends, single mass and mass lock, the ionizer (FL EE IE VF), degas, the multiplier (HV), NF, CA, CL, TP, the stored SP/ST/MV/MG, peak tuning (DI DS RI RS, behind jumper JP100), and a raw terminal.
- **Pressure interlock** (Lucas 2026-12-20): the filament and a degas need `vac_ghs` below 1e-4 Torr, the multiplier below 1e-5 Torr, each on a fresh reading. A signed-in person may override once, with a written reason, which is logged. The watchdog turns the filament and multiplier off after two fresh readings over the limit, unless overridden. With xenon on the manifold, `vac_ghs` reads about 1.1 mbar and everything is refused; evacuated, it reads about 1e-7.
- **The AI** may only scan: the Instrument page's "RGA scans" box, unticked by default. Everything that switches or tunes the head is for people.
- **The port:** the panel opens it at start (`--rga auto`). The page's Release button hands it to RGASoft (`C:\Program Files\Stanford Research Systems\RGASoft`) and turns nothing off; Connect takes it back. They cannot both hold it.
- **No electron multiplier** on this head: MO? = 0, CEM_ERR bit 7 (EM7), read 2026-12-20 14:58. It is a Faraday cup only, so the 1e-5 Torr CDEM limit never applies here. Jumper JP100 enables tuning (CE? 1). The stored sensitivities are SP 0.1377 and ST 0.0303 mA/Torr.
- **RF7:** on 2026-12-17 RGASoft's log showed STATUS 0x10, QMF_ERR 0x80 = **RF7** (the RF driver could not reach M_MAX). A fresh EQ? on 2026-12-20 14:58 read 0. If it comes back, peaks near 200 amu will be missing or low, and the page shows it.
- **Data:** `D:\xsphere-data\rga\<day>\` holds a CSV per scan series or trend, with a JSON header of the settings, plus `events.jsonl` (interlock refusals and overrides, watchdog trips, filament, multiplier and degas changes, terminal commands).


## 6. Proprioception: reading the register matrix

### 6.1 Endpoints

All of these are GET only.

- `http://xbox-pi:8088/api/state` returns `{now, snapshot:{generated_at, counts, states:{id:{value, unit, label, group, freshness, ts, age_s, source, avg, ...}}}, snapshot_age, state:{topic:{payload, ts}}, mqtt_connected}`. The register GUI at `/` polls this every 1.5 s [code WEB:124-136, GUI:31-159].
- `http://xbox-pi:8089/api/v1/overview`, `/states`, `/guide` come from aicontrol: the most AI-ready read. It annotates each zone's physical position and flags the 500 K surrogate [live; AIC].
- `http://127.0.0.1:8000/experiment/api/state` returns the DAQ's saturation, readiness, nebulizer and chopper state.
- `http://127.0.0.1:8000/chopper/api/state` is the chopper's full state: running, locked, reference mode, frequency, what each ring chops at, REF OUT and EXT REF IN frequencies. Read it; never POST to it (the operator runs the chopper).
- `http://127.0.0.1:8000/experiment/api/registers` is the same register matrix, grouped, joined with what each register physically is (`xsphere_daq/sensor_map.json`, from this study) and any plausibility flag now. The AI's `registers` tool reads it; `system_model` reads this document.

**Never** POST to `/api/cmd` on 8088 (it is an unauthenticated relay of any `xsphere/commands/*`) or to anything on 8089 [code WEB:139-146; doc AIC:195-209].

### 6.2 Rules

1. **Snapshot age is `now − snapshot.generated_at`** (both on the Pi clock).
   - It is normally about 0.4-1 s. Warn above 5 s; the DAQ treats more than 10 s as stale.
   - If the StateStore stops, every row freezes with its last freshness.
   - `snapshot_age` resets whenever the web app reconnects, so don't use it.
   - A row's true age is `age_s + (now − generated_at)` [code STORE:290-316; slowlink.py:38-40,96-116].
2. **Freshness:**
   - FRESH while age ≤ 1.5 × period_s; STALE up to 5 × period_s; INVALID after that, or if never seen.
   - Age is time since the store **received** the message, not the device sample time.
   - Status topics are retained, so after a store restart a dead publisher looks fresh for 1.5 × period_s.
   - `period_s: null` rows (`pid_*_mode`, `*_expr`, `gradient_*`, `pv_interlock_*`) are **fresh forever once seen**. Check the raw payload's own timestamps.

   [code STORE:252-316, core/mqtt.py:118-120]
3. **Cadences** [live]:
   - LabJack, PLC, NGE, PID: 1 s. Turbo: 2 s. Level probe: about 3.5 s.
   - GHS ESP32 sensors: about 1.37 s, but period_s is 10, so they go stale only after a 15 s gap. Gaps of 9-36 s happen several times per 15 min, so `p_xe_cube` is stale about 4 % of the time. **Debounce: hold the last good value for up to about 40 s.**
   - Heartbeat 10 s; interlocks 15 s.
4. **Averages.** `avg_60s` (level rows: `avg_300s`) is the plain mean of the messages in the window: not time-weighted, and null if empty. A stuck sensor gives a perfect average.
   - **Use avg60 for every wall comparison.** Single LJ samples scatter 0.25-0.85 K; 60 s means are good to about 0.07 K (rtd2, now bottom), 0.09 K (rtd3, now top) and 0.03 K (nozzle).
   - Until 2026-10-22 the DAQ saturation block used instantaneous wall values, so its "coldest" flipped with noise (at 15:46 it said "nozzle"; by avg60 the coldest was rtd3, then named bottom, now top, at 264.01 K). It now uses the 60 s means of fresh readings (`rig.Rig._steady`).

   [code STORE:170-174,275-285; live; HIST noise analysis]
5. **Derived rows** are recomputed every tick from whatever numbers their inputs hold, stale or invalid included, and take the worst freshness [code STORE:371-406]. Don't use `pid_*_error` or `dt_*_meas`. Compute gradients from the `*_cal` avg60 values.
6. **Plausibility.** "fresh" only means a message arrived. Before trusting a value, check:
   - it is not a surrogate (500 / 3 / 497, `gradient_base` 3);
   - it moved when its neighbours moved;
   - the raw payload is not a placeholder (TC emf 0.0 and cjc 0.0);
   - timestamps inside the payload are recent (Omega `last_read_utc` 2026-08-08).

   The GUI never shows plausibility, and a dead value shows as green "fresh" [code GUI; live; RDY:11-54].
7. **`interlocks_ok` is alert-only.** It covers temperatures stale for more than 30 s or outside 50-400 K, levels stale for more than 60 s, and PID output at 99 % or more for more than 300 s, and only for channels seen since start. It passes with today's dead sensors [code ILK:1-47,149-185].
8. **Calibration.** Only the three LJ PT100s are calibrated. The coefficients were committed on 2026-07-15; the bath date is unknown (Notion records an ice + LN 4-wire calibration on 4/20-21/2026), and the wiring changed on 6/23-25, so their validity is unconfirmed. The PLC RTDs are uncalibrated 3-wire PT100 with 0.1 K steps [doc CAL; N:S26 4/21, 5/4, 6/25].
   - The **raw** cube RTDs agree to about 0.1-0.15 K at rest below 265 K (0.4 K at 302 K).
   - The **calibrated** values differ by 0.58-0.74 K at rest (1.04-1.08 K warm, 2.3-2.6 K transiently during the cooldown). That offset is introduced almost entirely by the per-channel correction.
   - Until the operator confirms the calibration still matches the wiring, **the true wall spread is uncertain to about 0.6 K**. The limit is calibration, not noise [live HIST hourly means; CAL inversion: raw − cal at 264 K = +0.22 K (rtd2), +0.77 K (rtd3)].
9. **The raw cache holds topics that are not registers:** `setra/4`, `baro_temperature`, `ai_control`, `sequencer`, `trackers`, `calibration/rtd`, `level_probe/cryostat`, and turbo and NGE detail [live].
   - The sequencer has a program loaded and idle: step 1 sets all three setpoint_expr to 164 K for 3600 s; step 2 sets nozzle and top to 170 K for 1200 s; step 3 sweeps bottom 164 → 170 K in 1 K steps.
   - Its steps name zones. It was loaded before the swap deploy, when "bottom" meant the physical top: check which side each step means before it runs.
10. **Turbo power is a gas-load sensor.** The GHS turbo idles at 12-13 W at 1200 Hz; it drew 22-56 W while pumping gas on 10-13. Above about 14 W with Xe on the manifold, xenon is being pumped away [live; AIH; inf].

### 6.3 Dead, stuck or placeholder now (counts at 15:46: 167 fresh / 0 stale / 12 invalid)

| Register(s) | Problem | What to do |
|---|---|---|
| `t_bottom_clamp` (called `t_top_clamp` before the swap deploy) | Stuck at 200.75 K, shows fresh | Exclude. Never use it, or `rtd5` as a PV. |
| `dt_cube_lr`, `dt_cube_fb`, `dt_nipple`, `dt_lnvessel_base` | TC emf 0.0 and cjc 0.0; values are residue | Exclude. No face-to-face gradient information exists. |
| `level_cryostat` | 0.0 by design since the probe moved to USB (10-11) | Use `level_cryostat_probe` and its count |
| `level_ballast` | 0.005 V for at least 30 days | Unknown level. Flag if XV1 auto-open is armed. |
| `t_omega_*` (6 rows) | Invalid since 2026-08-08 | Ignore. They are 6 of the 12 invalid. |
| `pid_*_pv_expr_value`, `pid_*_setpoint_expr_value` (6 rows) | Invalid. Bottom and nozzle carry leftovers (292.769 / 293.455 K PV, 180 K SP); top's are null (never seen) | Ignore the numbers |
| `pid_*_pv`, `pid_*_setpoint`, `pid_*_error`, `gradient_*` | Surrogates 500 / 3 / 497 and 3 / 0 / 0 | Treat the zones as **not regulating** |
| `vac_ghs` | Flat 1.10 mbar | Use only as an "Xe on manifold" flag |
| `p_backup_bottle` | ±6.47 mbar single-sample glitches | Full/empty only |
| `dt_vertical_meas`, `dt_longitudinal_meas` | Raw-RTD bias; the sign flipped at the swap deploy | Recompute from `*_cal` avg60 |
| `gradient_*`, `pv_interlock_*` | Retained and about 4.5 days old, yet "fresh" | Read as last-published state, not as live intent |

### 6.4 Not observable at all

Infer these from pressure, temperature or cameras, or ask the operator.

- Every manual valve: Valve A and B, gas XV1-XV8, PV1 and PV2, the 4 L valve and regulator, the turbo gate valves.
- The real position of the pneumatic valves (relay readback only).
- Ballast contents (no gauge).
- **Where liquid sits** (bottom window, side ports, nozzle mesh, Xe tube or tee), how much there is, and frost on walls or pole tips.
- The temperature of the LN2 itself, and the dewar's level.
- The bottom clamp temperature (RTD5 is dead).
- Gradients across cube faces (all TCs are dead).
- SSR state (`pid_*_output` stands in).
- Laser on/off, power and alignment.
- The backlight.
- Nebulizer wetting, position and any amplifier.
- Magnetic-trap field values.
- The PicoScope input A signal.
- RGA and backing pumps.
- Operator procedures and intent.

## 7. Operating states and their register signatures

| State | Signature | Typical values (evidence) |
|---|---|---|
| Slow control down / snapshot frozen | `now − generated_at` keeps growing; `service_alive` stale after 22.5 s; rows keep their last freshness | [code STORE, GUI:144-146] |
| Parked PIDs (overlay after any restart) | PV 500 / SP 3 / OUT 0; exprs empty; `gradient_*` 3/0/0; `nge_power_total` about 0 with outputs on | Now, since 2026-10-18 06:15Z [live] |
| GHS + chamber evacuated | `p_xe_cube` at zero (0.75-0.9); `vac_ghs` about 1e-7; turbo about 12-13 W; `p_primary_bottle` either isolated or about 2.8 mbar | 10-13/14 [AIH]. Pre-fill target 1e-6 to 1e-7, rate-of-rise ≤ about 1e-6 [doc N:XFR, N:S26 1/15] |
| Pumping gas | `turbo_ghs_power` well above idle; `vac_ghs` falling through decades | 21.9 W and 56 W on 10-13 [AIH] |
| Fill transient | `p_primary_bottle` steps down while `p_xe_cube` steps up, then relaxes over about 1-2 min; `vac_ghs` jumps to about 1.1 | 10-21 18:14: Pb 2993 → 2778 → 2826, Pc 270 → 768 → 412 mbar [AIH; HIST] |
| Warm, gas-only idle | Walls about 300-302 K; tree about 296 K; probe about 0.9 V; PIDs parked; P flat below 816 mbar | 10-21 18:20 to 10-22 00:30: P 210.4 mbar (+0.06 mbar/h); walls 301.9 / 300.8 / 301.5 K [HIST] |
| LN2 fill / cooldown | `valve_cryostat` true; tree falls about 1 K/min; nozzle RTD first; walls at −63 to −83 K/h peak; P falls much less than ideal (warm volume, V_warm/V_cold ≈ 1.9); `vac_outer` normally **falls** during a fill (cryopumping: 5.2e-6 → 7.5e-7 mbar last night). A rise toward 1e-2 mbar has historically meant a frozen LN2 fitting or O-ring leaking [doc N:L25] | 00:44-03:30: walls 301 → about 235 K; P 210.6 → 192.5 mbar (min 04:09); tree 295.85 → 203.9 K [HIST; SNAP; AIH] |
| Cold, heaters off (passive base) | LN2 present, PID output 0; cube keeps falling toward about 115 K (nozzle about 150 K); Xe would freeze below 161.4 K | 5/15/2026 [doc N:S26] |
| **Passive warm-up, LN2 exhausted (NOW)** | Probe about 0.88 V (count 779); XV3 closed with auto_open off; walls rising about 2 K/h together; tree 4-6 K below the walls; P creeping up along the two-volume ideal-gas curve | See "Where the rig is now" below [live; HIST] |
| Cold, regulated, empty (ready to fill) | Probe cycling between empty and about 2.3 V, or tree in its 108-160 K saw-tooth; PIDs real (pv_expr set, 0 < output < 100); walls at setpoint; P at baseline | Base 165-170 K, all zones (5-6/2026); settle about 2-3 h after a 10 K change [doc N:S26 5/29, 6/2, 2/18] |
| Gas-only cold cell (unsaturated) | P below P_sat at every wall; P tracks T linearly; superheat positive everywhere; fill drops evaporate in seconds | e.g. 1350 mbar at 196 K [doc N:S26 2/17] |
| **Saturated, liquid present** | P > 816 mbar, flat with the bottle valve closed, **pinned to P_sat of the coldest surface**; puddle on the bottom window or side ports; beam refracted and shaking; mole balance shows missing gas | 5-6/2026: about 1000-1100 mbar at 165-170 K [doc]. 10-14/15: Pc median 903 mbar with walls 164.8-165.0 K, so the **coldest cube wall was 1.8-2.4 K above T_sat** [AIH]. 10-15: 980 mbar with walls 165.7 / 168.3 / 170.7 K [doc XR:135-138] |
| Nebulizing | DG822 CH1 output true with `off_at` set; bench armed; `used_s` rising; mist on wide/topdown that falls and evaporates in about 1 s when superheated | 113 kHz, 10 Vpp, −5 V; bursts 1-3 s [code EJ; XR] |
| Chopping | `/chopper/api/state` running and locked; REF OUT at the chopping frequency on scope input E (TTL 0-5 V); in an EXT mode, DG822 CH2 on as a 0-5 V square | the beam modulated at the ring's frequency; which ring the beam crosses is not recorded [code; operator 2026-11-02] |
| Beam on / trapping attempt | Not in any register; bright scatter at focus on closeup and scatter | "1 W laser, 165K all zones" [doc N:S26 6/10] |
| Frozen / flash-freeze | A wall below 161.4 K, or P falls below about 800-816 mbar with liquid present; frost visible; on warming P climbs back onto the liquid curve and ice falls off in pieces | Valve toggles from about 1000 mbar at 165 K froze the drops [doc N:S26 5/29-6/10, N:L25 10/02/2025] |
| Lowering P with the ballast | `pneumatic_ballast` toggles and/or XV7+PV2 open; Pc drops in steps | 10-14: 1766 → 874 → 735 mbar [AIH; doc N:XFR] |
| Recovery (cryopump to bottle) | `valve_primary_xe` open, `level_primary_xe` → about 2.6 V; Pb → about 2.8 mbar (Xe frozen); Pc → about 1 mbar; then hold for 10 min with valves closed, where a rise means Xe is still in the cube | 10-13, 10-15 [AIH; doc N:XFR] |
| Bottle warming after recovery | Pb rises over hours to its room-temperature value | 90.8 → 3345.9 mbar from 10-13 18:00Z to 10-14 03:50Z [AIH] |
| Residual Xe sublimating from a cold spot | After recovery, Pc rises with T but tracks a vapour curve several K below the coldest cube RTD | 10-15 11:00-16:00Z: about 7 K below the nozzle RTD [AIH; inf] |
| Walk-away safe | `pneumatic_ballast` and `pneumatic_bottle` true (open); manual paths to XB1 and XB2 open; pump valve and XV8 closed; Pc ≈ Pb | [doc SA:171-175]. Example [inf]: 10-15 17:31, Pc 1237.0, Pb 1182.3 mbar (ratio 1.046, consistent with one shared volume and Setra #1's ~4 % excess; valve states at that time unknown). **Not the current configuration.** |
| PV interlock trip | `pv_interlock_tripped` true (retained, edge-published); surrogates re-asserted every poll | [code PLC:685-805] |
| Controlled warm-up | Autofill disarmed; base ramped up; by about 200 K confirm the Xe is gone before opening lines | [doc OPS:317-322] |

### Where the rig is now (L@15:46 and D@15:46)

**State: passive warm-up with vapour only, after a single short LN2 fill around 00:40. No liquid is possible. Heaters are parked.**

**Cube:**
- `p_xe_cube` 200.82 mbar, rising about 0.6-0.8 mbar/h. Setra #4 reads 192.95. The DAQ regime is `no_liquid` (below 816 mbar).
- Walls by avg60, old names: software-top (rtd2, physical bottom) 264.93, software-bottom (rtd3, physical top) 264.01, nozzle 264.41 K.

**Cold side:**
- Tree 259.15 K; the only live clamp 263.75 K.
- Probe 0.88 V, so the LN2 vessel is empty.
- XV3 closed, auto_open off.

**Heaters:** all PIDs at PV 500 K / SP 3 K / 0 %, `nge_power_total` 0.02 W.

**Gas side:**
- `p_primary_bottle` 2832.4 mbar: nearly the whole inventory is in XB1.
- Pneumatics: pump OPEN, ballast CLOSED, bottle CLOSED, so not walk-away safe (harmless at 200 mbar).
- GHS turbo at 12.6 W with the pump pneumatic open, so a valve between PI3 and the turbo (XV8 or the stand's gate valve) must be closed.

**Vacuum:** `vac_outer` 2.73e-6 mbar; both turbos normal.

**DAQ:**
- Cameras 4/4 OK.
- Nebulizer off; bench not armed; no run.
- Readiness NOT READY, failing `plausible` (PID surrogates) and `liquid`.
- All operator thresholds unset.

**Last 21 h** [HIST; SNAP; AIH]:
- 10-21 18:14: Xe let from the bottle to the cube side.
- 18:16:43-18:16:53: Pc stepped from about 412 to 210 mbar (×0.51, so the connected volume roughly doubled) as the gas expanded through a manual valve (which one is unknown), after ballast and bottle closed at 18:16:15.
- Warm and flat until about 00:40.
- One XV3 fill: the tree reached only 203.9 K and the walls about 235 K by 03:30.
- Since then, passive warm-up at about 3 → 2 K/h.
- `nebulizer_on` was false in all 15121 rows.

### Predicted "ready to nebulize" envelope [inf]

These are my predictions, to compare with the operator's. Do not configure them. They follow from the physics and from the readout limits above.

1. **Plumbing and freshness.**
   - Snapshot under 5 s old; `service_alive` true; `pv_interlock_tripped` false.
   - `p_xe_cube` fresh, with about 40 s of hold-over for ESP32 gaps.
2. **Liquid possible and safe.**
   - `p_xe_cube` avg60 between about 850 and 1500 mbar: above the 816 mbar triple point, and below the burst-disk margin of 15 psig, about 2.0 bar abs.
   - Typically 900-1050 mbar at 163-166 K.
   - Flat to about 1 mbar/min over 10-15 min with the bottle valve closed.
3. **No freezing.** Coldest calibrated wall (avg60) at least about 162 K, and all walls at most about 172 K. `SAT`: T_sat is 162.9 K at 900, 164.4 at 980, 165.5 at 1042 and 172.1 at 1500 mbar; dP_sat/dT is about 57 mbar/K at 1 bar.
4. **Pressure pinned by a cube wall.**
   - Coldest cube wall avg60 within about +0.5 K of T_sat(P).
   - Read it against both Setra #1 and Setra #4, because Setra #1's 4 % excess shifts T_sat by about 0.7 K.
   - If T_sat(P) sits more than about 1 K below **every** cube RTD, the pressure is pinned by a colder non-cube spot (nozzle body, tube, tee). Mist will then evaporate whatever the gradient.
5. **Isothermal walls.** Spread on calibrated avg60 values no tighter than the readout allows, about 0.5-1 K given the 0.6-1 K offset seen with heaters off. Physics wants far less: a 10 µm drop at 0.5 K superheat lasts only about 2 s.
6. **Regulating.**
   - All three `pid_*_pv_expr` set, PV ≈ pv_expr_value, |error| ≲ 0.3 K over 60 s, outputs between about 5 and 95 %, `nge_chN_power` avg60 above 0.
   - Held for at least about 3 cube time constants (about 2.5 h) after the last setpoint change.
7. **LN2 present.**
   - Tree well below the cube (in its 108-160 K regime) and/or the probe recently near 2.3 V.
   - Not "XV3 autofill armed": with today's ladder inputs it cannot fire (§4.4).
   - A relative test (cube − tree > tens of K) is safer than an absolute one.
8. **Context only the operator or cameras give:** liquid visible where the nebulizer can draw it; beam on; pneumatic and manual valve state deliberate (walk-away buffer known).
9. **Never gate on** `t_top_clamp`, the `dt_*` TCs, `level_cryostat`, `gradient_*` as intent, `pid_*_error`, or `dt_*_meas`.

## 8. Open questions only the operator can answer

**Mapping and sensors**
1. SWAP is deployed on the Pi from a branch (by 10-24). Will it be merged to main, so a redeploy cannot flip the names back? How was the 10-15 test done, given RTD5 was stuck?
2. Why is PLC RTD5 frozen at 200.75 K, and since when?
3. Why do all four TC gradiometers return emf 0 and cjc 0? Are TC1 and TC4 left-right or front-back?
4. Is the calibrated wall offset at rest (rtd3, now top, 0.6-1.1 K below rtd2, now bottom; raw spread only about 0.4 K) a real gradient, a calibration residual, or a channel remap after the 7/15 calibration?
5. Should the Omega rows be removed so the invalid count means something?
6. Which register do the XV3 auto-open and auto-close rungs compare: DF303 (no source since 10-11) or DF333? The probe's full reading never reaches 2.5 V, so neither can fire as set.
6a. Which register holds PID3's setpoint: DF150 (code) or DF151 (plc.py header, SA)?
7. Is the ballast cryoflask level board dead?
8. What are the heaters' actual resistance and power, and why is the NGE at 21.5 V?

**Gas side**

9. Which Setra is right: #1 (span-set 2025-09-18 "assuming ambient 15 PSIA") or #2/#4, which agree with each other? Where is Setra #4 plumbed? Should it become a register?
   - Partly answered 10-25 and 10-27. The triple-point calibration gives true = #1 × 0.98840, #4 × 1.03455. Setra #4 is on the cube side of the chamber valve (the chamber gauge), and Setra #1 is on Cross A.
   - The exact port, and whether #4 becomes a register (and the panel's dew point moves to it), are still open.
10. Which valve between PI3 and the GHS turbo is closed now: XV8 or the stand's gate valve? Where exactly do the three pneumatic valves sit relative to the hand valves, and what supplies their air?
11. What happened on 10-21 at 18:16:45 (Pc 398 → 210 mbar)? Which volume took the gas, and does it still hold Xe? How much xenon is in the ballast?
12. What is the chamber burst-disk rating: 15 psig or about 1.5 barg? What is BD3's rating?
13. In the 10-14/15 liquid runs the cube walls sat 1.8-6 K above T_sat(P). Was there liquid in the cube, or was P pinned by a colder spot such as the fill line, nozzle body or feedthrough?
14. Is P&ID Rev A still accurate (with the 4 L line, Setra #3/#4 and the pneumatics added)? Is the RGA working?

**LN2**

15. What happened with last night's short fill (tree only 203.9 K)? Was the supply short, or was it deliberate? What is the normal cold fill cadence now?
16. The PIDs have been parked since 10-18. Will claude/pid-state-persistence be merged? Why is the interlock band 4-320 K instead of 77-310 K?

**DAQ, optics and nebulizer**

17. What is the nebulizer: type, mount, position relative to trap and cameras, how LXe reaches it, any amplifier on CH1? What is the procedure to remove wall xenon after nebulizing?
18. Which viewport does each camera use? Do the closeup and wide cameras view through the front, left or right face? Is topdown really through the top window, on the beam axis?
19. Is the green optical trap still used alongside the magnetic trap? What are the laser model and the trap-arm power?
20. Where is the bare-die scatter camera, and which beam does it catch? What is the wide view's backlight?
21. What are the magnetic-trap field values as installed (B·∇B is enough for LXe?), and which mount is fitted?
22. What is on PicoScope input A? (Partly answered 11-02: DG822 CH2 drives the optical chopper's EXT REF IN, and input E records its REF OUT; see 5.4.)
23. Topdown needs a new µm/px calibration and wide needs one at all. Who owns that?
24. The `AIH` history endpoint reads InfluxDB with the Pi's token. May the bench AI use it?
