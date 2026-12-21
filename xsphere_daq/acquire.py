"""Record all: every camera and the PicoScope into one named folder.

The dashboard's Acquire card has a base-name field and one button. Record
starts every connected camera's recorder and a PicoScope DAQ run on the
channels that are switched on, all writing into the next numbered folder under
that base name for the day (krypton -> 11-14-2026\\krypton\\1, then \\2, ...):

    <root>\\<MM-DD-YYYY>\\<base>\\<N>\\
        acquisition.json     what was recorded, when, and the rig around it
        cameras\\<role>_<camera>_<YYYYMMDD_HHMMSS_ffffff>.mp4  (+ the recorder's
                             .json / _timestamps.npy / _hwclock.npz sidecars)
        scope\\<base>-<N>_0.h5, <base>-<N>_1.h5, ...  (usphere schema, as DAQ
                             mode writes)

and Stop ends them. root: $XSPHERE_ACQ_ROOT, else <data root>\\acquisitions
(data root: $XSPHERE_DATA_ROOT, else D:\\xsphere-data). The day is the date the
acquisition started, by the PC's clock.

Rules, and why:
- The number is one past the highest numbered folder already under the base
  (Lucas, 11-14: no running number to keep track of), so a folder is never
  added to and numbers never repeat, even after one is deleted.
- The data root must exist; it is never created and nothing falls back to C:
  (nearly full). The acquisitions folder under it is created on first use.
- What can record does, and the rest is said: a camera already recording, a
  scope with no channel on or busy with its own run. Only when nothing at all
  can record is the start refused.
- The scope keeps the DAQ settings last used on its page (record length,
  rate); the run is until-stopped and free-running (trigger off). Stop lets
  the record under way finish (daq-finish), so the last seconds before the
  click, usually the reason for it, are kept: the scope can run up to one
  record past the cameras.
- The cameras' record-all is the dock's own (AllCameras): the Timelapse page
  and the camera tiles see it as a recording, and it holds the cameras the
  usual way (a camera already recording is left alone).
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from datetime import datetime
from typing import Callable, Optional

DEFAULT_DATA_ROOT = r"D:\xsphere-data"
DATA_ENV = "XSPHERE_DATA_ROOT"
ACQ_ENV = "XSPHERE_ACQ_ROOT"
DAY_FMT = "%m-%d-%Y"                 # 11-14-2026, as Lucas asked
MANIFEST = "acquisition.json"
NAME_CHARS = re.compile(r"^[A-Za-z0-9._-]+$")
NAME_MAX = 60
#: A camera file still being finalized after this long is left to finish on
#: its own; the manifest says so.
CAMERA_FINALIZE_S = 600.0
#: The scope's finish waits one record; past that plus this, it is stopped.
SCOPE_FINISH_GRACE_S = 20.0


class Refused(Exception):
    """A request the acquisition will not carry out now (HTTP 409)."""


def data_root() -> str:
    env = os.environ.get(DATA_ENV, "").strip()
    return os.path.abspath(env) if env else DEFAULT_DATA_ROOT


def acq_root() -> str:
    env = os.environ.get(ACQ_ENV, "").strip()
    return os.path.abspath(env) if env else os.path.join(data_root(), "acquisitions")


def clean_name(name: str) -> str:
    """The base folder name: letters, digits, - _ . (spaces become _).
    Anything else is refused rather than rewritten, so the folder is called
    what the operator typed."""
    raw = re.sub(r"\s+", "_", str(name or "").strip())
    if not raw:
        raise ValueError("give the recordings a base name (e.g. krypton)")
    if len(raw) > NAME_MAX:
        raise ValueError(f"the name is longer than {NAME_MAX} characters")
    if not NAME_CHARS.match(raw) or raw.strip(".") == "":
        raise ValueError("a name may use letters, digits, - _ and . only "
                         f"(not {name!r})")
    return raw


def next_number(base_dir: str) -> int:
    """One past the highest numbered folder in ``base_dir`` (1 for none)."""
    try:
        nums = [int(n) for n in os.listdir(base_dir)
                if n.isdigit() and os.path.isdir(os.path.join(base_dir, n))]
    except OSError:
        nums = []
    return max(nums, default=0) + 1


def _write_json(path: str, obj: dict) -> None:
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, default=str)
    os.replace(tmp, path)


def _folder_files(folder: str) -> tuple:
    """(files relative to folder, total bytes), skipping the manifest."""
    files, total = [], 0
    for dirpath, _dirs, names in os.walk(folder):
        for n in sorted(names):
            p = os.path.join(dirpath, n)
            rel = os.path.relpath(p, folder).replace("\\", "/")
            if rel == MANIFEST or rel.endswith(".part"):
                continue
            try:
                size = os.path.getsize(p)
            except OSError:
                size = 0
            files.append({"file": rel, "bytes": size})
            total += size
    return files, total


class Acquirer:
    """One named acquisition at a time: start, stop, status.

    ``all_cameras``: the dock's AllCameras. ``sessions``: its camera sessions
    (to follow each file to the end of its encode). ``scope``: the
    ScopeController, or None. ``conditions`` and ``laser``: callables giving
    the rig's state for the manifest (rig.conditions, the laser view's state);
    called off the request thread, and a failure is recorded, never raised.
    """

    def __init__(self, all_cameras, sessions: dict, scope=None, *,
                 conditions: Optional[Callable[[], dict]] = None,
                 laser: Optional[Callable[[], dict]] = None,
                 tiptilt: Optional[Callable[[], dict]] = None,
                 waveplate: Optional[Callable[[], dict]] = None,
                 lens: Optional[Callable[[], dict]] = None,
                 awg: Optional[Callable[[], dict]] = None,
                 root: Optional[str] = None,
                 now: Callable[[], datetime] = datetime.now) -> None:
        self.all_cameras = all_cameras
        self.sessions = sessions
        self.scope = scope
        self.conditions = conditions
        self.laser = laser
        self.tiptilt = tiptilt           # the tip-tilt mirror's DC levels and modulation
        self.waveplate = waveplate       # the IR waveplate's angle and IR fraction (laserpower)
        self.lens = lens                 # the lens Z stage: mm from its MIN switch (lens.py)
        self.awg = awg                   # the noise /awgnoise last loaded on each AWG channel
        self._root = root
        self._now = now
        self._lock = threading.RLock()
        self._phase = "idle"             # idle | recording | finalizing | done
        self._run: Optional[dict] = None
        self._finalizer: Optional[threading.Thread] = None

    # --- where -------------------------------------------------------------
    def root(self) -> str:
        return os.path.abspath(self._root) if self._root else acq_root()

    def _checked_root(self) -> str:
        root = self.root()
        # The data root (the drive's folder) must already be there: never
        # create it, so an unplugged D: cannot turn into a folder on C:.
        parent = os.path.dirname(root.rstrip("\\/")) or root
        if not os.path.isdir(parent):
            raise Refused(f"{parent} is not there (is the data drive connected?). "
                          f"Nothing was recorded.")
        os.makedirs(root, exist_ok=True)
        return root

    # --- start ---------------------------------------------------------------
    def preview(self, base: str) -> dict:
        """Where a recording under ``base`` started now would go."""
        base = clean_name(base)
        day = self._now().strftime(DAY_FMT)
        n = next_number(os.path.join(self.root(), day, base))
        return {"base": base, "day": day, "number": n, "rel": f"{day}/{base}/{n}"}

    def start(self, base: str, note: str = "", scope: Optional[dict] = None) -> dict:
        """``scope``: {"rate": Hz, "bits": N} for the DAQ run (the dashboard
        sends what its scope card shows); omitted, the scope's last settings."""
        base = clean_name(base)
        scope_cfg = {}
        for key, cast in (("rate", float), ("bits", int)):
            v = (scope or {}).get(key)
            if v not in (None, ""):
                try:
                    scope_cfg[key] = cast(v)
                except (TypeError, ValueError):
                    raise ValueError(f"scope {key}: not a number ({v!r})")
        with self._lock:
            if self._phase == "recording":
                raise Refused(f"{self._run['rel']} is recording: stop it first")
            if self._phase == "finalizing":
                raise Refused(f"{self._run['rel']} is still finalizing its files: "
                              f"a moment")
            root = self._checked_root()
            t0 = self._now()
            day = t0.strftime(DAY_FMT)
            base_dir = os.path.join(root, day, base)
            os.makedirs(base_dir, exist_ok=True)
            number = next_number(base_dir)
            while True:                       # never share a folder
                folder = os.path.join(base_dir, str(number))
                try:
                    os.makedirs(folder)
                    break
                except FileExistsError:
                    number += 1
            name = f"{base}-{number}"         # the scope files' root name
            run = {"base": base, "number": number, "name": name, "day": day,
                   "rel": f"{day}/{base}/{number}",
                   "folder": folder, "note": str(note or ""),
                   "started": t0.isoformat(timespec="milliseconds"),
                   "started_unix": time.time(),
                   "stopped": None, "stopped_unix": None, "ended_by": None,
                   "cameras": {}, "skipped": {}, "scope": None, "warnings": []}

            # Cameras: the dock's record-all, into cameras\.
            cam_dir = os.path.join(folder, "cameras")
            if self.all_cameras is None:
                run["skipped"]["cameras"] = "no cameras in this panel"
            else:
                try:
                    res = self.all_cameras.record_start(directory=cam_dir)
                except Exception as exc:          # a record-all already running
                    res = {"started": [], "paths": {}, "busy": {}, "failed": {},
                           "skipped": [], "error": str(exc)}
                for cam, path in (res.get("paths") or {}).items():
                    run["cameras"][cam] = {"role": self._role(cam),
                                           "file": os.path.relpath(path, folder)
                                                     .replace("\\", "/")}
                for cam, why in (res.get("busy") or {}).items():
                    run["skipped"][cam] = f"busy: {why}"
                for cam, why in (res.get("failed") or {}).items():
                    run["skipped"][cam] = f"failed: {why}"
                for cam in res.get("skipped") or []:
                    run["skipped"][cam] = "not connected"
                if res.get("error"):
                    run["skipped"]["cameras"] = res["error"]

            # The scope: a DAQ run on its enabled channels, into scope\.
            scope_dir = os.path.join(folder, "scope")
            run["scope"] = self._scope_start(name, scope_dir, run, scope_cfg)

            if not run["cameras"] and not (run["scope"] or {}).get("started"):
                why = "; ".join(f"{k}: {v}" for k, v in run["skipped"].items())
                for d in (folder, base_dir):  # leave no empty folder behind
                    try:
                        if not os.listdir(d):
                            os.rmdir(d)
                    except OSError:
                        pass
                raise Refused(f"nothing could record ({why or 'no cameras, no scope'})")

            self._run = run
            self._phase = "recording"
            self._save()
        threading.Thread(target=self._snapshot, args=(run, "start"),
                         name="acquire-start-snapshot", daemon=True).start()
        return self.status()

    def _role(self, cam: str) -> str:
        try:
            return self.all_cameras._role(cam)
        except Exception:
            return ""

    def _scope_start(self, name: str, directory: str, run: dict,
                     cfg: Optional[dict] = None) -> dict:
        ctrl = self.scope
        if ctrl is None:
            run["skipped"]["scope"] = "no PicoScope in this panel"
            return {"started": False}
        cfg = cfg or {}
        try:
            res = ctrl.start_daq(files=0, name=name, directory=directory,
                                 trigger="off", rate=cfg.get("rate"),
                                 bits=cfg.get("bits"))
        except Exception as exc:
            res = {"ok": False, "error": str(exc)}
        if not res.get("ok"):
            why = res.get("error") or "the scope refused"
            run["skipped"]["scope"] = why
            return {"started": False, "error": why}
        daq = res.get("daq") or {}
        plan = daq.get("plan") or {}
        cfg = daq.get("config") or {}
        out = {"started": True, "directory": "scope",
               "channels": list(plan.get("channels") or []),
               "ranges_v": plan.get("ranges"),
               "rate_hz": plan.get("actual_rate_hz"),
               "seconds_per_file": plan.get("duration_s"),
               "bits": cfg.get("n_bits")}
        for w in daq.get("warnings") or []:
            run["warnings"].append(f"scope: {w}")
        return out

    # --- stop ------------------------------------------------------------------
    def stop(self, ended_by: str = "stop") -> dict:
        with self._lock:
            if self._phase != "recording":
                raise Refused("nothing is recording")
            run = self._run
            run["stopped"] = self._now().isoformat(timespec="milliseconds")
            run["stopped_unix"] = time.time()
            run["ended_by"] = ended_by
            self._phase = "finalizing"
            self._save()
        cam_dir = os.path.join(run["folder"], "cameras")
        ac = self.all_cameras
        if run["cameras"] and ac is not None:
            cur = getattr(ac, "rec", None) or {}
            # Only our record-all: a camera-only one started later from the
            # Timelapse page is someone else's.
            if os.path.normcase(str(cur.get("directory") or "")) == os.path.normcase(cam_dir):
                try:
                    ac.record_stop()
                except Exception as exc:
                    run["warnings"].append(f"cameras: stop failed: {exc}")
        if (run["scope"] or {}).get("started") and self.scope is not None:
            try:
                fin = getattr(self.scope, "finish_daq", None)
                res = fin() if fin else self.scope.stop_daq()
                if not res.get("ok"):
                    run["warnings"].append(f"scope: {res.get('error')}")
            except Exception as exc:
                run["warnings"].append(f"scope: stop failed: {exc}")
        t = threading.Thread(target=self._finalize, args=(run,),
                             name="acquire-finalize", daemon=True)
        self._finalizer = t
        t.start()
        return self.status()

    def close(self) -> None:
        """The panel is shutting down: it finalizes the camera files and stops
        the scope itself. Record that in the manifest; never raises."""
        try:
            with self._lock:
                if self._phase != "recording":
                    return
                run = self._run
                run["stopped"] = self._now().isoformat(timespec="milliseconds")
                run["stopped_unix"] = time.time()
                run["ended_by"] = "panel shutdown"
                self._phase = "done"
                self._save()
        except Exception:
            pass

    def _finalize(self, run: dict) -> None:
        # Cameras: each file is done when its session goes back to idle.
        deadline = time.time() + CAMERA_FINALIZE_S
        cam_paths = {cam: os.path.join(run["folder"], d["file"])
                     for cam, d in run["cameras"].items()}
        pending = dict(cam_paths)
        while pending and time.time() < deadline:
            for cam, path in list(pending.items()):
                s = self.sessions.get(cam)
                if (s is None or s.rec_state == "idle"
                        or os.path.normcase(str(s.rec_path)) != os.path.normcase(path)):
                    pending.pop(cam)
                    stats = getattr(s, "rec_stats", None) if s is not None else None
                    if isinstance(stats, dict):
                        run["cameras"][cam]["stats"] = {
                            k: v for k, v in stats.items()
                            if isinstance(v, (int, float, str, bool)) or v is None}
                        # e.g. the encoder wrote fewer frames than it was sent
                        for key in ("warning", "error"):
                            if stats.get(key):
                                run["warnings"].append(f"{cam}: {stats[key]}")
            if pending:
                time.sleep(0.25)
        for cam in pending:
            run["warnings"].append(f"{cam}: still finalizing its file after "
                                   f"{CAMERA_FINALIZE_S:.0f} s")
        # The scope: one record at most, then a hard stop.
        sc = run.get("scope") or {}
        if sc.get("started") and self.scope is not None:
            daq = self.scope.daq
            limit = time.time() + float(sc.get("seconds_per_file") or 0) + SCOPE_FINISH_GRACE_S
            while daq.running and time.time() < limit:
                time.sleep(0.2)
            if daq.running:
                run["warnings"].append("scope: the last record did not finish in "
                                       "time; stopped (that record is dropped)")
                try:
                    self.scope.stop_daq()
                except Exception:
                    pass
            st = daq.state()
            sc.update({"files": st.get("files_written"),
                       "bytes": st.get("bytes_written"),
                       "stopped_reason": st.get("stopped_reason"),
                       "error": st.get("error"),
                       "overflow_files": {k: v for k, v in
                                          (st.get("overflow_files") or {}).items() if v}})
            if st.get("error"):
                run["warnings"].append(f"scope: {st['error']}")
        self._snapshot(run, "stop")
        files, total = _folder_files(run["folder"])
        with self._lock:
            run["files"] = files
            run["bytes"] = total
            run["finalized"] = self._now().isoformat(timespec="milliseconds")
            if self._run is run:
                self._phase = "done"
            self._save(run)

    # --- the rig around it -------------------------------------------------------
    def _snapshot(self, run: dict, when: str) -> None:
        snap = {"time": self._now().isoformat(timespec="milliseconds")}
        for key, fn in (("conditions", self.conditions), ("laser", self.laser),
                        ("tiptilt", self.tiptilt), ("waveplate", self.waveplate),
                        ("lens", self.lens), ("awg", self.awg)):
            if fn is None:
                continue
            try:
                snap[key] = fn()
            except Exception as exc:
                snap[key] = {"error": f"{type(exc).__name__}: {exc}"}
        with self._lock:
            run[f"rig_at_{when}"] = snap
            self._save(run)

    def _save(self, run: Optional[dict] = None) -> None:
        run = run or self._run
        if not run:
            return
        try:
            body = {k: v for k, v in run.items() if k != "folder"}
            body["folder"] = run["folder"]
            body["schema"] = 1
            _write_json(os.path.join(run["folder"], MANIFEST), body)
        except Exception as exc:
            run.setdefault("warnings", []).append(f"manifest not written: {exc}")

    # --- status ----------------------------------------------------------------
    def status(self) -> dict:
        with self._lock:
            phase, run = self._phase, self._run
        root = self.root()
        today = self._now().strftime(DAY_FMT)
        out = {"phase": phase, "recording": phase == "recording",
               "root": root, "today": today, "run": None}
        if run is None:
            return out
        now = time.time()
        end = run["stopped_unix"] or now
        r = {k: run.get(k) for k in ("base", "number", "name", "day", "rel", "folder",
                                     "note", "started",
                                     "stopped", "ended_by", "skipped", "warnings",
                                     "bytes", "finalized")}
        r["elapsed_s"] = round(end - run["started_unix"], 1)
        r["n_files"] = len(run.get("files") or [])
        cams = {}
        for cam, d in run["cameras"].items():
            c = {"role": d.get("role"), "file": d.get("file")}
            s = self.sessions.get(cam)
            path = os.path.join(run["folder"], d["file"])
            if s is not None and os.path.normcase(str(s.rec_path)) == os.path.normcase(path):
                try:
                    st = s.record_status()
                except Exception:
                    st = {}
                c.update({k: st.get(k) for k in ("rec_state", "captured", "dropped",
                                                 "behind_s", "limit_reached")
                          if k in st})
            else:
                c["rec_state"] = "idle"
            if "stats" in d:
                c["frames"] = d["stats"].get("frames")
            cams[cam] = c
        r["cameras"] = cams
        sc = dict(run.get("scope") or {})
        if sc.get("started") and self.scope is not None and phase != "done":
            try:
                st = self.scope.daq.state()
                sc.update({"running": st.get("running"), "finishing": st.get("finishing"),
                           "phase": st.get("phase"), "files": st.get("files_written"),
                           "bytes": st.get("bytes_written"), "error": st.get("error")})
                cap = st.get("capture") or {}
                if st.get("running") and cap.get("expected_s"):
                    sc["record_left_s"] = round(max(0.0, cap["expected_s"]
                                                    - (cap.get("elapsed_s") or 0.0)), 1)
            except Exception:
                pass
        r["scope"] = sc
        out["run"] = r
        return out


def create_app(acquirer: Optional[Acquirer]):
    """The routes, mounted at /acquire by the panel:

        GET  /api/status[?base=krypton]   ?base adds "next": where Record goes
        POST /api/start   {"base": "krypton", "note": ""}
        POST /api/stop
    """
    from fastapi import Body, FastAPI, HTTPException

    app = FastAPI(title="record all")
    app.state.acquirer = acquirer

    def need():
        if acquirer is None:
            raise HTTPException(503, "record all is not available in this panel")
        return acquirer

    @app.get("/api/status")
    def status(base: str = ""):
        a = need()
        out = a.status()
        if base.strip():
            try:
                out["next"] = a.preview(base)
            except ValueError as exc:
                out["next"] = {"error": str(exc)}
        return out

    @app.post("/api/start")
    def start(body: dict = Body(default={})):
        a = need()
        try:
            return a.start(body.get("base") or body.get("name", ""), body.get("note", ""),
                           body.get("scope") if isinstance(body.get("scope"), dict) else None)
        except ValueError as exc:
            raise HTTPException(422, str(exc))
        except Refused as exc:
            raise HTTPException(409, str(exc))

    @app.post("/api/stop")
    def stop():
        a = need()
        try:
            return a.stop()
        except Refused as exc:
            raise HTTPException(409, str(exc))

    return app
