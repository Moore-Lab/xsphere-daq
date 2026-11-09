---
name: notion-ai-development-page
description: "Where the AI-development lab book lives in Notion (Lucas Darroch's Space > Xenon Microsphere Pages > AI Development)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 0731cc1f-a050-4c7d-837f-54587ce3c526
  modified: 2026-10-26T15:16:22.675Z
---

The AI-development lab book is a Notion page, created 2026-10-25:
- Page: "AI Development" — https://app.notion.com/p/404f784aa314818daac2f5702f3cbfbb
- Parent hub: "Xenon Microsphere Pages" — https://app.notion.com/p/b85f784aa31483c0915581a4dfe6876c
- Workspace: "Lucas Darroch's Space" (the one the user owns; the Notion connector signs in as darroch.lucas@gmail.com). Older pages link to a separate `notion.so/moorelab` workspace, which the connector cannot reach.
- The user's personal notebooks sit under Xenon Microsphere Pages > Lab Notebooks ("Lucas Xenon Microsphere Lab Notebook - 2026").

A "scribe" session writes to this page when the user asks for something to go in the lab book. Entry format: [[lab-book-daily-entries]].

Editing tip: Notion stores underscores (`watch\_2026...`) and time ranges (`20\:30-21\:00`) escaped, so an `update_content` anchor that contains them silently fails to match ("no_match" warning). Anchor on nearby text without underscores or HH:MM-HH:MM ranges, or write the escaped form. The page is now too large to fetch whole into context; to check structure, parse the saved fetch output for `<toggle heading=...>` tags.

Uploads (tested 2026-10-26): the workspace is on the free plan, so each file is capped at 5 MiB (a 7.3 MiB upload was refused). Video embeds as a player only if the upload is created with `content_type: "video/mp4"`; left to inference it becomes "application/mp4" and shows as a file link. Upload flow: create-file-upload, then curl POST the file from inside its folder (Git Bash's curl can't read `/c/...` paths inside `-F file=@...`). An upload must be placed on the page within about 10 min of creation, or it expires. For big edits, first write the page with placeholder lines (e.g. `MEDIA-fig01-END`), then upload and swap each placeholder with a small `update_content` call.

Image and video blocks: `update_content` can't match them, so it can't move, delete or re-caption them (no_match even with the exact text). Only `replace_content` can drop or reorder them. In a `replace_content`, a reused `notion-file-block://` source keeps its original caption and ignores any new one, so changing a caption means uploading the file again.
