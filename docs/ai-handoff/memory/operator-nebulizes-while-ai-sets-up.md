---
name: operator-nebulizes-while-ai-sets-up
description: "Lucas nebulizes and traps by hand while the AI is busy with slow control; watch the generator and cameras too, or his runs go unseen"
metadata:
  node_type: memory
  type: project
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-10-29T16:19:16.851Z
---

On 2026-10-29, 03:41-03:47, the AI was waiting for a heater re-arm and watching valves. Meanwhile Lucas ran the nebulizer by hand for ~4.8 min (03:41:44 until he stopped it at 03:46:32) and trapped a 40 µm sphere shrinking at b −8.7 px²/s in continuous mist, less than half 10-28's S1 rate. The AI learned of it only from the Scribe's report.

**Why:** the AI's event monitor followed only slow-control valves and pressures. The 2 s logger (`runs/cryopump_log.py`) does not record the generator, and nobody glanced at the cameras.

**How to apply:**
- While Lucas is at the bench, watch the nebulizer output too (rig_status) and glance at the cameras when it turns on. The panel history's `nebulizer_on` logs the generator session's cached state and can lag the real off by about a minute (10-29: 03:47:40 against 03:46:32), so time the mist from the cameras.
- Check the generator before explaining a pressure rise. On 10-29 the mist evaporating raised Setra #1 about 2 mbar/min above the warming drift, and the AI had blamed the warming.
- When he runs something himself, say what you see; don't wait for the Scribe.

Related: [[observe-live-glance-and-decide]], [[ai-runs-human-approval]], [[scribe-writes-lab-book]].
