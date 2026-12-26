# Notion: connector, page, editing, uploads

## Connector

- **Workspace.** The lab book lives in Lucas's own workspace, "Lucas Darroch's Space". The connector signs in with his Notion account (darroch.lucas@gmail.com).
- **On the new Claude account**, add the Notion connector in the claude.ai settings (Connectors) and sign in with that account. No token or key is stored in this repo, and none should be.
- **Tool names** carry a per-connector prefix (`mcp__<id>__notion-fetch`), and the prefix will differ on the new account. The base names you need:
  - `notion-search` and `notion-fetch`;
  - `notion-update-page`;
  - `notion-create-file-upload`.

  If they are listed as deferred, load them with ToolSearch first.
- **Unreachable links.** Older pages link to a separate `notion.so/moorelab` workspace, which the connector can't reach.

## Where things are

- **AI Development** (the lab book): https://app.notion.com/p/404f784aa314818daac2f5702f3cbfbb, page id `404f784aa314818daac2f5702f3cbfbb`.
- **Parent hub**, Xenon Microsphere Pages: https://app.notion.com/p/b85f784aa31483c0915581a4dfe6876c.
- **Lucas's own notebooks** sit under Xenon Microsphere Pages > Lab Notebooks ("Lucas Xenon Microsphere Lab Notebook - 2026"). They are his. Don't edit them.

## Page structure (as of 2026-10-28)

```
Back to [Xenon Microsphere Pages](link)
Gauges: one-line note (Setra #4 is the chamber gauge, Setra #1 reads the lines)
H1 toggle  October
  H2 toggle  10/25/2026 - Teaching AI the system
    intro line + "At a glance" list (one line per topic, same order)
    H3  Triple point and calibration
    H3  Trapping: particles and droplets
    H3  Moving xenon (cryopumping)
    H3  First nebulizer bursts (01:06-01:53)
    H3  Freeze, thaw and freeze again (night)
    H3  AI control and permissions
    H3  Teaching the AI the rig
    H3  Open
  H2 toggle  10/26/2026            (not yet named by Lucas)
    intro line + "At a glance"
    H3  Why the droplets evaporate
    H3  Thin film on the nebulizer (afternoon)
    H3  Night wrap-up and next steps
  H2 toggle  10/27/2026            (not yet named by Lucas)
    intro line + "At a glance"
    H3  Thin pool from the gas side
    H3  Ballast cryopump test and the chamber gauge
    H3  Holding the film for nebulizing
    H3  Control notes              (text only)
```

Each H3 topic holds three things in order:
1. A 2-4 line summary.
2. The lead picture or video.
3. H4 toggles in time order.

Each H4 toggle opens with its picture, then one bold verdict line, then the details. The page holds 79 media items and 80 toggles (10/28); a fetch is about 120,000 characters.

## Reading the page

- **Fetch output.** `notion-fetch` on the page returns about 106,000 characters, too many to show. The harness saves it to a file in the session's `tool-results` folder and prints the path.
- **File format.** The file is JSON with a `text` field, and the page body sits between `<content>` and `</content>`. Parse it with Python: `tools/check_page.py` does this.
- **How Notion stores the markup:**
  - Toggles: `<toggle heading="h3">\nTitle\n ... </toggle>`.
  - Media: `<image source="...">caption</image>` and `<video source="...">caption</video>`.
  - Formatting: bold comes back as `<b>`, code as `<code>`.
  - Escapes: `\:` inside time ranges (`11\:00-15\:25`), `\_` in underscores (`watch\_20261025\_230502`), and `\~`.
  - Existing media: `notion-file-block://<block>/<file>?space_id=...&name=<filename>`.
- **On Windows**, set `PYTHONIOENCODING=utf-8` before printing page text, or ±, × and arrows crash the console.

## Editing

**Small edits: `update_content`.** Call `notion-update-page` with `command: "update_content"` and `content_updates: [{old_str, new_str}, ...]`.
- One call can hold several replacements.
- `old_str` must match the stored text exactly, escapes included. A miss gives a `no_match` warning, so check the result.
- Anchor on nearby text that has no underscores or time ranges, or write the escaped form. In JSON, `\:` is written `\\:`.
- You can insert whole toggles this way. On 10/26 a new H3 topic went in by anchoring on the end of the previous topic, including its two `</toggle>` lines, plus the next topic's opening lines.
- A warning "Content was automatically corrected ... to match the page" means the old_str matched fuzzily. Re-fetch and look at where the text landed. On 11/25 an old_str ending in `\n` matched a sentence in the middle of a bullet. The new bullet split the old one, and its tail rode along to the end of the next bullet added after it. Anchor list items on the start of the next item (`\n- <b>Cycle 7`), not on a trailing newline.
- `insert_content` with `after_content` puts the new list one level below the anchor line. On 12/01 three At a glance bullets each anchored on the previous bullet's last sub-bullet, and each landed one level deeper (a staircase). To add a top-level bullet after one with sub-bullets, use `update_content`: replace the last sub-bullet line with itself plus `\n- <b>New bullet</b>...`. Re-fetch afterwards and check the indentation.

**Limits on images and videos.**
- Swapping a picture in place works (12/15, 50 figures on the Xenon page): `old_str` = the whole stored `<image source="notion-file-block://...&name=X.png">` line, alone or with the start of its caption; `new_str` = `<image source="file-upload://ID">` plus the new start of the caption. The rest of the caption stays. Take the source line from a fresh fetch. Up to 17 in one call.
  Earlier notes here said an image tag can't be matched; that was true when tried in November. Not tried for videos, or for moving or deleting.
- It can edit the caption text (11/17): use an old_str made of caption words only, without the tag or `</image>`.
  To correct a plot, keep the old picture, re-caption it "First version", and insert the redone one beside it.
- You can still insert new ones next to text: swap a placeholder line, or prepend the image to a verdict line.

**Whole-page rewrites: `replace_content`.** Send the entire page as `new_str`.
- Use it only to reorder or delete. It is about 100,000 characters, so it is slow and expensive.
- Build the text with a script from the fetched page (`tools/reorder_topics.py`), read it through, then send it.
- Reused `notion-file-block://` sources keep their pictures, but each keeps its **original caption** and ignores a new one. To change a caption, upload the file again.

**Formatting rules.**
- Put an image on its own line, with blank lines around it. Inside a paragraph it renders as literal text.
- Write file and script names as inline code (`` `runs/ln2_pulse.py` ``). Otherwise Notion turns names like `pulse.py` into fake web links.
- Captions too: on 11/25 a bare `runs/xy_20261125/one_sphere.py` in an image caption became a fake link. Leave `.py` names out of captions and put them in the h4 below.
- Quoted log lines too: a `.py` name inside "..." becomes a fake link; put the command in inline code. Text like `F/<F>` is read as a tag and stored escaped (`F/\<F>`); it shows as written, but the update returns a warning.

## Uploading pictures and videos

1. **Create the upload.** Call `notion-create-file-upload` with `{filename}`.
   - For MP4 add `content_type: "video/mp4"`. Otherwise it is stored as `application/mp4` and shows as a file link, not a player.
   - The result holds `file_upload_id`, `upload_url` and an `authorization` header (`Bearer <token>`).
   - **The upload expires about 10 min after it is created**, so place it on the page before then.
2. **POST the file**, from inside its folder: Git Bash's curl can't read `/c/...` paths inside `-F file=@...`.
   ```bash
   cd /c/Users/xbox/Desktop/xsphere-daq/runs/labbook_20261026/film
   curl -s -X POST "<upload_url>" -H "authorization: Bearer <token>" -F "file=@fig_x.png;type=image/png"
   ```
   The reply says `"status":"uploaded"`.
3. **Place it** with `update_content`: `<image source="file-upload://<file_upload_id>">caption</image>`. After the page saves it, the source becomes a `notion-file-block://` URL.

**Limits and habits.**
- **Size:** 5 MiB per file (the workspace is on the free plan; a 7.3 MiB upload was refused).
- **Big edits, in two passes:**
  1. Write the text first, with a placeholder line where each picture goes (`MEDIA-filmlead-END`).
  2. Create the uploads, POST them, and swap all the placeholders in one `update_content` call.

  That keeps every upload inside its 10-minute window.
- **Many files:** write `id`, `token`, `path`, `type` to a TSV in your scratchpad and run `tools/upload_files.sh`. Long tokens pasted inline broke shell quoting. **Never put that TSV in the repo:** it holds tokens.
- **Same picture in two toggles:** upload it twice, since each upload becomes one block.

## Checking

After every edit, fetch the page and run:

```bash
PYTHONIOENCODING=utf-8 python docs/ai-handoff/scribe/tools/check_page.py "<saved fetch file>"
```

It prints:
- the media count and any media without a caption;
- leftover placeholders (`MEDIA-`) and unplaced uploads (`file-upload://`);
- fake links;
- the H2/H3 outline;
- the H4 toggles that don't open with a picture.

Text-only toggles are fine for tables, lists and rules: 12 exist on purpose. Add `--media` to list every picture with its caption.

## Group Notion copy (Moore Lab), from 12/21

Lucas, 12/21: "Yes, build it". Finished lab-book days are **copied one way** to his page in the group workspace ("Moore Lab"), so the group can read them there. The lab book itself stays in Lucas Darroch's Space and is still written through the connector, exactly as above. Setup note from Clarke Hardy's session: `C:\Users\xbox\Desktop\NOTION_SETUP_FOR_GROUP.md`.

**How it reaches the group workspace.** Dave's internal integration `lab-notebook-publisher` writes through the REST API. It reaches only pages Dave has connected to it, and everything under them. The connector plays no part, and the rest of Moore Lab stays unreadable (the old `notion.so/moorelab` links included). Posts show the bot as author.

**Setup, done by Lucas (once):**
1. Make a page in Moore Lab and copy its link.
2. Ask Dave to connect `lab-notebook-publisher` to it (••• → Connections).
3. Get the token from Clarke.
4. Store it at the hidden prompt, in PowerShell. This writes `~/.config/notion/token.toml`, readable only by his account:
   ```powershell
   $d="$HOME\.config\notion"; New-Item -ItemType Directory -Force $d | Out-Null; $s=Read-Host 'Notion token' -AsSecureString; $t=[Net.NetworkCredential]::new('',$s).Password; [IO.File]::WriteAllText("$d\token.toml","token = `"$t`"`n"); icacls "$d\token.toml" /inheritance:r /grant:r "${env:USERNAME}:(R,W)" | Out-Null; Remove-Variable t,s
   ```
5. The page ids (the last 32 hex characters of each link; not secret) go into `docs/ai-handoff/scribe/group_notion.json` under `roots` (since 12/21 16:4x: the two SIMPLE pages, see below).

**Rules:**
- **Never open, print or copy the token.** `tools/group_notion.py` reads it only when it sends a request. It never goes into this repo, a TSV, a message, or anything Dropbox syncs.
- **The token is shared**: it also reaches Clarke's notebook and every other connected page. The script checks every append and delete against the root page in `group_notion.json` (walking up the parents) and stops on anything else. Never weaken that check.
- **Never press Refresh** on the token or change the integration. If the token may have leaked, tell Lucas, who asks Dave.
- **Only what is finished, only after Lucas's yes.** A day goes over once it is published in the lab book. Results held for Lucas (such as the trap simulation of 12/17) go only after he says so.
- **Corrections:** when a copied day changes in the lab book, post it again with `--replace`. The new copy goes in the old one's place, and the old one moves to the Notion trash (recoverable for 30 days).

**Posting a day:**
1. Fetch the lab book with the connector and save the text: `python -I -X utf8 $S/xt.py $S "<tool-results file>" lab.txt`.
2. Cut out the day: `python -I docs/ai-handoff/scribe/tools/group_notion.py extract $S/lab.txt 12/17/2026 -o $S/day.txt`.
3. Plan it, with no network: `... post $S/day.txt`. This lists every picture and the local file found for it (by name: `--media-dir` first, then `runs/labbook_20261101/`, then the rest of `runs/`; never through links such as `runs/obs` to D:). A picture with no local file becomes a one-line note on the copy. `--fake` runs the whole post against an offline stand-in and prints the result.
4. Post it: `... post $S/day.txt --go`. The day goes under a month toggle named after its date (made if missing). A day already there is refused unless `--replace`.

`check` is read-only: it prints the bot's name and the root page's title. `selftest` runs offline (parser, the write guard, an end-to-end post against the stand-in). Pictures are re-saved without metadata and shrunk to under 500 kB. Videos over 5 MiB are not copied.

**Tested offline only (12/21).** `selftest` passes. All 31 days in a saved fetch (10/25-12/06) parse without warnings and post to the stand-in within the API's limits. 83 of their 614 pictures have no local file under that name (mostly 11/13-11/19 Analysis figures). The first real post goes to Lucas's page for him to look at before any other.

**Scope and pace (Lucas 12/21 14:1x):** "back copy, but we should work together for the sync - generally, its just the xneon microsphere that I want to bring over."
- Back-copy the old days too, not only new ones.
- Together, never unattended: each batch is planned and shown to him before `--go`. No scheduled or automatic syncing.
- Only the xenon microsphere project ("Xenon Microsphere Pages" in his Space) goes over; nothing else from his Space. Which of its 14 sections go (only the lab book "AI Experimenter", or also Analysis and the rest) is his call, still open at 14:17.
- The tool copies only lab-book days today. Other pages need a page mode (sub-pages via `POST /pages`), and their pictures have no local file, so they would be downloaded from his Notion first, with his OK. Links to his own pages (11 in the 12/15 save, all to Analysis pages) open only for him unless those pages are copied too and the links pointed at the copies.

**Two pages, read and write (Lucas 12/21 16:4x):** "I want to be able to read and write to SIMPLE/Xenon Microsphere Pages and SIMPLE/Microsphere Pages". These are the group's own pages in Moore Lab, which other people edit (his Space's Xenon Microsphere Pages was copied from the first one; Moore Lab's is more up to date, his has the Analysis and AI pages).
- Access: Dave connects `lab-notebook-publisher` to each of the two pages (not to SIMPLE above them). That adds the two pages and leaves the integration and everyone else's access as they are. Never refresh the token or change the integration. (Or Dave makes a second integration for these two pages only, with its own token; the script works the same.)
- `group_notion.json` now lists both pages under `roots`, and `days_page_id` (a page under a root, to be chosen with Lucas) for the copied lab-book days. A full link works in place of an id.
- Every read and write must lie under a root. The script only ADDS blocks, and deletes only blocks the bot created (checked by `created_by`), so other people's text is never edited or removed. Changing or removing someone else's block would need a new command and Lucas's yes for that change.
- Reading: `tree [PAGE] [--depth N]` lists the sub-pages (default: both roots); `pull PAGE [-o file] [--ids]` prints a page's text, toggles opened, without going into sub-pages. `check` shows each root's title, or NOT REACHABLE until Dave has connected it.
- The sync stays "one home per page" until Lucas decides otherwise: nothing is overwritten on either side without his yes.
