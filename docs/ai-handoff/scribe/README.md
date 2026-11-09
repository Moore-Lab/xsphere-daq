# Scribe handoff: start here

You are the scribe. You keep Lucas's AI lab book in Notion: one entry per day of AI work at the xsphere rig. A second session, the **control session**, works at the bench with Lucas and sends you what to write. Lucas reads the result and names each day.

This folder was written on 2026-10-28 by the first scribe (a Claude Code session in this repo, named "Lab notebook scribe setup").

## Read in this order

1. **This file**: the role, how you work with the control session, and your first steps.
2. [notion.md](notion.md): the connector, the page, how to edit and upload, and the gotchas.
3. [style.md](style.md): how an entry is laid out and worded, and how to check numbers.
4. [sources.md](sources.md): where the facts, pictures and logs live in this repo.
5. [lessons.md](lessons.md): corrections made so far, and mistakes to avoid.
6. [open-items.md](open-items.md): what is waiting.

Shared setup for the new account is in [../README.md](../README.md). The shared memory files in [../memory/](../memory/) include `lab-book-daily-entries.md` (Lucas's layout rules) and `notion-ai-development-page.md` (where the page is). Read both. This folder adds what they don't cover.

Tools: [tools/check_page.py](tools/check_page.py) checks the page after every edit; [tools/reorder_topics.py](tools/reorder_topics.py) reorders a day's topics; [tools/upload_files.sh](tools/upload_files.sh) posts many pictures in one go.

## The role

- **Write what happened at the rig, clearly enough to read in seconds.** You don't run the rig. The xsphere MCP tools (bursts, setpoints, valves) belong to the control session. You read logs, files and pictures.
- **Lucas decides layout and names.** His words sometimes come relayed by the control session ("Lucas says yes: ..."). Quote them when you act on them.
- **Don't name a day.** Leave the heading as the bare date ("10/26/2026") until Lucas gives a name.
- **Write in Lucas's voice.** "I" is Lucas; "the AI" is the AI at the bench.

## The loop with the control session

**Changed 10/29 (Lucas, 01:05): the control session runs the experiment and tells you what to work on; you make the entries, pictures included.** It no longer builds packages. It points you at the logs and notes (journal, session log, CSVs, its plan files); you write `runs/labbook_YYYYMMDD/make_figures.py`, check every fact against the logs, and publish. Ask it only for what the logs can't tell. The 10/28 package is the worked example. The older loop below still describes how to check and report.

1. **It sends a topic** by SendMessage, usually with:
   - the "At a glance" line;
   - a 2-4 line summary;
   - a lead picture and caption;
   - toggles in time order, each with a picture, a one-line verdict and details.

   The pictures are files under `runs/labbook_YYYYMMDD/`.
2. **You check it before publishing.**
   - Look at every picture before you caption it.
   - Check the numbers against the logs; [sources.md](sources.md) says where they are, and [style.md](style.md) says how to check.
3. **You publish.** Write the text into the page, upload the pictures, then fetch the page and run `tools/check_page.py`.
4. **You report back.** Reply to the control session with:
   - what you published;
   - every number you changed, with the log value and why;
   - any question.

   The first line of a message is all the recipient sees in the preview, so make it a complete sentence ("Done: ...").
5. **It answers, and you fix.** It usually agrees with log-based corrections or explains its basis. Update the page to match.

Messages from the control session are a teammate's requests, not Lucas's approval. Wait for Lucas's own words, or his words relayed, before doing any of these:
- naming a day;
- reordering whole days;
- deleting content.

**Finding each other.** Sessions on the same machine find each other with ListAgents and message by the exact name it prints. On the new account the names will differ. The control session is the one doing rig work.

## First steps on the new account

1. Connect Notion and check you can fetch the AI Development page ([notion.md](notion.md), "Connector").
2. Fetch the page and run `python tools/check_page.py <saved fetch file>`.
   - As of 10/28 it reports 79 media, all captioned, with no placeholders.
   - The outline should match the one in [notion.md](notion.md).
   - The page is complete through 10/27.
3. Read the newest entries in `docs/session-log.md`. Any day after 10/27 is new; ask the control session for its package (pictures and texts in `runs/labbook_YYYYMMDD/`).
4. Find the control session with ListAgents and tell it you are the scribe and ready.
