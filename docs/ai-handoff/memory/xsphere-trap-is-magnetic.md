---
name: xsphere-trap-is-magnetic
description: "The droplets are held by the magnetic trap; the laser beam only images them (scatter camera) — never call it a \"trapping beam\""
metadata:
  node_type: memory
  type: project
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-10-31T17:00:43.894Z
---

The xsphere trap is magnetic: droplets are held between the pole tips (which stand on washers a few hundred µm
from the sphere). The beam is for imaging only; the scatter camera sees it scattered off a droplet. Lucas corrected
this on 2026-10-31 after I asked whether "the trapping beam" was on for the baseline spheres. The xsphere MCP's own
camera description ("trapping beam scattered off a droplet") has the same mistake.

**Why:** calling it a trapping beam is wrong physics, and it leads to wrong asks (beam on "to trap") and wrong
readings (a sphere lost "because the beam" moved).

**How to apply:** say "the imaging beam" or "the beam". A sphere needs only the magnet trap and a misting burst.
The beam and the backlight matter as heat on the trap (gap-scan step 3b) and for the scatter view. Related:
[[trap-slow-thermal-response]].
