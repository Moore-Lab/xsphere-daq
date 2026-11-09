---
name: aicontrol-setpoint-lessons
description: "Driving the cryostat through the Pi's aicontrol: arm AND rails per group (rails often don't save — verify), saturated PID (>99 % for 5 min) drops the arm; an ESP32 level_stale blip only holds heater writes since the 10-30 grace deploy (past ~3 min it still disarms the heaters), a slow-control restart parks the heater PIDs (empty pv_expr: heaters dead until Lucas presses defaults), pneumatic min interval 2 s, stop loops before the owner disarms"
metadata:
  node_type: memory
  type: project
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-11-02T00:06:47.158Z
---

The Pi's aicontrol service (xbox-pi:8089, MCP at /mcp) is how the AI acts on the cryostat. `runs/aic.py` is the AI's helper. It allows heater setpoints, the cryostat LN2 valve (XV3) and the bottle pneumatic only. First used 2026-10-25/26, authorized by the owner run by run.

- **Arm plus rails, per group.** Each group (heaters, ln2, pneumatic) needs both the owner's arm (Control page, http://xbox-pi:8088/control, 8 h by default) and rails.
  - Rails per zone: setpoint min/max, step, rate. Per LN2 vessel: may operate, max open minutes. Per pneumatic valve: may open/close, minimum interval.
  - Rails often fail to save: it happened three times on 10-25/26. After the owner says "done", read `get_ai_control` → `rails_in_force` before acting, and tell them if it still shows off.
  - "Rails" is jargon: say "limits" to the owner.
- **The pid_saturated interlock drops the heater arm after a zone's output is at or above 99 % continuously for 300 s** (slow-control `interlocks.py`: PID_SAT_THRESHOLD 99, PID_SAT_DURATION_S 300; any dip below 99 % restarts the clock). Not 20 min. With a fresh LN2 fill (tree ~110 K) a zone can't hold even ~172 K at 100 %: set that zone's setpoint just under its present temperature (PV) to unload it, and keep the bottom below it.
- **A GHS ESP32 dropout holds the AI heater writes. Only a long one disarms the heaters, and it never touches LN2.**
  - The 120 s grace (`claude/heater-arm-esp32-grace`) has been live on the Pi since 2026-10-30 11:21 EDT. `get_ai_control` shows `level_stale_grace_s`. If that key is missing, the old behaviour is back.
  - **The hold.** A gap in a level reading turns the slow-control interlocks not-ok (`level_stale/ballast`, `level_stale/primary_xe`) 60-75 s in. aicontrol then holds the heaters:
    - the arm stays;
    - every AI heater write is refused, and `heater_hold` shows when the heaters will disarm;
    - writes come back by themselves when the interlocks clear.
  - **Past the grace.** About 3-3.3 min after the ESP32 went quiet, the heaters disarm. The reason still contains "interlocks".
    - `tree_thermo.py` stops with the arm; `thermo_keeper.py` waits for the re-arm.
    - An unattended thermostat run stays stopped until the owner re-arms. On 10-29 nobody re-armed after 20:04, and by 22:34 the cube was ~5 K warmer, with every heater at 0 %.
  - Before the deploy, every blip dropped the heater arm: 10-29 03:38 (79 s after arming) and 10-30 06:48Z.
  - When a thermostat run starts, tell the owner that a dropout over ~3 min can still end it and that re-arming resumes it.
- **A slow-control service restart parks the heater PIDs; a re-arm does not fix it** (system-model §3.4, "restart hazard").
  - The restart empties every `pid_*_pv_expr` and `setpoint_expr`. Each PID then keeps its last PV, with setpoint 3 K and output 0 %. Gradient base reads 3/0/0.
  - 2026-11-01, 02:00 EST: the MQTT outage came with a restart. With the LN2 vessel at ~145 K the cube froze: Setra #4 reached 719.5 mbar at 03:07, and the condensate lasted until ~06:18.
  - At 09:35 Lucas re-armed and ran a 12.5-min LN2 fill, and the heaters stayed dead. It froze again: walls 157 K by 10:32.
  - Check for empty `pid_*_pv_expr` after any outage, and before any LN2.
  - The AI cannot set PV sources, and aicontrol refuses setpoint raises without a live one. The fix is Lucas's **defaults** button next to the PV column on the dashboard temperature card.
  - **Defaults restores only the PV sources** (`dashboard.js`); the setpoints stay at 3 K and the outputs at 0 % until setpoints are written. On 11-01 that took a separate write 3 min after defaults. So no LN2 until every PID shows rtd3/rtd2/rtd1, a real setpoint, and a regulating output.
  - The known trigger is the weekly Sunday 02:00 backup on the Pi ([[sunday-0200-backup-parks-pids]]).
  - The aicontrol disarm itself only gates AI writes. It was first blamed for the 02:00 heater loss, wrongly.
  - Don't forecast "the liquid is gone in 70-80 min" with dead heaters; that figure is for heaters still holding.
- **Setpoint changes kick the output.** Lowering a setpoint drops that zone's output to 0 % for one PLC cycle; it recovers within ~10 s. The cause is unresolved: it looks like derivative action, but system-model §3.2 says the blocks run PI. After hours at 0 %, a zone's integral is wound low: the bottom stayed at 0 % at 1.2 K under its setpoint on 10-27, so raise the setpoint a few K to force heat, then ease back once it turns.
- **Pneumatic minimum interval: the Control page's floor is 2 s.** So the shortest AI valve pulse is about 2–4 s (each command waits for the PLC to confirm).
- **Stopping a loop by killing its task skips its close-on-exit.** On 10-27 a TaskStop on `tree_thermo.py` mid-pulse left XV3 open about 76 s. After every stop, read `valve_cryostat` and close XV3 explicitly (`ln2_pulse.valve(False, reason)`). Writes are not queued: a write sent while the loop is writing is refused ("another AI write is in progress"); just resend.
- **Wrap-up order.** Stop the AI loops first and confirm XV3 is closed. Leave the pneumatics as the owner set them (normally open is the safe mode). Only then ask the owner to disarm. On 10-26 the owner disarmed 11 s after the loop opened XV3; aicontrol refuses AI closes too once LN2 is disarmed, so the valve stayed open until the PLC closed it on a full vessel.
- **Re-arming renews in place.** Pressing arm while armed restarts the 8 h with no disarm (`arms.py:231-248`), so a re-arm mid-pulse or mid-hold is safe. To hold cold past an expiry, Lucas re-arms any time before it.
- **The PLC closes XV3 itself on a full vessel** (probe 2.30-2.34 V), 7.5-13 min into a long fill: all 7 long fills since 10-25 ended that way, including the 10-26 refused close. `system-model.md` calls that close inoperative; the logs say otherwise. It is blind during an MQTT outage, because the probe reaches the PLC over MQTT.
- A tool call's `reason` must be 200 characters or fewer. Any other refusal (`"ok": false, "refused": ...`) is final.
- Never use query_history (InfluxDB token).

Related: [[ai-control-working-agreement]], [[wait-for-thermal-lag]], [[read-pressure-for-where-xenon-is]].
