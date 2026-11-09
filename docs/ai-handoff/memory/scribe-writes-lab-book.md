---
name: scribe-writes-lab-book
description: "The control session runs the experiment; the Scribe session makes the lab-book entries and their pictures. Tell the Scribe what to work on, don't build packages"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 76eae7fa-2162-41ba-8bb6-f7b22cb555bc
  modified: 2026-10-29T05:11:13.776Z
---

Lucas (2026-10-29, 01:05): "why are you doing the scribe's work? You aren't supposed to make the lab entries - you are supposed to tell the scribe what to work on and let them do it. You are supposed to be running the experiment."

The AI control session had started building the 10/28 lab-book package (figures, manifest). He had clicked "Yes, build it" on the session's own offer to build it. The offer itself was the mistake.

**Why:** Lucas wants the control session's time on the rig. The Scribe (a separate Claude Desktop session, "Scribe" in ListAgents) owns the lab book and its pictures.

**How to apply:**
- After a run, send the Scribe what to cover: topics, capture ids, times, numbers, attribution and log sources, by SendMessage.
- Don't offer to build lab-book packages or figures, and don't ask Lucas whether to.
- Save short-lived data the Scribe will need before it expires. Example: the panel history keeps only 24 h; that was saved to runs/labbook_20261028/panel_history_20261028.csv.

Related: [[lab-book-daily-entries]], [[notion-ai-development-page]], [[ai-control-working-agreement]].
