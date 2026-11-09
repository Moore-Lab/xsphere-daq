---
name: ln2-short-pulses-dont-cool
description: XV3 pulses under ~1.5 min deliver no cooling (the line cools first); A (close when the tree turns) is the working LN2 thermostat; its pressure wobble is set by how the walls follow the tree
metadata:
  node_type: memory
  type: project
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-10-31T01:17:48.612Z
---

Tested overnight 2026-10-29/30 (step 2 of the superheat plan, "get rid of the pressure wobble"):

- 45 s XV3 pulses never dipped the LN2 tree, with a 3 min gap (B) or a 2 min gap (C, the plan's own setting). The
  tree warmed ~0.35 K/min at A's LN2 duty or more. Cold reaches the tree only after 1.5-3 min of flow; A's pulses
  close at 93-192 s, when the tree turns or liquid reaches the probe.
- A (`--hi 146 --drop 0.4 --gap 4 --max-open 6`) stays the hold. Pulses come in pairs; the tree swings ~143-147 K.
- The wobble (D std) under A ranged 0.6-2.6 mbar in steady state, by itself at fixed settings. It is large when the
  walls follow the tree's swing (±0.4 K, ~5 min later) and the pressure follows the bottom wall (~3 min later, up
  to ~30 mbar/K). It was small 01:40-02:10 and 09:00-10:26. Cause unknown.
- Quietest A blocks so far: 0.29-0.98 mbar, 18:44-20:45 on 10-30, right after a dewar change. Pulses closed on the
  probe in 108-126 s and the tree swung 1.7-2.1 K (night: closed on the tree turning, 136-202 s, 2.6-3.9 K). A
  fresh, strong supply may be what keeps it quiet; not established. With no liquid in the cube there is no wobble
  (0.2-0.7 mbar) however far the tree swings.

**Why:** a "quieter LN2" by shorter pulses is ruled out; the lever is the walls' response (PIDs, liquid placement).
**How to apply:** don't propose short-pulse LN2 settings again; any new wobble test needs Lucas's agreement
([[ai-control-working-agreement]]). Judge wobble over several blocks, never one 30 min block. Details: xsphere-daq
docs/session-log.md, 2026-10-29 (night) entry. Related: [[wait-for-thermal-lag]], [[read-pressure-for-where-xenon-is]].
