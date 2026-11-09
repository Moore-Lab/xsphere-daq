---
name: ai-control-working-agreement
description: "The owner's rules when he hands the AI cryostat controls: supervised, ask before anything outside the granted scope, release at night's end, no overnight trapping or cryopumping yet"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-11-01T03:54:47.970Z
---

The owner's rules (2026-10-25, 23:47) when he gives the AI cryostat controls:
- He supervises.
- The AI may use only what he named: on 10-25/26 that was the XV3 LN2 loop, heater setpoints, AI bursts, and the bottle pneumatic for a single test.
- Ask before anything else: moving xenon (pneumatics), more or less xenon, new kinds of action.
- When the night ends, release: stop the AI's loops, confirm the valves are closed, and ask him to disarm.
- No trapping or cryopumping overnight yet. He wants to teach the AI the system first.
- **A new experiment starts only after he has agreed its plan** (2026-10-29: "Make a plan for an experiment and consult with me before beginning"). Write the plan with predictions, steps, stop rules and what he must arm, give it to him, then wait.
- **Heater setpoints are his: change them only when he asks** (2026-10-28). Arming heaters is not a request to change them. When he said "hold the chamber conditions", the AI moved bottom 169 → 171 and top 171 → 172.5 to freeze the drift, and he had them put back. "Hold" means: keep his setpoints, run the LN2 loop to give them the cooling they need, watch, and propose any setpoint change in words.

**2026-10-31 ~23:55, more autonomy:** "you dont need to ask me, I want you to work autonomously. All the valves are open so things should be fine. You can use ln2 with the cryostat but no cryopumping into the bottles or using the pneumatic valves. Giveme updates and use your judgement if you think you need to consult me. E.g., you can probably nebulize for as long as you want, so long as it isnt running dry (no mist) for more than a few seconds."
- So within an agreed line of work (the b0 series that night), run bursts, timing and durations, and the XV3 LN2 loop, without asking. Send him updates.
- Still off-limits: pneumatics, and cryopumping into the bottles.
- Consult him for anything bigger: setpoint changes, a new experiment, or anything odd.

**Why:** cryopumping and gas moves can freeze the puddle, blow particles out with gusts, or overfill a bottle with a small burst disk. The ballast's is smaller than the main bottle's 50 psi disk. He wants to learn the AI's judgment before trusting it unattended.

**How to apply:**
- State each action before doing it, and stay inside the named scope.
- For gas moves, propose and wait for his go.
- At wrap-up, stop the loops first, then hand back.
- Never plan overnight autonomous runs that move xenon.

Related: [[aicontrol-setpoint-lessons]], [[ai-runs-human-approval]], [[check-rig-cold-before-nebulizing]].
