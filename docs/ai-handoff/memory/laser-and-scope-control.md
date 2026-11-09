---
name: laser-and-scope-control
description: "Driving the Mephisto laser and the PicoScope from the panel - laser ramps slowly and lands ~2.4 s after the POST, DC levels only; scope streaming crashed the driver, use DAQ mode; DAQ file Time is the capture END"
metadata:
  node_type: memory
  type: reference
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-11-03T19:36:26.104Z
---

Learned 2026-11-03, laser-impulse runs on trapped droplets.

**Changed the next morning (11-03):** Lucas replaced the laser's DG822 with a **DG1022Z** (`/wfg`, arbitrary waveforms; the dashboard's Laser power card now drives it). The old `/laser` page then reports stale state from an absent generator. Later on 11-03 CH1's envelope was reserved inside the DG1022Z's instrument session (refusals come back HTTP 409), and a panel shutdown now leaves the laser dark (−10 V, output on). Read the DAQ session log's "laser's generator is now a DG1022Z" and "CH1 is reserved before the laser goes back on MOD IN" entries before driving the laser; the DG822 details below are history. Until Lucas moves the cable, the DG1022Z's CH1 goes to PicoScope input D, not the laser. **Its `/wfg/api/laser/*` routes have no operator-key or AI-access gate** (enable, current, config incl. rails and slew; checked 11-03 in rigol_dg1022z/webapp.py). So the code does not enforce the old rules; I do: never call enable or config myself, command `current` only when Lucas has asked for laser steps and AI access is on, `disable` after.

**Laser** (`/laser/api/current {"amps": A}`; DG822 #2 CH1 → Mephisto MOD IN, 0.1 A/V on a 1.000 A dial):
- Lucas enables it (operator key); with his AI access on, I may command levels without a key. Lock it after: `/laser/api/disable` (moves nothing).
- A panel restart parks it dark and brings it back locked at ≤1.0 A, and AI access needs turning on again.
- Ramps run at most ~1.3 A/s in 50 mA steps (soft-start, by design), so a 1.95→1.0 A step takes ~0.5-0.7 s: quasi-static for a ~7-9 Hz trap.
- On the QPD the change lands 2.3-2.6 s after the POST is sent.
- The channel's reservation allows DC levels only (waveform/preset/arb refused, a watchdog restores DC). A sine or ring-up needs a code change and Lucas's OK on modulating the pump diode. The chopper blade (MC1F10HP) starts at 20 Hz.
- QPD sum F: 1.95 A ≈ 1.45 V, 1.5 A ≈ 0.29 V, 1.2 A ≈ 0.013 V, 1.0 A ≈ 0.002 V (empty trap).

**PicoScope** (`/scope/api/*`): QPD on F (sum, ±2 V), G and H (±0.5 V; H overflowed at ±0.2), chopper REF on E.
- `stream-start` crashed the driver inside the panel (access violation, then PICO_NOT_FOUND); only a panel restart brought it back. Use `daq-start` (bits 17 = 13.1 s per file at 10 kHz, ~40 ms gaps).
- A DAQ file's pos_data `Time` is when it was written, the END of its capture: start = Time − duration.

Related: [[watch-sphere-stop-when-gone]].
