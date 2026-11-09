---
name: ai-runs-human-approval
description: "The AI is an extra pair of eyes at the bench (burst, watch, comment, suggest), not an experimenter; the operator owns conditions and procedures; AI nebulizing only while the operator has armed it"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-25T03:37:44.137Z
---

How the owner wants the AI involved in running the xsphere experiment, refined
2026-10-15 (evening):

- **Not autonomous.** Planning runs that change temperature/pressure was "overly
  generalized". There is too much procedure the AI can't know. For example, nebulizing for
  a while moves xenon to the walls, and a specific procedure gets it off.
- **An extra set of eyes, as if sitting beside them.** The AI fires one nebulizer burst,
  watches the mist form, fall and evaporate on the cameras, forms an opinion, and says
  things like "give it a try again, I want to see". The operator moves to new
  conditions their way, and the AI looks again. It is not a pile of exported video and
  slow-control data to examine offline.
- Earlier the same day the owner chose run lists (AI plans, operator approves,
  time-limited hand-over). Those still exist, but are secondary: only for scripted
  sequences the operator asks for.

**Why:** the operator stays in control of the rig and its procedures, while getting a
knowledgeable second observer piped in live.

**Check physics before proposing any action (2026-10-22).** An AI session readied a burst into a
warm cube (300 K, 210 mbar: no liquid possible), and the owner asked whether the AI understands the
experiment at all. Before suggesting anything that actuates, read the temperatures, pressure and
LN2, and say whether the state even permits it. Treat interlock placeholders (PID PV 500 K / SP 3 K)
and stuck sensors as unknowns. The panel now enforces this (readiness.py; thresholds are the
owner's to set), but the habit matters in conversation too.

**Know the rig before reasoning about it (2026-10-22).** The owner wants the AI to understand
sensor locations, the gas handling and the register matrix ("your proprioception") well
enough to predict readiness thresholds unaided. Read `docs/system-model.md` and the
registers (MCP `system_model` / `registers`) before any judgement about the rig's state.
Since the Pi took the top/bottom swap (by 2026-10-24, from a branch), register names match
the physical sides; records up to 2026-10-22 use the old names, where "top" was the
physical bottom. The `t_cube_top` label ("LJ RTD3" now) tells which naming is live.

**How to apply:** the AI nebulizes only through `nebulize_and_watch` (xsphere_daq/bench.py),
and only while the operator has armed it with a per-burst max and total budget. The
budget matters because too much nebulizing puts xenon on the walls. Suggest condition
changes in words; don't plan or submit them. Never add an MCP tool to arm, approve or
hand over. File readings with `note` so they sit in the journal beside the bursts.

Related: [[fast-vs-slow-control-architecture]].
