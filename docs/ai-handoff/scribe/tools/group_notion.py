"""Read and write Lucas's pages in the group ("Moore Lab") Notion.

The pages: SIMPLE/Xenon Microsphere Pages and SIMPLE/Microsphere Pages (Lucas,
12/21), listed as "roots" in group_notion.json. The script talks to the REST API
as the group's integration bot (lab-notebook-publisher), which reaches only the
pages Dave has connected to it. The lab book stays in Lucas Darroch's Space and
is written through the Notion connector as before; finished days are copied
from it. Setup: docs/ai-handoff/scribe/notion.md, section "Group Notion copy".

SAFETY
- The token is SHARED: it also reaches other people's notebooks. Every write
  (append, delete) and every read is checked first: its target must be one of
  the roots or lie under one (walked up through the parents). Anything else is
  refused, and the run stops.
- Other people edit these pages. The script only ADDS blocks, and it deletes
  only blocks the bot itself created (an old copy of a day under --replace).
  It never edits or deletes anyone else's block.
- The token is read from ~/.config/notion/token.toml when a request is made and
  is never printed, logged or copied. Never put it in this repo.
- Nothing is written without --go. Without it, post/init only show the plan.

Commands (run from the repo root; Git Bash or PowerShell):
  python -I docs/ai-handoff/scribe/tools/group_notion.py selftest
  python -I docs/ai-handoff/scribe/tools/group_notion.py check
  python -I docs/ai-handoff/scribe/tools/group_notion.py tree [PAGE] [--depth N]
  python -I docs/ai-handoff/scribe/tools/group_notion.py pull PAGE [-o page.txt] [--ids]
  python -I docs/ai-handoff/scribe/tools/group_notion.py extract LAB.txt 12/17/2026 -o day.txt
  python -I docs/ai-handoff/scribe/tools/group_notion.py post day.txt [--media-dir DIR]... [--replace] [--go]
  python -I docs/ai-handoff/scribe/tools/group_notion.py init [--go]

check prints the bot and each root's title. tree lists the sub-pages under a
page (default: every root). pull prints a page's text, toggles opened, without
going into its sub-pages. All three only read.

LAB.txt is the lab book as the connector's fetch returns it (saved with xt.py).
extract cuts one day (its h2 toggle) and records its month (the h1 toggle above).
post puts the day under a month toggle of the same name on the days page
(days_page_id in group_notion.json, which must lie under a root), creating that
toggle if needed. A day already there is refused unless --replace, which puts
the new copy right after the old one and then moves the old one to the trash
(recoverable in Notion for 30 days).
"""
from __future__ import annotations

import argparse
import io
import json
import mimetypes
import os
import re
import sys
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]  # tools -> scribe -> ai-handoff -> docs -> repo
CONFIG = HERE.parent / "group_notion.json"
TOKEN_FILE = Path.home() / ".config" / "notion" / "token.toml"
API = "https://api.notion.com/v1/"
NOTION_VERSION = "2022-06-28"  # what Clarke's publisher uses; newer versions change databases
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4")
IMAGE_MAX = 500_000  # bytes; re-encode larger images (Clarke keeps them under 500 kB)
VIDEO_MAX = 5 * 1024 * 1024
TEXT_MAX = 2000  # characters in one rich-text item
RICH_MAX = 100  # items in one rich-text array
BATCH = 50  # blocks per append request (limit 100)
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")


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
    r"<b>|</b>|<code>|</code>|<mention[^>]*?url=\"([^\"]*)\"[^>]*>|</mention[a-z\-]*>|<mention[^>]*/>"
    r"|\[([^\]\n]*)\]\((https?://[^)\s]+)\)"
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
    bold = code = False
    keep = False  # code span with a Windows path: no unescaping
    link = None
    pos = 0

    def add(text, lk=None, raw_text=False):
        if not text:
            return
        t = text if (raw_text or keep) else unescape(text)
        seg = {"text": t, "bold": bold, "code": code, "link": lk if lk else link}
        if segs and all(segs[-1][k] == seg[k] for k in ("bold", "code", "link")):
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
            if s.get("link"):
                item["text"]["link"] = {"url": s["link"]}
            ann = {}
            if s.get("bold"):
                ann["bold"] = True
            if s.get("code"):
                ann["code"] = True
            if s.get("italic"):
                ann["italic"] = True
            if ann:
                item["annotations"] = ann
            out.append(item)
    if len(out) > RICH_MAX:  # rare: fold the tail into one plain item
        tail = "".join(i["text"]["content"] for i in out[RICH_MAX - 1:])
        out = out[:RICH_MAX - 1] + [{"type": "text", "text": {"content": tail[:TEXT_MAX]}}]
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
_MEDIA = re.compile(r"^\s*<(image|video) source=\"([^\"]*)\"\s*(/?)>(.*)$")


def media_name(source: str) -> str:
    q = urllib.parse.urlparse(source).query
    name = urllib.parse.parse_qs(q).get("name", [""])[0]
    return name or Path(urllib.parse.urlparse(source).path).name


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
                             name=media_name(src)))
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
        elif s in ("<p>", "</p>"):
            pass
        else:
            if s.startswith("<") and not re.match(r"<(b|code|mention)", s):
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
            if s not in ("<p>", "</p>"):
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
def media_index(extra_dirs: list[Path]) -> dict[str, list[Path]]:
    """Name -> paths. Order of preference: --media-dir, runs/labbook_20261101, rest of runs/.
    Links and junctions are never followed (runs/obs points at the D: data drive)."""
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
            elif e.name.lower().endswith(MEDIA_EXT):
                p = Path(e.path).resolve()
                if p not in seen:
                    seen.add(p)
                    idx.setdefault(e.name, []).append(p)

    for d in extra_dirs + [REPO / "runs" / "labbook_20261101", REPO / "runs"]:
        if d.is_dir():
            walk(d)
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
    if ext == ".mp4":
        if path.stat().st_size > VIDEO_MAX:
            return None, "", f"video over {VIDEO_MAX // 1048576} MiB, not copied"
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
        f = min(1.0, 2000 / max(w, h))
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
            wait = 0.34 - (time.time() - self._last)  # about 3 requests per second
            if wait > 0:
                time.sleep(wait)
            self._last = time.time()
            self.calls += 1
            req = urllib.request.Request(API + path, data=data, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code == 429 or e.code >= 500:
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
        if len(got) != len(children) or any(g.get("type") != c.get("type") for g, c in zip(got, children)):
            raise RuntimeError("append: the reply does not list exactly the new blocks; stopped")
        ids = [norm(g["id"]) for g in got]
        self.under_root.update(ids)
        self.mine.update(ids)
        return ids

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
        # the API has no fourth heading level: a toggle with a bold title
        bold = [dict(s, bold=True) for s in b.segs]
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
    if b.kind == "table":
        rows = b.extra["rows"]
        return {"type": "table", "table": {
            "table_width": len(rows[0]), "has_column_header": b.extra["header"], "has_row_header": False,
            "children": [{"type": "table_row", "table_row": {"cells": [rich_text(c) for c in r]}} for r in rows]}}
    if b.kind in ("image", "video"):
        fid = uploads.get(id(b))
        if fid:
            return {"type": b.kind, b.kind: {"type": "file_upload", "file_upload": {"id": fid}, "caption": rt}}
        note = [{"text": f"[{b.kind} not copied: {b.extra['name']}] ", "italic": True,
                 "bold": False, "code": False, "link": None}]
        return {"type": "paragraph", "paragraph": {"rich_text": rich_text(note + b.segs)}}
    return {"type": "paragraph", "paragraph": {"rich_text": rt}}


def append_tree(api: Notion, parent: str, blocks: list[Block], uploads, after: str | None = None) -> list[str]:
    ids_all = []
    for k in range(0, len(blocks), BATCH):
        chunk = blocks[k:k + BATCH]
        ids = api.append(parent, [api_block(b, uploads) for b in chunk], after)
        if after:
            after = ids[-1]
        for b, bid in zip(chunk, ids):
            if b.children and b.kind != "table":
                append_tree(api, bid, b.children, uploads)
        ids_all += ids
    return ids_all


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


def pull_lines(api: "Notion", block_id: str, ids: bool = False, depth: int = 0, out=None) -> list[str]:
    """A page's text, toggles and lists opened, without going into sub-pages."""
    out = out if out is not None else []
    for b in api.children(block_id):
        line = block_text(b)
        if line or ids:
            tag = f"  <{norm(b['id'])}>" if ids else ""
            out.append("  " * depth + line.replace("\n", "\n" + "  " * depth) + tag)
        if b.get("has_children") and b.get("type") not in ("child_page", "child_database"):
            pull_lines(api, b["id"], ids, depth + 1, out)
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


def cmd_post(a, api=None):
    month, day, warn = load_day(Path(a.day))
    dm = re.match(r"(\d{1,2})/\d{1,2}/(\d{4})", plain(day.segs))
    if dm:  # the month toggle follows the date (the lab book's h1 toggles can lag behind)
        month = MONTHS[int(dm.group(1)) - 1]
    if not month:
        raise SystemExit("no month: the day's title has no date and the file records none")
    idx = media_index([Path(d) for d in a.media_dir])
    media = [b for b in walk([day]) if b.kind in ("image", "video")]
    found = {}
    print(f"day: {plain(day.segs)!r} under month {month!r}")
    print(f"blocks: {sum(1 for _ in walk([day]))}, media: {len(media)}")
    for b in media:
        p, note = resolve(idx, b.extra["name"])
        found[b.extra["name"]] = p
        print(f"  {'ok ' if p else '-- '}{b.extra['name']}  {p.relative_to(REPO) if p and p.is_relative_to(REPO) else p or ''}  {note}")
    for w in warn:
        print("warning:", w)
    if a.outline or not a.go:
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
        month_id = api.append(days_page, [api_block(Block("heading", inline(month), level=1, toggle=True), {})])[0]
        print(f"made the month toggle {month!r}")
    title = plain(day.segs)
    date = title.split()[0]
    old = [b for b in api.children(month_id)
           if b.get("type") == "heading_2" and heading_text(b).split()[:1] == [date]]
    if old and not a.replace:
        raise SystemExit(f"{date} is already on the group page; use --replace to put a new copy in its place")
    uploads = {}  # one upload per media block: a file used twice is sent twice
    with tempfile.TemporaryDirectory() as td:
        ready = {}
        for b in media:
            name = b.extra["name"]
            if not found.get(name):
                continue
            if name not in ready:
                ready[name] = prepare(found[name], Path(td))
            f, ctype, note = ready[name]
            if f is None:
                print(f"  not copied: {name} ({note})")
                continue
            uploads[id(b)] = api.upload(f, ctype)
            print(f"  uploaded {name}{' (' + note + ')' if note else ''}")
    after = norm(old[-1]["id"]) if old else None
    day_id = api.append(month_id, [api_block(Block("heading", day.segs, level=2, toggle=True), {})], after)[0]
    append_tree(api, day_id, day.children, uploads)
    for b in old:
        api.delete(b["id"])
        print(f"moved the old copy of {date} to the trash")
    print(f"posted {title!r}: {api.calls} requests")
    if isinstance(api, FakeNotion):
        print("(offline stand-in; nothing was sent)")
        print("\n".join(api.dump()[:a.show]))
    return api


INTRO = ("My lab notebook for the xenon microsphere experiment, with the AI at the bench. "
         "It is copied from my own Notion by my AI scribe, so posts show the bot "
         "lab-notebook-publisher as their author.")


def days_target(api) -> str:
    if isinstance(api, FakeNotion):
        return api.R
    days = load_config()["days"]
    if not days:
        raise SystemExit("No page for the lab-book days yet: set days_page_id in group_notion.json "
                         "(a page under one of the roots, chosen with Lucas).")
    return days


def cmd_init(a):
    print("intro paragraph:", INTRO)
    if not a.go:
        print("Plan only. Add --go to write.")
        return
    api = make_api()[0]
    days_page = days_target(api)
    if api.children(days_page) and not a.force:
        raise SystemExit("the days page is not empty; add --force to put the intro at its end anyway")
    api.append(days_page, [api_block(Block("paragraph", inline(INTRO)), {})])
    print("intro written")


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
        if b["type"] in ("image", "video"):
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
            return {"id": self.BOT, "name": "lab-notebook-publisher (offline stand-in)", "type": "bot"}
        if parts[0] == "file_uploads":
            if len(parts) == 1:
                fid = uuid.uuid4().hex
                self.uploaded.add(fid)
                return {"id": fid, "status": "pending"}
            return {"status": "uploaded"}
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
                node["kids"].insert(pos, k)
                pos += 1
                out.append({"id": k, "type": c["type"]})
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
    p.add_argument("--go", action="store_true")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_init)
    a = ap.parse_args()
    try:
        a.fn(a)
    except Refused as e:
        raise SystemExit(f"REFUSED: {e}")


if __name__ == "__main__":
    main()
