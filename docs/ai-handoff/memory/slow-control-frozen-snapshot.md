---
name: slow-control-frozen-snapshot
description: "The Pi's /api/state can serve a frozen snapshot (MQTT down) whose registers all still say fresh; check mqtt_connected and now - snapshot.generated_at first"
metadata:
  node_type: memory
  type: project
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-28T15:03:19.256Z
---

On 2026-10-25 at 02:00:05, in the middle of an LN2 fill, the slow-control web app (xbox-pi:8088) lost its MQTT connection. GET /api/state kept answering with the snapshot from that moment, and every register in it still read "fresh" with an age under 1 s, because those ages are measured at snapshot time. The only tells were the top-level `snapshot_age` (956 s and growing) and `mqtt_connected: false`.

My own read-only fill alarm polled /api/state directly and was blind for 15 minutes. It saw the tree at 159.05 K and the probe at 1.2941 V unchanged from 02:00 to 02:15. The DAQ's slow link did catch it, because it checks the snapshot's age and MQTT ("slow-control web app reports MQTT down").

**Why:** a frozen snapshot that looks fresh is the worst failure for an observer. Numbers that are identical over many minutes are the clue.

**How to apply:**
- In any script or reading that uses the Pi's /api/state directly, first check `mqtt_connected` and the real age, `now − snapshot.generated_at`. Both are on the Pi's clock; fail if the age is over about 10 s.
  - `snapshot_age` alone is not enough: it restarts when the web app reconnects and reloads an old retained snapshot. Found in code review, 10-28.
  - The DAQ's `slowlink.py` uses `generated_at`.
- Better, read through the DAQ (`/experiment/api/state` or the `rig_status` / `registers` tools), which already do.
- If several readings sit at exactly the same value for minutes, suspect a frozen snapshot before believing it.

Related: [[observe-live-glance-and-decide]], [[ln2-empty-is-not-urgent]].
