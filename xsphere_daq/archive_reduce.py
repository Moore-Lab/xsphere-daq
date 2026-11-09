"""Thin the always-on camera archive: 1 Hz for two weeks, one frame per 100 s forever (2026-11-08).

The camera dock saves every camera at 1 Hz into ``<root>\\camera\\archive`` (the contract is in
``D:\\xsphere-data\\README.md``, "The always-on archive"):

    camera\\archive\\<YYYY-MM-DD>\\<camera>\\<HH>\\<camera>_<YYYYMMDD>_<HHMMSS>_<ffffff>.png   (local time)
    camera\\archive\\<YYYY-MM-DD>\\<camera>\\frames.csv   unix_s,local_time,file,width,height,...  (file = HH/name.png)

Lucas (11-08): every two weeks, take the archive data older than two weeks and decimate it, so there is always
1 Hz for at least two weeks after recording and 10 mHz forever. The rule, per day folder whose day ended more
than ``--older-than-days`` (14) days ago and that has no ``REDUCED.json``:

    per camera, keep the FIRST frame in each 100 s bin, floor(unix_s / 100); delete the others;
    rewrite frames.csv with the kept rows; then write <day>\\REDUCED.json (last).

Usage:

    python -m xsphere_daq.archive_reduce                      # root: $XSPHERE_DATA_ROOT, else D:\\xsphere-data
    python -m xsphere_daq.archive_reduce --dry-run            # say what it would do, change nothing
    python -m xsphere_daq.archive_reduce --dry-run --verbose  # ... and list every file it would delete
    python -m xsphere_daq.archive_reduce --only-day 2026-11-08
    python -m xsphere_daq.archive_reduce --root D:\\xsphere-data --older-than-days 14 --keep-every-s 100

Scheduled every 14 days at 03:30 as the Windows task "xsphere archive reduce", through
``xsphere_daq\\archive_reduce_task.cmd`` (it logs to ``<root>\\camera\\archive\\reduce_task.log``). Each day
processed also gets one JSON line in ``<root>\\camera\\archive\\reduce_log.jsonl``. Exit code 0 = done (or
nothing to do), 1 = something was left for the next run (see the errors), 2 = refused to start.

Safety. This program deletes files by design, so it only ever deletes a ``.png`` that is
  - inside ``<root>\\camera\\archive\\<YYYY-MM-DD>\\<camera>\\<HH>\\``, reached without any junction or symlink
    (none is followed; a linked day, camera or hour folder or file is left and reported),
  - named exactly ``<camera>_<YYYYMMDD>_<HHMMSS>_<ffffff>.png`` with the date and hour of its folders,
  - a plain file, in a day folder that qualifies: date + 1 day <= now - older_than_days (today and recent days
    are never touched; --older-than-days is at least 1).
Anything else is left where it is and reported (``unexpected``). ``camera\\captures`` (snapshots, manual
timelapses), ``camera\\recordings`` and everything outside ``camera\\archive`` are never looked at.

What to keep is decided from the timestamps: ``unix_s`` from frames.csv when the file is listed there, otherwise the
file name (local time, converted with this PC's time zone, as unix_s is written; in the repeated hour when the
clocks go back, the file's modified time picks which of the two it was). A frame listed in frames.csv but missing
on disk is not an error (counted as ``missing_files``, its row dropped). A frame on disk that frames.csv does not
list still follows the rule, by its name (``unlisted_files``). Rows the program does not understand are kept as
they are. Deletes come first, then frames.csv (tmp + os.replace), then REDUCED.json, so an interrupted run is
simply redone next time; a day with any error gets no REDUCED.json. Running twice changes nothing.
Hour folders left empty are removed; day and camera folders and frames.csv never are.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import os
import re
import stat
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Callable, Dict, List, Optional

PROGRAM = "xsphere_daq/archive_reduce.py"
DEFAULT_ROOT = r"D:\xsphere-data"
ROOT_ENV = "XSPHERE_DATA_ROOT"
LOG_NAME = "reduce_log.jsonl"
MARKER = "REDUCED.json"
CSV_NAME = "frames.csv"
# Files the program (or its task wrapper) keeps at the archive's top level: not day folders, not reported.
ARCHIVE_OWN_FILES = {LOG_NAME, "reduce_task.log"}

DAY_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
HOUR_RE = re.compile(r"^([01]\d|2[0-3])$")
CAM_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
NAME_TIME_TOLERANCE_US = 60 * 1_000_000   # unix_s vs file name: more than this apart is reported (time_mismatch)
MAX_LISTED = 50                           # unexpected paths kept per day in the log / REDUCED.json


# --- small helpers ------------------------------------------------------------------------------------------

def _is_link(st: os.stat_result) -> bool:
    """A symlink, a junction or any other reparse point (never followed, never deleted)."""
    if stat.S_ISLNK(st.st_mode):
        return True
    return bool(getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _norm(p: str) -> str:
    return os.path.normcase(os.path.abspath(p))


def _inside(path: str, base: str) -> bool:
    """True if ``path`` is strictly below ``base`` (both compared as given, case-insensitively on Windows)."""
    p, b = _norm(path), _norm(base)
    try:
        return os.path.commonpath([p, b]) == b and p != b
    except ValueError:            # different drives
        return False


def frame_pattern(camera: str) -> "re.Pattern[str]":
    return re.compile(re.escape(camera) + r"_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})_(\d{6})\.png")


def name_local_time(camera: str, name: str) -> Optional[dt.datetime]:
    """The naive local time in a contract file name, or None if the name is not a contract name."""
    m = frame_pattern(camera).fullmatch(name)
    if not m:
        return None
    y, mo, d, h, mi, s, us = (int(g) for g in m.groups())
    try:
        return dt.datetime(y, mo, d, h, mi, s, us)
    except ValueError:
        return None


def local_to_unix_us(t: dt.datetime, mtime_s: Optional[float] = None) -> int:
    """Naive local time -> integer unix microseconds, with this PC's time zone.

    In the hour repeated when the clocks go back, a name is ambiguous: of the two readings the one closer to the
    file's modified time ``mtime_s`` wins (the frame is written within a second of being taken)."""
    base = t.replace(microsecond=0)
    s0 = int(base.replace(fold=0).timestamp())
    s1 = int(base.replace(fold=1).timestamp())
    s = s0
    if s1 != s0 and mtime_s is not None and abs(s1 - mtime_s) < abs(s0 - mtime_s):
        s = s1
    return s * 1_000_000 + t.microsecond


def parse_unix_us(text: str) -> Optional[int]:
    try:
        d = Decimal(str(text).strip())
    except (InvalidOperation, ValueError):
        return None
    if not d.is_finite():
        return None
    return int((d * 1_000_000).to_integral_value())


def _norm_key(file_field: str) -> str:
    k = str(file_field).strip().replace("\\", "/")
    while k.startswith("./"):
        k = k[2:]
    return k


def _atomic_write(path: str, data: bytes) -> None:
    tmp = f"{path}.tmp-{os.getpid()}"
    try:
        with open(tmp, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            if os.path.lexists(tmp):
                os.remove(tmp)    # our own temp file, never a frame
        except OSError:
            pass
        raise


# --- the one place that deletes -------------------------------------------------------------------------------

class Refused(Exception):
    pass


def safe_unlink(path: str, archive: str) -> int:
    """Delete one archive frame after re-checking everything; returns the bytes freed (0 if already gone).

    Raises Refused for anything that is not a plain contract .png at <archive>/<day>/<camera>/<HH>/, reached
    without links."""
    if not _inside(path, archive):
        raise Refused(f"outside the archive: {path}")
    rel = os.path.relpath(os.path.abspath(path), os.path.abspath(archive))
    parts = rel.split(os.sep)
    if len(parts) != 4:
        raise Refused(f"not <day>/<camera>/<HH>/<frame>: {path}")
    day, cam, hh, name = parts
    m_day = DAY_RE.fullmatch(day)
    if not m_day or not HOUR_RE.fullmatch(hh) or not CAM_RE.fullmatch(cam):
        raise Refused(f"not <day>/<camera>/<HH>/<frame>: {path}")
    # The name must follow the contract, for the camera and the day and hour folders it is in.
    t = name_local_time(cam, name)
    if t is None:
        raise Refused(f"not a contract frame name: {path}")
    if (t.strftime("%Y-%m-%d"), f"{t.hour:02d}") != (day, hh):
        raise Refused(f"name does not match its folders: {path}")
    # No link anywhere from the archive down, and the archive itself is not a link.
    probe = os.path.abspath(archive)
    for comp in [None] + parts[:-1]:
        if comp is not None:
            probe = os.path.join(probe, comp)
        try:
            st = os.lstat(probe)
        except FileNotFoundError:
            return 0
        if _is_link(st) or not stat.S_ISDIR(st.st_mode):
            raise Refused(f"link or not a folder on the way: {probe}")
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return 0
    if _is_link(st) or not stat.S_ISREG(st.st_mode):
        raise Refused(f"not a plain file: {path}")
    try:
        os.remove(path)
    except FileNotFoundError:
        return 0
    return int(st.st_size)


# --- per camera-day --------------------------------------------------------------------------------------------

@dataclass
class Frame:
    key: str            # "HH/name.png", as frames.csv writes it
    path: str
    size: int
    mtime: float
    name_t: dt.datetime
    t_us: Optional[int] = None
    listed: bool = False


@dataclass
class CamResult:
    camera: str
    kept: int = 0
    removed: int = 0
    bytes_freed: int = 0
    unlisted_files: int = 0
    missing_files: int = 0
    unexpected: int = 0
    frames_csv: bool = False
    csv_rows_kept_as_is: int = 0     # rows the program did not understand, left in frames.csv
    bad_time_rows: int = 0           # listed frames whose unix_s did not parse (their name was used)
    time_mismatch: int = 0           # listed frames whose unix_s is > 60 s from their name
    empty_hours_removed: int = 0
    errors: List[str] = field(default_factory=list)
    unexpected_paths: List[str] = field(default_factory=list)
    to_delete: List[str] = field(default_factory=list)

    def summary(self) -> dict:
        return {"kept": self.kept, "removed": self.removed, "bytes_freed": self.bytes_freed,
                "unlisted_files": self.unlisted_files, "missing_files": self.missing_files,
                "unexpected": self.unexpected, "frames_csv": self.frames_csv,
                "csv_rows_kept_as_is": self.csv_rows_kept_as_is, "bad_time_rows": self.bad_time_rows,
                "time_mismatch": self.time_mismatch, "empty_hours_removed": self.empty_hours_removed,
                "errors": list(self.errors)}

    def _odd(self, path: str, why: str) -> None:
        self.unexpected += 1
        if len(self.unexpected_paths) < MAX_LISTED:
            self.unexpected_paths.append(f"{path}  ({why})")


def _read_csv(path: str):
    """(header, rows, line terminator, BOM?, unix_s column, file column) of frames.csv; ValueError if unusable."""
    with open(path, "rb") as f:
        raw = f.read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    term = "\r\n" if text.split("\n", 1)[0].endswith("\r") else "\n"
    rows = list(csv.reader(io.StringIO(text, newline="")))
    if not rows:
        raise ValueError("frames.csv is empty (no header)")
    header = rows[0]
    cols = [c.strip() for c in header]
    if "unix_s" not in cols or "file" not in cols:
        raise ValueError(f"frames.csv header has no unix_s/file columns: {header!r}")
    return header, [r for r in rows[1:] if r], term, bom, cols.index("unix_s"), cols.index("file")


def reduce_camera(cam_path: str, camera: str, day: dt.date, archive: str, period_us: int,
                  dry_run: bool) -> CamResult:
    res = CamResult(camera)
    day_s = day.strftime("%Y-%m-%d")

    # 1. What is on disk. Only plain, contract-named files in plain hour folders are frames.
    frames: Dict[str, Frame] = {}
    left_keys = set()                  # contract names left for safety (their frames.csv rows stay)
    hours: Dict[str, str] = {}
    csv_path = os.path.join(cam_path, CSV_NAME)
    for e in sorted(os.scandir(cam_path), key=lambda e: e.name):
        st = e.stat(follow_symlinks=False)
        if e.name == CSV_NAME:
            if _is_link(st) or not stat.S_ISREG(st.st_mode):
                res.errors.append(f"{csv_path} is a link or not a file: camera left alone")
                return res
            continue
        if _is_link(st):
            res._odd(e.path, "link, not followed")
        elif stat.S_ISDIR(st.st_mode) and HOUR_RE.fullmatch(e.name):
            hours[e.name] = e.path
        else:
            res._odd(e.path, "not an hour folder")
    for hh, hpath in sorted(hours.items()):
        for e in sorted(os.scandir(hpath), key=lambda e: e.name):
            st = e.stat(follow_symlinks=False)
            t = name_local_time(camera, e.name)
            key = f"{hh}/{e.name}"
            if _is_link(st):
                res._odd(e.path, "link, not followed")
                if t is not None:
                    left_keys.add(key)
            elif not stat.S_ISREG(st.st_mode):
                res._odd(e.path, "not a plain file")
            elif t is None:
                res._odd(e.path, "not a contract frame name")
            elif (t.strftime("%Y-%m-%d"), f"{t.hour:02d}") != (day_s, hh):
                res._odd(e.path, "name does not match its day/hour folder")
                left_keys.add(key)
            else:
                frames[key] = Frame(key, e.path, int(st.st_size), float(st.st_mtime), t)

    # 2. frames.csv: unix_s for the frames it lists.
    header = rows = term = None
    bom = False
    keep_row = []                      # per row: None = not ours (keep as is), else the frame key
    if os.path.lexists(csv_path):
        res.frames_csv = True
        try:
            header, rows, term, bom, i_t, i_f = _read_csv(csv_path)
        except (OSError, ValueError, UnicodeDecodeError, csv.Error) as exc:
            res.errors.append(f"{csv_path}: {exc}: camera left alone")
            return res
        missing = set()
        for r in rows:
            key = _norm_key(r[i_f]) if len(r) > i_f else ""
            hh, _, name = key.partition("/")
            if not (HOUR_RE.fullmatch(hh) and "/" not in name and name_local_time(camera, name)):
                keep_row.append(None)
                res.csv_rows_kept_as_is += 1
                continue
            keep_row.append(key)
            f = frames.get(key)
            if f is None:
                if key not in left_keys:
                    missing.add(key)
                continue
            if f.listed:
                continue                # a duplicate row: the first one's time counts
            f.listed = True
            t_us = parse_unix_us(r[i_t]) if len(r) > i_t else None
            if t_us is None:
                res.bad_time_rows += 1
            else:
                f.t_us = t_us
        res.missing_files = len(missing)

    # 3. Times; the name for frames frames.csv doesn't list (or whose unix_s is unreadable).
    for f in frames.values():
        name_us = local_to_unix_us(f.name_t, f.mtime)
        if f.t_us is None:
            f.t_us = name_us
        elif abs(f.t_us - name_us) > NAME_TIME_TOLERANCE_US:
            res.time_mismatch += 1
        if not f.listed:
            res.unlisted_files += 1

    # 4. The rule: the first frame in each bin.
    seen_bins = set()
    keep, drop = [], []
    for f in sorted(frames.values(), key=lambda f: (f.t_us, f.key)):
        b = f.t_us // period_us
        if b in seen_bins:
            drop.append(f)
        else:
            seen_bins.add(b)
            keep.append(f)
    res.kept = len(keep)
    res.removed = len(drop)
    res.to_delete = [f.path for f in drop]

    hour_counts: Dict[str, int] = {}
    for hh, hpath in hours.items():
        try:
            hour_counts[hh] = len(os.listdir(hpath))
        except OSError:
            hour_counts[hh] = -1
    dropped_per_hour: Dict[str, int] = {}
    for f in drop:
        hh = f.key.split("/", 1)[0]
        dropped_per_hour[hh] = dropped_per_hour.get(hh, 0) + 1

    if dry_run:
        res.bytes_freed = sum(f.size for f in drop)
        res.empty_hours_removed = sum(1 for hh, n in hour_counts.items() if n == dropped_per_hour.get(hh, 0))
        return res

    # 5. Act: delete, then frames.csv, then empty hour folders.
    failed = set()
    removed = 0
    for f in drop:
        try:
            res.bytes_freed += safe_unlink(f.path, archive)
            removed += 1
        except (Refused, OSError) as exc:
            failed.add(f.key)
            if len(res.errors) < MAX_LISTED:
                res.errors.append(f"not deleted: {f.path}: {exc}")
    res.removed = removed
    res.to_delete = [f.path for f in drop if f.key not in failed]
    if failed:
        res.errors.append(f"{len(failed)} frame(s) could not be deleted (left; frames.csv keeps their rows)")

    if header is not None:
        stay = {f.key for f in keep} | failed | left_keys
        out_rows = [r for r, k in zip(rows, keep_row) if k is None or k in stay]
        if len(out_rows) != len(rows):
            buf = io.StringIO(newline="")
            w = csv.writer(buf, lineterminator=term)
            w.writerow(header)
            w.writerows(out_rows)
            try:
                _atomic_write(csv_path, (b"\xef\xbb\xbf" if bom else b"") + buf.getvalue().encode("utf-8"))
            except OSError as exc:
                res.errors.append(f"{csv_path} not rewritten: {exc}")

    for hh, hpath in sorted(hours.items()):
        try:
            st = os.lstat(hpath)
            if not _is_link(st) and stat.S_ISDIR(st.st_mode) and not os.listdir(hpath):
                os.rmdir(hpath)
                res.empty_hours_removed += 1
        except OSError as exc:
            res.errors.append(f"{hpath}: {exc}")
    return res


# --- per day / whole archive ------------------------------------------------------------------------------------

def qualifies(day: dt.date, now: dt.datetime, older_than_days: float) -> bool:
    """The day ended (local midnight after it) at least ``older_than_days`` before ``now``."""
    end = dt.datetime.combine(day + dt.timedelta(days=1), dt.time())
    return end <= now - dt.timedelta(days=older_than_days)


def _parse_day(name: str) -> Optional[dt.date]:
    m = DAY_RE.fullmatch(name)
    if not m:
        return None
    try:
        return dt.date(*(int(g) for g in m.groups()))
    except ValueError:
        return None


def reduce_archive(root: str, older_than_days: float = 14, keep_every_s: float = 100, dry_run: bool = False,
                   only_day: Optional[str] = None, now: Optional[dt.datetime] = None,
                   out: Callable[[str], None] = print, verbose: bool = False) -> dict:
    """Reduce every qualifying day of ``<root>/camera/archive``. Returns a report dict (see ``main``)."""
    if older_than_days < 1:
        raise ValueError("older_than_days must be at least 1: today's folder is being written")
    if keep_every_s <= 0:
        raise ValueError("keep_every_s must be positive")
    now = now or dt.datetime.now()
    root = os.path.abspath(root)
    archive = os.path.join(root, "camera", "archive")
    def _num(x: float):
        return int(x) if float(x).is_integer() else float(x)

    rule = {"keep_every_s": _num(keep_every_s), "older_than_days": _num(older_than_days)}
    period_us = int(round(keep_every_s * 1_000_000))
    rep = {"root": root, "archive": archive, "dry_run": dry_run, "now": now.isoformat(timespec="seconds"),
           "rule": rule, "days": [], "recent": [], "already_reduced": [], "unexpected": [], "errors": []}

    if not os.path.lexists(archive):
        rep["note"] = "no archive folder yet"
        return rep
    for p in (os.path.join(root, "camera"), archive):
        st = os.lstat(p)
        if _is_link(st) or not stat.S_ISDIR(st.st_mode):
            rep["errors"].append(f"refused: {p} is a link or not a folder")
            rep["refused"] = True
            return rep

    entries = sorted(os.scandir(archive), key=lambda e: e.name)
    if only_day is not None:
        entries = [e for e in entries if e.name == only_day]
        if not entries:
            rep["note"] = f"no day folder {only_day}"
    log_path = os.path.join(archive, LOG_NAME)
    for e in entries:
        st = e.stat(follow_symlinks=False)
        day = _parse_day(e.name)
        if day is None:
            if e.name not in ARCHIVE_OWN_FILES:
                rep["unexpected"].append(f"{e.path}  (not a day folder)")
            continue
        if _is_link(st) or not stat.S_ISDIR(st.st_mode):
            rep["unexpected"].append(f"{e.path}  (link or not a folder, not followed)")
            continue
        if not qualifies(day, now, older_than_days):
            rep["recent"].append(e.name)
            continue
        if os.path.lexists(os.path.join(e.path, MARKER)):
            rep["already_reduced"].append(e.name)
            continue
        rep["days"].append(_reduce_day(e.path, day, archive, rule, period_us, dry_run, log_path, out, verbose))
    return rep


def _reduce_day(day_path: str, day: dt.date, archive: str, rule: dict, period_us: int, dry_run: bool,
                log_path: str, out: Callable[[str], None], verbose: bool) -> dict:
    cams: Dict[str, CamResult] = {}
    unexpected: List[str] = []
    errors: List[str] = []
    for e in sorted(os.scandir(day_path), key=lambda e: e.name):
        if e.name == MARKER:
            continue
        st = e.stat(follow_symlinks=False)
        if _is_link(st):
            unexpected.append(f"{e.path}  (link, not followed)")
        elif stat.S_ISDIR(st.st_mode) and CAM_RE.fullmatch(e.name):
            try:
                cams[e.name] = reduce_camera(e.path, e.name, day, archive, period_us, dry_run)
            except OSError as exc:
                errors.append(f"{e.path}: {exc}")
        else:
            unexpected.append(f"{e.path}  (not a camera folder)")
    for c in cams.values():
        unexpected.extend(c.unexpected_paths)
        errors.extend(f"{c.camera}: {m}" for m in c.errors)
    n_unexpected = len(unexpected) + sum(max(0, c.unexpected - len(c.unexpected_paths)) for c in cams.values())

    status = "dry-run" if dry_run else ("reduced" if not errors else "incomplete")
    stamp = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    record = {"reduced_at": stamp, "rule": rule,
              "cameras": {k: c.summary() for k, c in cams.items()},
              "program": PROGRAM}
    if n_unexpected:
        record["unexpected"] = n_unexpected
        record["unexpected_examples"] = unexpected[:MAX_LISTED]
    day_rep = {"day": day.isoformat(), "status": status, "cameras": record["cameras"],
               "unexpected": n_unexpected, "unexpected_examples": unexpected[:MAX_LISTED], "errors": errors}

    if not dry_run:
        if not errors:
            try:
                _atomic_write(os.path.join(day_path, MARKER), (json.dumps(record, indent=1) + "\n").encode("utf-8"))
            except OSError as exc:
                errors.append(f"{MARKER} not written: {exc}")
                day_rep["status"] = "incomplete"
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps({"at": stamp, **day_rep, "rule": rule, "program": PROGRAM}) + "\n")
        except OSError as exc:
            errors.append(f"{log_path} not appended: {exc}")
    if verbose:
        for c in cams.values():
            for p in c.to_delete:
                out(("  would delete " if dry_run else "  deleted ") + p)
    return day_rep


# --- CLI ------------------------------------------------------------------------------------------------------

def _mb(n: int) -> str:
    return f"{n / 1e6:.1f} MB"


def print_report(rep: dict, out: Callable[[str], None] = print) -> None:
    dry = rep["dry_run"]
    out(f"archive_reduce {'(DRY RUN: nothing changed) ' if dry else ''}"
        f"{rep['archive']}  now {rep['now']}  rule: keep the first frame per {rep['rule']['keep_every_s']} s "
        f"in days that ended > {rep['rule']['older_than_days']} days ago")
    if rep.get("note"):
        out(f"  {rep['note']}")
    if rep["recent"]:
        out(f"  recent, not touched: {len(rep['recent'])} day(s) ({rep['recent'][0]} .. {rep['recent'][-1]})")
    if rep["already_reduced"]:
        out(f"  already reduced: {len(rep['already_reduced'])} day(s)")
    verb = "would remove" if dry else "removed"
    for d in rep["days"]:
        out(f"  {d['day']}  {d['status']}")
        for cam, c in d["cameras"].items():
            out(f"    {cam:<18} kept {c['kept']:>6}  {verb} {c['removed']:>6}  ({_mb(c['bytes_freed'])})"
                f"  unlisted {c['unlisted_files']}  missing {c['missing_files']}  unexpected {c['unexpected']}"
                + ("" if c["frames_csv"] else "  [no frames.csv]")
                + (f"  time_mismatch {c['time_mismatch']}" if c["time_mismatch"] else "")
                + (f"  empty hour folders {c['empty_hours_removed']}" if c["empty_hours_removed"] else ""))
        if d["unexpected"]:
            out(f"    left alone ({d['unexpected']}):")
            for p in d["unexpected_examples"][:10]:
                out(f"      {p}")
        for m in d["errors"][:20]:
            out(f"    ERROR {m}")
    for p in rep["unexpected"]:
        out(f"  left alone: {p}")
    for m in rep["errors"]:
        out(f"  ERROR {m}")
    if not rep["days"]:
        out("  nothing to do")
    else:
        tot = sum(c["removed"] for d in rep["days"] for c in d["cameras"].values())
        b = sum(c["bytes_freed"] for d in rep["days"] for c in d["cameras"].values())
        out(f"  total: {len(rep['days'])} day(s), {verb} {tot} frame(s), {_mb(b)}")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.archive_reduce",
                                 description="Decimate the always-on camera archive (1 Hz -> 1 per 100 s) "
                                             "for days older than two weeks.")
    ap.add_argument("--root", default=os.environ.get(ROOT_ENV) or DEFAULT_ROOT,
                    help=f"data root (default: ${ROOT_ENV}, else {DEFAULT_ROOT})")
    ap.add_argument("--older-than-days", type=float, default=14.0,
                    help="reduce only days that ended at least this long ago (default 14, minimum 1)")
    ap.add_argument("--keep-every-s", type=float, default=100.0, help="bin width in seconds (default 100)")
    ap.add_argument("--dry-run", action="store_true", help="change nothing; report what would be done")
    ap.add_argument("--only-day", metavar="YYYY-MM-DD", help="consider this day folder only (it must still qualify)")
    ap.add_argument("--verbose", "-v", action="store_true", help="list every file deleted (or to be deleted)")
    a = ap.parse_args(argv)
    if a.older_than_days < 1:
        ap.error("--older-than-days must be at least 1")
    if a.keep_every_s <= 0:
        ap.error("--keep-every-s must be positive")
    if a.only_day is not None and _parse_day(a.only_day) is None:
        ap.error("--only-day must be YYYY-MM-DD")
    rep = reduce_archive(a.root, a.older_than_days, a.keep_every_s, a.dry_run, a.only_day, verbose=a.verbose)
    print_report(rep)
    sys.stdout.flush()
    if rep.get("refused"):
        return 2
    if rep["errors"] or any(d["errors"] for d in rep["days"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
