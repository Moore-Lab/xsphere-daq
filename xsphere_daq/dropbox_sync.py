"""Upload the data drive to Dropbox with rclone, gently, on a schedule (2026-11-18).

Lucas (11-18): the Dropbox desktop app is laggy and slows the PC down; upload the data instead with a simple
system, on one core, at regular intervals. This program does that with rclone (installed with winget; one exe,
no background service), run every hour by the Windows task "xsphere dropbox sync".

What goes up. ``rclone copy`` of the data root (``$XSPHERE_DATA_ROOT``, else ``D:\\xsphere-data``) to
``dropbox:Microspheres/Xenon/xsphere-data``, keeping the same paths. Copy, never sync: nothing is ever deleted in
Dropbox, and a file changed on D: is uploaded again (Dropbox keeps the old version in its history). Left out:
  - the always-on camera archive at full rate: ``camera\\archive\\<day>`` goes up only once the day has
    ``REDUCED.json`` (1 frame per 100 s, xsphere_daq/archive_reduce.py). The 1 Hz frames (118 GB and ~430k files a
    day) stay on D: only. The day folders are not even listed until then;
  - ``_sync`` (this program's logs and state);
  - files modified in the last 15 min (still being written): they go up on a later run;
  - Thumbs.db, desktop.ini, ~$* (Office lock files).
``camera\\recordings`` is also compared with the copy the desktop app uploaded on 11-05
(``Microspheres/Xenon/XSphere_DAQ_recordings``, 218 GB, 07-15 to 11-04): a file found there with the same name
and size is not uploaded again.

How gently:
  - everything runs in a Windows job object pinned to ONE logical CPU (27 by default, an E-core of the i7-14700;
    the P-cores are 0-15), at idle CPU priority; rclone also gets GOMAXPROCS=1 and very low I/O priority (the
    camera recorders and the archive write to the same disk). Closing the job kills rclone, so rclone never
    outlives this program;
  - upload bandwidth is capped at 20 MiB/s, 4 files at a time;
  - while the panel records ("record all", or any camera recording), rclone is stopped and the program waits for
    the recording to end, then runs the job again. ``rclone copy`` skips what is already there, so only the files
    that were in flight are redone. A panel that does not answer counts as recording; a panel that is not running
    does not (nothing records without it).

Jobs. One rclone run per folder. The QUICK jobs (the data root's own files, acquisitions, camera\\recordings, scope,
tiptilt, index) run every time. The FULL pass (every other folder: captures, archive, legacy, daq-recordings,
imported, _migration, bench last, and any new top-level folder) runs when the last complete full pass is more than
20 h old. During a long full pass the quick jobs run again every hour, between folders, so new data keeps going
up during the first upload (~300 GB and 1.3 million small files).

Files in ``<root>\\_sync``:
  logs\\<YYYY-MM-DD>.log   rclone's log (every file copied, errors, a stats line every 5 min) and this program's
  state.json              per job: last start, last success, last exit code; last quick and full pass
  status.json             what it is doing now (phase, job, why it waits), for people and the AI session
  PAUSE                   create it to stop uploading (a running rclone is stopped within ~20 s); delete to resume
  config.json             optional overrides of DEFAULTS below, e.g. {"bwlimit": "40M", "cpu": 26}
  run.lock                the running instance's pid

Safety:
  - it refuses to upload while the Dropbox desktop app runs on this PC: the app would download everything
    uploaded into the shared folder back onto C: (93 GB free on 11-18). Quit the app, or exclude
    Microspheres/Xenon/xsphere-data with its Selective Sync and set "allow_desktop_app": true;
  - it only ever runs ``rclone copy`` (and ``listremotes``/``version``); it never deletes or moves anything.

Usage:
    python -m xsphere_daq.dropbox_sync run                 # what the task runs: quick jobs, full pass when due
    python -m xsphere_daq.dropbox_sync run --quick         # quick jobs only
    python -m xsphere_daq.dropbox_sync run --full          # full pass now, even if not due
    python -m xsphere_daq.dropbox_sync run --job bench --dry-run   # one job; rclone says what it would copy
    python -m xsphere_daq.dropbox_sync status              # what it is doing, the last results, rclone's last stats
    python -m xsphere_daq.dropbox_sync plan                # the jobs and the rclone command for each
    python -m xsphere_daq.dropbox_sync pause | resume
    python -m xsphere_daq.dropbox_sync install-task        # register the hourly task "xsphere dropbox sync"

One-time setup (by Lucas: it signs in to his Dropbox): ``rclone config create dropbox dropbox`` opens a browser;
sign in and allow rclone. Until then every run ends at once with "not signed in" (exit code 2).

Exit codes: 0 done (or nothing due / paused / already running), 1 a job failed (it is retried next run),
2 refused (not signed in, rclone missing, the desktop app running).
"""

from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import glob
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

PROGRAM = "xsphere_daq/dropbox_sync.py"
TASK_NAME = "xsphere dropbox sync"
DEFAULT_ROOT = r"D:\xsphere-data"
ROOT_ENV = "XSPHERE_DATA_ROOT"
SYNC_DIR = "_sync"

DEFAULTS: Dict[str, object] = {
    "remote": "dropbox:Microspheres/Xenon/xsphere-data",
    # Recordings the desktop app already uploaded (11-05); compared by name and size, not uploaded again.
    "old_recordings": "dropbox:Microspheres/Xenon/XSphere_DAQ_recordings",
    "rclone": "",                 # path to rclone.exe; "" = on PATH, else the winget package folder
    "cpu": 27,                    # logical CPU to pin to (i7-14700: 16-27 are E-cores); the last one if out of range
    "bwlimit": "20M",             # rclone --bwlimit (MiB/s with M); also a timetable such as "08:00,10M 20:00,40M"
    "transfers": 4,
    "checkers": 4,
    "min_age": "15m",             # skip files modified more recently (still being written)
    "chunk_size": "32M",          # Dropbox upload chunk; each transfer holds one in memory
    "quick_every_s": 3600,        # re-run the quick jobs between full-pass folders when they are this old
    "full_every_s": 20 * 3600,    # a full pass is due when the last complete one is older than this
    "panel": "http://127.0.0.1:8000",
    "poll_s": 20,                 # how often to look at the panel and the PAUSE file while rclone runs
    "allow_desktop_app": False,
    "log_level": "INFO",          # INFO lists every file copied
}

# The jobs that run every time, in this order ("." = the root's own files). Any other folder is in the full pass.
QUICK = [".", "acquisitions", "camera/recordings", "scope", "tiptilt", "index"]
# Top-level folders that get one job per subfolder (plus one for their own files).
SPLIT = {"camera"}
# Full-pass order; folders not listed come after these, then LAST.
FULL_FIRST = ["camera/captures", "camera/archive", "camera/legacy", "daq-recordings", "imported", "_migration"]
LAST = ["bench"]                  # ~1.1 million small files: last, so everything else goes up first
COMMON_FILTERS = ["- Thumbs.db", "- desktop.ini", "- ~$*"]


# --- small helpers ------------------------------------------------------------------------------------------

def _now() -> dt.datetime:
    return dt.datetime.now().astimezone()


def _iso(t: Optional[dt.datetime] = None) -> str:
    return (t or _now()).isoformat(timespec="seconds")


def _age_s(iso: Optional[str], now: Optional[dt.datetime] = None) -> Optional[float]:
    if not iso:
        return None
    try:
        return ((now or _now()) - dt.datetime.fromisoformat(iso)).total_seconds()
    except (TypeError, ValueError):
        return None


def _atomic_json(path: str, data: dict) -> None:
    tmp = f"{path}.tmp{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    os.replace(tmp, path)


def _read_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


@dataclass
class Config:
    root: str
    values: Dict[str, object] = field(default_factory=lambda: dict(DEFAULTS))

    def __getattr__(self, name):            # cfg.bwlimit etc.
        try:
            return self.__dict__["values"][name]
        except KeyError:
            raise AttributeError(name) from None

    @property
    def sync_dir(self) -> str:
        return os.path.join(self.root, SYNC_DIR)

    def path(self, *parts: str) -> str:
        return os.path.join(self.sync_dir, *parts)


def load_config(root: Optional[str] = None) -> Config:
    root = root or os.environ.get(ROOT_ENV) or DEFAULT_ROOT
    cfg = Config(root=root)
    over = _read_json(os.path.join(root, SYNC_DIR, "config.json"))
    for k, v in over.items():
        if k in DEFAULTS:
            cfg.values[k] = v
    return cfg


# --- the jobs -----------------------------------------------------------------------------------------------

@dataclass
class Job:
    name: str                     # path relative to the root, "/" separated; "." = the root's own files
    src: str
    dst: str
    quick: bool
    filters: List[str] = field(default_factory=list)
    extra: List[str] = field(default_factory=list)


def reduced_days(archive: str) -> List[str]:
    """Day folders of the camera archive that archive_reduce.py has finished (REDUCED.json present)."""
    try:
        names = sorted(os.listdir(archive))
    except OSError:
        return []
    return [n for n in names
            if os.path.isfile(os.path.join(archive, n, "REDUCED.json"))]


def _dirs_and_files(path: str):
    dirs, files = [], []
    try:
        with os.scandir(path) as it:
            for e in it:
                try:
                    (dirs if e.is_dir() else files).append(e.name)
                except OSError:
                    pass
    except OSError:
        pass
    return sorted(dirs), sorted(files)


def plan_jobs(cfg: Config) -> List[Job]:
    """The jobs for this data root, quick ones first, then the full pass in its order."""
    root, remote = cfg.root, str(cfg.remote).rstrip("/")
    names: List[str] = []
    top_dirs, top_files = _dirs_and_files(root)
    if top_files:
        names.append(".")
    for d in top_dirs:
        if d == SYNC_DIR:
            continue
        if d in SPLIT:
            subdirs, subfiles = _dirs_and_files(os.path.join(root, d))
            if subfiles:
                names.append(f"{d}/.")
            names.extend(f"{d}/{s}" for s in subdirs)
        else:
            names.append(d)

    def rank(n: str):
        if n in QUICK:
            return (0, QUICK.index(n))
        if n in FULL_FIRST:
            return (1, FULL_FIRST.index(n))
        if n in LAST:
            return (3, LAST.index(n))
        return (2, n)

    jobs = []
    for n in sorted(names, key=rank):
        rel = n[:-2] if n.endswith("/.") else ("" if n == "." else n)
        src = os.path.join(root, *rel.split("/")) if rel else root
        dst = f"{remote}/{rel}" if rel else remote
        job = Job(name=n, src=src, dst=dst, quick=n in QUICK)
        if n == "." or n.endswith("/."):
            job.extra += ["--max-depth", "1"]          # that folder's own files only
        if n == "camera/archive":
            # Only finished (reduced) days; never the 1 Hz frames. "- /*/**" also stops rclone listing the rest.
            job.filters += [f"+ /{d}/**" for d in reduced_days(src)] + ["- /*/**"]
        if n == "camera/recordings" and cfg.old_recordings:
            job.extra += ["--size-only", "--compare-dest", str(cfg.old_recordings)]
        jobs.append(job)
    return jobs


def configured_remote(remote: str) -> Optional[str]:
    """The rclone remote a destination names ("dropbox" in "dropbox:Microspheres/..."), or None for a local
    path ("C:\\...", "/tmp/x") or an on-the-fly backend (":local:..."), which need no sign-in."""
    name, colon, _ = remote.partition(":")
    if not colon or len(name) < 2 or name.startswith((".", "/", "\\")):
        return None
    return name


def find_rclone(cfg: Config) -> Optional[str]:
    if cfg.rclone and os.path.isfile(str(cfg.rclone)):
        return str(cfg.rclone)
    exe = shutil.which("rclone")
    if exe:
        return exe
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    hits = glob.glob(os.path.join(base, "Rclone.Rclone_*", "rclone-v*", "rclone.exe"))

    def ver(p):
        v = os.path.basename(os.path.dirname(p)).split("-")[1].lstrip("v")
        try:
            return tuple(int(x) for x in v.split("."))
        except ValueError:
            return (0,)
    return max(hits, key=ver) if hits else None


def rclone_cmd(rclone: str, job: Job, cfg: Config, filter_file: str, log_file: str,
               dry_run: bool = False) -> List[str]:
    cmd = [rclone, "copy", job.src, job.dst,
           "--filter-from", filter_file,
           "--min-age", str(cfg.min_age),
           "--bwlimit", str(cfg.bwlimit),
           "--transfers", str(cfg.transfers),
           "--checkers", str(cfg.checkers),
           "--dropbox-chunk-size", str(cfg.chunk_size),
           "--use-mmap",
           "--retries", "3", "--retries-sleep", "30s", "--low-level-retries", "10",
           "--log-file", log_file, "--log-level", str(cfg.log_level),
           "--stats", "5m", "--stats-log-level", "NOTICE", "--stats-one-line"]
    cmd += job.extra
    if dry_run:
        cmd.append("--dry-run")
    return cmd


def write_filter_file(job: Job, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(COMMON_FILTERS + job.filters) + "\n")


# --- the panel: is anything recording? ----------------------------------------------------------------------

# The AI driver's lock (runs/xe_one.py, from growth start through the drive's save); see recording_now.
DRIVE_LOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "xe_hold", "driving.lock")
DRIVE_LOCK_STALE_S = 2400.0

def _get_json(url: str, timeout: float):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _refused(exc: BaseException) -> bool:
    r = getattr(exc, "reason", exc)
    return isinstance(r, ConnectionRefusedError) or (isinstance(r, OSError) and getattr(r, "winerror", 0) == 10061)


def recording_now(panel: str, timeout: float = 6.0) -> Optional[str]:
    """Why not to upload now, or None. Record all or any camera recording -> a reason. A panel that is not
    running -> None (nothing records without it). A panel that does not answer -> a reason (it may be busy
    recording)."""
    # 12-05: the AI driver (runs/xe_one.py) records a neighbour-wait video and then the drive video ~15 s apart. The
    # sync restarted in that gap (21:12:26-21:12:47) and overlapped the drive recording's first seconds (frame gaps on
    # the D: HDD). Hold for the whole cycle while its lock exists; a lock older than 40 min is taken as stale.
    lock = DRIVE_LOCK
    try:
        if lock and os.path.exists(lock) and time.time() - os.path.getmtime(lock) < DRIVE_LOCK_STALE_S:
            return "an AI drive cycle is running (runs/xe_hold/driving.lock)"
    except OSError:
        pass
    panel = panel.rstrip("/")
    try:
        try:
            a = _get_json(f"{panel}/acquire/api/status", timeout)
            if isinstance(a, dict) and a.get("recording"):
                run = a.get("run") or {}
                return f"record all is running ({run.get('rel') or run.get('name') or '?'})"
        except urllib.error.HTTPError:
            pass                                   # no record all in this panel: the cameras still tell
        try:
            cams = _get_json(f"{panel}/cameras/cameras", timeout)
        except urllib.error.HTTPError:
            return None
        rec = [c.get("name", "?") for c in (cams or []) if isinstance(c, dict) and c.get("rec_state") == "recording"]
        if rec:
            return "recording on " + ", ".join(rec)
        return None
    except (urllib.error.URLError, OSError, ValueError) as exc:
        if _refused(exc):
            return None
        if isinstance(exc, (socket.timeout, TimeoutError)) or isinstance(getattr(exc, "reason", None),
                                                                          (socket.timeout, TimeoutError)):
            return "the panel is not answering"
        return f"the panel could not be read ({exc})"


def desktop_app_running() -> bool:
    try:
        import psutil
    except ImportError:
        return False
    for p in psutil.process_iter(["name"]):
        if (p.info.get("name") or "").lower() == "dropbox.exe":
            return True
    return False


# --- one core, low priority ---------------------------------------------------------------------------------

def pick_cpu(want) -> int:
    n = os.cpu_count() or 1
    try:
        c = int(want)
    except (TypeError, ValueError):
        c = n - 1
    return c if 0 <= c < n else n - 1


class _Limits:
    """A Windows job object holding this process and rclone: one CPU, idle priority, killed together."""

    def __init__(self, cpu: int):
        self.cpu, self.handle, self.note = cpu, None, ""
        if os.name != "nt":
            self.note = "not Windows: no limits"
            return
        from ctypes import wintypes

        class IO_COUNTERS(ctypes.Structure):
            _fields_ = [(n, ctypes.c_ulonglong) for n in ("ReadOperationCount", "WriteOperationCount",
                                                          "OtherOperationCount", "ReadTransferCount",
                                                          "WriteTransferCount", "OtherTransferCount")]

        class BASIC(ctypes.Structure):
            _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                        ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                        ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                        ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                        ("SchedulingClass", wintypes.DWORD)]

        class EXTENDED(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BASIC), ("IoInfo", IO_COUNTERS),
                        ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        job = k32.CreateJobObjectW(None, None)
        if not job:
            self.note = f"no job object (error {ctypes.get_last_error()})"
            return
        info = EXTENDED()
        JOB_OBJECT_LIMIT_AFFINITY, JOB_OBJECT_LIMIT_PRIORITY_CLASS = 0x10, 0x20
        JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
        info.BasicLimitInformation.LimitFlags = (JOB_OBJECT_LIMIT_AFFINITY | JOB_OBJECT_LIMIT_PRIORITY_CLASS
                                                 | JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE)
        info.BasicLimitInformation.Affinity = 1 << cpu
        info.BasicLimitInformation.PriorityClass = 0x40          # IDLE_PRIORITY_CLASS
        if not k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):  # Extended limits
            self.note = f"job limits refused (error {ctypes.get_last_error()})"
            return
        if not k32.AssignProcessToJobObject(job, k32.GetCurrentProcess()):
            self.note = f"could not join the job object (error {ctypes.get_last_error()})"
            return
        self.handle = job                                        # kept open for the life of this process
        self.note = f"pinned to CPU {cpu}, idle priority"
        _io_very_low(os.getpid())


def _io_very_low(pid: int) -> bool:
    try:
        import psutil
        psutil.Process(pid).ionice(psutil.IOPRIO_VERYLOW)
        return True
    except Exception:
        return False


# --- running ------------------------------------------------------------------------------------------------

class Runner:
    def __init__(self, cfg: Config, *, dry_run: bool = False, out: Optional[Callable[[str], None]] = None,
                 recording: Optional[Callable[[], Optional[str]]] = None, sleep: Callable[[float], None] = time.sleep):
        self.cfg, self.dry_run = cfg, dry_run
        self.recording = recording or (lambda: recording_now(str(cfg.panel)))
        self.sleep = sleep
        self._out = out
        os.makedirs(cfg.path("logs"), exist_ok=True)
        self.state = _read_json(cfg.path("state.json"))
        self.state.setdefault("jobs", {})
        self.status: dict = {}

    # logging and status
    def log_file(self) -> str:
        return self.cfg.path("logs", f"{_now():%Y-%m-%d}.log")

    def say(self, text: str) -> None:
        line = f"{_now():%Y/%m/%d %H:%M:%S} SYNC  : {text}"
        try:
            with open(self.log_file(), "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass
        if self._out is not None:
            self._out(line)
        elif sys.stdout is not None:                 # pythonw has no stdout
            try:
                print(line, flush=True)
            except (OSError, ValueError):
                pass

    def set_status(self, **kw) -> None:
        self.status.update(kw)
        self.status["updated"] = _iso()
        self.status["pid"] = os.getpid()
        try:
            _atomic_json(self.cfg.path("status.json"), self.status)
        except OSError:
            pass

    def save_state(self) -> None:
        if self.dry_run:
            return
        try:
            _atomic_json(self.cfg.path("state.json"), self.state)
        except OSError as exc:
            self.say(f"could not save state.json: {exc}")

    def paused(self) -> bool:
        return os.path.exists(self.cfg.path("PAUSE"))

    # one job
    def run_job(self, job: Job, rclone: str) -> str:
        """Run one rclone copy to the end, stopping it while the panel records. Returns "ok", "failed rc=N",
        or "paused"."""
        js = self.state["jobs"].setdefault(job.name, {})
        filt = self.cfg.path(f"filter_{os.getpid()}.txt")
        while True:
            if self.paused():
                return "paused"
            why = self.recording()
            if why:
                if self.status.get("waiting") != why:
                    self.say(f"{job.name}: waiting: {why}")
                self.set_status(phase="waiting", job=job.name, waiting=why)
                self.sleep(float(self.cfg.poll_s))
                continue
            write_filter_file(job, filt)
            cmd = rclone_cmd(rclone, job, self.cfg, filt, self.log_file(), self.dry_run)
            self.say(f"{job.name}: start{' (dry run)' if self.dry_run else ''}: {job.src} -> {job.dst}")
            if not self.dry_run:
                js["last_start"] = _iso()
            proc = self._start(cmd)
            self.set_status(phase="test run (uploads nothing)" if self.dry_run else "uploading", job=job.name,
                            waiting="", rclone_pid=proc.pid, job_started=_iso())
            stopped = ""
            while True:
                try:
                    rc = proc.wait(timeout=float(self.cfg.poll_s))
                    break
                except subprocess.TimeoutExpired:
                    pass
                stopped = "PAUSE file" if self.paused() else (self.recording() or "")
                if stopped:
                    proc.kill()
                    proc.wait()
                    break
            self.set_status(rclone_pid=None)
            if stopped:
                self.say(f"{job.name}: rclone stopped: {stopped}")
                continue                            # wait, then run the job again from the top
            try:
                os.remove(filt)
            except OSError:
                pass
            if not self.dry_run:
                js.update(last_end=_iso(), last_rc=rc)
                if rc == 0:
                    js["last_ok"] = js["last_end"]
                self.save_state()
            self.say(f"{job.name}: {'done' if rc == 0 else f'rclone exit code {rc} (see the log above)'}")
            return "ok" if rc == 0 else f"failed rc={rc}"

    def _start(self, cmd: List[str]) -> subprocess.Popen:
        env = dict(os.environ, GOMAXPROCS="1")
        flags = 0
        if os.name == "nt":
            flags = subprocess.CREATE_NO_WINDOW | 0x4               # CREATE_SUSPENDED: limits before it runs
        proc = subprocess.Popen(cmd, env=env, creationflags=flags, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.name == "nt":
            try:
                import psutil
                p = psutil.Process(proc.pid)
                try:
                    p.ionice(psutil.IOPRIO_VERYLOW)
                except Exception as exc:
                    self.say(f"could not lower rclone's I/O priority: {exc}")
                p.resume()
            except Exception as exc:
                proc.kill()
                raise RuntimeError(f"could not start rclone: {exc}") from exc
        return proc

    # a whole run
    def run(self, *, quick_only: bool = False, force_full: bool = False, only: Optional[str] = None) -> int:
        cfg = self.cfg
        rclone = find_rclone(cfg)
        if not rclone:
            return self._refuse("rclone is not installed (winget install Rclone.Rclone)")
        remote_name = configured_remote(str(cfg.remote))
        if remote_name:
            try:
                remotes = subprocess.run([rclone, "listremotes"], capture_output=True, text=True, timeout=60,
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.split()
            except (OSError, subprocess.SubprocessError) as exc:
                return self._refuse(f"rclone did not run: {exc}")
            if remote_name + ":" not in remotes:
                return self._refuse(f"not signed in: rclone has no remote {remote_name}: "
                                    f"(run: rclone config create {remote_name} dropbox)")
        if desktop_app_running() and not cfg.allow_desktop_app:
            return self._refuse("the Dropbox desktop app is running: it would download everything uploaded "
                                "onto C:. Quit it (or exclude Microspheres/Xenon/xsphere-data with its Selective "
                                "Sync and set allow_desktop_app in _sync/config.json)")
        if self.paused():
            self.say("paused (_sync/PAUSE exists): nothing uploaded")
            self.set_status(phase="paused", job="", waiting="")
            return 0

        jobs = plan_jobs(cfg)
        if only:
            jobs = [j for j in jobs if j.name == only or j.name == only.rstrip("/") + "/."]
            if not jobs:
                self.say(f"no job named {only!r}; see: python -m xsphere_daq.dropbox_sync plan")
                return 2
        quick = [j for j in jobs if j.quick]
        full = [j for j in jobs if not j.quick]
        full_age = _age_s(self.state.get("last_full_ok"))
        full_due = force_full or full_age is None or full_age > float(cfg.full_every_s)
        if only:
            todo, full_due = jobs, False
        else:
            todo = quick + (full if (full_due and not quick_only) else [])
        self.say(f"run start ({len(todo)} jobs{', full pass' if full_due and not quick_only and not only else ''}"
                 f"{', dry run' if self.dry_run else ''}); rclone {rclone}")
        self.set_status(phase="starting", started=_iso(), job="", waiting="", result="")

        failed = []
        quick_started = None
        for job in todo:
            if job.quick and not only:
                quick_started = quick_started or _now()
            elif not only and quick_started and (_now() - quick_started).total_seconds() > float(cfg.quick_every_s):
                # A long full pass: send what is new before the next folder.
                self.say("quick jobs again (an hour into the full pass)")
                quick_started = _now()
                for q in quick:
                    r = self.run_job(q, rclone)
                    if r == "paused":
                        return self._end("paused", failed)
                    if r != "ok":
                        failed.append(q.name)
            r = self.run_job(job, rclone)
            if r == "paused":
                return self._end("paused", failed)
            if r != "ok":
                failed.append(job.name)
        if not self.dry_run and not only:
            if not failed:
                self.state["last_quick_ok"] = _iso()
                if full_due and not quick_only:
                    self.state["last_full_ok"] = _iso()
            self.save_state()
        return self._end("done", failed)

    def _end(self, how: str, failed: List[str]) -> int:
        msg = how + (f"; failed: {', '.join(failed)} (retried next run)" if failed else "")
        self.say(f"run end: {msg}")
        self.set_status(phase="idle" if how == "done" else how, job="", waiting="", result=msg, ended=_iso())
        return 1 if failed else 0

    def _refuse(self, why: str) -> int:
        self.say(f"refused: {why}")
        self.set_status(phase="refused", job="", waiting="", result=why, ended=_iso())
        return 2


# --- single instance ----------------------------------------------------------------------------------------

def _pid_alive(pid: int) -> bool:
    try:
        import psutil
        p = psutil.Process(pid)
        return p.is_running() and "python" in (p.name() or "").lower()
    except Exception:
        return False


def take_lock(cfg: Config) -> bool:
    path = cfg.path("run.lock")
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            return True
        except FileExistsError:
            try:
                with open(path) as f:
                    pid = int(f.read().strip() or 0)
            except (OSError, ValueError):
                pid = 0
            if pid and _pid_alive(pid):
                return False
            try:
                os.remove(path)                     # a stale lock from a run that was killed
            except OSError:
                return False
    return False


def drop_lock(cfg: Config) -> None:
    try:
        with open(cfg.path("run.lock")) as f:
            if f.read().strip() == str(os.getpid()):
                os.remove(cfg.path("run.lock"))
    except OSError:
        pass


# --- status, plan, the task ---------------------------------------------------------------------------------

def last_stats(log_dir: str) -> str:
    logs = sorted(glob.glob(os.path.join(log_dir, "*.log")))
    for path in reversed(logs[-2:]):
        try:
            with open(path, "rb") as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 256_000))
                lines = f.read().decode("utf-8", "replace").splitlines()
        except OSError:
            continue
        for ln in reversed(lines):
            if " / " in ln and "ETA" in ln:
                return ln.strip()
    return ""


def print_status(cfg: Config, out: Callable[[str], None] = print) -> None:
    st = _read_json(cfg.path("status.json"))
    state = _read_json(cfg.path("state.json"))
    alive = bool(st.get("pid")) and _pid_alive(int(st["pid"]))
    out(f"data root {cfg.root} -> {cfg.remote}")
    phase = st.get("phase", "never run")
    if st and not alive and phase in ("uploading", "waiting", "starting", "test run (uploads nothing)"):
        phase += " (that run is gone)"
    out(f"now: {phase}" + (f", job {st['job']}" if st.get("job") else "")
        + (f", waiting: {st['waiting']}" if st.get("waiting") else "") + (f"  [{st.get('updated')}]" if st else ""))
    if st.get("result"):
        out(f"last run: {st['result']} (ended {st.get('ended', '?')})")
    if os.path.exists(cfg.path("PAUSE")):
        out("PAUSED: delete _sync/PAUSE (or: python -m xsphere_daq.dropbox_sync resume) to upload again")
    out(f"last complete quick pass: {state.get('last_quick_ok', 'never')}; full pass: {state.get('last_full_ok', 'never')}")
    for name, j in sorted(state.get("jobs", {}).items()):
        out(f"  {name:22s} ok {j.get('last_ok', 'never'):25s} last exit {j.get('last_rc', '-')}")
    s = last_stats(cfg.path("logs"))
    if s:
        out(f"rclone's last stats: {s}")


def task_xml(python_w: str, workdir: str) -> str:
    start = (_now() + dt.timedelta(minutes=5)).replace(second=0, microsecond=0)
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.4" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Upload D:\\xsphere-data to Dropbox (Microspheres/Xenon/xsphere-data) with rclone, one CPU, low priority, paused while the panel records. See {PROGRAM}.</Description>
  </RegistrationInfo>
  <Triggers>
    <TimeTrigger>
      <Repetition><Interval>PT1H</Interval><StopAtDurationEnd>false</StopAtDurationEnd></Repetition>
      <StartBoundary>{start:%Y-%m-%dT%H:%M:%S}</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
    <IdleSettings><StopOnIdleEnd>false</StopOnIdleEnd><RestartOnIdle>false</RestartOnIdle></IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <ExecutionTimeLimit>PT72H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>{python_w}</Command>
      <Arguments>-m xsphere_daq.dropbox_sync run</Arguments>
      <WorkingDirectory>{workdir}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
"""


def install_task(cfg: Config, out: Callable[[str], None] = print) -> int:
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), "pythonw.exe")
    if not os.path.isfile(pyw):
        out(f"no pythonw.exe next to {exe}")
        return 2
    workdir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    xml = cfg.path("task.xml")
    os.makedirs(cfg.sync_dir, exist_ok=True)
    with open(xml, "w", encoding="utf-16") as f:
        f.write(task_xml(pyw, workdir))
    r = subprocess.run(["schtasks", "/Create", "/TN", TASK_NAME, "/XML", xml, "/F"],
                       capture_output=True, text=True)
    out((r.stdout or r.stderr).strip())
    return 0 if r.returncode == 0 else 1


# --- command line -------------------------------------------------------------------------------------------

def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.dropbox_sync",
                                 description="Upload the data drive to Dropbox with rclone, gently.")
    ap.add_argument("--root", default=None, help=f"data root (default ${ROOT_ENV}, else {DEFAULT_ROOT})")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="upload: quick jobs, and the full pass when due")
    g = r.add_mutually_exclusive_group()
    g.add_argument("--quick", action="store_true", help="quick jobs only")
    g.add_argument("--full", action="store_true", help="full pass now, even if not due")
    g.add_argument("--job", help="one job, by name (see plan)")
    r.add_argument("--dry-run", action="store_true", help="rclone lists what it would copy; nothing is uploaded")
    sub.add_parser("status", help="what it is doing, last results")
    sub.add_parser("plan", help="the jobs and their rclone commands")
    sub.add_parser("pause", help="stop uploading (creates _sync/PAUSE)")
    sub.add_parser("resume", help="upload again (removes _sync/PAUSE)")
    sub.add_parser("install-task", help=f'register the hourly Windows task "{TASK_NAME}"')
    a = ap.parse_args(argv)

    cfg = load_config(a.root)
    if not os.path.isdir(cfg.root):
        print(f"data root {cfg.root} is missing; nothing to do")      # never created here
        return 2
    os.makedirs(cfg.path("logs"), exist_ok=True)

    if a.cmd == "status":
        print_status(cfg)
        return 0
    if a.cmd == "plan":
        rc = find_rclone(cfg) or "rclone"
        for j in plan_jobs(cfg):
            print(f"[{'quick' if j.quick else 'full '}] {j.name}")
            print("    " + subprocess.list2cmdline(rclone_cmd(rc, j, cfg, "<filters>", "<log>")))
            if j.filters:
                print("    filters: " + "; ".join(COMMON_FILTERS + j.filters))
        return 0
    if a.cmd == "pause":
        open(cfg.path("PAUSE"), "a").close()
        print("paused: a running upload stops within ~20 s; resume with: python -m xsphere_daq.dropbox_sync resume")
        return 0
    if a.cmd == "resume":
        try:
            os.remove(cfg.path("PAUSE"))
        except FileNotFoundError:
            pass
        print("resumed: the next hourly run uploads (or: python -m xsphere_daq.dropbox_sync run)")
        return 0
    if a.cmd == "install-task":
        return install_task(cfg)

    if not take_lock(cfg):
        print("another upload run is going; see: python -m xsphere_daq.dropbox_sync status")
        return 0
    try:
        limits = _Limits(pick_cpu(cfg.cpu))
        runner = Runner(cfg, dry_run=a.dry_run)
        runner.say(f"{PROGRAM} pid {os.getpid()}: {limits.note}")
        return runner.run(quick_only=a.quick, force_full=a.full, only=a.job)
    finally:
        drop_lock(cfg)


if __name__ == "__main__":
    sys.exit(main())
