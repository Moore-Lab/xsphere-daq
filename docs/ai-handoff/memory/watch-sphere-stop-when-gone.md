---
name: watch-sphere-stop-when-gone
description: "Sphere experiments - watch one camera (scatter) with stills, take only big spheres, and stop every run the moment the sphere is gone; data after it is bad data"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-11-03T07:09:56.260Z
---

Lucas, 2026-11-03 during the laser-impulse runs: "the sphere evaporated and you kept taking data for a while after it finished ... You are taking bad quality data because of this." He wants:
- one camera (the scatter cam, ids-4103060588) kept out of the recordings and taking stills about once a second, to show whether there is a sphere and how big it is;
- big spheres only: if the sphere is small once the mist settles, nebulize again;
- no run started without a sphere, and every run (laser, scope, camera capture) stopped as soon as it is gone.

**Why:** cycles on an empty trap dilute the data and cost him analysis time; small spheres die in about one cycle.

**How to apply:** on the scatter stills the sphere is a dark disk in the beam. Compare against the empty trap from the 25 s just before each burst, never a fixed old reference: LN2 pulses shift the beam pattern and a fixed reference read ~3000 px with no sphere. Count only a compact, round dark region, and require about 1500 px or more (beam-pattern shifts read up to ~1300). Stills taken at low laser current are dark and say nothing. Scripts: scratch `disk_check.py`, `gate.py`, `impulse_cycles.py --watch` (2026-11-03 session). Related: [[laser-and-scope-control]], [[observe-live-glance-and-decide]].
