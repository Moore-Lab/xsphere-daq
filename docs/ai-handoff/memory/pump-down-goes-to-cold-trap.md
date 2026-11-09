---
name: pump-down-goes-to-cold-trap
description: "A chamber pump-down that recovers within minutes is the operators' pump-on-the-sphere procedure: the xenon cryopumps into a cold trap and comes back; it is not a loss, and vac_ghs (~1.1 mbar all day) says nothing about it"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-10-29T22:47:40.062Z
---

On 2026-10-29 Lucas pumped down a trapped sphere several times: at 15:13 and 15:26 the chamber fell to about 550 mbar, at 18:35 to 1050, and at 18:41 to about 288 mbar. Each time it recovered within minutes, back to about 1117 mbar by 18:46. Twice I warned him that xenon might be going down the GHS turbo line and asked where it went. His answer (18:48): "Recovered, cold trap. Its already back in the system - I never closed any valves."

**Why:** the procedure cryopumps the vapour into a cold trap and lets it back. I had read `vac_ghs` at 1.1-1.17 mbar as the path. It reads that all day, before and after every pump-down, so it is the line's normal level.

**How to apply:**
- A fast dip followed by a recovery to the old pressure, with Lucas or Siddhant at the bench, is this procedure. Note it, log the trace and the files, and don't raise an inventory alarm.
- Ask only if the pressure does not come back.
- Below 816 mbar the puddle freezes, so expect the nebulizer to need time before it mists again.
- Give the LN2 thermostat a pressure guard below the dips: 150 mbar worked on 10-29, while 300 tripped at 18:40:59.

Related: [[siddhant-runs-pump-procedures]], [[setra4-is-the-chamber-gauge]], [[read-pressure-for-where-xenon-is]].
