---
name: scribe-builds-lab-book-entries
description: "Since 10/29 the scribe makes lab-book entries itself, pictures included; the control session runs the experiment and only points the scribe at what to write"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 9464ebf1-9099-4094-867b-2094de371afb
  modified: 2026-10-29T05:22:43.722Z
---

Lucas, 2026-10-29 01:05 (relayed by the control session): the control session runs the experiment and tells the scribe what to work on; the scribe makes the entries. The control session no longer builds `runs/labbook_YYYYMMDD/` packages.

**Why:** building packages pulled the control session away from the bench; the scribe has the time to check every number against the logs anyway.

**How to apply:**
- Control session: tell the scribe what happened and where the data is (journal, session log, CSVs, plan files, obs ids); answer only what the logs can't.
- Scribe: write `runs/labbook_YYYYMMDD/make_figures.py`, the figures and `manifest.md` yourself, check facts against the logs, publish, then report corrections back. Worked example: `runs/labbook_20261028/`.
- Layout rules are unchanged: [[lab-book-daily-entries]]. The page: [[notion-ai-development-page]].
