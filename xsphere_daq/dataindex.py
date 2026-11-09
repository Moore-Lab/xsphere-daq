"""The data catalog and the sphere register: what data covers a given moment (2026-11-08).

Lucas (11-08): "We should have some sort of index so you and I can later look up data. All spheres should get
some index." The key question is: something interesting happened at 18:46:10 -- which videos, timelapses, scope
files and slow-control logs cover that moment, and which sphere was in the trap?

Everything it writes goes into ``<root>\\index\\`` (root: $XSPHERE_DATA_ROOT, else D:\\xsphere-data):

    catalog.sqlite   one row per dataset (table ``datasets``), scope files (``parts``), camera roles seen
                     (``role_obs``), the events timeline (``events``) and a copy of the register (``spheres``)
    catalog.csv      the datasets table, for people and spreadsheets
    events.csv       the timeline: every journal entry (notes, bursts, watches, arms) plus events_manual.csv
    spheres.csv      THE SPHERE REGISTER, edited by hand: the source of truth. build never rewrites it (it only
                     creates an empty one with the header if it is missing); the catalog links datasets to
                     spheres by time overlap.

It reads, never writes: ``<root>\\camera\\{recordings,captures,archive,legacy}``, ``<root>\\scope\\recordings``,
``<root>\\daq-recordings``, ``<root>\\imported`` and the repo's ``runs\\`` (slow-control and analysis logs, the
bench captures in ``runs\\obs``, the AI's ``journal.jsonl``).

A dataset is one recording bundle (video + .json + _timestamps.npy + _hwclock.npz), one timelapse folder per
camera, one snapshot, one always-on archive camera-day, one scope run folder, one log/CSV from runs\\, one bench
capture, or (for old and imported material) one folder. Times come from the most authoritative source there is,
and ``time_source`` says which: per-frame timestamps (_timestamps.npy, anchored at the sidecar's start_unix),
h5 attrs (scope: Time is when a file was written, i.e. the END of its capture), frames.csv, file names (local
time), log lines, and file modification times last.

Rebuildable and incremental: a dataset whose files have the same paths, sizes and mtimes as last time is not
re-read; datasets whose files have gone are dropped. ``build --full`` re-reads everything.

Usage:

    python -m xsphere_daq.dataindex build [--full]
    python -m xsphere_daq.dataindex at "2026-11-05 18:46:10"
    python -m xsphere_daq.dataindex find --from "2026-11-05 18:00" --to "2026-11-05 19:00" [--kind recording]
                                         [--camera closeup] [--text pump]
    python -m xsphere_daq.dataindex spheres [--text attempt]
    python -m xsphere_daq.dataindex sphere S20261105-24
    python -m xsphere_daq.dataindex summary
    (add --json to any query for machine-readable output; --root / --runs to point elsewhere)
"""

from __future__ import annotations

import argparse
import bisect
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import statistics
import struct
import sys
import time
from collections import Counter, defaultdict
from typing import Callable, Dict, Iterable, Iterator, List, Optional, Tuple

DEFAULT_ROOT = r"D:\xsphere-data"
ROOT_ENV = "XSPHERE_DATA_ROOT"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_RUNS = os.path.join(REPO, "runs")
INDEX_DIR = "index"
DB_NAME = "catalog.sqlite"
CATALOG_CSV = "catalog.csv"
SPHERES_CSV = "spheres.csv"
EVENTS_CSV = "events.csv"
EVENTS_MANUAL_CSV = "events_manual.csv"
SCHEMA_VERSION = 1

SPHERE_COLUMNS = ["sphere_id", "first_seen", "last_seen", "how_made", "max_diameter_um", "fate", "conditions",
                  "key_files", "source", "confidence", "notes"]
EVENT_COLUMNS = ["time", "kind", "text", "source"]
CATALOG_COLUMNS = ["id", "kind", "name", "start_local", "end_local", "duration_s", "start_unix", "end_unix",
                   "time_source", "cameras", "roles", "role_source", "bytes", "n_files", "frames", "rate",
                   "rate_hz", "settings", "notes", "spheres", "error", "path"]

VIDEO_EXT = {".mp4", ".avi", ".mkv", ".mov"}
IMAGE_EXT = {".png", ".tif", ".tiff", ".jpg", ".jpeg", ".bmp"}
# Folder-level entries: their time span is coarse, so they are not linked to spheres.
FOLDER_KINDS = {"legacy", "imported", "analysis", "folder"}
# Nor is anything longer than this: a 12-day log says nothing about which sphere it saw.
LINK_MAX_SPAN_S = 2 * 86400
# Camera model token (file-name prefix) -> the dock's session family (session = family-serial).
FAMILY = {"cs165mu": "zelux", "c1285r12m": "ids", "hy-1136": "hayear", "simcam": "sim", "aca1440": "basler"}
# Since 2026-11-05 ~03:14 the panel's role labels no longer match what four cameras look at (memory note
# camera-roles-changed-1105). Printed under `at` / `sphere` answers that involve those cameras after that time.
ROLE_CAVEAT_FROM = "2026-11-05 03:14:00"
ROLE_CAVEAT = ("since 2026-11-05 03:14 the role labels are stale: 'topdown' (zelux-35969) and 'wide' "
               "(zelux-29559) are laser-beam images; 'scatter' (ids-4103060588) and 'qpdview' (ids-4103060615) "
               "are the real top-down and side wide-field views. 'closeup' is still the close-up.")

TS_RE = re.compile(r"(?<!\d)(\d{8})_(\d{6})(?:_(\d{6}))?(?!\d)")                 # 20261105_182859[_258952]
STEM_RE = re.compile(r"^(?P<stem>(?P<prefix>.+?)_(?P<d>\d{8})_(?P<t>\d{6})(?:_(?P<us>\d{6}))?)"
                     r"(?P<rest>(?:_[A-Za-z][A-Za-z0-9]*)*(?:\.[A-Za-z0-9]+)+)$")
SESSION_DIR_RE = re.compile(r"^(?:(?P<role>[A-Za-z]+)_)?(?P<cam>(?:zelux|ids|basler|hayear|sim)-[A-Za-z0-9]+)$")
FNAME_DATE_RE = re.compile(r"(?<!\d)(20\d{2})(\d{2})(\d{2})(?:_(\d{2})(\d{2})(\d{2})?)?(?!\d)")
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CLOCK_RE = re.compile(r"^\s*\[?(\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?\]?\s")
ISO_LINE_RE = re.compile(r"^\s*\[?(\d{4}-\d{2}-\d{2})[T ](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?")
UNIX_MIN, UNIX_MAX = 1.5e9, 2.2e9
PRESSURE_COLS = ("p4_true", "p4", "p_xe_cube", "p1", "p1_true", "p_mbar")
TIME_COLS = ("t", "ts", "unix", "unix_s", "t_unix", "time_unix", "t_burst", "t_start", "t_end")


# --- time -----------------------------------------------------------------------------------------------------

def local_to_unix(d: dt.datetime) -> float:
    """A naive local datetime -> unix seconds (this PC's time zone, as the recorders name files)."""
    return time.mktime(d.timetuple()) + d.microsecond / 1e6


def unix_to_local(u: Optional[float], with_ms: bool = False) -> str:
    if u is None:
        return ""
    d = dt.datetime.fromtimestamp(u)
    return d.strftime("%Y-%m-%d %H:%M:%S.%f")[:23] if with_ms else d.strftime("%Y-%m-%d %H:%M:%S")


def name_time(name: str) -> Optional[float]:
    """Local time in a file name like cs165mu_20261105_182859_258952.png (microseconds optional)."""
    m = TS_RE.search(name)
    if not m:
        return None
    try:
        d = dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
    except ValueError:
        return None
    u = local_to_unix(d)
    if m.group(3):
        u += int(m.group(3)) / 1e6
    return u


WHEN_RE = re.compile(r"^\s*(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?)?"
                     r"\s*(Z|UTC|EST|EDT|[+-]\d{2}:?\d{2})?\s*$", re.I)
TZ_NAMES = {"Z": 0, "UTC": 0, "EST": -5 * 3600, "EDT": -4 * 3600}


def parse_when(s: str, end_of_day: bool = False) -> float:
    """'2026-11-05 18:46:10' (local), '2026-11-05T18:46', '2026-11-05' (a whole day), '20261105_184610',
    '2026-11-01 01:30:00 -05:00' or '... EST' (an explicit zone, for the repeated hour), or unix seconds."""
    s = str(s).strip()
    try:
        v = float(s)
        if UNIX_MIN < v < UNIX_MAX:
            return v
    except ValueError:
        pass
    m = TS_RE.fullmatch(s)
    if m:
        return name_time(s)
    m = WHEN_RE.match(s)
    if not m:
        raise ValueError(f"not a time: {s!r} (use e.g. 2026-11-05 18:46:10)")
    y, mo, d, hh, mm, ss, frac, tz = m.groups()
    date_only = hh is None
    base = dt.datetime(int(y), int(mo), int(d), int(hh or 0), int(mm or 0), int(ss or 0),
                       int((frac or "0")[:6].ljust(6, "0")))
    if date_only and end_of_day:
        base = base + dt.timedelta(days=1) - dt.timedelta(microseconds=1)
    if tz:
        tzu = tz.upper()
        if tzu in TZ_NAMES:
            off = TZ_NAMES[tzu]
        else:
            sign = -1 if tz[0] == "-" else 1
            digits = tz[1:].replace(":", "")
            off = sign * (int(digits[:2]) * 3600 + int(digits[2:]) * 60)
        return base.replace(tzinfo=dt.timezone(dt.timedelta(seconds=off))).timestamp()
    return local_to_unix(base)


def fmt_dur(s: Optional[float]) -> str:
    if s is None:
        return ""
    s = float(s)
    if s < 120:
        return f"{s:.1f} s" if s < 10 else f"{s:.0f} s"
    if s < 7200:
        return f"{s / 60:.1f} min"
    if s < 3 * 86400:
        return f"{s / 3600:.1f} h"
    return f"{s / 86400:.1f} d"


def fmt_bytes(n: Optional[int]) -> str:
    if n is None:
        return ""
    n = float(n)
    for unit in ("B", "kB", "MB", "GB", "TB"):
        if n < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000.0
    return ""


def _clock_series_to_unix(secs: List[float], anchor: dt.date, anchor_is_end: bool) -> List[float]:
    """Times of day (seconds since midnight, in file order) -> unix, rolling over midnights.
    The anchor date is the first line's date (from the file name) or the last line's (from the mtime)."""
    if not secs:
        return []
    days = [0] * len(secs)
    for i in range(1, len(secs)):
        days[i] = days[i - 1] + (1 if secs[i] < secs[i - 1] - 3600 else 0)   # back by >1 h = next day
    shift = -days[-1] if anchor_is_end else 0
    base = dt.datetime.combine(anchor, dt.time())
    return [local_to_unix(base + dt.timedelta(days=days[i] + shift, seconds=secs[i])) for i in range(len(secs))]


def _date_in_name(name: str) -> Optional[dt.date]:
    m = FNAME_DATE_RE.search(name)
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


# --- small file helpers ---------------------------------------------------------------------------------------

def _stat(path: str) -> Optional[os.stat_result]:
    try:
        return os.stat(path)
    except OSError:
        return None


def _sig_of(entries: Iterable[Tuple[str, int, int]]) -> str:
    """Signature of a dataset's files: names, sizes and mtimes (ns). Equal signature -> not re-read."""
    return "|".join(f"{n}:{s}:{m}" for n, s, m in sorted(entries))


def _sig_summary(entries: List[Tuple[str, int, int]]) -> str:
    """Signature of a big folder: file count, total bytes, newest mtime and a hash of every name, size, mtime
    (hashlib, not hash(): str hashes change from one Python process to the next)."""
    n = len(entries)
    total = sum(e[1] for e in entries)
    newest = max((e[2] for e in entries), default=0)
    h = hashlib.md5("\n".join(f"{a}:{b}:{c}" for a, b, c in sorted(entries)).encode("utf-8", "replace"))
    return f"n={n};b={total};m={newest};h={h.hexdigest()}"


def _files_in(dirpath: str) -> Tuple[List[Tuple[str, int, int]], List[str]]:
    """(files as (name, size, mtime_ns), subfolder paths) of one folder. DirEntry.stat() costs no extra
    system call on Windows, which matters in folders of 50 000 timelapse frames."""
    files, dirs = [], []
    try:
        it = os.scandir(dirpath)
    except OSError:
        return files, dirs
    with it:
        for e in it:
            try:
                if e.is_symlink() or (hasattr(e, "is_junction") and e.is_junction()):
                    continue                             # never follow links: no loops, no double counting
                if e.is_dir():
                    dirs.append(e.path)
                elif e.is_file():
                    st = e.stat()
                    files.append((e.name, st.st_size, st.st_mtime_ns))
            except OSError:
                continue                                 # vanished mid-scan (data is being moved in)
    dirs.sort()
    return files, dirs


def _walk(top: str) -> Iterator[Tuple[str, List[Tuple[str, int, int]]]]:
    """(dirpath, files) for top and every folder below it, in name order."""
    files, dirs = _files_in(top)
    yield top, files
    for d in dirs:
        yield from _walk(d)


def _png_size(path: str) -> Optional[Tuple[int, int]]:
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
            return struct.unpack(">II", head[16:24])
    except OSError:
        pass
    return None


def _read_json(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _median_step(ts: List[float]) -> Optional[float]:
    if len(ts) < 2:
        return None
    ts = sorted(ts)
    steps = [b - a for a, b in zip(ts, ts[1:]) if b > a]
    return statistics.median(steps) if steps else None


def _rate_text(step: Optional[float]) -> Tuple[Optional[float], str]:
    if not step:
        return None, ""
    if step < 1.0:
        return 1.0 / step, f"{1.0 / step:.1f} fps"
    return 1.0 / step, f"every {step:.0f} s" if step >= 10 else f"every {step:.1f} s"


def _family_of(prefix: str) -> str:
    p = prefix.lower()
    for tok, fam in FAMILY.items():
        if p.startswith(tok):
            return fam
    return ""


def _camera_label(prefix: str, serial: str = "") -> str:
    fam = _family_of(prefix)
    if fam and serial:
        return f"{fam}-{serial}"
    if fam:
        return f"{fam} ({prefix})"
    return prefix


def _relkey(area: str, base: str, path: str) -> str:
    rel = os.path.relpath(path, base).replace("\\", "/")
    return f"{area}:{rel}"


def _ds(kind: str, key: str, path: str, **kw) -> dict:
    d = dict(kind=kind, key=key, path=path, name=os.path.basename(path.rstrip("\\/")), start_unix=None,
             end_unix=None, time_source="", cameras="", roles="", role_source="", bytes=None, n_files=None,
             frames=None, rate_hz=None, rate="", settings="", notes="", error="", extra={}, parts=[], role_obs=[])
    d.update(kw)
    return d


class Candidate:
    """A dataset found by a scan: its key, its signature, and how to read it (only when the signature changed)."""
    __slots__ = ("key", "sig", "parse")

    def __init__(self, key: str, sig: str, parse: Callable[[], dict]):
        self.key, self.sig, self.parse = key, sig, parse


# --- recordings (camera\recordings, daq-recordings): bundles of video + sidecars ------------------------------

def _bundles(folder: str) -> Dict[Tuple[str, str], List[Tuple[str, int, int]]]:
    """Group the files under ``folder`` (recursively) by (dir, stem). Files that are neither part of a
    timestamp-named bundle nor a video are ignored (README.md, .gitkeep)."""
    out: Dict[Tuple[str, str], List[Tuple[str, int, int]]] = defaultdict(list)
    for dirpath, files in _walk(folder):
        for fn, size, mt in files:
            m = STEM_RE.match(fn)
            ext = os.path.splitext(fn)[1].lower()
            if m:
                stem = m.group("stem")
            elif ext in VIDEO_EXT:
                stem = os.path.splitext(fn)[0]
            else:
                continue
            out[(dirpath, stem)].append((fn, size, mt))
    return out


def scan_recordings(base: str, folder: str, area: str = "data") -> Iterator[Candidate]:
    if not os.path.isdir(folder):
        return
    for (dirpath, stem), members in sorted(_bundles(folder).items()):
        key = _relkey(area, base, os.path.join(dirpath, stem))
        yield Candidate(key, _sig_of(members),
                        lambda dirpath=dirpath, stem=stem, members=members, key=key:
                        parse_recording(dirpath, stem, members, key))


def _find_key(d, needle: str, depth: int = 0):
    if not isinstance(d, dict) or depth > 2:
        return None
    for k, v in d.items():
        if needle in k.lower() and not isinstance(v, (dict, list)):
            return v
    for v in d.values():
        r = _find_key(v, needle, depth + 1)
        if r is not None:
            return r
    return None


def parse_recording(dirpath: str, stem: str, members: List[Tuple[str, int, int]], key: str) -> dict:
    import numpy as np
    names = {m[0] for m in members}
    video = next((m[0] for m in sorted(members) if os.path.splitext(m[0])[1].lower() in VIDEO_EXT
                  and m[0].startswith(stem + ".")), None)
    if video is None:
        video = next((m[0] for m in sorted(members) if os.path.splitext(m[0])[1].lower() in VIDEO_EXT), None)
    main = os.path.join(dirpath, video or sorted(names)[0])
    d = _ds("recording", key, main, name=video or stem, bytes=sum(m[1] for m in members), n_files=len(members))
    notes = []
    if video is None:
        notes.append("no video file in the bundle")
    m = STEM_RE.match(stem + ".x")
    prefix = m.group("prefix") if m else stem
    meta = _read_json(os.path.join(dirpath, stem + ".json")) if stem + ".json" in names else None
    if meta is not None and not isinstance(meta, dict):
        meta = None
    meta = meta or {}
    cam = meta.get("camera")
    serial, model = "", prefix
    if isinstance(cam, dict):
        serial = str(cam.get("serial") or "")
        model = str(cam.get("model") or prefix).lower()
    elif isinstance(cam, str) and cam:
        notes.append(f"camera '{cam}'")
    d["cameras"] = _camera_label(prefix if _family_of(prefix) else model, serial)
    t_name = name_time(stem)

    # Timing: per-frame timestamps first (relative, anchored at the sidecar's start_unix = first frame).
    ts = None
    if stem + "_timestamps.npy" in names:
        try:
            ts = np.load(os.path.join(dirpath, stem + "_timestamps.npy"), mmap_mode="r")
            ts = np.asarray(ts, dtype=float).ravel()
            if ts.size == 0:
                ts = None
        except Exception as e:                          # truncated mid-copy, odd dtype...
            notes.append(f"timestamps unreadable ({type(e).__name__})")
            ts = None
    start_unix = meta.get("start_unix")
    stop_unix = meta.get("stop_unix")
    n_frames = meta.get("n_frames")
    fps = meta.get("hw_measured_fps") or meta.get("sw_measured_fps") or meta.get("measured_fps")
    if ts is not None:
        span = float(ts[-1] - ts[0])
        n_frames = int(ts.size)
        if span > 0 and n_frames > 1:
            fps = fps or (n_frames - 1) / span
        if isinstance(start_unix, (int, float)):
            d["start_unix"], d["end_unix"] = float(start_unix), float(start_unix) + span
            d["time_source"] = "timestamps.npy (anchored at the sidecar's start_unix)"
            d["extra"]["anchor_unix"] = float(start_unix)
        elif t_name is not None:
            d["start_unix"], d["end_unix"] = t_name, t_name + span
            d["time_source"] = "timestamps.npy (anchored at the file name)"
            d["extra"]["anchor_unix"] = t_name
        if d["start_unix"] is not None:
            d["extra"]["timestamps"] = os.path.join(dirpath, stem + "_timestamps.npy")
    if d["start_unix"] is None and isinstance(start_unix, (int, float)):
        d["start_unix"] = float(start_unix)
        d["end_unix"] = float(stop_unix) if isinstance(stop_unix, (int, float)) else float(start_unix)
        d["time_source"] = "sidecar .json start_unix/stop_unix"
    if d["start_unix"] is None or not n_frames:
        # No usable sidecars: ask the container (frame count, nominal fps).
        if video is not None:
            try:
                import cv2
                cap = cv2.VideoCapture(os.path.join(dirpath, video))
                if cap.isOpened():
                    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
                    f = float(cap.get(cv2.CAP_PROP_FPS) or 0)
                    n_frames = n_frames or (n or None)
                    fps = fps or (f or None)
                    if not d["extra"].get("w"):
                        d["extra"]["w"] = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
                        d["extra"]["h"] = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
                cap.release()
            except Exception:
                pass
    if d["start_unix"] is None:
        dur = (n_frames / fps) if (n_frames and fps) else 0.0
        if t_name is not None:
            d["start_unix"], d["end_unix"] = t_name, t_name + dur
            d["time_source"] = "file name" + (" + frame count / fps" if dur else "")
        else:
            mt = max(m[2] for m in members) / 1e9
            d["start_unix"], d["end_unix"] = mt - dur, mt
            d["time_source"] = "file mtime (end)" + (" - frame count / fps" if dur else "")
    d["frames"] = int(n_frames) if n_frames else None
    if fps:
        d["rate_hz"], d["rate"] = float(fps), f"{float(fps):.1f} fps"

    s = []
    w, h = meta.get("width") or d["extra"].get("w"), meta.get("height") or d["extra"].get("h")
    if w and h:
        s.append(f"{w}x{h}")
    if meta.get("roi") is not None:
        s.append(f"roi {meta['roi']}")
    if meta.get("binning") and list(meta.get("binning")) != [1, 1]:
        s.append(f"bin {meta['binning']}")
    exp = _find_key(meta, "exposure")
    if exp is not None:
        s.append(f"exposure {exp}")
    if meta.get("um_per_px"):
        s.append(f"{meta['um_per_px']} um/px")
    orient = meta.get("orientation")
    if isinstance(orient, dict) and (orient.get("rotate") or orient.get("mirror")):
        s.append(f"rot {orient.get('rotate', 0)}" + (" mirror" if orient.get("mirror") else ""))
    if meta.get("codec"):
        s.append(str(meta["codec"]))
    d["settings"] = "; ".join(s)
    if meta.get("dropped_frames"):
        notes.append(f"{meta['dropped_frames']} frames dropped")
    if meta.get("stop_reason"):
        notes.append(f"stop: {meta['stop_reason']}")
    if meta.get("encoder_error"):
        notes.append(f"encoder error: {str(meta['encoder_error'])[:80]}")
    others = sorted(n for n in names if n not in {video, stem + ".json", stem + "_timestamps.npy",
                                                   stem + "_hwclock.npz"})
    if others:
        notes.append("also " + ", ".join(others)[:120])
    d["notes"] = "; ".join(notes)
    return d


# --- scope runs (scope\recordings\<run>_<YYYYMMDD>_<HHMMSS>\*.h5, usphere format) ------------------------------

def _natural(name: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def scan_scope(base: str, folder: str, area: str = "data") -> Iterator[Candidate]:
    if not os.path.isdir(folder):
        return
    _, runs = _files_in(folder)
    for rp in runs:
        here, subs = _files_in(rp)
        # A run is a folder of .h5 files; a few (impulse_20261103\i1, s2 ...) keep theirs one level down.
        for p, fl in [(rp, here)] + [(s, _files_in(s)[0]) for s in subs]:
            files = [f for f in fl if f[0].lower().endswith((".h5", ".hdf5"))]
            if not files:
                continue
            key = _relkey(area, base, p)
            yield Candidate(key, _sig_of(files), lambda p=p, files=files, key=key: parse_scope_run(p, files, key))


def _attr(a, k, default=None):
    try:
        v = a[k]
    except (KeyError, Exception):
        return default
    if hasattr(v, "tolist"):
        v = v.tolist()
    if isinstance(v, bytes):
        v = v.decode("utf-8", "replace")
    return v


def parse_scope_run(path: str, files: List[Tuple[str, int, int]], key: str) -> dict:
    import h5py
    d = _ds("scope_run", key, path, bytes=sum(f[1] for f in files), n_files=len(files))
    if "scope/recordings/" in key:
        d["name"] = key.split("scope/recordings/", 1)[1]           # impulse_20261103/i1 for a nested run
    parts, fs, labels, ranges, errors = [], set(), None, None, 0
    chopper = Counter()
    total = 0
    for name, size, mt in sorted(files, key=lambda f: _natural(f[0])):
        p = os.path.join(path, name)
        try:
            with h5py.File(p, "r") as h:
                ds = h["beads/data/pos_data"]
                n = int(ds.shape[-1])
                fsamp = float(_attr(ds.attrs, "Fsamp"))
                t_end = float(_attr(ds.attrs, "Time"))
                parts.append((name, t_end - n / fsamp, t_end))
                fs.add(fsamp)
                total += n
                if labels is None and "beads/data/PicoScope" in h:
                    a = h["beads/data/PicoScope"].attrs
                    labels = _attr(a, "channel_labels")
                    ranges = _attr(a, "channel_ranges_volts")
                if "beads/data/Chopper" in h:
                    a = h["beads/data/Chopper"].attrs
                    if _attr(a, "running"):
                        f = _attr(a, "frequency_hz")
                        lk = _attr(a, "locked")
                        chopper[f"chopper {f:.1f} Hz{' locked' if lk else ''}" if isinstance(f, (int, float))
                                else "chopper running"] += 1
                    else:
                        chopper["chopper not running (per the h5 Chopper attrs)"] += 1
        except Exception:
            errors += 1
            parts.append((name, None, mt / 1e9))
    good = [p for p in parts if p[1] is not None]
    m = re.search(r"_(\d{8})_(\d{6})$", os.path.basename(path))
    if good:
        d["start_unix"] = min(p[1] for p in good)
        d["end_unix"] = max(p[2] for p in good)
        d["time_source"] = "h5 attrs (Time = end of each file, start = Time - n/Fsamp)"
    else:
        t0 = name_time(m.group(1) + "_" + m.group(2)) if m else None
        t1 = max(p[2] for p in parts)
        d["start_unix"], d["end_unix"] = (t0 if t0 is not None else t1), t1
        d["time_source"] = "folder name + file mtimes" if t0 is not None else "file mtimes"
    d["parts"] = [(n, a, b) for n, a, b in parts]
    d["frames"] = total or None
    if fs:
        f = sorted(fs)[0]
        d["rate_hz"] = f
        d["rate"] = f"Fsamp {f / 1000:g} kHz" + (" (mixed)" if len(fs) > 1 else "")
    s = []
    if labels:
        s.append("ch " + ",".join(str(x) for x in labels))
    if ranges:
        s.append("ranges " + ",".join(f"{float(x):g}" for x in ranges) + " V")
    d["settings"] = "; ".join(s)
    notes = []
    tag = re.sub(r"_\d{8}_\d{6}$", "", d["name"])
    notes.append(f"run '{tag}'")
    if chopper:
        notes.append(", ".join(f"{k} ({v})" if len(chopper) > 1 else k for k, v in chopper.most_common()))
    if errors:
        notes.append(f"{errors} unreadable file(s)")
        d["error"] = f"{errors} of {len(files)} h5 files unreadable"
    d["notes"] = "; ".join(notes)
    return d


# --- captures (snapshots, timelapse folders, timelapse renders) -------------------------------------------------

def scan_captures(base: str, folder: str, area: str = "data") -> Iterator[Candidate]:
    if not os.path.isdir(folder):
        return
    for dirpath, entries in _walk(folder):
        imgs = [e for e in entries if os.path.splitext(e[0])[1].lower() in IMAGE_EXT]
        if dirpath == folder:
            byname = {e[0]: e for e in entries}
            for e in imgs:
                p = os.path.join(dirpath, e[0])
                key = _relkey(area, base, p)
                yield Candidate(key, _sig_of([e]), lambda p=p, e=e, key=key: parse_snapshot(p, e, key))
            for e in entries:
                if os.path.splitext(e[0])[1].lower() in VIDEO_EXT:
                    stem = os.path.splitext(e[0])[0]
                    members = [e] + ([byname[stem + ".json"]] if stem + ".json" in byname else [])
                    p = os.path.join(dirpath, e[0])
                    key = _relkey(area, base, p)
                    yield Candidate(key, _sig_of(members),
                                    lambda p=p, members=members, key=key: parse_capture_video(p, members, key))
            continue
        if not imgs:
            continue
        key = _relkey(area, base, dirpath)
        sig = _sig_summary(entries)
        yield Candidate(key, sig, lambda dirpath=dirpath, entries=entries, imgs=imgs, key=key, folder=folder:
                        parse_image_folder(dirpath, entries, imgs, key, folder))


def parse_snapshot(p: str, e: Tuple[str, int, int], key: str) -> dict:
    d = _ds("snapshot", key, p, bytes=e[1], n_files=1, frames=1)
    t = name_time(e[0])
    if t is not None:
        d["start_unix"] = d["end_unix"] = t
        d["time_source"] = "file name"
    else:
        d["start_unix"] = d["end_unix"] = e[2] / 1e9
        d["time_source"] = "file mtime"
    m = STEM_RE.match(e[0])
    if m:
        d["cameras"] = _camera_label(m.group("prefix"))
    sz = _png_size(p)
    if sz:
        d["settings"] = f"{sz[0]}x{sz[1]}"
    return d


def parse_capture_video(p: str, members, key: str) -> dict:
    d = _ds("timelapse_video", key, p, bytes=sum(m[1] for m in members), n_files=len(members))
    meta = _read_json(os.path.splitext(p)[0] + ".json")
    acq = (meta or {}).get("acquisition") if isinstance(meta, dict) else None
    if isinstance(acq, dict) and acq.get("first") and acq.get("last"):
        try:
            d["start_unix"] = dt.datetime.fromisoformat(acq["first"]).timestamp()
            d["end_unix"] = dt.datetime.fromisoformat(acq["last"]).timestamp()
            d["time_source"] = "render .json (acquisition first/last)"
            iv = acq.get("interval_s")
            if iv:
                d["rate_hz"], d["rate"] = _rate_text(float(iv))
        except ValueError:
            pass
    if d["start_unix"] is None:
        t = name_time(os.path.basename(p))
        mt = max(m[2] for m in members) / 1e9
        d["start_unix"], d["end_unix"] = (t, mt) if t is not None else (mt, mt)
        d["time_source"] = "file name + mtime" if t is not None else "file mtime"
    if isinstance(meta, dict):
        d["frames"] = meta.get("frames")
        cams = meta.get("cameras")
        if isinstance(cams, list):
            d["cameras"] = ",".join(str(c) for c in cams)
        if meta.get("caption"):
            d["notes"] = str(meta["caption"])
    d["notes"] = ("rendered timelapse video; " + d["notes"]).rstrip("; ")
    return d


def parse_image_folder(dirpath: str, entries, imgs, key: str, captures_root: str) -> dict:
    rel = os.path.relpath(dirpath, captures_root).replace("\\", "/")
    parts = rel.split("/")
    is_tl = any(p.lower().startswith(("timelapse", "stopmotion")) for p in parts)
    d = _ds("timelapse" if is_tl else "stills", key, dirpath, name=rel,
            bytes=sum(e[1] for e in entries), n_files=len(entries), frames=len(imgs))
    times = sorted(t for t in (name_time(e[0]) for e in imgs) if t is not None)
    if times:
        d["start_unix"], d["end_unix"] = times[0], times[-1]
        d["time_source"] = "file names" + (f" ({len(times)} of {len(imgs)} images)" if len(times) < len(imgs)
                                           else "")
        d["rate_hz"], d["rate"] = _rate_text(_median_step(times))
    else:
        mts = [e[2] / 1e9 for e in imgs]
        d["start_unix"], d["end_unix"] = min(mts), max(mts)
        d["time_source"] = "file mtimes"
    m = SESSION_DIR_RE.match(parts[-1])
    if m:
        d["cameras"] = m.group("cam")
        if m.group("role"):
            d["roles"] = m.group("role").lower()
            d["role_source"] = "folder name"
            d["role_obs"] = [(d["start_unix"], d["cameras"], d["roles"], "")]
    else:
        prefixes = Counter((STEM_RE.match(e[0]).group("prefix") if STEM_RE.match(e[0]) else "") for e in imgs)
        top = [p for p, _ in prefixes.most_common() if p]
        if top:
            d["cameras"] = ",".join(_camera_label(p) for p in top[:3])
    first = sorted(imgs)[0]
    sz = _png_size(os.path.join(dirpath, first[0]))
    exts = Counter(os.path.splitext(e[0])[1].lower() for e in imgs)
    d["settings"] = "; ".join(x for x in [f"{sz[0]}x{sz[1]}" if sz else "",
                                          ",".join(f"{v} {k}" for k, v in exts.most_common())] if x)
    others = [e[0] for e in entries if os.path.splitext(e[0])[1].lower() not in IMAGE_EXT]
    notes = []
    if len(parts) > 1:
        notes.append(f"in {'/'.join(parts[:-1])}")
    if others:
        notes.append("also " + ", ".join(sorted(others))[:100])
    d["notes"] = "; ".join(notes)
    d["extra"]["kind_dir"] = "images"
    return d


# --- the always-on archive (camera\archive\<YYYY-MM-DD>\<camera>\frames.csv) -----------------------------------

def scan_archive(base: str, folder: str, area: str = "data") -> Iterator[Candidate]:
    if not os.path.isdir(folder):
        return
    for day in sorted(os.scandir(folder), key=lambda e: e.name):
        if not (day.is_dir() and DAY_RE.match(day.name)):
            continue
        reduced = os.path.join(day.path, "REDUCED.json")
        rst = _stat(reduced)
        for cam in sorted(os.scandir(day.path), key=lambda e: e.name):
            if not cam.is_dir():
                continue
            fcsv = os.path.join(cam.path, "frames.csv")
            st = _stat(fcsv)
            if st is None:
                continue
            key = _relkey(area, base, cam.path)
            sig = f"csv={st.st_size}:{st.st_mtime_ns};reduced={rst.st_mtime_ns if rst else 0}"
            yield Candidate(key, sig, lambda p=cam.path, key=key, day=day.name, reduced=rst is not None:
                            parse_archive_day(p, key, day, reduced))


def parse_archive_day(path: str, key: str, day: str, reduced: bool) -> dict:
    cam = os.path.basename(path)
    d = _ds("archive_day", key, path, name=f"{day} {cam}", cameras=cam)
    ts, sizes, exps, roles, rois = [], Counter(), [], [], Counter()
    role_obs, last_role = [], None
    with open(os.path.join(path, "frames.csv"), newline="", encoding="utf-8-sig", errors="replace") as f:
        for row in csv.DictReader(f):
            try:
                u = float(row.get("unix_s") or "")
            except ValueError:
                continue
            ts.append(u)
            sizes[f"{row.get('width', '')}x{row.get('height', '')}"] += 1
            try:
                exps.append(float(row.get("exposure_us") or ""))
            except ValueError:
                pass
            r = (row.get("role") or "").strip()
            if r and r != last_role:
                role_obs.append((u, cam, r, ""))
                last_role = r
                roles.append(r)
            if row.get("roi"):
                rois[row["roi"]] += 1
    n_files, total = 0, 0
    for dirpath, files in _walk(path):
        for fn, size, mt in files:
            if fn.lower().endswith(".png"):
                n_files += 1
                total += size
    d["n_files"], d["bytes"], d["frames"] = n_files, total, len(ts)
    if ts:
        d["start_unix"], d["end_unix"] = min(ts), max(ts)
        d["time_source"] = "frames.csv unix_s"
        d["rate_hz"], d["rate"] = _rate_text(_median_step(ts))
    else:
        d["time_source"] = "none (empty frames.csv)"
    if roles:
        d["roles"] = ",".join(dict.fromkeys(roles))
        d["role_source"] = "frames.csv"
    d["role_obs"] = role_obs
    s = [",".join(f"{k}" for k, _ in sizes.most_common(3))]
    if exps:
        lo, hi = min(exps), max(exps)
        s.append(f"exposure {lo:g} us" if lo == hi else f"exposure {lo:g}-{hi:g} us")
    if len(rois) > 1:
        s.append(f"{len(rois)} ROIs")
    elif rois:
        s.append(f"roi {next(iter(rois))}")
    d["settings"] = "; ".join(x for x in s if x)
    notes = []
    if reduced:
        notes.append("reduced to the first frame per 100 s (REDUCED.json)")
    if n_files != len(ts):
        notes.append(f"{n_files} PNGs on disk vs {len(ts)} rows in frames.csv")
    d["notes"] = "; ".join(notes)
    return d


# --- old, imported and analysis folders: one entry per folder ---------------------------------------------------

def _walk_entries(path: str) -> List[Tuple[str, int, int]]:
    out = []
    for dirpath, files in _walk(path):
        rel = os.path.relpath(dirpath, path)
        for fn, size, mt in files:
            out.append((fn if rel == "." else os.path.join(rel, fn), size, mt))
    return out


def scan_folders(base: str, folder: str, kind: str, area: str = "data",
                 skip: Callable[[str], bool] = lambda name: False,
                 loose: bool = True, name_times_only: bool = False, depth: int = 1) -> Iterator[Candidate]:
    """One entry per child folder of ``folder`` (recursive stats), plus one for the loose files in it.
    depth=2 goes one level further down: imported/<source>/<folder>."""
    if not os.path.isdir(folder):
        return
    loose_entries, subdirs = _files_in(folder)
    for sp in subdirs:
        if skip(os.path.basename(sp)):
            continue
        if depth > 1:
            yield from scan_folders(base, sp, kind, area, skip, loose, name_times_only, depth - 1)
            continue
        entries = _walk_entries(sp)
        if not entries:
            continue
        key = _relkey(area, base, sp)
        yield Candidate(key, _sig_summary(entries), lambda p=sp, entries=entries, key=key:
                        parse_folder(p, entries, kind, key, name_times_only))
    loose_entries = [e for e in loose_entries if not skip(e[0])] if loose else []
    if loose_entries:
        key = _relkey(area, base, folder) + "/(loose files)"
        yield Candidate(key, _sig_summary(loose_entries), lambda key=key, entries=loose_entries: dict(
            parse_folder(folder, entries, kind, key, name_times_only),
            name=os.path.basename(folder) + " (loose files)"))


def parse_folder(path: str, entries, kind: str, key: str, name_times_only: bool = False) -> dict:
    d = _ds(kind, key, path, bytes=sum(e[1] for e in entries), n_files=len(entries))
    exts = Counter(os.path.splitext(e[0])[1].lower() or "(none)" for e in entries)
    named = sorted(t for t in (name_time(os.path.basename(e[0])) for e in entries) if t is not None)
    mts = [e[2] / 1e9 for e in entries]
    vids = sum(v for k, v in exts.items() if k in VIDEO_EXT)
    imgs = sum(v for k, v in exts.items() if k in IMAGE_EXT)
    if named and (len(named) >= 0.5 * len(entries) or name_times_only):
        d["start_unix"], d["end_unix"] = named[0], named[-1]
        d["time_source"] = f"file names ({len(named)} of {len(entries)} files)"
    elif not name_times_only:
        d["start_unix"], d["end_unix"] = min(mts), max(mts)
        d["time_source"] = "file mtimes"
    else:
        d["time_source"] = "none (analysis outputs: file times are when they were written)"
    d["frames"] = (imgs or None) if not vids else None
    d["settings"] = ", ".join(f"{v} {k}" for k, v in exts.most_common(6))
    d["notes"] = "; ".join(x for x in [
        f"{vids} videos" if vids else "", f"{imgs} images" if imgs else "",
        f"written {unix_to_local(min(mts))[:16]} to {unix_to_local(max(mts))[:16]}"] if x)
    return d


# --- the repo's runs\ (read-only): logs, CSVs, bench captures, run lists ---------------------------------------

def scan_runs(runs: str) -> Iterator[Candidate]:
    if not os.path.isdir(runs):
        return
    area = "runs"
    for e in sorted(os.scandir(runs), key=lambda e: e.name):
        if e.is_file():
            ext = os.path.splitext(e.name)[1].lower()
            st = e.stat()
            sig = _sig_of([(e.name, st.st_size, st.st_mtime_ns)])
            key = _relkey(area, runs, e.path)
            if ext == ".csv":
                yield Candidate(key, sig, lambda p=e.path, key=key: parse_runs_csv(p, key))
            elif ext in (".log", ".out"):
                yield Candidate(key, sig, lambda p=e.path, key=key: parse_text_log(p, key))
    for sub in ("grow", "impulse"):
        folder = os.path.join(runs, sub)
        if os.path.isdir(folder):
            for e in sorted(os.scandir(folder), key=lambda e: e.name):
                if e.is_file() and e.name.lower().endswith(".csv"):
                    st = e.stat()
                    key = _relkey(area, runs, e.path)
                    yield Candidate(key, _sig_of([(e.name, st.st_size, st.st_mtime_ns)]),
                                    lambda p=e.path, key=key, sub=sub: parse_runs_csv(
                                        p, key, kind="grow_log" if sub == "grow" else None))
    obs = os.path.join(runs, "obs")
    if os.path.isdir(obs):
        for e in sorted(os.scandir(obs), key=lambda e: e.name):
            if not e.is_dir():
                continue
            shot = os.path.join(e.path, "shot.json")
            st = _stat(shot)
            if st is None:
                continue                                 # a capture still running: next build
            key = _relkey(area, runs, e.path)
            yield Candidate(key, f"{st.st_size}:{st.st_mtime_ns}",
                            lambda p=e.path, key=key: parse_bench_capture(p, key))
    for e in sorted(os.scandir(runs), key=lambda e: e.name):
        if e.is_dir() and e.name.startswith("run_"):
            rj = os.path.join(e.path, "run.json")
            st = _stat(rj)
            if st is not None:
                key = _relkey(area, runs, e.path)
                yield Candidate(key, f"{st.st_size}:{st.st_mtime_ns}",
                                lambda p=e.path, key=key: parse_run_list(p, key))
    yield from scan_folders(runs, runs, "analysis", area=area, loose=False, name_times_only=True,
                            skip=lambda n: n in ("obs", "__pycache__") or n.startswith(("run_", ".")))


def _csv_kind(path: str, cols: List[str]) -> str:
    low = [c.lower() for c in cols]
    if os.path.basename(path).lower().startswith("pressure") or any(c in low for c in PRESSURE_COLS):
        return "pressure_log"
    return "run_csv"


def parse_runs_csv(path: str, key: str, kind: Optional[str] = None) -> dict:
    st = os.stat(path)
    d = _ds("run_csv", key, path, bytes=st.st_size, n_files=1)
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        rd = csv.reader(f)
        header = next(rd, [])
        cols = [h.strip() for h in header]
        low = [c.lower() for c in cols]
        tcols = [low.index(c) for c in TIME_COLS if c in low]
        iso_i = low.index("iso") if "iso" in low else None
        ts, clocks, rows = [], [], 0
        for row in rd:
            rows += 1
            got = False
            for i in tcols:
                if i < len(row):
                    try:
                        v = float(row[i])
                    except ValueError:
                        continue
                    if UNIX_MIN < v < UNIX_MAX:
                        ts.append(v)
                        got = True
            if not got and iso_i is not None and iso_i < len(row):
                m = re.match(r"^\s*(\d{1,2}):(\d{2}):(\d{2})(?:\.(\d+))?", row[iso_i])
                if m:
                    clocks.append(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
                                  + (float("0." + m.group(4)) if m.group(4) else 0.0))
    d["kind"] = kind or _csv_kind(path, cols)
    d["frames"] = rows
    if ts:
        d["start_unix"], d["end_unix"] = min(ts), max(ts)
        d["time_source"] = "unix time column"
        d["rate_hz"], d["rate"] = _rate_text(_median_step(ts))
        d["extra"]["tcol"] = cols[tcols[0]]
    elif clocks:
        dd = _date_in_name(os.path.basename(path))
        if dd is not None:
            us = _clock_series_to_unix(clocks, dd, False)
            d["time_source"] = "clock times + date in the file name"
        else:
            us = _clock_series_to_unix(clocks, dt.date.fromtimestamp(st.st_mtime), True)
            d["time_source"] = "clock times + date of the file mtime"
        d["start_unix"], d["end_unix"] = min(us), max(us)
        d["rate_hz"], d["rate"] = _rate_text(_median_step(us))
    else:
        d["start_unix"] = d["end_unix"] = st.st_mtime
        d["time_source"] = "file mtime (no time column)"
    d["settings"] = f"{len(cols)} columns: " + ",".join(cols)[:160]
    d["notes"] = f"{rows} rows"
    return d


def log_line_times(path: str) -> Tuple[List[Tuple[float, str]], str, int]:
    """([(unix, line)] for every timed line, time source, line count) of a text log. Lines carry a full date
    and time, or just HH:MM:SS: then the date comes from the file name (first line) or the file's mtime (last
    line), rolling over midnights."""
    st = os.stat(path)
    isos, clocks, lines = [], [], 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            lines += 1
            m = ISO_LINE_RE.match(line)
            if m:
                try:
                    isos.append((local_to_unix(dt.datetime.strptime(
                        f"{m.group(1)} {m.group(2)}:{m.group(3)}:{m.group(4)}", "%Y-%m-%d %H:%M:%S")),
                        line.rstrip()))
                except ValueError:
                    pass
                continue
            m = CLOCK_RE.match(line)
            if m:
                clocks.append((int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)), line.rstrip()))
    if isos:
        return isos, "log lines (dates and times)", lines
    if clocks:
        dd = _date_in_name(os.path.basename(path))
        if dd is not None:
            us = _clock_series_to_unix([c[0] for c in clocks], dd, False)
            src = "log line times + date in the file name"
        else:
            us = _clock_series_to_unix([c[0] for c in clocks], dt.date.fromtimestamp(st.st_mtime), True)
            src = "log line times + date of the file mtime"
        return [(u, c[1]) for u, c in zip(us, clocks)], src, lines
    return [], "file mtime (no times in the lines)", lines


def parse_text_log(path: str, key: str) -> dict:
    st = os.stat(path)
    d = _ds("log", key, path, bytes=st.st_size, n_files=1)
    timed, d["time_source"], lines = log_line_times(path)
    d["frames"] = lines
    if timed:
        d["start_unix"] = min(u for u, _ in timed)
        d["end_unix"] = max(u for u, _ in timed)
    else:
        d["start_unix"] = d["end_unix"] = st.st_mtime
    d["notes"] = f"{lines} lines"
    return d


def _iso_unix(s) -> Optional[float]:
    if not s:
        return None
    try:
        return dt.datetime.fromisoformat(str(s)).timestamp()
    except ValueError:
        return None


def parse_bench_capture(path: str, key: str) -> dict:
    shot = _read_json(os.path.join(path, "shot.json")) or {}
    kind = str(shot.get("kind") or os.path.basename(path).split("_")[0])
    d = _ds(kind if kind in ("burst", "watch", "monitor") else "bench", key, path)
    t0 = _iso_unix(shot.get("started"))
    tl = shot.get("timeline_s") or {}
    spec = shot.get("spec") or {}
    end = tl.get("end")
    if end is None:
        end = sum(float(spec.get(k) or 0) for k in ("pre_s", "nebulize_s", "post_s"))
    if t0 is not None:
        d["start_unix"], d["end_unix"] = t0, t0 + float(end or 0)
        d["time_source"] = "shot.json started + timeline end"
    else:
        st = os.stat(os.path.join(path, "shot.json"))
        d["start_unix"] = d["end_unix"] = st.st_mtime
        d["time_source"] = "shot.json mtime"
    cams = shot.get("cameras") or {}
    roles, sessions, frames, recs, obs = [], [], 0, [], []
    for role, c in cams.items():
        if not isinstance(c, dict):
            continue
        roles.append(role)
        cam = str(c.get("camera") or "")
        sessions.append(cam)
        frames += int(c.get("film_frames") or 0)
        rec = re.split(r"[\\/]", str(c.get("recording") or ""))[-1]      # a Windows path, whatever the OS
        if rec:
            recs.append(rec)
        obs.append((d["start_unix"], cam, role, rec))
    d["roles"], d["cameras"] = ",".join(roles), ",".join(sessions)
    d["role_source"] = "shot.json"
    d["role_obs"] = obs
    d["frames"] = frames or None
    hz = spec.get("sample_hz")
    if kind == "monitor":
        every = spec.get("every_s")
        d["rate_hz"], d["rate"] = (1.0 / every, f"snapshot every {every:g} s") if every else (None, "")
    else:
        d["rate_hz"], d["rate"] = (10.0, "film 10 fps" + (f" (sampled {hz:g} Hz)" if hz else ""))
    s = []
    neb = spec.get("nebulize_s")
    if neb:
        s.append(f"nebulize {neb:g} s")
    nz = shot.get("nebulizer") or {}
    if neb and nz.get("amplitude"):
        s.append(f"{nz.get('amplitude'):g} Vpp {float(nz.get('frequency') or 0) / 1000:g} kHz")
    cond = (shot.get("conditions_before") or {}).get("saturation") or shot.get("conditions_first") or {}
    if isinstance(cond, dict) and cond.get("p_mbar"):
        s.append(f"P {float(cond['p_mbar']):.0f} mbar (Setra #1)")
    if recs:
        s.append(f"{len(recs)} videos")
    d["settings"] = "; ".join(s)
    notes = [str(shot.get("note") or "").strip()[:300]]
    if shot.get("ended"):
        notes.append(f"ended: {shot['ended']}")
    if recs:
        notes.append("videos: " + ", ".join(recs))
    d["notes"] = "; ".join(x for x in notes if x)
    d["extra"]["timeline"] = tl
    return d


def parse_run_list(path: str, key: str) -> dict:
    rj = _read_json(os.path.join(path, "run.json")) or {}
    d = _ds("run_list", key, path)
    times = [t for t in [_iso_unix(rj.get("created"))] +
             [_iso_unix(e.get("t")) for e in (rj.get("events") or []) if isinstance(e, dict)] if t is not None]
    if times:
        d["start_unix"], d["end_unix"] = min(times), max(times)
        d["time_source"] = "run.json created + event times"
    else:
        st = os.stat(os.path.join(path, "run.json"))
        d["start_unix"] = d["end_unix"] = st.st_mtime
        d["time_source"] = "run.json mtime"
    d["notes"] = f"{rj.get('title', '')} [{rj.get('status', '')}, by {rj.get('author', '')}]"
    return d


# --- events (journal) and the sphere register ------------------------------------------------------------------

def read_journal(runs: Optional[str]) -> List[dict]:
    out = []
    if not runs:
        return out
    p = os.path.join(runs, "journal.jsonl")
    if not os.path.exists(p):
        return out
    with open(p, "r", encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f, 1):
            try:
                e = json.loads(line)
            except ValueError:
                continue
            u = e.get("ts")
            if not isinstance(u, (int, float)):
                u = _iso_unix(e.get("t"))
            if u is None:
                continue
            text = str(e.get("text") or "").strip()
            if e.get("kind") == "burst" and e.get("nebulize_s") is not None:
                text = f"[{e.get('nebulize_s'):g} s burst] {text}".strip()
            src = f"journal.jsonl:{i} ({e.get('by', '')}" + (f", {e['obs']}" if e.get("obs") else "") + ")"
            out.append({"t_unix": float(u), "time": unix_to_local(float(u)), "kind": str(e.get("kind") or ""),
                        "text": text, "source": src})
    return out


def read_manual_events(index_dir: str) -> Tuple[List[dict], List[str]]:
    p = os.path.join(index_dir, EVENTS_MANUAL_CSV)
    out, problems = [], []
    if not os.path.exists(p):
        return out, problems
    with open(p, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            try:
                u = parse_when(row.get("time") or "")
            except ValueError as e:
                problems.append(f"{EVENTS_MANUAL_CSV} line {i}: {e}")
                continue
            out.append({"t_unix": u, "time": unix_to_local(u), "kind": row.get("kind") or "manual",
                        "text": row.get("text") or "", "source": row.get("source") or EVENTS_MANUAL_CSV})
    return out, problems


SPHERE_ID_RE = re.compile(r"^S\d{8}-\d{2,}$")


def read_spheres(index_dir: str) -> Tuple[List[dict], List[str]]:
    """The register, as edited by hand. Returns rows with first_unix/last_unix added, and any problems."""
    p = os.path.join(index_dir, SPHERES_CSV)
    rows, problems = [], []
    if not os.path.exists(p):
        return rows, problems
    seen = set()
    with open(p, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            row = {k.strip(): (v or "").strip() for k, v in row.items() if k}
            sid = row.get("sphere_id", "")
            if not sid:
                continue
            if not SPHERE_ID_RE.match(sid):
                problems.append(f"{SPHERES_CSV} line {i}: sphere_id {sid!r} is not like S20261105-01")
            if sid in seen:
                problems.append(f"{SPHERES_CSV} line {i}: duplicate sphere_id {sid}")
            seen.add(sid)
            try:
                row["first_unix"] = parse_when(row.get("first_seen", "")) if row.get("first_seen") else None
            except ValueError as e:
                problems.append(f"{SPHERES_CSV} line {i} ({sid}): first_seen {e}")
                row["first_unix"] = None
            try:
                row["last_unix"] = parse_when(row["last_seen"]) if row.get("last_seen") else None
            except ValueError as e:
                problems.append(f"{SPHERES_CSV} line {i} ({sid}): last_seen {e}")
                row["last_unix"] = None
            if row["first_unix"] is not None and row["last_unix"] is not None and \
                    row["last_unix"] < row["first_unix"]:
                problems.append(f"{SPHERES_CSV} line {i} ({sid}): last_seen is before first_seen")
            rows.append(row)
    return rows, problems


def sphere_window(row: dict, pad: float = 0.0) -> Optional[Tuple[float, float]]:
    a = row.get("first_unix")
    if a is None:
        return None
    b = row.get("last_unix")
    return a - pad, (b if b is not None else a) + pad


# --- the database ----------------------------------------------------------------------------------------------

SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS datasets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  key TEXT UNIQUE NOT NULL,
  kind TEXT NOT NULL, name TEXT, path TEXT,
  start_unix REAL, end_unix REAL, start_local TEXT, end_local TEXT, duration_s REAL, time_source TEXT,
  cameras TEXT, roles TEXT, role_source TEXT, bytes INTEGER, n_files INTEGER, frames INTEGER,
  rate_hz REAL, rate TEXT, settings TEXT, notes TEXT, spheres TEXT, error TEXT, extra TEXT,
  sig TEXT, indexed_unix REAL);
CREATE INDEX IF NOT EXISTS datasets_time ON datasets(start_unix, end_unix);
CREATE INDEX IF NOT EXISTS datasets_kind ON datasets(kind);
CREATE TABLE IF NOT EXISTS parts (dataset_key TEXT, idx INTEGER, name TEXT, start_unix REAL, end_unix REAL);
CREATE INDEX IF NOT EXISTS parts_key ON parts(dataset_key);
CREATE TABLE IF NOT EXISTS role_obs (dataset_key TEXT, t_unix REAL, camera TEXT, role TEXT, recording TEXT);
CREATE INDEX IF NOT EXISTS role_obs_key ON role_obs(dataset_key);
CREATE TABLE IF NOT EXISTS events (t_unix REAL, time TEXT, kind TEXT, text TEXT, source TEXT);
CREATE INDEX IF NOT EXISTS events_t ON events(t_unix);
CREATE TABLE IF NOT EXISTS spheres (sphere_id TEXT, first_unix REAL, last_unix REAL, first_seen TEXT,
  last_seen TEXT, how_made TEXT, max_diameter_um TEXT, fate TEXT, conditions TEXT, key_files TEXT, source TEXT,
  confidence TEXT, notes TEXT);
"""


def data_root(root: Optional[str] = None) -> str:
    return os.path.abspath(root or os.environ.get(ROOT_ENV, "").strip() or DEFAULT_ROOT)


def index_dir(root: str) -> str:
    return os.path.join(root, INDEX_DIR)


def connect(root: str, create: bool = False) -> sqlite3.Connection:
    p = os.path.join(index_dir(root), DB_NAME)
    if not create and not os.path.exists(p):
        raise SystemExit(f"no catalog at {p}: run  python -m xsphere_daq.dataindex build")
    conn = sqlite3.connect(p, timeout=30)
    conn.row_factory = sqlite3.Row
    if create:
        conn.executescript(SCHEMA)
        conn.execute("INSERT OR REPLACE INTO meta VALUES ('schema_version', ?)", (str(SCHEMA_VERSION),))
    return conn


def _upsert(conn: sqlite3.Connection, d: dict, sig: str) -> None:
    s, e = d.get("start_unix"), d.get("end_unix")
    if s is not None and e is not None and e < s:
        s, e = e, s
    row = dict(key=d["key"], kind=d["kind"], name=d.get("name"), path=d.get("path"), start_unix=s, end_unix=e,
               start_local=unix_to_local(s), end_local=unix_to_local(e),
               duration_s=(e - s) if (s is not None and e is not None) else None,
               time_source=d.get("time_source"), cameras=d.get("cameras"), roles=d.get("roles"),
               role_source=d.get("role_source"), bytes=d.get("bytes"), n_files=d.get("n_files"),
               frames=d.get("frames"), rate_hz=d.get("rate_hz"), rate=d.get("rate"), settings=d.get("settings"),
               notes=d.get("notes"), error=d.get("error"), extra=json.dumps(d.get("extra") or {}), sig=sig,
               indexed_unix=time.time())
    cols = list(row)
    conn.execute(f"INSERT INTO datasets ({','.join(cols)}) VALUES ({','.join('?' * len(cols))}) "
                 f"ON CONFLICT(key) DO UPDATE SET {','.join(f'{c}=excluded.{c}' for c in cols if c != 'key')}",
                 [row[c] for c in cols])
    conn.execute("DELETE FROM parts WHERE dataset_key=?", (d["key"],))
    conn.executemany("INSERT INTO parts VALUES (?,?,?,?,?)",
                     [(d["key"], i, n, a, b) for i, (n, a, b) in enumerate(d.get("parts") or [])])
    conn.execute("DELETE FROM role_obs WHERE dataset_key=?", (d["key"],))
    conn.executemany("INSERT INTO role_obs VALUES (?,?,?,?,?)",
                     [(d["key"], t, c, r, rec) for (t, c, r, rec) in (d.get("role_obs") or [])
                      if t is not None and c and r])


def assign_roles(conn: sqlite3.Connection) -> int:
    """Recordings carry a camera serial, not a role. Take the role from the bench capture that made the video,
    else from the camera's label at the time (the nearest earlier capture, timelapse folder or archive row)."""
    by_rec, timeline = {}, defaultdict(list)
    for r in conn.execute("SELECT t_unix, camera, role, recording FROM role_obs ORDER BY t_unix"):
        if r["recording"]:
            by_rec[r["recording"]] = r["role"]
        timeline[r["camera"]].append((r["t_unix"], r["role"]))
    times = {c: [t for t, _ in v] for c, v in timeline.items()}
    n = 0
    rows = conn.execute("SELECT key, name, cameras, start_unix FROM datasets WHERE kind='recording'").fetchall()
    for r in rows:
        role, src = "", ""
        if r["name"] in by_rec:
            role, src = by_rec[r["name"]], "bench capture that made it"
        elif r["cameras"] in timeline and r["start_unix"] is not None:
            tl, ts = timeline[r["cameras"]], times[r["cameras"]]
            i = bisect.bisect_right(ts, r["start_unix"])
            if i > 0:
                role, src = tl[i - 1][1], "label at the time (nearest earlier capture)"
            elif ts and ts[0] - r["start_unix"] < 86400:
                role, src = tl[0][1], "label at the time (next capture, <1 day later)"
        conn.execute("UPDATE datasets SET roles=?, role_source=? WHERE key=?", (role, src, r["key"]))
        n += bool(role)
    return n


def link_spheres(conn: sqlite3.Connection, spheres: List[dict]) -> int:
    wins = [(s["sphere_id"],) + w for s in spheres for w in [sphere_window(s)] if w]
    wins.sort(key=lambda w: w[1])
    starts = [w[1] for w in wins]
    n = 0
    rows = conn.execute("SELECT key, kind, start_unix, end_unix FROM datasets").fetchall()
    for r in rows:
        ids = []
        if r["kind"] not in FOLDER_KINDS and r["start_unix"] is not None and                 r["end_unix"] - r["start_unix"] <= LINK_MAX_SPAN_S:
            hi = bisect.bisect_right(starts, r["end_unix"])
            ids = [w[0] for w in wins[:hi] if w[2] >= r["start_unix"]]
        conn.execute("UPDATE datasets SET spheres=? WHERE key=?", (";".join(ids), r["key"]))
        n += bool(ids)
    return n


def _write_csv(path: str, columns: List[str], rows: Iterable[dict]) -> Optional[str]:
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: ("" if r.get(c) is None else r.get(c)) for c in columns})
    try:
        os.replace(tmp, path)
        return None
    except PermissionError:                              # open in Excel: leave the new copy beside it
        alt = os.path.splitext(path)[0] + time.strftime("_%Y%m%d_%H%M%S") + ".csv"
        os.replace(tmp, alt)
        return f"{os.path.basename(path)} is open elsewhere; wrote {os.path.basename(alt)} instead"


def iter_candidates(root: str, runs: Optional[str]) -> Iterator[Candidate]:
    cam = os.path.join(root, "camera")
    yield from scan_recordings(root, os.path.join(cam, "recordings"))
    yield from scan_captures(root, os.path.join(cam, "captures"))
    yield from scan_archive(root, os.path.join(cam, "archive"))
    yield from scan_folders(root, os.path.join(cam, "legacy"), "legacy")
    yield from scan_scope(root, os.path.join(root, "scope", "recordings"))
    daq = os.path.join(root, "daq-recordings")
    yield from scan_recordings(root, daq)
    yield from scan_folders(root, os.path.join(root, "imported"), "imported", depth=2)
    if runs:
        yield from scan_runs(runs)


def build(root: Optional[str] = None, runs: Optional[str] = DEFAULT_RUNS, full: bool = False,
          log: Optional[Callable[[str], None]] = None, verbose: bool = False) -> dict:
    log = log or (lambda s: print(s, flush=True))
    root = data_root(root)
    if not os.path.isdir(root):
        raise SystemExit(f"data root {root} not found (set {ROOT_ENV} or pass --root)")
    idx = index_dir(root)
    os.makedirs(idx, exist_ok=True)
    t0 = time.time()
    conn = connect(root, create=True)
    old = {r["key"]: r["sig"] for r in conn.execute("SELECT key, sig FROM datasets")}
    stats = Counter(new=0, updated=0, unchanged=0, removed=0)
    seen = set()
    errors = []
    with conn:
        for c in iter_candidates(root, runs):
            if c.key in seen:
                continue
            seen.add(c.key)
            if not full and old.get(c.key) == c.sig:
                stats["unchanged"] += 1
                continue
            if verbose:
                log(f"  reading {c.key}")
            try:
                d = c.parse()
            except Exception as e:                       # one bad dataset never stops the build
                d = _ds("unreadable", c.key, c.key.split(":", 1)[-1], error=f"{type(e).__name__}: {e}"[:300],
                        time_source="none")
            if d.get("error"):
                errors.append(f"{c.key}: {d['error']}")
            _upsert(conn, d, c.sig)
            stats["updated" if c.key in old else "new"] += 1
            if (stats["new"] + stats["updated"]) % 500 == 0:
                log(f"  ... {stats['new'] + stats['updated']} read, {stats['unchanged']} unchanged")
        gone = [k for k in old if k not in seen]
        for k in gone:
            conn.execute("DELETE FROM datasets WHERE key=?", (k,))
            conn.execute("DELETE FROM parts WHERE dataset_key=?", (k,))
            conn.execute("DELETE FROM role_obs WHERE dataset_key=?", (k,))
        stats["removed"] = len(gone)
        stats["roles_assigned"] = assign_roles(conn)

        # The register and the events timeline (re-read every build: they are small and edited by hand).
        sp_path = os.path.join(idx, SPHERES_CSV)
        if not os.path.exists(sp_path):
            _write_csv(sp_path, SPHERE_COLUMNS, [])
        spheres, problems = read_spheres(idx)
        conn.execute("DELETE FROM spheres")
        conn.executemany("INSERT INTO spheres VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                         [(s.get("sphere_id"), s.get("first_unix"), s.get("last_unix"), s.get("first_seen"),
                           s.get("last_seen"), s.get("how_made"), s.get("max_diameter_um"), s.get("fate"),
                           s.get("conditions"), s.get("key_files"), s.get("source"), s.get("confidence"),
                           s.get("notes")) for s in spheres])
        stats["spheres"] = len(spheres)
        stats["datasets_with_spheres"] = link_spheres(conn, spheres)
        events = read_journal(runs)
        manual, p2 = read_manual_events(idx)
        problems += p2
        events = sorted(events + manual, key=lambda e: e["t_unix"])
        conn.execute("DELETE FROM events")
        conn.executemany("INSERT INTO events VALUES (?,?,?,?,?)",
                         [(e["t_unix"], e["time"], e["kind"], e["text"], e["source"]) for e in events])
        stats["events"] = len(events)
        stats["total"] = conn.execute("SELECT COUNT(*) FROM datasets").fetchone()[0]
        elapsed = time.time() - t0
        for k, v in (("last_build_unix", time.time()), ("last_build_local", unix_to_local(time.time())),
                     ("last_build_stats", json.dumps(dict(stats))), ("last_build_s", f"{elapsed:.1f}"),
                     ("root", root), ("runs", runs or "")):
            conn.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (k, str(v)))
    warn = []
    rows = [dict(r) for r in conn.execute("SELECT * FROM datasets ORDER BY start_unix, key")]
    w = _write_csv(os.path.join(idx, CATALOG_CSV), CATALOG_COLUMNS, rows)
    if w:
        warn.append(w)
    w = _write_csv(os.path.join(idx, EVENTS_CSV), EVENT_COLUMNS, events)
    if w:
        warn.append(w)
    conn.close()
    stats["seconds"] = round(time.time() - t0, 1)
    return {"stats": dict(stats), "errors": errors, "problems": problems, "warnings": warn, "root": root}


# --- queries ---------------------------------------------------------------------------------------------------

def _rows(conn, sql, args=()) -> List[dict]:
    out = []
    for r in conn.execute(sql, args):
        d = dict(r)
        try:
            d["extra"] = json.loads(d.get("extra") or "{}")
        except ValueError:
            d["extra"] = {}
        out.append(d)
    return out


def locate(conn, ds: dict, t: float) -> str:
    """Where in a dataset the moment ``t`` falls: frame, file, nearest image or log row. Best effort."""
    try:
        k, s = ds["kind"], ds["start_unix"]
        if s is None:
            return ""
        if k == "recording":
            x = ds["extra"]
            if x.get("timestamps") and os.path.exists(x["timestamps"]):
                import numpy as np
                ts = np.asarray(np.load(x["timestamps"]), dtype=float).ravel()
                rel = ts - ts[0]
                i = int(np.clip(np.searchsorted(rel, t - x["anchor_unix"]), 0, len(rel) - 1))
                if i > 0 and abs(rel[i - 1] - (t - x["anchor_unix"])) < abs(rel[i] - (t - x["anchor_unix"])):
                    i -= 1
                return f"+{t - s:.2f} s, frame {i} of {len(rel)}"
            if ds.get("rate_hz"):
                return f"+{t - s:.2f} s, frame ~{int((t - s) * ds['rate_hz'])}"
            return f"+{t - s:.2f} s"
        if k == "scope_run":
            parts = conn.execute("SELECT name, start_unix, end_unix FROM parts WHERE dataset_key=? "
                                 "ORDER BY idx", (ds["key"],)).fetchall()
            best = None
            for p in parts:
                if p["start_unix"] is None:
                    continue
                gap = 0.0 if p["start_unix"] <= t <= p["end_unix"] else min(abs(t - p["start_unix"]),
                                                                            abs(t - p["end_unix"]))
                if best is None or gap < best[0]:
                    best = (gap, p)
            if best:
                g, p = best
                if g == 0:
                    smp = f", sample {int((t - p['start_unix']) * ds['rate_hz'])}" if ds.get("rate_hz") else ""
                    return f"{p['name']} +{t - p['start_unix']:.3f} s{smp}"
                return f"between files; nearest {p['name']} ({g:.1f} s away)"
            return ""
        if k in ("timelapse", "stills"):
            best = None
            for fn in os.listdir(ds["path"]):
                u = name_time(fn)
                if u is not None and (best is None or abs(u - t) < abs(best[0] - t)):
                    best = (u, fn)
            return f"{best[1]} ({best[0] - t:+.1f} s)" if best else ""
        if k == "archive_day":
            best = None
            with open(os.path.join(ds["path"], "frames.csv"), newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    try:
                        u = float(row["unix_s"])
                    except (KeyError, ValueError):
                        continue
                    if best is None or abs(u - t) < abs(best[0] - t):
                        best = (u, row.get("file", ""))
            return f"{best[1]} ({best[0] - t:+.1f} s)" if best else ""
        if k in ("pressure_log", "grow_log", "run_csv") and ds["extra"].get("tcol"):
            tcol = ds["extra"]["tcol"]
            best = None
            with open(ds["path"], newline="", encoding="utf-8-sig", errors="replace") as f:
                for row in csv.DictReader(f):
                    try:
                        u = float(row.get(tcol) or "")
                    except ValueError:
                        continue
                    if best is None or abs(u - t) < abs(best[0] - t):
                        best = (u, row)
            if not best:
                return ""
            u, row = best
            show = [c for c in ("p4_true", "p4", "p_xe_cube", "p1", "pid_bottom_pv", "pv_bottom", "bottom",
                                "t_lnvessel_base", "tree", "d_um", "n_obj", "held") if c in row][:5]
            vals = ", ".join(f"{c} {_short(row[c])}" for c in show)
            return f"row {row.get('iso') or unix_to_local(u)[11:]} ({u - t:+.1f} s): {vals}"
        if k in ("burst", "watch", "monitor"):
            tl = ds["extra"].get("timeline") or {}
            on = tl.get("nebulizer_on")
            off = tl.get("nebulizer_off")
            extra = f"; nebulizer on +{on:.1f} to +{off:.1f} s" if (k == "burst" and on is not None and off) else ""
            return f"+{t - s:.1f} s{extra}"
        if k == "log":
            timed = log_line_times(ds["path"])[0]
            if timed:
                u, line = min(timed, key=lambda x: abs(x[0] - t))
                return f"({u - t:+.0f} s) {line.strip()[:90]}"
            return ""
    except Exception:
        return ""
    return ""


def _short(v) -> str:
    try:
        f = float(v)
        return f"{f:.4g}"
    except (TypeError, ValueError):
        return str(v)[:12]


def query_at(root: str, t: float, near_s: float = 120.0, n_nearest: int = 8, events_window_s: float = 600.0,
             n_events: int = 12) -> dict:
    conn = connect(root)
    # Analysis folders are left out: their span is when outputs were made or what they cover, not data.
    skip = "kind != 'analysis'"
    cov = _rows(conn, f"SELECT * FROM datasets WHERE {skip} AND start_unix <= ? AND end_unix >= ? "
                      "ORDER BY (end_unix - start_unix), start_unix", (t, t))
    cov.sort(key=lambda d: (d["kind"] in FOLDER_KINDS, d["duration_s"] or 0))
    for d in cov:
        d["where"] = locate(conn, d, t)
    near = _rows(conn, f"SELECT * FROM datasets WHERE {skip} AND NOT (start_unix <= ? AND end_unix >= ?) AND "
                       "end_unix >= ? AND start_unix <= ?", (t, t, t - near_s, t + near_s))
    for d in near:
        d["gap_s"] = (d["start_unix"] - t) if d["start_unix"] > t else (d["end_unix"] - t)
        d["where"] = locate(conn, d, t) if d["kind"] in ("timelapse", "stills", "archive_day") else ""
    near.sort(key=lambda d: abs(d["gap_s"]))
    nearest = []
    if not cov and not near:
        before = _rows(conn, f"SELECT * FROM datasets WHERE {skip} AND end_unix < ? ORDER BY end_unix DESC "
                             "LIMIT ?", (t, n_nearest))
        after = _rows(conn, f"SELECT * FROM datasets WHERE {skip} AND start_unix > ? ORDER BY start_unix "
                            "LIMIT ?", (t, n_nearest))
        for d in before:
            d["gap_s"] = d["end_unix"] - t
        for d in after:
            d["gap_s"] = d["start_unix"] - t
        nearest = sorted(before + after, key=lambda d: abs(d["gap_s"]))[:n_nearest]
    spheres, _ = read_spheres(index_dir(root))
    in_trap, close = [], []
    for s in spheres:
        w = sphere_window(s)
        if not w:
            continue
        if w[0] <= t <= w[1]:
            in_trap.append(s)
        elif w[0] - 600 <= t <= w[1] + 600:
            close.append(dict(s, gap_s=(w[0] - t) if t < w[0] else (w[1] - t)))
    close.sort(key=lambda s: abs(s["gap_s"]))
    ev = [dict(r) for r in conn.execute("SELECT * FROM events WHERE t_unix BETWEEN ? AND ? ",
                                        (t - events_window_s, t + events_window_s))]
    ev = sorted(sorted(ev, key=lambda e: abs(e["t_unix"] - t))[:n_events], key=lambda e: e["t_unix"])
    conn.close()
    caveat = t >= parse_when(ROLE_CAVEAT_FROM) and any(
        r in (d.get("roles") or "") for d in cov + near for r in ("topdown", "wide", "scatter", "qpdview"))
    return {"t_unix": t, "local": unix_to_local(t, with_ms=True), "covering": cov, "nearby": near,
            "nearest": nearest, "spheres": in_trap, "spheres_nearby": close, "events": ev,
            "role_caveat": ROLE_CAVEAT if caveat else ""}


def query_find(root: str, t_from: Optional[float] = None, t_to: Optional[float] = None,
               kinds: Optional[List[str]] = None, camera: Optional[str] = None, text: Optional[str] = None,
               sphere: Optional[str] = None, limit: int = 500) -> List[dict]:
    conn = connect(root)
    sql, args = "SELECT * FROM datasets WHERE 1=1", []
    if t_from is not None:
        sql += " AND end_unix >= ?"
        args.append(t_from)
    if t_to is not None:
        sql += " AND start_unix <= ?"
        args.append(t_to)
    if kinds:
        sql += f" AND kind IN ({','.join('?' * len(kinds))})"
        args += kinds
    if camera:
        sql += " AND (lower(cameras) LIKE ? OR lower(roles) LIKE ?)"
        args += [f"%{camera.lower()}%"] * 2
    if text:
        sql += " AND (lower(path) LIKE ? OR lower(notes) LIKE ? OR lower(settings) LIKE ? OR lower(name) LIKE ?)"
        args += [f"%{text.lower()}%"] * 4
    if sphere:
        sql += " AND (';' || spheres || ';') LIKE ?"
        args.append(f"%;{sphere};%")
    sql += " ORDER BY start_unix, key LIMIT ?"
    args.append(limit)
    out = _rows(conn, sql, args)
    conn.close()
    return out


def query_sphere(root: str, sid: str, pad: float = 60.0) -> dict:
    spheres, problems = read_spheres(index_dir(root))
    match = [s for s in spheres if s["sphere_id"].lower() == sid.lower()]
    if not match:
        cand = [s["sphere_id"] for s in spheres if sid.lower() in s["sphere_id"].lower()]
        raise SystemExit(f"no sphere {sid} in the register" + (f" (did you mean {', '.join(cand[:8])}?)"
                                                               if cand else ""))
    s = match[0]
    w = sphere_window(s, pad)
    data, events = [], []
    if w:
        conn = connect(root)
        data = _rows(conn, "SELECT * FROM datasets WHERE start_unix <= ? AND end_unix >= ? ORDER BY start_unix",
                     (w[1], w[0]))
        data = [d for d in data if d["kind"] not in FOLDER_KINDS]
        for d in data:
            d["where"] = locate(conn, d, max(s["first_unix"], d["start_unix"]))
        events = [dict(r) for r in conn.execute("SELECT * FROM events WHERE t_unix BETWEEN ? AND ? "
                                                "ORDER BY t_unix", w)]
        conn.close()
    caveat = bool(w) and w[1] >= parse_when(ROLE_CAVEAT_FROM) and any(
        r in (d.get("roles") or "") for d in data for r in ("topdown", "wide", "scatter", "qpdview"))
    return {"sphere": s, "window": [unix_to_local(w[0]), unix_to_local(w[1])] if w else None, "pad_s": pad,
            "datasets": data, "events": events, "role_caveat": ROLE_CAVEAT if caveat else ""}


def query_spheres(root: str, text: Optional[str] = None, confidence: Optional[str] = None,
                  t_from: Optional[float] = None, t_to: Optional[float] = None) -> Tuple[List[dict], List[str]]:
    spheres, problems = read_spheres(index_dir(root))
    try:
        conn = connect(root)
        rows = conn.execute("SELECT kind, spheres FROM datasets WHERE spheres != ''").fetchall()
        conn.close()
    except SystemExit:
        rows = []
    counts = defaultdict(Counter)
    for r in rows:
        for sid in (r["spheres"] or "").split(";"):
            if sid:
                counts[sid][r["kind"]] += 1
    out = []
    for s in spheres:
        if text and text.lower() not in " ".join(str(v) for v in s.values()).lower():
            continue
        if confidence and confidence.lower() not in (s.get("confidence") or "").lower():
            continue
        w = sphere_window(s)
        if t_from is not None and (not w or w[1] < t_from):
            continue
        if t_to is not None and (not w or w[0] > t_to):
            continue
        c = counts.get(s["sphere_id"], Counter())
        out.append(dict(s, data=", ".join(f"{v} {k}" for k, v in sorted(c.items()))))
    return out, problems


def query_summary(root: str) -> dict:
    conn = connect(root)
    kinds = [dict(r) for r in conn.execute(
        "SELECT kind, COUNT(*) n, SUM(bytes) bytes, SUM(frames) frames, MIN(start_unix) first, "
        "MAX(end_unix) last FROM datasets GROUP BY kind ORDER BY kind")]
    for k in kinds:
        k["first_local"], k["last_local"] = unix_to_local(k["first"]), unix_to_local(k["last"])
    months = defaultdict(lambda: {"n": 0, "bytes": 0, "kinds": Counter()})
    for r in conn.execute("SELECT kind, start_local, bytes FROM datasets WHERE start_unix IS NOT NULL"):
        m = (r["start_local"] or "")[:7]
        months[m]["n"] += 1
        months[m]["bytes"] += r["bytes"] or 0
        months[m]["kinds"][r["kind"]] += 1
    tot = conn.execute("SELECT COUNT(*) n, SUM(bytes) b, MIN(start_unix) a, MAX(end_unix) z FROM datasets "
                       "WHERE kind NOT IN ('analysis')").fetchone()
    errors = [dict(r) for r in conn.execute("SELECT key, kind, error FROM datasets WHERE error != '' "
                                            "ORDER BY key")]
    untimed = [dict(r) for r in conn.execute("SELECT key, kind, time_source FROM datasets WHERE start_unix IS "
                                             "NULL OR time_source LIKE 'none%' ORDER BY key")]
    weak = [dict(r) for r in conn.execute("SELECT kind, time_source, COUNT(*) n FROM datasets "
                                          "GROUP BY kind, time_source ORDER BY kind, n DESC")]
    meta = {r["key"]: r["value"] for r in conn.execute("SELECT * FROM meta")}
    n_ev = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    n_sp = conn.execute("SELECT COUNT(*) FROM spheres").fetchone()[0]
    conn.close()
    return {"kinds": kinds, "months": {m: {"n": v["n"], "bytes": v["bytes"], "kinds": dict(v["kinds"])}
                                       for m, v in sorted(months.items())},
            "total": {"n": tot["n"], "bytes": tot["b"], "first": unix_to_local(tot["a"]),
                      "last": unix_to_local(tot["z"])},
            "errors": errors, "untimed": untimed, "time_sources": weak, "meta": meta, "events": n_ev,
            "spheres": n_sp}


# --- output ----------------------------------------------------------------------------------------------------

def _cell(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:.6g}"
    return str(v).replace("\n", " ").replace("\r", " ")


def table(rows: List[dict], cols: List[Tuple[str, str, int]], out=None) -> None:
    """cols: (header, key or callable, max width)."""
    out = out or sys.stdout
    if not rows:
        out.write("  (none)\n")
        return
    data = [[_cell(k(r) if callable(k) else r.get(k)) for (_, k, _) in cols] for r in rows]
    widths = [min(mw, max([len(h)] + [len(d[i]) for d in data])) for i, (h, _, mw) in enumerate(cols)]

    def fit(s, w):
        return s if len(s) <= w else s[:max(1, w - 2)] + ".."
    out.write("  " + "  ".join(h.ljust(w) for (h, _, _), w in zip(cols, widths)).rstrip() + "\n")
    out.write("  " + "  ".join("-" * w for w in widths) + "\n")
    for d in data:
        out.write("  " + "  ".join(fit(c, w).ljust(w) for c, w in zip(d, widths)).rstrip() + "\n")


def _cam_role(d) -> str:
    """'closeup (zelux-32943)' for one camera; the roles alone for a multi-camera capture."""
    cams, roles = d.get("cameras") or "", d.get("roles") or ""
    if roles and cams and "," not in cams:
        return f"{roles} ({cams})"
    return roles or cams


def _shortpath(d) -> str:
    k = d.get("key") or ""
    return k.split(":", 1)[-1] if ":" in k else (d.get("path") or "")


DS_COLS = [("id", "id", 6), ("kind", "kind", 12), ("start", "start_local", 19), ("end", lambda d: (
    d.get("end_local") or "")[11:] if (d.get("end_local") or "")[:10] == (d.get("start_local") or "")[:10]
    else d.get("end_local"), 19), ("length", lambda d: fmt_dur(d.get("duration_s")), 8),
    ("camera / role", _cam_role, 28), ("rate", "rate", 14), ("size", lambda d: fmt_bytes(d.get("bytes")), 9),
    ("path", _shortpath, 70)]


def _json_default(o):
    return str(o)


def _dump(obj) -> None:
    def clean(d):
        if isinstance(d, dict):
            return {k: clean(v) for k, v in d.items() if k not in ("sig",)}
        if isinstance(d, list):
            return [clean(x) for x in d]
        return d
    print(json.dumps(clean(obj), indent=1, default=_json_default, ensure_ascii=False))


def print_at(res: dict) -> None:
    print(f"At {res['local']} (unix {res['t_unix']:.3f})")
    print(f"\nCOVERING THIS MOMENT ({len(res['covering'])}):")
    table(res["covering"], DS_COLS[:6] + [("where in it", "where", 46), ("path", _shortpath, 70)])
    if res["nearby"]:
        print(f"\nCLOSE BY, within +/-2 min, not covering ({len(res['nearby'])}):")
        table(res["nearby"], [("gap", lambda d: f"{d['gap_s']:+.1f} s", 9)] + DS_COLS[:6] +
              [("nearest frame", "where", 40), ("path", _shortpath, 70)])
    if res["nearest"]:
        print("\nNOTHING COVERS IT. NEAREST DATA (nearest first):")
        table(res["nearest"], [("gap", lambda d: fmt_dur(abs(d["gap_s"])) + (" before" if d["gap_s"] < 0
                                                                            else " after"), 14)] + DS_COLS)
    print("\nSPHERES IN THE TRAP (register):")
    table(res["spheres"], SPHERE_COLS)
    if res["spheres_nearby"]:
        print("  within 10 min: " + ", ".join(f"{s['sphere_id']} ({fmt_dur(abs(s['gap_s']))} "
                                               f"{'later' if s['gap_s'] > 0 else 'earlier'})"
                                               for s in res["spheres_nearby"][:6]))
    print("\nEVENTS NEARBY (journal, nearest few, in time order):")
    table(res["events"], EV_COLS)
    if res.get("role_caveat"):
        print(f"\nNote: {res['role_caveat']}")


SPHERE_COLS = [("sphere", "sphere_id", 13), ("first seen", "first_seen", 19), ("last seen", "last_seen", 19),
               ("how made", "how_made", 26), ("max um", "max_diameter_um", 6), ("fate", "fate", 30),
               ("confidence", "confidence", 10)]
EV_COLS = [("time", "time", 19), ("kind", "kind", 8), ("text", "text", 120)]


def print_sphere(res: dict) -> None:
    s = res["sphere"]
    print(f"{s['sphere_id']}")
    for c in SPHERE_COLUMNS[1:]:
        if s.get(c):
            print(f"  {c:16s} {s[c]}")
    if not res["window"]:
        print("\n  (no first_seen: cannot look up data)")
        return
    print(f"\nDATA OVERLAPPING {res['window'][0]} to {res['window'][1]} (window padded by {res['pad_s']:g} s), "
          f"'where' = at first_seen:")
    table(res["datasets"], DS_COLS[:6] + [("where", "where", 44), ("path", _shortpath, 70)])
    print("\nEVENTS IN THE WINDOW:")
    table(res["events"], EV_COLS)
    if res.get("role_caveat"):
        print(f"\nNote: {res['role_caveat']}")


def print_summary(res: dict) -> None:
    m = res["meta"]
    t = res["total"]
    print(f"Catalog of {m.get('root', '')} (+ runs: {m.get('runs', '')}), built {m.get('last_build_local', '')} "
          f"in {m.get('last_build_s', '')} s")
    print(f"  {t['n']} datasets, {fmt_bytes(t['bytes'])}, from {t['first']} to {t['last']} "
          f"(analysis folders not counted in the dates); {res['events']} events; {res['spheres']} spheres in "
          f"the register")
    print("\nBY KIND:")
    table(res["kinds"], [("kind", "kind", 16), ("n", "n", 6), ("size", lambda d: fmt_bytes(d["bytes"]), 9),
                         ("frames/rows", "frames", 12), ("first", "first_local", 19), ("last", "last_local", 19)])
    print("\nBY MONTH (by start):")
    table([dict(month=k, **v) for k, v in res["months"].items()],
          [("month", "month", 8), ("n", "n", 6), ("size", lambda d: fmt_bytes(d["bytes"]), 9),
           ("kinds", lambda d: ", ".join(f"{v} {k}" for k, v in sorted(d["kinds"].items())), 110)])
    print("\nTIME SOURCES:")
    table(res["time_sources"], [("kind", "kind", 16), ("n", "n", 6), ("time from", "time_source", 80)])
    print(f"\nUNREADABLE OR WITH ERRORS ({len(res['errors'])}):")
    table(res["errors"][:30], [("kind", "kind", 12), ("dataset", "key", 70), ("error", "error", 80)])
    print(f"\nNO TIME ({len(res['untimed'])}):")
    table(res["untimed"][:30], [("kind", "kind", 12), ("dataset", "key", 70), ("why", "time_source", 70)])


# --- CLI -------------------------------------------------------------------------------------------------------

def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.dataindex",
                                 description="The xsphere data catalog and sphere register "
                                             "(see D:\\xsphere-data\\index\\README.md).")
    ap.add_argument("--root", help=f"data root (default ${ROOT_ENV}, else {DEFAULT_ROOT})")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="scan the data and update the catalog (incremental)")
    b.add_argument("--full", action="store_true", help="re-read every dataset, not just changed ones")
    b.add_argument("--runs", default=DEFAULT_RUNS, help="the repo's runs folder (read-only)")
    b.add_argument("--no-runs", action="store_true", help="skip runs\\ (logs, bench captures, journal)")
    b.add_argument("--verbose", action="store_true", help="print every dataset as it is read")
    a = sub.add_parser("at", help="everything covering a moment")
    a.add_argument("when", nargs="+", help='e.g. "2026-11-05 18:46:10" (local time)')
    a.add_argument("--near", type=float, default=120.0, help="also list data within this many s (default 120)")
    a.add_argument("--events", type=float, default=10.0, help="events within this many min (default 10)")
    f = sub.add_parser("find", help="datasets overlapping a time range, by kind/camera/text")
    f.add_argument("--from", dest="t_from")
    f.add_argument("--to", dest="t_to")
    f.add_argument("--kind", help="comma list, e.g. recording,scope_run")
    f.add_argument("--camera", help="camera or role, e.g. closeup, zelux-32943, ids")
    f.add_argument("--text", help="text in the path, name, notes or settings")
    f.add_argument("--sphere", help="datasets linked to this sphere id")
    f.add_argument("--limit", type=int, default=500)
    s1 = sub.add_parser("sphere", help="one sphere: its register row and the data overlapping it")
    s1.add_argument("sphere_id")
    s1.add_argument("--pad", type=float, default=60.0, help="widen the window by this many s (default 60)")
    s2 = sub.add_parser("spheres", help="the sphere register")
    s2.add_argument("--text")
    s2.add_argument("--confidence")
    s2.add_argument("--from", dest="t_from")
    s2.add_argument("--to", dest="t_to")
    sub.add_parser("summary", help="totals by kind and month, first and last dates, problems")
    args = ap.parse_args(argv)
    root = data_root(args.root)

    if args.cmd == "build":
        res = build(root, runs=None if args.no_runs else args.runs, full=args.full, verbose=args.verbose)
        if args.json:
            _dump(res)
        else:
            st = res["stats"]
            print(f"Catalog {os.path.join(index_dir(root), DB_NAME)}: {st.get('total', 0)} datasets "
                  f"({st.get('new', 0)} new, {st.get('updated', 0)} re-read, {st.get('unchanged', 0)} unchanged, "
                  f"{st.get('removed', 0)} removed) in {st.get('seconds')} s; {st.get('events', 0)} events; "
                  f"{st.get('spheres', 0)} spheres, linked to {st.get('datasets_with_spheres', 0)} datasets.")
            for k, lst in (("errors", res["errors"]), ("register/events problems", res["problems"]),
                           ("warnings", res["warnings"])):
                if lst:
                    print(f"{k} ({len(lst)}):")
                    for x in lst[:40]:
                        print(f"  {x}")
        return 0
    if args.cmd == "at":
        t = parse_when(" ".join(args.when))
        res = query_at(root, t, near_s=args.near, events_window_s=args.events * 60)
        _dump(res) if args.json else print_at(res)
        return 0
    if args.cmd == "find":
        rows = query_find(root, parse_when(args.t_from) if args.t_from else None,
                          parse_when(args.t_to, end_of_day=True) if args.t_to else None,
                          [k.strip() for k in args.kind.split(",")] if args.kind else None,
                          args.camera, args.text, args.sphere, args.limit)
        if args.json:
            _dump(rows)
        else:
            print(f"{len(rows)} datasets" + (" (limit reached)" if len(rows) >= args.limit else "") + ":")
            table(rows, DS_COLS + [("spheres", "spheres", 30), ("notes", "notes", 60)])
        return 0
    if args.cmd == "sphere":
        res = query_sphere(root, args.sphere_id, args.pad)
        _dump(res) if args.json else print_sphere(res)
        return 0
    if args.cmd == "spheres":
        rows, problems = query_spheres(root, args.text, args.confidence,
                                       parse_when(args.t_from) if args.t_from else None,
                                       parse_when(args.t_to, end_of_day=True) if args.t_to else None)
        if args.json:
            _dump({"spheres": rows, "problems": problems})
        else:
            print(f"{len(rows)} spheres in {os.path.join(index_dir(root), SPHERES_CSV)}:")
            table(rows, SPHERE_COLS + [("data overlapping", "data", 60)])
            for p in problems:
                print(f"  problem: {p}")
        return 0
    if args.cmd == "summary":
        res = query_summary(root)
        _dump(res) if args.json else print_summary(res)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
