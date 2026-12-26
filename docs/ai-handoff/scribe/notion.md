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

## Group Notion copy (Moore Lab), from 12/21; live since 12/26

What only my Space has (the lab book, the Analysis pages, the AI pages, my 2026 notebook) is **copied one way** to Moore Lab's "SIMPLE/Xenon Microsphere Pages". My Space stays the original for these and is still written through the connector, as above. For the sections both have (Hardware, Procedures, ...) Moore Lab's page is the up-to-date one; nothing is copied over it.

**What Lucas decided:**
- 12/21: "back copy, but we should work together for the sync - generally, its just the xneon microsphere that I want to bring over." So old days too, each batch shown to him first, no automatic syncing, only the xenon project.
- 12/21: "I want to be able to read and write to SIMPLE/Xenon Microsphere Pages and SIMPLE/Microsphere Pages".
- 12/26: a new token for these two pages ("our token for those pages (others dont have access)"), and "let's started migrating the missing content".
- 12/26 ~01:03: "Yes, copy all", to "Copy the rest, downloading 243 pictures from your own Notion?". Both paper drafts included.
- Not answered yet: whether each scribe (this one, and usphere-daq's later) stays on its own page. "One home per page, never a two-way merge" is the Scribe's proposal.

**Access.** Our own integration, bot `lucas-microsphere-publisher`, through the REST API. It reaches the two pages and everything under them (135 pages on 12/26) and nothing else in Moore Lab. Posts show the bot as author. The token is in `~/.config/notion/token.toml` (readable only by his account). To store a new one, in PowerShell, at a hidden prompt:
```powershell
$d="$HOME\.config\notion"; New-Item -ItemType Directory -Force $d | Out-Null; $s=Read-Host 'Notion token' -AsSecureString; $t=[Net.NetworkCredential]::new('',$s).Password; [IO.File]::WriteAllText("$d\token.toml","token = `"$t`"`n"); icacls "$d\token.toml" /inheritance:r /grant:r "${env:USERNAME}:(R,W)" | Out-Null; Remove-Variable t,s
```

**Rules:**
- **Never open, print or copy the token.** The script reads it only when it sends a request. It never goes into this repo, a TSV, a message, or anything Dropbox syncs. Don't refresh it or change the integration.
- **Other people's pages lie under both roots** (Siddhant's and Sylvie's notebooks among them). The script checks that every read and write is under a root in `group_notion.json`, only ADDS, and deletes only blocks the bot made. Never weaken that. Changing someone else's block needs Lucas's yes for that change.
- **Only what is finished.** A day goes over once it is published in the lab book. Results held for Lucas (the trap simulation of 12/17) go only after he says so.

**Where things go in Moore Lab:** the lab book is the page "AI Experimenter" right under Xenon Microsphere Pages (`days_page_id`); my "Analysis" sub-pages go under "Analysis Walkthrough", its counterpart there. `group_notion_map.json` lists source page -> copy; links between my pages are pointed at the copies in it. A link to a page not in the map keeps pointing to my Space, where only I can open it, so make the empty pages first (`--stub`).

**Copying a page** (`page`): fetch it with the connector and save the whole JSON result, then
`python -I docs/ai-handoff/scribe/tools/group_notion.py page SAVED.json --parent PAGE --media-dir DIR` (plan: pictures without a local file, sub-pages and databases it holds), then the same with `--go`. A page already copied is refused. Give each sub-page or database it holds with `--sub SUB.json`: it is made at its place in the page, then filled with its own `page` run (the script's header has the database format; "Parts" on AI Design is the example).

**The right picture.** A file name is not enough: `image.png` stands for 43 pictures in the 2026 notebook, and on 12/26 the local file was a different drawing from the one on the page for 38 pictures (30 of them on the Demonstration paper). So for a page whose figures were redrawn, download the originals first: `notion_originals.py list` gives the references, small-model helpers call `notion-get-file-content` on each (about 40 per helper, a minute), `notion_originals.py collect SESSION OUT` puts them in OUT with a `refs.json`, and `--media-dir OUT` uses them. Those of 12/26 are in `runs/labbook_20261101/notion_originals_1226/`.

**Copying a lab-book day** (`post`):
1. Fetch the lab book and save the text: `python -I -X utf8 $S/xt.py $S "<tool-results file>" lab.txt`.
2. `... extract $S/lab.txt 12/17/2026 -o $S/day.txt`, then `... post $S/day.txt` (plan) and `... post $S/day.txt --go`.
3. Post the oldest day first: Notion can only insert after a block, so a day older than the first one there is refused.
4. When a copied day changes in the lab book, post it again with `--replace`: the new copy goes in its place, the old one to the trash (30 days).

After writing, both commands read the copy back and compare it with the source block by block; a difference ends the run with an error. Pictures are found by file name (`--media-dir` first, then `runs/labbook_20261101/`, then the rest of `runs/`, never through links to D:), re-saved without metadata, at full size (made smaller only over 5 MB). Files over 20 MB are not copied. `.py`, `.dxf` and `.step` files go as `.py.txt` and so on (the API refuses those types). A picture with no local file becomes a one-line note. Notion's API has no h4: those become toggles with a bold title. `tree`, `pull` and `check` only read; `selftest` is offline.

**State 12/26 02:34: everything my Space had and Moore Lab didn't is copied and read back.** The lab book with all 40 days (10/25-12/10, as last edited 12/15) and its Data page; ten Analysis pages, both paper drafts included; AI Design with the Parts table and Face clamp v4; my 2026 notebook with its two derivations; Water Trapping. Siddhant's calculations page was already there in the same words, so Water Trapping links to the one there. From now on: a new or changed day with `post` (`--replace` for a changed one). A changed PAGE has no replace command yet: `page` refuses a page that has content.
