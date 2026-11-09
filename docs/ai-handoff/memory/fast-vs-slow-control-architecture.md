---
name: fast-vs-slow-control-architecture
description: xsphere-daq IS the fast control system (cameras first); slow control is a separate system — the DAQ only reads it (and approved run lists set gradient setpoints) over its public web API
metadata:
  node_type: memory
  type: project
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-15T07:15:21.794Z
---

The xsphere experiment has **two distinct control systems**: a **slow control** system
(sibling repo `xsphere-slow-control`, Flask web app on xbox-pi:8088) and a **fast control**
system.

`xsphere-daq` **is the fast control system**. The cameras (`xsphere-camera-dock`) are its
**starting point / first subsystem**; more fast-control subsystems will follow under
xsphere-daq.

The fast and slow systems are **separate** — xsphere-daq does **NOT** integrate into the
slow control system. (Clarified by the user 2026-06-12, correcting an earlier wrong
assumption that slow-control was a future integration target for this work.)

**Nuance since 2026-10-15:** the experiment work (finding saturated-vapour conditions so a
droplet stays trapped) needs pressure/temperature next to the cameras, so the DAQ's
`/experiment` surface is a *client* of slow control's public `/api/state` and `/api/cmd`
(`xsphere_daq/slowlink.py`, `--slow`). Neither codebase imports the other and nothing on
the slow-control side changed. Writes happen only from approved run lists, limited to
the gradient setpoints listed in `experiment.json`. Keep that shape: bridge over HTTP,
never merge the systems.

See [[ai-runs-human-approval]].
