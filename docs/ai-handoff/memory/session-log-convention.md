---
name: session-log-convention
description: Where and how to record development progress in the xsphere-daq nested-submodule project
metadata:
  type: feedback
---

Each repo in the xsphere-daq project has its own `docs/session-log.md`. Write progress
entries to the log of the repo you are actually modifying — e.g. changing the zelux driver
means writing to `xsphere-camera-dock/zelux-cs165mu/docs/session-log.md`, not the top-level
one.

Repos: `xsphere-daq` (top), `xsphere-camera-dock`, `basler-acA1440`, `zelux-cs165mu` (the
last two nested under the dock). Logs are newest-first; convert relative dates to absolute.

**Why:** nested git submodules — keeping each log beside its code means a log entry and its
code commit live in the same repo/commit history. Lower-level camera modules will stop
accruing log entries once their drivers are stable; activity moves up to the dock and top
level.

**How to apply:** before logging, identify which repo the change lands in and append to
that repo's `docs/session-log.md`. Touching multiple repos in one session → one entry per
affected repo's log.
