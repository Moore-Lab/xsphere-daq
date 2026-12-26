"""Collect files downloaded from my own Notion into a --media-dir for group_notion.py.

The connector's notion-get-file-content (one notion-file-block:// reference per call)
saves each picture in this session's tool-results folder and names the saved file in
its answer. This script reads those answers in the session's transcript and its
helpers', copies the pictures to OUT under readable names, and writes OUT/refs.json
({file reference -> file name}), which group_notion.py uses before any file name.

  python -I docs/ai-handoff/scribe/tools/notion_originals.py list SAVED.json|LAB.txt... > refs.txt
  python -I docs/ai-handoff/scribe/tools/notion_originals.py collect SESSION_ID OUT

list prints the picture references of saved pages, one per line, for the fetching
helpers (about 40 references each; use a small model, all it does is call the tool).
Nothing here reads or writes Notion.
"""
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import group_notion as g  # noqa: E402

REF = re.compile(r'notion-file-block://[^"\s]+')


def cmd_list(files):
    seen = {}
    for f in files:
        t = Path(f).read_text(encoding="utf-8")
        for m in REF.finditer(json.loads(t)["text"] if f.endswith(".json") else t):
            if m.group(0).lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):
                seen[m.group(0)] = 1
    print("\n".join(seen))


def cmd_collect(session, out):
    from PIL import Image
    base = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(g.REPO))
    asked, got = {}, {}
    for f in [base / f"{session}.jsonl", *(base / session / "subagents").glob("*.jsonl")]:
        for line in f.open(encoding="utf-8"):
            if "notion-file-block" not in line and "-blob-" not in line:
                continue
            c = (json.loads(line).get("message") or {}).get("content")
            for x in c if isinstance(c, list) else []:
                if x.get("type") == "tool_use" and x["name"].endswith("notion-get-file-content"):
                    asked[x["id"]] = x["input"].get("file", "")
                elif x.get("type") == "tool_result" and x["tool_use_id"] in asked:
                    text = x["content"] if isinstance(x["content"], str) else " ".join(y.get("text", "") for y in x["content"])
                    m = re.search(r"tool-results[\\/](\S*?-blob-[\w.-]+)", text)
                    if m:
                        got[asked[x["tool_use_id"]]] = base / session / "tool-results" / m.group(1)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    known = out / "refs.json"
    refs = json.loads(known.read_text(encoding="utf-8")) if known.is_file() else {}
    n = 0
    for ref, p in got.items():
        key = g.media_ref(ref)
        if key in refs or not p.is_file():
            continue
        with Image.open(p) as im:  # the saved name always says .png: take the type from the file
            ext = {"PNG": ".png", "JPEG": ".jpg", "GIF": ".gif", "WEBP": ".webp"}[im.format]
        name = f"{key[-12:]}_{re.sub(r'[^A-Za-z0-9._-]', '_', Path(g.media_name(ref)).stem)}{ext}"
        shutil.copyfile(p, out / name)
        refs[key] = name
        n += 1
    known.write_text(json.dumps(refs, indent=0) + "\n", encoding="utf-8")
    print(f"{n} new files, {len(refs)} in {known}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 2 and sys.argv[1] == "list":
        cmd_list(sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == "collect":
        cmd_collect(*sys.argv[2:])
    else:
        sys.exit(__doc__)
