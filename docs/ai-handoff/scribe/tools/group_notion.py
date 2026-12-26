"""Read and write Lucas's pages in the group ("Moore Lab") Notion.

The pages: SIMPLE/Xenon Microsphere Pages and SIMPLE/Microsphere Pages (Lucas,
12/21), listed as "roots" in group_notion.json. The script talks to the REST API
as Lucas's own integration bot (lucas-microsphere-publisher, from 12/26), which
reaches only those two pages and what lies under them. The lab book stays in
Lucas Darroch's Space and is written through the Notion connector as before;
finished days and pages are copied from it, one way.
Setup: docs/ai-handoff/scribe/notion.md, section "Group Notion copy".

SAFETY
- Other people's notebooks lie under these pages too. Every write (append, new
  page, delete) and every read is checked first: its target must be one of the
  roots or lie under one (walked up through the parents). Anything else is
  refused, and the run stops.
- Other people edit these pages. The script only ADDS blocks, and it deletes
  only blocks the bot itself created (an old copy of a day under --replace).
  It never edits or deletes anyone else's block.
- The token is read from ~/.config/notion/token.toml when a request is made and
  is never printed, logged or copied. Never put it in this repo.
- Nothing is written without --go. Without it, post/page/init only show the plan.
- After writing, post and page read the copy back and compare it with the source,
  block by block. A difference is printed and ends the run with an error.

Commands (run from the repo root; Git Bash or PowerShell):
  python -I docs/ai-handoff/scribe/tools/group_notion.py selftest
  python -I docs/ai-handoff/scribe/tools/group_notion.py check
  python -I docs/ai-handoff/scribe/tools/group_notion.py tree [PAGE] [--depth N]
  python -I docs/ai-handoff/scribe/tools/group_notion.py pull PAGE [-o page.txt] [--ids]
  python -I docs/ai-handoff/scribe/tools/group_notion.py extract LAB.txt 12/17/2026 -o day.txt
  python -I docs/ai-handoff/scribe/tools/group_notion.py post day.txt [--media-dir DIR]... [--replace] [--go]
  python -I docs/ai-handoff/scribe/tools/group_notion.py init LABBOOK.json --parent PAGE [--go]
  python -I docs/ai-handoff/scribe/tools/group_notion.py page SAVED.json --parent PAGE [--media-dir DIR]... [--sub SUB.json]... [--stub] [--go]

check prints the bot and each root's title. tree lists the sub-pages under a
page (default: every root). pull prints a page's text, toggles opened, without
going into its sub-pages. All three only read.

LAB.txt is the lab book as the connector's fetch returns it (saved with xt.py).
extract cuts one day (its h2 toggle) and records its month (the h1 toggle above).
post puts the day under a month toggle of the same name on the days page
(days_page_id in group_notion.json, which must lie under a root), creating that
toggle if needed. A day already there is refused unless --replace, which puts
the new copy right after the old one and then moves the old one to the trash
(recoverable in Notion for 30 days). Days and months are kept in date order.

SAVED.json is a page as the connector's fetch returns it (the whole JSON).
init makes the lab book's page in Moore Lab (its title, icon and opening lines)
and sets days_page_id. page copies a whole page to a new sub-page of --parent;
--stub only makes the empty page, so that links to it work before it is filled.
Both record source page -> copy in group_notion_map.json. Links between my own
pages are pointed at the copies listed there; a link to a page that is not
copied keeps pointing to my Space. --sub names a saved sub-page or database that
the page holds: it is made at its own place in the page (a sub-page inside a toggle
goes just before that toggle, which keeps a link to it). The sub-page is empty until
`page SUB.json` fills it. A database file is {id, title, description, inline, columns
(the API's property schema), rows: [{id, title, values}]}; its rows' pages are filled
with `page` too.

Pictures: a --media-dir may hold a refs.json, {file reference -> file name}, for files
downloaded from my own Notion. It wins over file names, which are not unique (image.png)
and may stand for a newer drawing than the one on the page.
"""
from __future__ import annotations

import argparse
import io
import itertools
import json
import mimetypes
import os
import re
import sys
import tempfile
import threading
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]  # tools -> scribe -> ai-handoff -> docs -> repo
CONFIG = HERE.parent / "group_notion.json"
MAP = HERE.parent / "group_notion_map.json"  # page in my own Space -> its place in Moore Lab
TOKEN_FILE = Path.home() / ".config" / "notion" / "token.toml"
API = "https://api.notion.com/v1/"
NOTION_VERSION = "2022-06-28"  # what Clarke's publisher uses; newer versions change databases
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".svg")
FILE_EXT = (".csv", ".py", ".pdf", ".md", ".txt", ".json", ".dxf", ".step")  # only for file blocks
AS_TEXT = (".py", ".dxf", ".step")  # the API refuses these types: sent as text, named x.py.txt
IMAGE_MAX = 5_000_000  # bytes; larger images are made smaller. Was 500 kB until 12/26: tall figures became unreadable
VIDEO_MAX = 20_000_000  # one request carries up to 20 MB; Moore Lab's plan allows larger files in parts
TEXT_MAX = 2000  # characters in one rich-text item
RICH_MAX = 100  # items in one rich-text array
MEDIA_KINDS = ("image", "video", "file", "pdf", "audio")
WORKERS = 4  # requests in flight at once; their starts are still spaced for the rate limit
BATCH = 50  # blocks per append request (limit 100)
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")


LINKS: dict[str, str] = {}  # filled from MAP: links to my own pages are pointed at their copies


def load_links() -> dict[str, str]:
    if MAP.is_file():
        LINKS.update({k: v["to"] for k, v in json.loads(MAP.read_text(encoding="utf-8"))["pages"].items()})
    return LINKS


def record_link(source: str, to: str, title: str) -> None:
    m = json.loads(MAP.read_text(encoding="utf-8")) if MAP.is_file() else {"pages": {}}
    m["pages"][source] = {"to": to, "title": title}
    MAP.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    LINKS[source] = to


def relink(url: str | None) -> str | None:
    """A link to one of my own Notion pages -> its copy in Moore Lab, when there is one.
    A relative link without a copy has no use outside my Space: dropped (the text stays)."""
    if not url:
        return None
    m = re.match(r"(?:https://(?:app\.notion\.com|(?:www\.)?notion\.so)(?:/p)?)?/(?:[^/?#]*-)?([0-9a-f]{32})", url)
    if not m:
        return url if url.startswith("http") else None
    to = LINKS.get(m.group(1))
    if to:
        return f"https://www.notion.so/{to}"
    return url if url.startswith("http") else None


class Refused(RuntimeError):
    """A write whose target is not under the root page."""


def norm(i: str) -> str:
    h = re.sub(r"[^0-9a-fA-F]", "", i or "").lower()
    if len(h) != 32:
        raise ValueError(f"not a Notion id: {i!r}")
    return h


def page_id(s: str) -> str:
    """The id from a page link or a bare id: the last 32 hex characters of the path."""
    path = urllib.parse.urlparse(s.strip()).path if "://" in s else s.strip()
    m = re.search(r"([0-9a-fA-F]{32,})$", path.replace("-", ""))
    return m.group(1)[-32:].lower() if m else norm(s)


def load_config() -> dict:
    """{'roots': [(path, id)], 'days': id or None} from group_notion.json."""
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    roots = [(r.get("path", ""), page_id(r["id"])) for r in cfg.get("roots", []) if (r.get("id") or "").strip()]
    if not roots:
        raise SystemExit(f"No pages yet: put the page ids in {CONFIG.relative_to(REPO)} (roots).")
    days = (cfg.get("days_page_id") or "").strip()
    return {"roots": roots, "days": page_id(days) if days else None}


def make_api() -> tuple["Notion", dict]:
    cfg = load_config()
    return Notion([i for _, i in cfg["roots"]]), cfg


# ---------------------------------------------------------------------------
# Inline text: <b>, <code>, <mention url=...>, [text](url), backslash escapes
# ---------------------------------------------------------------------------
_TAG = re.compile(
    r"</?(?:b|i|s|u)>|<br ?/?>|<code>|</code>|<mention[^>]*?url=\"([^\"]*)\"[^>]*>|</mention[a-z\-]*>|<mention[^>]*/>"
    r"|\[([^\]\n]*)\]\((https?://[^)\s]+|/[0-9a-f]{32}[^)\s]*)\)"
)
_ESC = re.compile(r"\\([!-/:-@\[-`{-~])")


def unescape(s: str) -> str:
    return _ESC.sub(r"\1", s)


def inline(raw: str) -> list[dict]:
    """Segments [{'text', 'bold', 'code', 'link'}] from one line of fetch markup.

    Inside a code span that holds a Windows path (contains ':\\'), backslashes are
    kept as they are: Notion stores those verbatim (D:\\xsphere-data\\_sync).
    """
    segs: list[dict] = []
    bold = code = italic = strike = False
    keep = False  # code span with a Windows path: no unescaping
    link = None
    pos = 0

    def add(text, lk=None, raw_text=False):
        if not text:
            return
        t = text if (raw_text or keep) else unescape(text)
        seg = {"text": t, "bold": bold, "code": code, "italic": italic, "strike": strike,
               "link": lk if lk else link}
        if segs and all(segs[-1][k] == seg[k] for k in ("bold", "code", "italic", "strike", "link")):
            segs[-1]["text"] += t
        else:
            segs.append(seg)

    for m in _TAG.finditer(raw):
        before = raw[pos:m.start()]
        tok = m.group(0)
        escaped = before.endswith("\\") and not before.endswith("\\\\") and not keep
        if escaped and tok.startswith("<") and not tok.startswith("</"):
            add(before[:-1] + tok, raw_text=True)  # an escaped '<': literal text
            pos = m.end()
            continue
        add(before)
        if tok == "<b>":
            bold = True
        elif tok == "</b>":
            bold = False
        elif tok in ("<i>", "</i>"):
            italic = tok == "<i>"
        elif tok in ("<s>", "</s>"):
            strike = tok == "<s>"
        elif tok in ("<u>", "</u>"):
            pass
        elif tok.startswith("<br"):
            add("\n", raw_text=True)
        elif tok == "<code>":
            code = True
            close = raw.find("</code>", m.end())
            keep = ":\\" in raw[m.end():close if close >= 0 else len(raw)]
        elif tok == "</code>":
            code = False
            keep = False
        elif tok.startswith("<mention") and tok.endswith("/>"):
            pass
        elif tok.startswith("<mention"):
            link = m.group(1) or None
        elif tok.startswith("</mention"):
            link = None
        elif tok.startswith("["):
            add(m.group(2), lk=m.group(3))
        pos = m.end()
    add(raw[pos:])
    return segs


def rich_text(segs: list[dict]) -> list[dict]:
    out = []
    for s in segs:
        t = s["text"]
        for k in range(0, len(t), TEXT_MAX):
            item = {"type": "text", "text": {"content": t[k:k + TEXT_MAX]}}
            url = relink(s.get("link"))
            if url:
                item["text"]["link"] = {"url": url}
            ann = {}
            if s.get("bold"):
                ann["bold"] = True
            if s.get("code"):
                ann["code"] = True
            if s.get("italic"):
                ann["italic"] = True
            if s.get("strike"):
                ann["strikethrough"] = True
            if ann:
                item["annotations"] = ann
            out.append(item)
    if len(out) > RICH_MAX:
        raise ValueError(f"over {RICH_MAX} pieces of formatted text in one block: {plain(segs)[:80]!r}; split it")
    return out


def plain(segs: list[dict]) -> str:
    return "".join(s["text"] for s in segs)


# ---------------------------------------------------------------------------
# Blocks from the fetch markup
# ---------------------------------------------------------------------------
class Block:
    def __init__(self, kind, segs=None, children=None, **extra):
        self.kind = kind  # heading (extra level, toggle), toggle, paragraph, bullet, number,
        self.segs = segs or []  # quote, divider, table (extra rows, header), image, video
        self.children = children or []
        self.extra = extra

    def __repr__(self):
        return f"<{self.kind} {plain(self.segs)[:40]!r} +{len(self.children)}>"


_LIST = re.compile(r"^( *)(- |\d+\. )(.*)$")
_TOGGLE = re.compile(r"^\s*<toggle(?: heading=\"h(\d)\")?>\s*$")
_MEDIA = re.compile(r"^\s*<(image|video|file|pdf|audio) source=\"([^\"]*)\"\s*(/?)>(.*)$")


_HEAD = re.compile(r"^(#{1,4}) (.*)$")


def take_until(lines, i, close):
    """Lines after i up to the one that is `close` (nesting of the same tag counted), and the next index."""
    tag = close[2:-1]
    out, depth = [], 1
    i += 1
    while i < len(lines):
        s = lines[i].strip()
        if re.match(rf"<{tag}[ >]", s) and not s.endswith(close):
            depth += 1
        elif s == close:
            depth -= 1
            if depth == 0:
                return out, i + 1
        out.append(lines[i])
        i += 1
    return out, i


def split_lead(blocks: list) -> tuple[list, list]:
    """(text of the first paragraph, the other blocks): for callouts and list items."""
    if blocks and blocks[0].kind == "paragraph":
        return blocks[0].segs, blocks[1:]
    return [], blocks


def media_name(source: str) -> str:
    q = urllib.parse.urlparse(source).query
    name = urllib.parse.parse_qs(q).get("name", [""])[0]
    return name or Path(urllib.parse.urlparse(source).path).name


def media_ref(source: str) -> str:
    """The part of a file reference that is one file's own: names such as image.png are used many times."""
    u = urllib.parse.urlparse(source)
    return (u.netloc + u.path).strip("/")


def split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", s)]


def parse(lines: list[str], i: int = 0, in_toggle: bool = False, warn=None) -> tuple[list[Block], int]:
    warn = warn if warn is not None else []
    out: list[Block] = []
    n = len(lines)
    while i < n:
        line = lines[i].rstrip("\r")
        s = line.strip()
        if not s:
            i += 1
            continue
        if s == "</toggle>":
            if in_toggle:
                return out, i + 1
            warn.append(f"line {i + 1}: stray </toggle>")
            i += 1
            continue
        m = _TOGGLE.match(line)
        if m:
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            title = inline(lines[j].strip()) if j < n else []
            kids, i = parse(lines, j + 1, True, warn)
            if m.group(1):
                out.append(Block("heading", title, kids, level=int(m.group(1)), toggle=True))
            else:
                out.append(Block("toggle", title, kids))
            continue
        if re.fullmatch(r"<toggle(?: heading=\"h\d\")?>\s*</toggle>", s):
            i += 1  # an empty toggle
            continue
        m = _HEAD.match(s)
        if m:
            out.append(Block("heading", inline(m.group(2)), level=len(m.group(1)), toggle=False))
            i += 1
            continue
        if s.startswith("<callout"):
            inner, i = take_until(lines, i, "</callout>")
            lead, rest_blocks = split_lead(parse(inner, warn=warn)[0])
            attr = dict(re.findall(r'(\w+)="([^"]*)"', s))
            out.append(Block("callout", lead, rest_blocks, icon=attr.get("icon", ""), color=attr.get("color", "")))
            continue
        if s in ("<ul>", "<ol>"):
            inner, i = take_until(lines, i, "</" + s[1:])
            j = 0
            while j < len(inner):
                if inner[j].strip() == "<li>":
                    item, j = take_until(inner, j, "</li>")
                    lead, kids = split_lead(parse(item, warn=warn)[0])
                    out.append(Block("bullet" if s == "<ul>" else "number", lead, kids))
                else:
                    if inner[j].strip():
                        warn.append(f"list text outside <li>: {inner[j].strip()[:60]}")
                    j += 1
            continue
        if s == "$$":
            j = i + 1
            while j < n and lines[j].strip() != "$$":
                j += 1
            out.append(Block("equation", expression="\n".join(lines[i + 1:j]).strip()))
            i = j + 1
            continue
        if s.startswith("```"):
            j = i + 1
            while j < n and lines[j].strip() != "```":
                j += 1
            out.append(Block("code", [{"text": "\n".join(lines[i + 1:j]), "bold": False, "code": False, "link": None}],
                             language=s[3:].strip()))
            i = j + 1
            continue
        if s.startswith("<table"):
            inner, i = take_until(lines, i, "</table>")
            html = "\n".join(inner)
            rows = [[inline(re.sub(r"\s*\n\s*", " ", c).strip()) for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
                    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S)]
            width = max(len(r) for r in rows)
            out.append(Block("table", rows=[r + [[]] * (width - len(r)) for r in rows], header="header-row=\"true\"" in s))
            continue
        if s.startswith("<page ") or s.startswith("<database "):
            kind = "page" if s.startswith("<page ") else "database"
            url = re.search(r'url="([^"]*)"', s)
            inner, i = take_until(lines, i, f"</{kind}>")
            out.append(Block("sub" + kind, inline(" ".join(x.strip() for x in inner if x.strip())), url=url.group(1) if url else ""))
            continue
        if re.fullmatch(r"</?columns?[^>]*>|<empty-block ?/>", s):
            i += 1  # columns are laid out one below the other
            continue
        m = _MEDIA.match(line)
        if m:
            kind, src, selfclose, rest = m.groups()
            cap: list[str] = []
            if not selfclose:
                tail = rest
                while True:
                    end = tail.find(f"</{kind}>")
                    if end >= 0:
                        cap.append(tail[:end])
                        break
                    cap.append(tail)
                    i += 1
                    if i >= n:
                        warn.append(f"unclosed <{kind}>")
                        break
                    tail = lines[i].rstrip("\r")
            i += 1
            out.append(Block(kind, inline(" ".join(c.strip() for c in cap if c.strip())),
                             name=media_name(src), ref=media_ref(src)))
            continue
        if s.startswith("|"):
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            header = len(rows) > 1 and all(re.fullmatch(r":?-{3,}:?", c) for c in rows[1] if c)
            if header:
                rows = [rows[0]] + rows[2:]
            width = max(len(r) for r in rows)
            rows = [r + [""] * (width - len(r)) for r in rows]
            out.append(Block("table", rows=[[inline(c) for c in r] for r in rows], header=header))
            continue
        if _LIST.match(line):
            items, i = parse_list(lines, i, warn)
            out.extend(items)
            continue
        if s.startswith("> "):
            out.append(Block("quote", inline(s[2:])))
        elif s == ">":
            pass
        elif re.fullmatch(r"-{3,}", s):
            out.append(Block("divider"))
        elif s in ("<p>", "</p>", "<p />", "<p/>"):
            pass
        else:
            if s.startswith("<") and not re.match(r"<(b|i|s|u|code|mention)\b", s):
                warn.append(f"line {i + 1}: unknown markup kept as text: {s[:60]}")
            out.append(Block("paragraph", inline(s)))
        i += 1
    if in_toggle:
        warn.append("a toggle was not closed")
    return out, i


def parse_list(lines, i, warn):
    """Consecutive list lines (2 spaces per level) and indented continuation text."""
    top: list[Block] = []
    stack: list[tuple[int, Block]] = []
    n = len(lines)
    while i < n:
        line = lines[i].rstrip("\r")
        if not line.strip():
            # a blank line ends the list unless indented text follows
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and stack and (lines[j].startswith("  ") or _LIST.match(lines[j])):
                i = j
                continue
            return top, j
        m = _LIST.match(line)
        if m:
            level = len(m.group(1)) // 2
            b = Block("bullet" if m.group(2) == "- " else "number", inline(m.group(3)))
            while stack and stack[-1][0] >= level:
                stack.pop()
            (stack[-1][1].children if stack else top).append(b)
            stack.append((level, b))
            i += 1
            continue
        if line.startswith("  ") and stack:
            s = line.strip()
            if s not in ("<p>", "</p>", "<p />", "<p/>"):
                level = (len(line) - len(line.lstrip(" "))) // 2
                parent = stack[-1][1]
                for lv, blk in reversed(stack):
                    if lv < level:
                        parent = blk
                        break
                parent.children.append(Block("paragraph", inline(s)))
            i += 1
            continue
        return top, i
    return top, i


def extract(text: str, day: str) -> tuple[str, list[str]]:
    """(month title, lines of the day's h2 toggle) from a saved lab-book fetch."""
    lines = text.split("\n")
    month = ""
    for k, line in enumerate(lines):
        m = _TOGGLE.match(line)
        if not m:
            continue
        j = k + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        title = lines[j].strip() if j < len(lines) else ""
        if m.group(1) == "1":
            month = plain(inline(title))
        if m.group(1) == "2" and plain(inline(title)).startswith(day):
            depth = 0
            for e in range(k, len(lines)):
                if _TOGGLE.match(lines[e]):
                    depth += 1
                elif lines[e].strip() == "</toggle>":
                    depth -= 1
                    if depth == 0:
                        return month, lines[k:e + 1]
            raise SystemExit(f"the toggle of {day} is not closed in the file")
    raise SystemExit(f"no day toggle starting with {day!r}")


# ---------------------------------------------------------------------------
# Media: find the local file that was uploaded to the lab book
# ---------------------------------------------------------------------------
_INDEX: dict = {}  # the walk over runs/ takes seconds: once per run and set of folders


def media_index(extra_dirs: list[Path]) -> dict[str, list[Path]]:
    """Name -> paths. Order of preference: --media-dir, runs/labbook_20261101, rest of runs/.
    Links and junctions are never followed (runs/obs points at the D: data drive)."""
    key = tuple(map(str, extra_dirs))
    if key in _INDEX:
        return _INDEX[key]
    idx: dict[str, list[Path]] = {}
    seen: set[Path] = set()

    def walk(d: Path):
        try:
            entries = list(os.scandir(d))
        except OSError:
            return
        for e in entries:
            if e.is_symlink() or os.path.isjunction(e.path):
                continue
            if e.is_dir(follow_symlinks=False):
                if e.name not in (".git", "__pycache__", "node_modules"):
                    walk(Path(e.path))
            elif e.name.lower().endswith(MEDIA_EXT + FILE_EXT):
                p = Path(e.path).resolve()
                if p not in seen:
                    seen.add(p)
                    idx.setdefault(e.name, []).append(p)

    for d in extra_dirs + [REPO / "runs" / "labbook_20261101", REPO / "runs"]:
        if d.is_dir():
            walk(d)
    _INDEX[key] = idx
    return idx


def resolve(idx, name) -> tuple[Path | None, str]:
    paths = idx.get(name, [])
    if not paths:
        return None, "MISSING"
    if len(paths) == 1:
        return paths[0], ""
    return paths[0], f"{len(paths)} files of that name; took the first by preference"


def prepare(path: Path, tmp: Path) -> tuple[Path | None, str, str]:
    """(file to upload, content type, note). Images are re-saved without metadata,
    and made smaller when over IMAGE_MAX."""
    ext = path.suffix.lower()
    if ext in FILE_EXT or ext == ".svg":
        if path.stat().st_size > VIDEO_MAX:
            return None, "", f"over {VIDEO_MAX // 1_000_000} MB, not copied"
        if ext in AS_TEXT:
            out = tmp / (path.name + ".txt")
            out.write_bytes(path.read_bytes())
            return out, "text/plain", "as .txt"
        return path, {".svg": "image/svg+xml", ".csv": "text/csv", ".pdf": "application/pdf",
                      ".json": "application/json", ".md": "text/markdown"}.get(ext, "text/plain"), ""
    if ext == ".mp4":
        if path.stat().st_size > VIDEO_MAX:
            return None, "", f"video over {VIDEO_MAX // 1_000_000} MB, not copied"
        return path, "video/mp4", ""
    if ext == ".gif":
        if path.stat().st_size > VIDEO_MAX:
            return None, "", "gif too large, not copied"
        return path, "image/gif", ""
    try:
        from PIL import Image
    except ImportError:
        if path.stat().st_size > VIDEO_MAX:
            return None, "", "image too large and PIL missing"
        return path, mimetypes.guess_type(path.name)[0] or "image/png", "sent as is (no PIL)"
    im = Image.open(path)
    im.load()
    note = ""
    if ext in (".jpg", ".jpeg"):  # photos stay JPEG; re-saving drops EXIF and other metadata
        out = tmp / (path.stem + ".jpg")
        im = im.convert("RGB")
        w, h = im.size
        f = min(1.0, 4096 / max(w, h))
        if f < 1:
            im = im.resize((round(w * f), round(h * f)), Image.LANCZOS)
            note = f"resized to {im.size[0]}x{im.size[1]}"
        q = 90
        im.save(out, "JPEG", quality=q, optimize=True)
        while out.stat().st_size > IMAGE_MAX and q > 60:
            q -= 8
            im.save(out, "JPEG", quality=q, optimize=True)
        if q < 90:
            note = (note + "; " if note else "") + f"JPEG q{q}"
        return out, "image/jpeg", note
    out = tmp / (path.stem + ".png")
    im.save(out, "PNG", optimize=True)  # no metadata carried over
    if out.stat().st_size > IMAGE_MAX:
        w, h = im.size
        f = min(1.0, 1600 / max(w, h))
        if f < 1:
            im = im.resize((round(w * f), round(h * f)), Image.LANCZOS)
            im.save(out, "PNG", optimize=True)
            note = f"resized to {im.size[0]}x{im.size[1]}"
        if out.stat().st_size > IMAGE_MAX:
            rgb = im.convert("RGBA")
            bg = Image.new("RGB", rgb.size, "white")
            bg.paste(rgb, mask=rgb.split()[3])
            out = tmp / (path.stem + ".jpg")
            q = 88
            bg.save(out, "JPEG", quality=q, optimize=True)
            while out.stat().st_size > IMAGE_MAX and q > 60:
                q -= 8
                bg.save(out, "JPEG", quality=q, optimize=True)
            note = (note + "; " if note else "") + f"JPEG q{q}"
            return out, "image/jpeg", note
    return out, "image/png", note


# ---------------------------------------------------------------------------
# API with the write guard
# ---------------------------------------------------------------------------
class Notion:
    def __init__(self, roots, token_file: Path = TOKEN_FILE, opener=None):
        roots = [roots] if isinstance(roots, str) else list(roots)
        self.roots = {norm(r) for r in roots}
        self.root = norm(roots[0])
        self.token_file = token_file
        self._opener = opener  # tests pass a fake
        self.under_root = set(self.roots)
        self.mine: set[str] = set()  # blocks this run created
        self._bot = None
        self._last = 0.0
        self._lock = threading.Lock()
        self.calls = 0

    def bot_id(self) -> str:
        if self._bot is None:
            self._bot = norm(self.request("GET", "users/me")["id"])
        return self._bot

    def _token(self) -> str:
        if not self.token_file.is_file():
            raise SystemExit(f"No token file at {self.token_file}: see notion.md, 'Group Notion copy'.")
        return tomllib.loads(self.token_file.read_text(encoding="utf-8"))["token"].strip()

    def request(self, method, path, body=None, data=None, ctype="application/json"):
        if self._opener:
            return self._opener(method, path, body)
        headers = {"Authorization": "Bearer " + self._token(), "Notion-Version": NOTION_VERSION}
        if body is not None:
            data = json.dumps(body).encode()
        if data is not None:
            headers["Content-Type"] = ctype
        for attempt in range(7):
            with self._lock:  # about 3 requests per second, over all threads
                wait = 0.34 - (time.time() - self._last)
                if wait > 0:
                    time.sleep(wait)
                self._last = time.time()
                self.calls += 1
            req = urllib.request.Request(API + path, data=data, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code in (409, 429) or e.code >= 500:  # 409: another write to the page was being saved
                    time.sleep(float(e.headers.get("Retry-After") or 2 ** attempt))
                    continue
                try:
                    msg = json.load(e).get("message", "")
                except Exception:
                    msg = ""
                raise RuntimeError(f"{method} {path}: HTTP {e.code} {msg}") from None
            except urllib.error.URLError as e:
                if attempt < 6:
                    time.sleep(2 ** attempt)
                    continue
                raise RuntimeError(f"{method} {path}: {e.reason}") from None
        raise RuntimeError(f"{method} {path}: gave up after retries")

    # -- the guard -------------------------------------------------------
    def check_under_root(self, block_id: str) -> None:
        cur = norm(block_id)
        chain = []
        for _ in range(30):
            if cur in self.under_root:
                self.under_root.update(chain)
                return
            chain.append(cur)
            parent = self.request("GET", f"blocks/{cur}").get("parent", {})
            kind = parent.get("type")
            if kind in ("block_id", "page_id", "database_id"):
                cur = norm(parent[kind])
            else:
                break
        raise Refused(f"{block_id} is not under any of the pages in group_notion.json: refused")

    def append(self, parent_id: str, children: list[dict], after: str | None = None) -> list[str]:
        self.check_under_root(parent_id)
        body = {"children": children}
        if after:
            self.check_under_root(after)
            body["after"] = after
        res = self.request("PATCH", f"blocks/{norm(parent_id)}/children", body)
        got = res.get("results", [])
        if after and len(got) > len(children):  # then the reply goes on with the blocks that were already there
            got = got[:len(children)]
            if [block_text(x) for x in got] != [block_text(c) for c in children]:
                raise RuntimeError("append: the reply does not start with the new blocks; stopped")
        if len(got) != len(children) or any(g.get("type") != c.get("type") for g, c in zip(got, children)):
            raise RuntimeError("append: the reply does not list exactly the new blocks; stopped")
        ids = [norm(g["id"]) for g in got]
        self.under_root.update(ids)
        self.mine.update(ids)
        return ids

    def create_page(self, parent_page: str, title: str, icon: str = "") -> str:
        """An empty sub-page under a page that lies under a root."""
        self.check_under_root(parent_page)
        body = {"parent": {"type": "page_id", "page_id": norm(parent_page)},
                "properties": {"title": {"title": [{"type": "text", "text": {"content": title[:TEXT_MAX]}}]}}}
        if icon:
            body["icon"] = {"type": "emoji", "emoji": icon}
        pid = norm(self.request("POST", "pages", body)["id"])
        self.under_root.add(pid)
        self.mine.add(pid)
        return pid

    def create_database(self, parent_page: str, spec: dict) -> str:
        """A database with the columns of a saved one ({title, description, inline, columns})."""
        self.check_under_root(parent_page)
        text = [{"type": "text", "text": {"content": spec["title"]}}]
        did = norm(self.request("POST", "databases", {
            "parent": {"type": "page_id", "page_id": norm(parent_page)}, "title": text, "is_inline": bool(spec.get("inline")),
            "description": rich_text(inline(spec.get("description", ""))), "properties": spec["columns"]})["id"])
        self.under_root.add(did)
        self.mine.add(did)
        return did

    def create_row(self, database: str, props: dict) -> str:
        self.check_under_root(database)
        pid = norm(self.request("POST", "pages", {"parent": {"type": "database_id", "database_id": norm(database)},
                                                  "properties": props})["id"])
        self.under_root.add(pid)
        self.mine.add(pid)
        return pid

    def delete(self, block_id: str) -> None:
        """Only blocks the bot created: other people's work is never deleted."""
        b = norm(block_id)
        if b in self.roots:
            raise Refused("never deletes a root page")
        self.check_under_root(b)
        if b not in self.mine:
            by = norm((self.request("GET", f"blocks/{b}").get("created_by") or {}).get("id", "0" * 32))
            if by != self.bot_id():
                raise Refused(f"{b} was not created by the bot: never deletes someone else's block")
        self.request("DELETE", f"blocks/{b}")

    def children(self, block_id: str) -> list[dict]:
        out, cursor = [], None
        while True:
            q = f"blocks/{norm(block_id)}/children?page_size=100" + (f"&start_cursor={cursor}" if cursor else "")
            res = self.request("GET", q)
            out += res.get("results", [])
            if not res.get("has_more"):
                return out
            cursor = res.get("next_cursor")

    def upload(self, path: Path, ctype: str) -> str:
        meta = self.request("POST", "file_uploads", {"filename": path.name, "content_type": ctype})
        fid = meta["id"]
        boundary = uuid.uuid4().hex
        body = io.BytesIO()
        body.write(f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
                   f"filename=\"{path.name}\"\r\nContent-Type: {ctype}\r\n\r\n".encode())
        body.write(path.read_bytes())
        body.write(f"\r\n--{boundary}--\r\n".encode())
        res = self.request("POST", f"file_uploads/{fid}/send", data=body.getvalue(),
                           ctype=f"multipart/form-data; boundary={boundary}")
        if res.get("status") != "uploaded":
            raise RuntimeError(f"upload of {path.name}: status {res.get('status')}")
        return fid


# ---------------------------------------------------------------------------
# Blocks -> API objects
# ---------------------------------------------------------------------------
def api_block(b: Block, uploads: dict[int, str]) -> dict:
    rt = rich_text(b.segs)
    if b.kind == "heading":
        lv = b.extra["level"]
        if lv <= 3:
            t = f"heading_{lv}"
            return {"type": t, t: {"rich_text": rt, "is_toggleable": bool(b.extra.get("toggle"))}}
        # the API has no fourth heading level: a toggle (or a paragraph) with a bold title
        bold = [dict(s, bold=True) for s in b.segs]
        if not b.extra.get("toggle"):
            return {"type": "paragraph", "paragraph": {"rich_text": rich_text(bold)}}
        return {"type": "toggle", "toggle": {"rich_text": rich_text(bold)}}
    if b.kind == "toggle":
        return {"type": "toggle", "toggle": {"rich_text": rt}}
    if b.kind == "bullet":
        return {"type": "bulleted_list_item", "bulleted_list_item": {"rich_text": rt}}
    if b.kind == "number":
        return {"type": "numbered_list_item", "numbered_list_item": {"rich_text": rt}}
    if b.kind == "quote":
        return {"type": "quote", "quote": {"rich_text": rt}}
    if b.kind == "divider":
        return {"type": "divider", "divider": {}}
    if b.kind == "callout":
        c = {"rich_text": rt}
        if b.extra.get("icon"):
            c["icon"] = {"type": "emoji", "emoji": b.extra["icon"]}
        if b.extra.get("color"):
            c["color"] = b.extra["color"].replace("_bg", "_background")
        return {"type": "callout", "callout": c}
    if b.kind == "equation":
        if len(b.extra["expression"]) > 1000:
            raise ValueError(f"equation over 1000 characters: {b.extra['expression'][:80]!r}")
        return {"type": "equation", "equation": {"expression": b.extra["expression"]}}
    if b.kind == "code":
        return {"type": "code", "code": {"rich_text": rt, "language": b.extra["language"] or "plain text"}}
    if b.kind in ("subpage", "subdatabase") and b.extra.get("made"):  # a real sub-page, already in its place
        t = "child_" + b.kind[3:]
        return {"type": t, t: {"title": b.extra["title"]}, "id": b.extra["made"]}
    if b.kind in ("subpage", "subdatabase"):
        to = relink(b.extra["url"]) if b.kind == "subpage" else None
        copied = bool(to) and to.startswith("https://www.notion.so/")
        segs = [{"text": "Sub-page: " if copied else f"[{b.kind[3:]} not copied yet: ", "italic": not copied}] + \
               [dict(s, link=to if copied else None, italic=not copied) for s in b.segs] + \
               ([] if copied else [{"text": "]", "italic": True}])
        return {"type": "paragraph", "paragraph": {"rich_text": rich_text(segs)}}
    if b.kind == "table":
        rows = b.extra["rows"]
        return {"type": "table", "table": {
            "table_width": len(rows[0]), "has_column_header": b.extra["header"], "has_row_header": False,
            "children": [{"type": "table_row", "table_row": {"cells": [rich_text(c) for c in r]}} for r in rows]}}
    if b.kind in ("image", "video", "file", "pdf", "audio"):
        fid = uploads.get(id(b))
        if fid:
            return {"type": b.kind, b.kind: {"type": "file_upload", "file_upload": {"id": fid}, "caption": rt}}
        note = [{"text": f"[{b.kind} not copied: {b.extra['name']}] ", "italic": True,
                 "bold": False, "code": False, "link": None}]
        return {"type": "paragraph", "paragraph": {"rich_text": rich_text(note + b.segs)}}
    return {"type": "paragraph", "paragraph": {"rich_text": rt}}


def append_tree(api: Notion, parent: str, blocks: list[Block], uploads, after: str | None = None) -> list[str]:
    """Level by level: blocks under one parent go in order, different parents at the same time."""
    def fill(job):
        par, kids, aft = job
        ids = []
        for k in range(0, len(kids), BATCH):
            ids += api.append(par, [api_block(b, uploads) for b in kids[k:k + BATCH]], aft)
            if aft:
                aft = ids[-1]
        return ids

    first = None
    jobs = [(parent, blocks, after)] if blocks else []
    with ThreadPoolExecutor(WORKERS) as ex:
        while jobs:
            done = list(ex.map(fill, jobs))
            first = first if first is not None else done[0]
            jobs = [(bid, b.children, None) for (_, kids, _), ids in zip(jobs, done)
                    for b, bid in zip(kids, ids) if b.children and b.kind != "table"]
    return first or []


def load_subs(paths) -> dict[str, dict]:
    """id -> saved sub-page or database, for append_page."""
    out = {}
    for p in map(Path, paths):
        d = json.loads(p.read_text(encoding="utf-8"))
        if "columns" in d:
            out[norm(d["id"])] = d
        else:
            s = load_saved(p)
            out[s["id"]] = s
    return out


def row_values(columns: dict, row: dict) -> dict:
    """A row's values in the API's form; the text values are in the connector's markup."""
    out = {}
    for name, v in row.items():
        kind = next(iter(columns[name]))
        if v is None or v == "":
            continue
        if kind in ("title", "rich_text"):
            out[name] = {kind: rich_text(inline(v))}
        elif kind == "select":
            out[name] = {"select": {"name": v}}
        elif kind == "date":
            out[name] = {"date": {"start": v}}
        else:
            raise ValueError(f"column type not handled: {kind}")
    return out


def append_page(api: Notion, to: str, blocks: list[Block], uploads, subs: dict[str, dict] | None = None) -> None:
    """A page's blocks in order. A sub-page or database given in subs is made at its own place among them
    (the API adds it at the end of the page, so what follows it is sent after). One that sits inside
    a toggle cannot be made there: it goes just before that toggle, which keeps a link to it."""
    run: list[Block] = []
    for b in list(blocks):
        for x in walk(b.children):
            i = page_id(x.extra["url"]) if x.kind == "subpage" else None
            if i in (subs or {}) and i not in LINKS:
                append_tree(api, to, run, uploads)
                run, s = [], subs[i]
                new = api.create_page(to, s["title"], s["icon"])
                record_link(i, new, s["title"])
                blocks.insert(next(k for k, y in enumerate(blocks) if y is b),
                              Block("subpage", inline(s["title"]), url=x.extra["url"], made=new, title=s["title"]))
                print(f"made the sub-page {s['title']!r}")
        old = page_id(b.extra["url"]) if b.kind in ("subpage", "subdatabase") else None
        if not old or old not in (subs or {}) or old in LINKS:
            run.append(b)
            continue
        append_tree(api, to, run, uploads)
        run, s = [], subs[old]
        if b.kind == "subpage":
            new = api.create_page(to, s["title"], s["icon"])
        else:
            new = api.create_database(to, s)
            for r in s["rows"]:
                record_link(norm(r["id"]), api.create_row(new, row_values(s["columns"], r["values"])), r["title"])
        b.extra.update(made=new, title=s["title"])
        record_link(old, new, s["title"])
        print(f"made the sub-{b.kind[3:]} {s['title']!r}")
    append_tree(api, to, run, uploads)


def walk(blocks):
    for b in blocks:
        yield b
        yield from walk(b.children)


def outline(blocks, depth=0, out=None):
    out = out if out is not None else []
    for b in blocks:
        label = b.kind if b.kind != "heading" else f"h{b.extra['level']}{' toggle' if b.extra.get('toggle') else ''}"
        text = plain(b.segs) if b.kind not in ("image", "video") else f"{b.extra['name']}: {plain(b.segs)}"
        if b.kind == "table":
            text = f"{len(b.extra['rows'])} rows x {len(b.extra['rows'][0])}"
        out.append(f"{'  ' * depth}{label}: {text[:90]}")
        outline(b.children, depth + 1, out)
    return out


def heading_text(blk: dict) -> str:
    t = blk.get("type", "")
    return "".join(r.get("plain_text", r.get("text", {}).get("content", "")) for r in blk.get(t, {}).get("rich_text", []))


# ---------------------------------------------------------------------------
# Reading: API blocks -> plain text
# ---------------------------------------------------------------------------
def rt_text(rt: list[dict]) -> str:
    out = []
    for r in rt or []:
        t = r.get("plain_text") or r.get("text", {}).get("content", "")
        href = r.get("href") or (r.get("text", {}).get("link") or {}).get("url")
        out.append(f"[{t}]({href})" if href and t else t)
    return "".join(out)


def block_text(b: dict) -> str:
    t = b.get("type", "")
    body = b.get(t) or {}
    rt = rt_text(body.get("rich_text", []))
    if t.startswith("heading_"):
        return "#" * int(t[-1]) + " " + rt + ("  (toggle)" if body.get("is_toggleable") else "")
    simple = {"paragraph": "", "bulleted_list_item": "- ", "numbered_list_item": "1. ",
              "toggle": "> toggle: ", "quote": "> ", "callout": "callout: "}
    if t in simple:
        return simple[t] + rt
    if t == "to_do":
        return ("- [x] " if body.get("checked") else "- [ ] ") + rt
    if t == "code":
        return f"```{body.get('language', '')}\n{rt}\n```"
    if t == "divider":
        return "---"
    if t in ("image", "video", "file", "pdf", "audio"):
        return f"[{t}] {rt_text(body.get('caption', []))}".rstrip()
    if t in ("child_page", "child_database"):
        return f"[{t.split('_')[1]}] {body.get('title', '')}  ({norm(b['id'])})"
    if t == "link_to_page":
        return f"[link to page] {body.get(body.get('type', ''), '')}"
    if t in ("bookmark", "embed", "link_preview"):
        return f"[{t}] {body.get('url', '')}"
    if t == "equation":
        return f"${body.get('expression', '')}$"
    if t == "table_row":
        return "| " + " | ".join(rt_text(c) for c in body.get("cells", [])) + " |"
    if t in ("table", "column_list", "column", "synced_block"):
        return ""  # their content follows as children
    if t in ("table_of_contents", "breadcrumb"):
        return ""
    return f"[{t}] {rt}".rstrip()


def fetch_tree(api: "Notion", block_id: str) -> dict[str, list[dict]]:
    """block id -> its children, for everything under a page except its sub-pages."""
    tree, level = {}, [norm(block_id)]
    with ThreadPoolExecutor(WORKERS) as ex:
        while level:
            tree.update(zip(level, ex.map(api.children, level)))
            level = [norm(b["id"]) for k in level for b in tree[k]
                     if b.get("has_children") and b.get("type") not in ("child_page", "child_database")]
    return tree


def pull_lines(api: "Notion", block_id: str, ids: bool = False, depth: int = 0, out=None, tree=None) -> list[str]:
    """A page's text, toggles and lists opened, without going into sub-pages."""
    out = out if out is not None else []
    tree = tree if tree is not None else fetch_tree(api, block_id)
    for b in tree[norm(block_id)]:
        line = block_text(b)
        if line or ids:
            tag = f"  <{norm(b['id'])}>" if ids else ""
            out.append("  " * depth + line.replace("\n", "\n" + "  " * depth) + tag)
        if b.get("has_children") and b.get("type") not in ("child_page", "child_database"):
            pull_lines(api, b["id"], ids, depth + 1, out, tree)
    return out


def tree_lines(api: "Notion", page_id: str, depth: int, level: int = 0, out=None) -> list[str]:
    """Sub-pages and databases under a page (also inside toggles and columns)."""
    out = out if out is not None else []
    if level >= depth:
        return out
    stack = [page_id]
    while stack:
        for b in api.children(stack.pop(0)):
            t = b.get("type")
            if t in ("child_page", "child_database"):
                out.append("  " * level + block_text(b))
                if t == "child_page":
                    tree_lines(api, b["id"], depth, level + 1, out)
            elif b.get("has_children") and t in _CONTAINERS:
                stack.append(b["id"])
    return out


_CONTAINERS = ("toggle", "column_list", "column", "synced_block", "callout", "quote",
               "heading_1", "heading_2", "heading_3")  # where sub-pages can sit; lists are not opened


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def load_day(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"<!-- month: (.*?) -->\n", text)
    month = m.group(1) if m else ""
    body = text[m.end():] if m else text
    warn: list[str] = []
    blocks, _ = parse(body.split("\n"), warn=warn)
    if len(blocks) != 1 or blocks[0].kind != "heading" or blocks[0].extra["level"] != 2:
        raise SystemExit("the file must hold exactly one day (one h2 toggle); make it with 'extract'")
    return month, blocks[0], warn


def cmd_extract(a):
    month, lines = extract(Path(a.lab).read_text(encoding="utf-8"), a.day)
    text = f"<!-- month: {month} -->\n" + "\n".join(lines) + "\n"
    if a.o:
        Path(a.o).write_text(text, encoding="utf-8")
        print(f"{a.day}: {len(lines)} lines, month {month!r} -> {a.o}")
    else:
        sys.stdout.write(text)


def page_title(page: dict) -> str:
    return "".join(t.get("plain_text", "") for p in page.get("properties", {}).values()
                   if p.get("type") == "title" for t in p.get("title", []))


def cmd_check(a):
    api, cfg = make_api()
    me = api.request("GET", "users/me")
    print(f"bot: {me.get('name')} ({me.get('type')})")
    for path, pid in cfg["roots"]:
        try:
            page = api.request("GET", f"pages/{pid}")
        except RuntimeError as e:  # 404: not connected to the integration yet
            print(f"{path}: NOT REACHABLE ({e})")
            continue
        print(f"{path}: {page_title(page)!r}  {page.get('url')}  ({len(api.children(pid))} blocks on it)")
    if cfg["days"]:
        api.check_under_root(cfg["days"])
        print(f"days page: {cfg['days']} (under a root)")
    else:
        print("days page: not set yet (days_page_id)")


def cmd_tree(a, api=None):
    if api is None:
        api, cfg = make_api()
        starts = [(p, i) for p, i in cfg["roots"]] if not a.page else [(a.page, page_id(a.page))]
    else:
        starts = [(a.page or "root", page_id(a.page) if a.page else api.root)]
    for label, pid in starts:
        api.check_under_root(pid)  # reads stay under the roots too
        print(label)
        for line in tree_lines(api, pid, a.depth):
            print("  " + line)


def cmd_pull(a, api=None):
    api = api or make_api()[0]
    pid = page_id(a.page)
    api.check_under_root(pid)
    text = "\n".join(pull_lines(api, pid, a.ids)) + "\n"
    if a.o:
        Path(a.o).write_text(text, encoding="utf-8")
        print(f"{text.count(chr(10))} lines -> {a.o} ({api.calls} requests)")
    else:
        sys.stdout.write(text)


def find_media(blocks, media_dirs) -> tuple[list, dict]:
    """(media blocks, key -> local file); prints what is missing. A refs.json in a media folder
    (file reference -> file name) wins over names: it is how files downloaded from my Notion are matched."""
    refs: dict[str, Path] = {}
    for d in map(Path, media_dirs):
        if (d / "refs.json").is_file():
            refs.update({k: d / v for k, v in json.loads((d / "refs.json").read_text(encoding="utf-8")).items()})
    idx = media_index([Path(d) for d in media_dirs])
    media = [b for b in walk(blocks) if b.kind in MEDIA_KINDS]
    found = {}
    for b in media:
        if b.extra["ref"] in refs:
            b.extra["key"], found[b.extra["ref"]] = b.extra["ref"], refs[b.extra["ref"]]
            continue
        p, note = resolve(idx, b.extra["name"])
        b.extra["key"], found[b.extra["name"]] = b.extra["name"], p
        if note:
            print(f"  {'ok ' if p else '-- '}{b.extra['name']}  {note}")
    print(f"media: {len(media)}, found here: {sum(1 for b in media if found[b.extra['key']])}"
          f" ({sum(1 for b in media if b.extra['ref'] in refs)} by reference)")
    return media, found


def upload_media(api, media, found) -> dict[int, str]:
    """One upload per media block: a file used twice is sent twice."""
    with tempfile.TemporaryDirectory() as td:
        names = list(dict.fromkeys(b.extra["key"] for b in media if found.get(b.extra["key"])))
        dirs = [Path(td) / str(k) for k in range(len(names))]  # own folders: a.png and a.jpg can't collide
        for d in dirs:
            d.mkdir()
        with ThreadPoolExecutor(4) as ex:  # re-encoding is the slow part
            ready = dict(zip(names, ex.map(lambda x: prepare(found[x[0]], x[1]), zip(names, dirs))))
        for name, (f, _, note) in ready.items():
            if f is None:
                print(f"  not copied: {name} ({note})")
        send = [b for b in media if ready.get(b.extra["key"], (None,))[0]]
        with ThreadPoolExecutor(WORKERS) as ex:
            uploads = dict(zip(map(id, send), ex.map(lambda b: api.upload(*ready[b.extra["key"]][:2]), send)))
    print(f"uploaded {len(uploads)} files")
    return uploads


def expected(blocks, uploads, depth=0, out=None) -> list[str]:
    """The lines pull_lines must give for a copy of these blocks."""
    out = out if out is not None else []
    for b in blocks:
        o = api_block(b, uploads)
        line = block_text(o)
        if line:
            out.append("  " * depth + line.replace("\n", "\n" + "  " * depth))
        if b.kind == "table":
            out += ["  " * (depth + 1) + block_text(r) for r in o["table"]["children"]]
        else:
            expected(b.children, uploads, depth + 1, out)
    return out


def _same(s: str) -> str:
    """Notion rewrites links to its own pages; compare them by page id. Spaces at a line's end don't count."""
    s = re.sub(r"\((?:https://(?:www\.notion\.so|app\.notion\.com/p))?/([0-9a-f]{32})[^)]*\)", r"(\1)", s)
    s = re.sub(r"\((https?://[^/)]+)/\)", r"(\1)", s)
    return s.rstrip()


def verify(api, parent, blocks, uploads) -> int:
    want = [_same(x) for x in expected(blocks, uploads)]
    got = [_same(x) for x in pull_lines(api, parent)]
    bad = [(k, w, g) for k, (w, g) in enumerate(itertools.zip_longest(want, got, fillvalue="(nothing)")) if w != g]
    print(f"read back: {len(got)} lines, {len(want)} expected, {len(bad)} differ")
    for k, w, g in bad[:6]:
        print(f"  line {k}\n    source: {w[:200]}\n    copy:   {g[:200]}")
    return len(bad)


def cmd_post(a, api=None):
    month, day, warn = load_day(Path(a.day))
    dm = re.match(r"(\d{1,2})/\d{1,2}/(\d{4})", plain(day.segs))
    if dm:  # the month toggle follows the date (the lab book's h1 toggles can lag behind)
        month = MONTHS[int(dm.group(1)) - 1]
    if not month:
        raise SystemExit("no month: the day's title has no date and the file records none")
    print(f"day: {plain(day.segs)!r} under month {month!r}, {sum(1 for _ in walk([day]))} blocks")
    media, found = find_media([day], a.media_dir)
    for w in warn:
        print("warning:", w)
    if a.outline:
        print("\n".join(outline([day])))
    if not a.go and not a.fake:
        print("\nPlan only. Add --go to write.")
        return
    if api is None:
        api = FakeNotion() if a.fake else make_api()[0]
    days_page = days_target(api)
    print(f"bot: {api.request('GET', 'users/me').get('name')}")
    api.check_under_root(days_page)
    top = api.children(days_page)
    month_blk = next((b for b in top if b.get("type") == "heading_1" and heading_text(b) == month), None)
    if month_blk:
        month_id = norm(month_blk["id"])
        api.under_root.add(month_id)
    else:
        after = place([(MONTHS.index(heading_text(b)), b) for b in top
                       if b.get("type") == "heading_1" and heading_text(b) in MONTHS],
                      MONTHS.index(month) if month in MONTHS else 99, month)
        month_id = api.append(days_page, [api_block(Block("heading", inline(month), level=1, toggle=True), {})], after)[0]
        print(f"made the month toggle {month!r}")
    title = plain(day.segs)
    date = title.split()[0]
    there = [b for b in api.children(month_id) if b.get("type") == "heading_2"]
    old = [b for b in there if day_key(heading_text(b)) == day_key(title)]
    if old and not a.replace:
        raise SystemExit(f"{date} is already on the group page; use --replace to put a new copy in its place")
    after = norm(old[-1]["id"]) if old else place(
        [(day_key(heading_text(b)), b) for b in there if day_key(heading_text(b))], day_key(title), title)
    uploads = upload_media(api, media, found)
    day_id = api.append(month_id, [api_block(Block("heading", day.segs, level=2, toggle=True), {})], after)[0]
    append_tree(api, day_id, day.children, uploads)
    if verify(api, day_id, day.children, uploads):
        raise SystemExit("the copy differs from the source; " + ("the old copy was kept" if old else "look at it before going on"))
    for b in old:
        api.delete(b["id"])
        print(f"moved the old copy of {date} to the trash")
    print(f"posted {title!r}: {api.calls} requests")
    if isinstance(api, FakeNotion):
        print("(offline stand-in; nothing was sent)")
        print("\n".join(api.dump()[:a.show]))
    return api


INTRO = ("My lab notebook for the xenon microsphere experiment, with the AI at the bench. "
         "I keep it in my own Notion, and my AI scribe copies it here, so posts show the bot "
         "lucas-microsphere-publisher as their author. Changes made here do not go back to my copy.")


def day_key(title: str):
    """(year, month, day) from a day's title; 11/1/2026 and 11/01/2026 are the same day."""
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", title)
    return (int(m.group(3)), int(m.group(1)), int(m.group(2))) if m else None


def place(existing: list, key, what: str) -> str | None:
    """Where a new block goes: after the last one with an earlier key (None = nothing there yet)."""
    if not existing:
        return None
    earlier = [b for k, b in existing if k < key]
    if not earlier:  # the API can only insert after a block
        raise SystemExit(f"{what} would come first, before what is already there; post the older ones first")
    return norm(earlier[-1]["id"])


def days_target(api) -> str:
    if isinstance(api, FakeNotion):
        return api.R
    days = load_config()["days"]
    if not days:
        raise SystemExit("No page for the lab-book days yet: set days_page_id in group_notion.json "
                         "(a page under one of the roots, chosen with Lucas).")
    return days


def load_saved(path: Path) -> dict:
    """A page saved from the connector's fetch: id, title, icon, body, blocks, warnings, date."""
    d = json.loads(path.read_text(encoding="utf-8"))
    text = d["text"]
    icon = d.get("icon") or {}
    warn: list[str] = []
    body = text[text.index("<content>") + 9:text.rindex("</content>")]
    asof = re.search(r" as of (\S+?):\n", text)
    return {"id": page_id(d["url"]), "title": d["title"], "warn": warn,
            "icon": icon.get("emoji", "") if icon.get("type") == "emoji" else "",
            "blocks": parse(body.split("\n"), warn=warn)[0], "asof": asof.group(1)[:10] if asof else ""}


def cmd_page(a, api=None):
    src = load_saved(Path(a.saved))
    blocks = src["blocks"]
    print(f"page: {src['title']!r}, version of {src['asof']}, {sum(1 for _ in walk(blocks))} blocks")
    media, found = find_media(blocks, a.media_dir)
    for w in src["warn"]:
        print("warning:", w)
    for b in walk(blocks):
        if b.kind in ("subpage", "subdatabase"):
            print(f"  holds a {b.kind[3:]}: {plain(b.segs)!r}")
    expected(blocks, {id(b): "x" for b in media})  # every block can be made: stops here if one cannot
    if a.outline:
        print("\n".join(outline(blocks)))
    if not a.go:
        print("\nPlan only. Add --go to write.")
        return
    api = api or make_api()[0]
    to = LINKS.get(src["id"])
    if to:
        api.check_under_root(to)
        if api.children(to):
            raise SystemExit(f"already copied: https://www.notion.so/{to}")
    else:
        to = api.create_page(page_id(a.parent), src["title"], src["icon"])
        record_link(src["id"], to, src["title"])
    print(f"copy: https://www.notion.so/{to}")
    if a.stub:
        return to
    uploads = upload_media(api, media, found)
    append_page(api, to, blocks, uploads, load_subs(getattr(a, "sub", None) or []))
    print(f"{api.calls} requests")
    if verify(api, to, blocks, uploads):
        raise SystemExit("the copy differs from the source; look at it before going on")
    return to


def cmd_init(a):
    src = load_saved(Path(a.saved))
    head = list(itertools.takewhile(lambda b: b.kind != "heading", src["blocks"]))  # the lines above the first month
    head.insert(1 if head and plain(head[0].segs).startswith("Back to") else 0, Block("paragraph", inline(INTRO)))
    print(f"page: {src['title']!r} {src['icon']}")
    print("\n".join(outline(head)))
    if not a.go:
        print("\nPlan only. Add --go to write.")
        return
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    if (cfg.get("days_page_id") or "").strip():
        raise SystemExit("days_page_id is set already: the lab book's page exists")
    api = make_api()[0]
    to = api.create_page(page_id(a.parent), src["title"], src["icon"])
    cfg["days_page_id"] = to
    CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    record_link(src["id"], to, src["title"])
    append_tree(api, to, head, {})
    print(f"made https://www.notion.so/{to}")
    if verify(api, to, head, {}):
        raise SystemExit("the opening lines differ from the source")


class FakeNotion(Notion):
    """In-memory stand-in for the API, for offline tests. It holds a root page R and,
    as a trap, another person's page O; it checks every request against the API's
    limits (children per request, nesting, rich-text sizes)."""

    R, R2, O = "a" * 32, "c" * 32, "b" * 32  # two roots (like the two SIMPLE pages), someone else's page
    BOT, PERSON = "e" * 32, "f" * 32

    def __init__(self):
        super().__init__([self.R, self.R2], opener=self._handle)
        self.tree = {k: {"parent": ("workspace", None), "type": "page", "kids": [], "obj": {}, "by": self.PERSON}
                     for k in (self.R, self.R2, self.O)}
        self.uploaded = set()
        self.attached = set()

    def add_theirs(self, parent, obj) -> str:
        """A block made by a person (as on the group pages), for tests."""
        k = uuid.uuid4().hex
        kind = "block_id" if self.tree[parent]["type"] != "page" else "page_id"
        ntype = "page" if obj["type"] == "child_page" else obj["type"]
        self.tree[k] = {"parent": (kind, parent), "type": ntype, "kids": [], "obj": obj, "by": self.PERSON}
        self.tree[parent]["kids"].append(k)
        return k

    def request(self, method, path, body=None, data=None, ctype="application/json"):
        self.calls += 1
        return self._handle(method, path, body)

    def _check_rt(self, rt):
        assert len(rt) <= RICH_MAX, "rich text over 100 items"
        for r in rt:
            assert len(r["text"]["content"]) <= TEXT_MAX, "rich text item over 2000 characters"

    def _check_block(self, b, depth):
        assert depth <= 2, "nesting over two levels in one request"
        body = b[b["type"]]
        if "rich_text" in body:
            self._check_rt(body["rich_text"])
        if "caption" in body:
            self._check_rt(body["caption"])
        if b["type"] == "equation":
            assert 1 <= len(body["expression"]) <= 1000
        assert not b["type"].startswith("child_"), "sub-pages are not made by an append"
        if b["type"] in ("image", "video", "file", "pdf"):
            fid = body["file_upload"]["id"]
            assert fid in self.uploaded and fid not in self.attached, "file upload used twice or unknown"
            self.attached.add(fid)
        if b["type"] == "table":
            assert len(body["children"]) <= 100
            for row in body["children"]:
                assert len(row["table_row"]["cells"]) == body["table_width"]
                for c in row["table_row"]["cells"]:
                    self._check_rt(c)
        for c in body.get("children", []):
            if c["type"] != "table_row":
                self._check_block(c, depth + 1)

    def _handle(self, method, path, body):
        parts = path.split("?")[0].split("/")
        if path == "users/me":
            return {"id": self.BOT, "name": "offline stand-in", "type": "bot"}
        if parts[0] == "file_uploads":
            if len(parts) == 1:
                fid = uuid.uuid4().hex
                self.uploaded.add(fid)
                return {"id": fid, "status": "pending"}
            return {"status": "uploaded"}
        if method == "POST" and path == "databases":
            p, k = body["parent"]["page_id"], uuid.uuid4().hex
            assert sum("title" in c for c in body["properties"].values()) == 1, "a database has one title column"
            self.tree[k] = {"parent": ("page_id", p), "type": "database", "kids": [], "by": self.BOT, "columns": body["properties"],
                            "obj": {"type": "child_database", "child_database": {"title": body["title"][0]["text"]["content"]}}}
            self.tree[p]["kids"].append(k)
            return {"id": k}
        if method == "POST" and path == "pages" and "database_id" in body["parent"]:
            p, k = body["parent"]["database_id"], uuid.uuid4().hex
            for name, v in body["properties"].items():
                assert next(iter(v)) in self.tree[p]["columns"][name], f"wrong type for the column {name}"
            self.tree[k] = {"parent": ("database_id", p), "type": "page", "kids": [], "by": self.BOT, "obj": {}, "row": body["properties"]}
            return {"id": k}
        if method == "POST" and path == "pages":
            p = body["parent"]["page_id"]
            k = uuid.uuid4().hex
            title = body["properties"]["title"]["title"][0]["text"]["content"]
            self.tree[k] = {"parent": ("page_id", p), "type": "page", "kids": [], "by": self.BOT,
                            "obj": {"type": "child_page", "child_page": {"title": title}}}
            self.tree[p]["kids"].append(k)
            return {"id": k}
        bid = parts[1]
        node = self.tree[bid]
        if method == "GET" and len(parts) == 2:
            t, p = node["parent"]
            return {"id": bid, "type": node["type"], "created_by": {"object": "user", "id": node["by"]},
                    "parent": {"type": t, t: p} if p else {"type": t, "workspace": True}}
        if method == "GET":
            return {"results": [dict(self.tree[k]["obj"], id=k, has_children=bool(self.tree[k]["kids"]),
                                     created_by={"object": "user", "id": self.tree[k]["by"]})
                                for k in node["kids"]], "has_more": False}
        if method == "PATCH":
            kids = body["children"]
            assert 1 <= len(kids) <= 100, "children per request"
            out = []
            pos = node["kids"].index(body["after"]) + 1 if body.get("after") else len(node["kids"])
            for c in kids:
                self._check_block(c, 1)
                k = uuid.uuid4().hex
                kind = "block_id" if node["type"] != "page" else "page_id"
                obj = {"type": c["type"], c["type"]: c[c["type"]]}
                self.tree[k] = {"parent": (kind, bid), "type": c["type"], "kids": [], "obj": obj, "by": self.BOT}
                for row in c[c["type"]].get("children", []) if c["type"] == "table" else []:
                    r = uuid.uuid4().hex
                    self.tree[r] = {"parent": ("block_id", k), "type": "table_row", "kids": [], "obj": row, "by": self.BOT}
                    self.tree[k]["kids"].append(r)
                node["kids"].insert(pos, k)
                pos += 1
                out.append(dict(obj, id=k))
            if body.get("after"):  # like the real API: what follows the new blocks is listed too
                out += [dict(self.tree[k]["obj"], id=k) for k in node["kids"][pos:]]
            return {"results": out}
        if method == "DELETE":
            t, p = node["parent"]
            self.tree[p]["kids"].remove(bid)
            return {}
        raise AssertionError(f"unexpected {method} {path}")

    def dump(self, k=None, depth=0, out=None):
        out = out if out is not None else []
        for c in self.tree[k or self.R]["kids"]:
            o = self.tree[c]["obj"]
            text = heading_text(o) if o else ""
            if o.get("type") in ("image", "video"):
                text = "[file] " + "".join(r["text"]["content"] for r in o[o["type"]]["caption"])
            out.append(f"{'  ' * depth}{o.get('type')}: {text[:80]}")
            self.dump(c, depth + 1, out)
        return out


def cmd_selftest(a):
    sample = "\n".join([
        '<!-- month: December -->',
        '<toggle heading="h2">',
        '12/17/2026',
        '',
        'At a glance:',
        '',
        '- <b>Trap model:</b> ratio 1.49 \\± 0.04, see <mention url="https://app.notion.com/p/'
        '428f784aa31481d5b279fc13667e8415">Xenon trapping (11/28-)</mention>.',
        '  - nested 00\\:50-00\\:56 with <code>leak\\_table</code> and <code>D:\\xsphere-data\\_sync\\x</code>',
        '',
        '  <p>',
        '  A paragraph under the item.',
        '  </p>',
        '1. first',
        '2. second',
        '',
        '<toggle heading="h3">',
        'Topic',
        '',
        '<image source="notion-file-block://a/b?space_id=c&name=fig%201.png">',
        'Caption with a [link](https://example.org) and \\| pipe.',
        '</image>',
        '',
        '| A | B \\| C |',
        '| --- | --- |',
        '| 1 | <b>2</b> |',
        '',
        '> a quote',
        '<toggle heading="h4">',
        'Sub',
        '',
        'text ' + 'x' * 4500,
        '</toggle>',
        '</toggle>',
        '</toggle>',
    ])
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "day.txt"
        f.write_text(sample, encoding="utf-8")
        month, day, warn = load_day(f)
    assert month == "December" and not warn, (month, warn)
    assert plain(day.segs) == "12/17/2026"
    kinds = [b.kind for b in day.children]
    assert kinds == ["paragraph", "bullet", "number", "number", "heading"], kinds
    b1 = day.children[1]
    assert b1.segs[0]["bold"] and b1.segs[0]["text"] == "Trap model:"
    assert any(s["link"] and s["text"] == "Xenon trapping (11/28-)" for s in b1.segs)
    assert "±" in plain(b1.segs)
    nested = b1.children[0]
    assert plain(nested.segs) == "nested 00:50-00:56 with leak_table and D:\\xsphere-data\\_sync\\x", plain(nested.segs)
    assert [c.kind for c in b1.children] == ["bullet", "paragraph"], b1.children
    topic = day.children[4]
    img, table, quote, sub = topic.children
    assert img.kind == "image" and img.extra["name"] == "fig 1.png"
    assert plain(img.segs) == "Caption with a link and | pipe."
    assert table.extra["header"] and len(table.extra["rows"]) == 2
    assert plain(table.extra["rows"][0][1]) == "B | C"
    j = api_block(sub, {})
    assert j["type"] == "toggle" and j["toggle"]["rich_text"][0]["annotations"]["bold"]
    para = api_block(sub.children[0], {})
    assert len(para["paragraph"]["rich_text"]) == 3 and all(
        len(r["text"]["content"]) <= TEXT_MAX for r in para["paragraph"]["rich_text"])
    assert api_block(img, {})["type"] == "paragraph"  # media not found -> a note, not a broken block
    assert api_block(img, {id(img): "u1"})["image"]["file_upload"]["id"] == "u1"
    assert api_block(table, {})["table"]["table_width"] == 2

    # the guard, with a fake API: root R; R > M > D is ours; X sits under another page O
    R, M, D, X, O = ("1" * 32, "2" * 32, "3" * 32, "4" * 32, "5" * 32)
    parents = {M: ("page_id", R), D: ("block_id", M), X: ("page_id", O), O: ("workspace", None)}
    log = []

    def fake(method, path, body):
        log.append((method, path))
        if path == "users/me":
            return {"id": "9" * 32, "type": "bot"}
        if method == "GET" and path.startswith("blocks/") and "/children" not in path:
            k = path.split("/")[1]
            t, p = parents[k]
            return {"parent": {"type": t, t: p} if p else {"type": t, "workspace": True},
                    "created_by": {"object": "user", "id": "8" * 32}}  # all made by a person
        if method == "PATCH":
            return {"results": [{"id": uuid.uuid4().hex, "type": c["type"]} for c in body["children"]]}
        return {}

    api = Notion(R, opener=fake)
    ids = api.append(D, [{"type": "paragraph", "paragraph": {"rich_text": []}}])
    assert ids[0] in api.under_root and D in api.under_root
    for bad in (lambda: api.append(X, [{"type": "divider", "divider": {}}]),
                lambda: api.delete(R), lambda: api.delete(O),
                lambda: api.append(D, [{"type": "divider", "divider": {}}], after=X)):
        try:
            bad()
        except Refused:
            pass
        else:
            raise AssertionError("a write outside the root was not refused")
    assert not any(m in ("PATCH", "DELETE") and (X in p or O in p) for m, p in log), log
    try:  # D is under the root but a person made it: never deleted
        api.delete(D)
        raise AssertionError("someone else's block was deleted")
    except Refused:
        pass
    api.delete(ids[0])  # the bot's own block: allowed
    assert ("DELETE", f"blocks/{ids[0]}") in log and ("DELETE", f"blocks/{D}") not in log

    # page ids from links
    pid = "1a2b3c4d" * 4
    for s in (pid, f"https://www.notion.so/moorelab/Cafe-{pid}?pvs=4", f"https://app.notion.com/p/{pid}",
              "1a2b3c4d-1a2b-3c4d-1a2b-3c4d1a2b3c4d"):
        assert page_id(s) == pid, (s, page_id(s))

    # end to end on the stand-in: post, refuse a second post, replace in a later run
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "day.txt"
        f.write_text(sample, encoding="utf-8")
        args = argparse.Namespace(day=str(f), media_dir=[], replace=False, outline=False, go=True,
                                  fake=True, show=0)
        out = io.StringIO()
        real, sys.stdout = sys.stdout, out
        try:
            fk = cmd_post(args, FakeNotion())
            try:
                cmd_post(args, fk)
                raise AssertionError("a second post of the same day was not refused")
            except SystemExit:
                pass
            fk.mine.clear()  # as in a new run: the old copy is known as the bot's only by created_by
            args.replace = True
            cmd_post(args, fk)
        finally:
            sys.stdout = real
    months = fk.tree[fk.R]["kids"]
    assert len(months) == 1 and heading_text(fk.tree[months[0]]["obj"]) == "December"
    days = fk.tree[months[0]]["kids"]
    assert len(days) == 1 and heading_text(fk.tree[days[0]]["obj"]) == "12/17/2026"
    assert not fk.tree[fk.O]["kids"], "the other page was touched"

    # the second root, people's pages on it, reading, and deletes of their blocks
    sub = fk.add_theirs(fk.R2, {"type": "child_page", "child_page": {"title": "Hardware and Optics"}})
    para = fk.add_theirs(sub, {"type": "paragraph", "paragraph": {"rich_text": [
        {"type": "text", "text": {"content": "Laser: "}, "plain_text": "Laser: "},
        {"type": "text", "text": {"content": "manual", "link": {"url": "https://example.org"}},
         "plain_text": "manual", "href": "https://example.org"}]}})
    tog = fk.add_theirs(fk.R2, {"type": "toggle", "toggle": {"rich_text": [{"plain_text": "Old"}]}})
    fk.add_theirs(tog, {"type": "child_page", "child_page": {"title": "Inside a toggle"}})
    lines = tree_lines(fk, fk.R2, 3)
    inner = fk.tree[tog]["kids"][0]
    assert lines == [f"[page] Hardware and Optics  ({sub})", f"[page] Inside a toggle  ({inner})"], lines
    assert pull_lines(fk, sub) == ["Laser: [manual](https://example.org)"]
    assert any(line.startswith("# December  (toggle)") for line in pull_lines(fk, fk.R))
    fk.append(sub, [{"type": "divider", "divider": {}}])  # adding to a person's page under a root: allowed
    for bad in (lambda: fk.delete(para), lambda: fk.delete(sub), lambda: fk.delete(fk.R2),
                lambda: fk.append(fk.O, [{"type": "divider", "divider": {}}])):
        try:
            bad()
            raise AssertionError("refusal missing")
        except Refused:
            pass
    try:
        pull_args = argparse.Namespace(page=fk.O, o=None, ids=False)
        cmd_pull(pull_args, fk)
        raise AssertionError("a read outside the roots was not refused")
    except Refused:
        pass
    assert para in fk.tree and sub in fk.tree

    # a whole page: callout, equation, tables, files, lists in tags, headings, sub-pages, links to copies
    me, other = "1" * 32, "2" * 32
    LINKS.clear()
    LINKS[other] = "7" * 32
    page = "\n".join([
        '<page url="x">', '<content>', '<callout icon="X" color="gray_bg">', '<b>At a glance.</b> One.', '',
        '- <b>first</b> point', '- second', '</callout>', '', '# Big', '### Small <i>slanted</i> <s>gone</s>',
        '$$', r'\frac{a}{b}=1', '$$', '<toggle heading="h2"></toggle>', '<ul>', '<li>', 'item one', '</li>',
        '<li>', '<b>item two. </b>more', '</li>', '</ul>', '<p />',
        '<table header-row="true">', '<tr>', '<td>**a**</td>', '<td>b</td>', '</tr>', '<tr>', '<td>1</td>', '</tr>', '</table>',
        '<file source="notion-file-block://a/b?name=data.csv">', 'data.csv', '</file>',
        '<image source="notion-file-block://a/b?name=fig.png">', 'Fig', '</image>',
        f'See <mention url="https://app.notion.com/p/{other}">copied</mention>, [mine](/{me}?pvs=25), '
        '[web](https://example.org/a).',
        f'<page url="https://app.notion.com/p/{other}">', 'Sub', '</page>', '</content>', '</page>'])
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "p.json"
        f.write_text(json.dumps({"title": "A page", "url": f"https://app.notion.com/p/{me}?pvs=204", "icon": None,
                                 "text": "fetch as of 2026-12-01T00:00:00.000Z:\n" + page}), encoding="utf-8")
        got = load_saved(f)
        assert got["id"] == me and got["asof"] == "2026-12-01" and not got["warn"], got
        kinds = [b.kind for b in got["blocks"]]
        assert kinds == ["callout", "heading", "heading", "equation", "bullet", "bullet", "table", "file", "image",
                         "paragraph", "subpage"], kinds
        call = got["blocks"][0]
        assert plain(call.segs) == "At a glance. One." and [c.kind for c in call.children] == ["bullet", "bullet"]
        links = [r["text"].get("link", {}).get("url") for r in api_block(got["blocks"][9], {})["paragraph"]["rich_text"]]
        assert [x for x in links if x] == ["https://www.notion.so/" + "7" * 32, "https://example.org/a"], links
        global MAP
        real_map, MAP = MAP, Path(td) / "map.json"
        (Path(td) / "data.csv").write_text("a,b\n", encoding="utf-8")
        args = argparse.Namespace(saved=str(f), parent=sub, media_dir=[td], outline=False, stub=True, go=True)
        real, sys.stdout = sys.stdout, io.StringIO()
        try:
            to = cmd_page(args, fk)  # the empty page first, then its content
            assert not fk.children(to) and json.loads(MAP.read_text(encoding="utf-8"))["pages"][me]["to"] == to
            args.stub = False
            assert cmd_page(args, fk) == to
            try:
                cmd_page(args, fk)
                raise AssertionError("a second copy of the page was not refused")
            except SystemExit:
                pass
            args.parent = fk.O
            LINKS.pop(me)
            try:
                cmd_page(args, fk)
                raise AssertionError("a page outside the roots was not refused")
            except Refused:
                pass
            # two files called image.png, a sub-page and a database, each at its place
            new, dbid, rowid = "3" * 32, "4" * 32, "5" * 32
            (Path(td) / "one.csv").write_text("1\n", encoding="utf-8")
            (Path(td) / "two.csv").write_text("22\n", encoding="utf-8")
            (Path(td) / "refs.json").write_text(json.dumps({"q/1": "one.csv", "q/2": "two.csv"}), encoding="utf-8")
            s1, s2, s3 = (Path(td) / f"s{k}.json" for k in (1, 2, 3))
            wrap = "fetch as of 2026-12-01T00:00:00.000Z:\n<content>\n{}\n</content>"
            s1.write_text(json.dumps({"title": "Parent", "url": f"https://app.notion.com/p/{'6' * 32}", "icon": None, "text": wrap.format(
                "\n".join(['<file source="notion-file-block://q/1?name=image.csv" />', '<file source="notion-file-block://q/2?name=image.csv" />',
                           f'<page url="https://app.notion.com/p/{new}">', "Child", "</page>", "between", "",
                           f'<database url="https://app.notion.com/p/{dbid}" inline="true">', "Parts", "</database>", "after"]))}), encoding="utf-8")
            s2.write_text(json.dumps({"title": "Child", "url": f"https://app.notion.com/p/{new}", "icon": None,
                                      "text": wrap.format("inside")}), encoding="utf-8")
            s3.write_text(json.dumps({"id": dbid, "title": "Parts", "inline": True, "rows": [
                {"id": rowid, "title": "Clamp", "values": {"Part": "Clamp", "Folder": r"C:\\x\_y", "Status": "Open", "When": "2026-10-31"}}],
                "columns": {"Part": {"title": {}}, "Folder": {"rich_text": {}}, "Status": {"select": {"options": [{"name": "Open"}]}},
                            "When": {"date": {}}}}), encoding="utf-8")
            args2 = argparse.Namespace(saved=str(s1), parent=sub, media_dir=[td], outline=False, stub=False, go=True, sub=[str(s2), str(s3)])
            p1 = cmd_page(args2, fk)
            assert [fk.tree[k]["obj"]["type"] for k in fk.tree[p1]["kids"]] == [
                "file", "file", "child_page", "paragraph", "child_database", "paragraph"]
            assert LINKS[new] == fk.tree[p1]["kids"][2] and LINKS[dbid] == fk.tree[p1]["kids"][4]
            row = fk.tree[LINKS[rowid]]
            assert row["parent"][1] == LINKS[dbid] and row["row"]["Folder"]["rich_text"][0]["text"]["content"] == r"C:\x_y"
            m, fnd = find_media(load_saved(s1)["blocks"], [td])
            assert [fnd[b.extra["key"]].name for b in m] == ["one.csv", "two.csv"], "files of one name were mixed up"
            LINKS.pop(new)  # the same sub-page inside a toggle: made before it, and the toggle links to it
            s4 = Path(td) / "s4.json"
            s4.write_text(json.dumps({"title": "Notes", "url": f"https://app.notion.com/p/{'8' * 32}", "icon": None, "text": wrap.format(
                "\n".join(["top", "<toggle>", "March", "", f'<page url="https://app.notion.com/p/{new}">', "Child", "</page>", "</toggle>"]))}),
                encoding="utf-8")
            args2.saved = str(s4)
            p2 = cmd_page(args2, fk)
            assert [fk.tree[k]["obj"]["type"] for k in fk.tree[p2]["kids"]] == ["paragraph", "child_page", "toggle"]
            assert pull_lines(fk, p2)[-1] == f"  Sub-page: [Child](https://www.notion.so/{LINKS[new]})", pull_lines(fk, p2)
            args2.saved = str(s2)
            assert cmd_page(args2, fk) == LINKS[new] and pull_lines(fk, LINKS[new]) == ["inside"]
            fk.tree[fk.tree[to]["kids"][1]]["obj"]["heading_1"]["rich_text"][0]["text"]["content"] = "Bug"
            assert verify(fk, to, got["blocks"], {}) > 0, "a changed copy was not noticed"
        finally:
            sys.stdout, MAP = real, real_map
            LINKS.clear()
    assert not fk.tree[fk.O]["kids"]

    # a block put in before others: only the new one counts as ours
    k1, k2 = (fk.append(sub, [api_block(Block("heading", inline(x), level=1, toggle=True), {})])[0] for x in ("October", "Data"))
    new = fk.append(sub, [api_block(Block("heading", inline("November"), level=1, toggle=True), {})], k1)
    assert len(new) == 1 and fk.tree[sub]["kids"][-3:] == [k1, new[0], k2]

    # dates: days go in order, and the same day is recognised with or without a leading zero
    assert day_key("11/1/2026") == day_key("11/01/2026 - x") == (2026, 11, 1) and day_key("Notes") is None
    a1, a3 = {"id": "1" * 32}, {"id": "3" * 32}
    assert place([(1, a1), (3, a3)], 2, "x") == "1" * 32 and place([], 2, "x") is None
    assert place([(1, a1)], 2, "x") == "1" * 32  # not at the page's end: sub-pages can follow the last month
    try:
        place([(1, a1)], 0, "x")
        raise AssertionError("a day before the first one must be refused")
    except SystemExit:
        pass
    print("selftest passed")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    p = sub.add_parser("tree")
    p.add_argument("page", nargs="?", help="a page link or id (default: every root)")
    p.add_argument("--depth", type=int, default=2)
    p.set_defaults(fn=cmd_tree)
    p = sub.add_parser("pull")
    p.add_argument("page", help="a page link or id under a root")
    p.add_argument("-o")
    p.add_argument("--ids", action="store_true", help="show each block's id")
    p.set_defaults(fn=cmd_pull)
    p = sub.add_parser("extract")
    p.add_argument("lab")
    p.add_argument("day")
    p.add_argument("-o")
    p.set_defaults(fn=cmd_extract)
    p = sub.add_parser("post")
    p.add_argument("day")
    p.add_argument("--media-dir", action="append", default=[])
    p.add_argument("--replace", action="store_true")
    p.add_argument("--outline", action="store_true")
    p.add_argument("--go", action="store_true")
    p.add_argument("--fake", action="store_true", help="run against the offline stand-in (no network)")
    p.add_argument("--show", type=int, default=40, help="with --fake: lines of the result to print")
    p.set_defaults(fn=cmd_post)
    p = sub.add_parser("init")
    p.add_argument("saved", help="the lab book's saved fetch (JSON)")
    p.add_argument("--parent", required=True)
    p.add_argument("--go", action="store_true")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("page")
    p.add_argument("saved", help="the page's saved fetch (JSON)")
    p.add_argument("--parent", required=True, help="the page under a root that gets the new sub-page")
    p.add_argument("--media-dir", action="append", default=[])
    p.add_argument("--sub", action="append", default=[], help="a saved sub-page or database to make at its place in the page")
    p.add_argument("--outline", action="store_true")
    p.add_argument("--stub", action="store_true", help="only make the empty page")
    p.add_argument("--go", action="store_true")
    p.set_defaults(fn=cmd_page)
    a = ap.parse_args()
    if a.cmd != "selftest":
        load_links()
    try:
        a.fn(a)
    except Refused as e:
        raise SystemExit(f"REFUSED: {e}")


if __name__ == "__main__":
    main()
