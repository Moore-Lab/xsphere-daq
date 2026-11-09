---
name: lab-book-daily-entries
description: "Lab book: one toggle per day 'M/D/YYYY - Name'; a day runs from the morning (overnight runs go on the day before); inside, scannable topics: heading, annotated picture or video, 2-4 summary lines, details hidden in toggles. Too much text gets ignored"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-11-02T14:52:03.094Z
---

In the Notion lab books the user keeps one entry per day. The layout, copied from their own notebooks:
- the first line of the page is "Back to [parent page](link)";
- a toggle H1 per month ("October"), with a toggle H2 per day inside it;
- the day heading is the US date, "10/25/2026". At the end of the day the user names it, and it becomes "10/25/2026 - Calibrate photodiode".

**A day runs from the morning** (the user, 2026-11-02): "I think we should consider a day from the morning on. Overnight runs should go into the day that proceeded it. Typically, in the morning, we will review and revaluate a plan for the day - which is a great time to start a new entry." So a night's run, and its tail into the morning, go on the page of the day it started. The new day opens with the morning's review of the plan.

**Inside a day: scannable, picture first, details hidden** (the user, 2026-10-26).
- A toggle H3 per topic (e.g. "Triple point", "Trapping").
- Under each topic:
  1. 2–4 plain lines on what was done, what was found and why it matters.
  2. The single best annotated plot, picture or video.
  3. Nested toggles for the details, each with its own picture: per hold, per event, per test. Timelines, numbers, settings and caveats go there.
- Example topic summary: "We used the pressure plateau to find the triple point. The temperature swings from an empty to a full dewar were too large for the PID, so we adopted short fills that kept the tree at about 135 K. Eight holds over 5 h; the last lasted an hour and ended when the operator intervened." Then a three-phase picture. Then one toggle per hold.
- Every figure and video carries annotations (labels and arrows on the image) and a one-line caption.

**The 5-10 second rule** (the user, 2026-10-26): a reader gives a page 5-10 s before they start scanning, so those seconds must say what the entry contains. Open each day with an "At a glance" list: one bold topic name plus its result per line. Detail is hierarchical: heading → summary → per-run summary with its plot → details. When a topic is made of runs (e.g. triple-point holds), give every run its own toggle that opens with its plot and a one-line verdict, then the details. People read the details only after deciding a run matters ("something important happened in run 5"). The aim is efficient transfer from notebook to human, not grabbing attention. Pictures, short captions and headings do most of the work.

**Why:** a human reader ignores walls of text. They scan the day's title, then the topic headings, then the summary line and the picture, and open toggles only for what they need. The user said documentation for humans works as a pronounced title, a picture with a few lines, and details in a drop-down.

**How to apply:**
- Append to today's toggle, creating it unnamed if needed, and a month toggle when the month changes. Don't invent a day's name; leave it for the user.
- When sending material to the scribe, send pictures and short summaries first, with details marked "for a toggle".
- The same pattern suits reports and artifacts for this user.

The page is [[notion-ai-development-page]].
