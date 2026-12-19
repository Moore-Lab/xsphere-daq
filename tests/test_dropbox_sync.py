"""xsphere_daq.dropbox_sync: which folders go up, in what order, and that uploading gets out of the way of the
panel's recordings (2026-11-18). The rclone tests copy into a local temp folder, never to Dropbox."""

import http.server
import json
import os
import socket
import subprocess
import sys
import threading
import time

import pytest

from xsphere_daq import dropbox_sync as ds


def _touch(path, text="x", age_s=3600):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    t = time.time() - age_s
    os.utime(path, (t, t))


def _tree(root):
    """A small data root shaped like D:\\xsphere-data."""
    _touch(os.path.join(root, "README.md"))
    _touch(os.path.join(root, "acquisitions", "11-18-2026", "krypton", "1", "acquisition.json"))
    _touch(os.path.join(root, "camera", "recordings", "old.mp4"), "0123456789")
    _touch(os.path.join(root, "camera", "recordings", "new.mp4"), "abc")
    _touch(os.path.join(root, "camera", "captures", "tl", "f.png"))
    arch = os.path.join(root, "camera", "archive")
    _touch(os.path.join(arch, "2026-11-08", "zelux-1", "03", "a.png"))
    _touch(os.path.join(arch, "2026-11-08", "REDUCED.json"))
    _touch(os.path.join(arch, "2026-11-08", "Thumbs.db"))
    _touch(os.path.join(arch, "2026-11-09", "zelux-1", "04", "b.png"))     # not reduced: stays home
    _touch(os.path.join(arch, "reduce_task.log"))
    _touch(os.path.join(root, "scope", "recordings", "r1", "x.h5"))
    _touch(os.path.join(root, "bench", "obs", "c1", "f.png"))
    _touch(os.path.join(root, "newthing", "n.txt"))
    _touch(os.path.join(root, "_sync", "logs", "old.log"))
    return root


def _cfg(root, dst, **over):
    cfg = ds.load_config(str(root))
    cfg.values.update(remote=str(dst), old_recordings="", allow_desktop_app=True, poll_s=0.2,
                      bwlimit="off", min_age="15m")
    cfg.values.update(over)
    return cfg


def test_plan_order_and_what_is_left_home(tmp_path):
    root = _tree(str(tmp_path / "root"))
    cfg = _cfg(root, "dropbox:X/xsphere-data", old_recordings="dropbox:X/OLD")
    jobs = ds.plan_jobs(cfg)
    names = [j.name for j in jobs]
    assert names == [".", "acquisitions", "camera/recordings", "scope",                   # quick, in order
                     "camera/captures", "camera/archive", "newthing", "bench"]          # full, bench last
    assert "_sync" not in names
    by = {j.name: j for j in jobs}
    assert [j.quick for j in jobs] == [True] * 4 + [False] * 4
    assert by["."].src == root and by["."].dst == "dropbox:X/xsphere-data" and "--max-depth" in by["."].extra
    assert by["camera/archive"].filters == ["+ /2026-11-08/**", "- /*/**"]
    assert by["camera/archive"].dst == "dropbox:X/xsphere-data/camera/archive"
    assert by["camera/recordings"].extra == ["--size-only", "--compare-dest", "dropbox:X/OLD"]


def test_configured_remote():
    assert ds.configured_remote("dropbox:Microspheres/Xenon/xsphere-data") == "dropbox"
    assert ds.configured_remote(r"C:\tmp\dst") is None
    assert ds.configured_remote(":local:C:/tmp") is None
    assert ds.configured_remote("/tmp/dst") is None


def test_rclone_command_is_gentle(tmp_path):
    cfg = _cfg(str(tmp_path), "dropbox:X", bwlimit="20M")
    job = ds.Job("acquisitions", "src", "dst", True)
    cmd = ds.rclone_cmd("rclone", job, cfg, "f.txt", "log.txt", dry_run=True)
    assert cmd[:4] == ["rclone", "copy", "src", "dst"]          # copy only: never sync, never delete
    joined = " ".join(cmd)
    for part in ("--bwlimit 20M", "--min-age 15m", "--transfers 4", "--checkers 4", "--filter-from f.txt",
                 "--log-file log.txt", "--dry-run"):
        assert part in joined
    assert "sync" not in cmd and "move" not in cmd and "delete" not in cmd


def test_pick_cpu():
    n = os.cpu_count()
    assert ds.pick_cpu(0) == 0
    assert ds.pick_cpu(n + 5) == n - 1
    assert ds.pick_cpu("x") == n - 1


rclone = ds.find_rclone(ds.load_config("."))
needs_rclone = pytest.mark.skipif(not rclone, reason="rclone not installed")


@needs_rclone
def test_rclone_filters_leave_unreduced_days_home(tmp_path):
    root = _tree(str(tmp_path / "root"))
    cfg = _cfg(root, str(tmp_path / "dst"))
    job = next(j for j in ds.plan_jobs(cfg) if j.name == "camera/archive")
    filt = str(tmp_path / "f.txt")
    ds.write_filter_file(job, filt)
    out = subprocess.run([rclone, "lsf", "-R", "--files-only", "--filter-from", filt, job.src],
                         capture_output=True, text=True, timeout=60).stdout.split()
    assert sorted(out) == ["2026-11-08/REDUCED.json", "2026-11-08/zelux-1/03/a.png", "reduce_task.log"]


@needs_rclone
def test_full_run_copies_into_a_local_folder(tmp_path):
    root = _tree(str(tmp_path / "root"))
    _touch(os.path.join(root, "acquisitions", "11-19-2026", "k", "1", "writing.mp4"), age_s=10)   # still fresh
    old = tmp_path / "old"
    _touch(str(old / "old.mp4"), "0123456789")                  # already uploaded on 11-05: same name and size
    dst = tmp_path / "dst"
    cfg = _cfg(root, str(dst), old_recordings=str(old))
    lines = []
    r = ds.Runner(cfg, out=lines.append, recording=lambda: None)
    assert r.run() == 0
    got = sorted(os.path.relpath(os.path.join(d, f), dst).replace("\\", "/")
                 for d, _, fs in os.walk(dst) for f in fs)
    assert got == ["README.md",
                   "acquisitions/11-18-2026/krypton/1/acquisition.json",
                   "bench/obs/c1/f.png",
                   "camera/archive/2026-11-08/REDUCED.json",
                   "camera/archive/2026-11-08/zelux-1/03/a.png",
                   "camera/archive/reduce_task.log",
                   "camera/captures/tl/f.png",
                   "camera/recordings/new.mp4",
                   "newthing/n.txt",
                   "scope/recordings/r1/x.h5"]
    state = json.load(open(os.path.join(root, "_sync", "state.json")))
    assert state["last_full_ok"] and state["last_quick_ok"]
    assert all(j["last_rc"] == 0 for j in state["jobs"].values())
    assert json.load(open(os.path.join(root, "_sync", "status.json")))["phase"] == "idle"
    log = open(r.log_file(), encoding="utf-8").read()
    assert "Copied (new)" in log                                # rclone's own lines land in the same log

    # Next hour: the full pass is not due, only the quick jobs run.
    lines.clear()
    assert ds.Runner(cfg, out=lines.append, recording=lambda: None).run() == 0
    assert any("run start (4 jobs)" in ln for ln in lines)


@needs_rclone
def test_refuses_when_not_signed_in(tmp_path):
    root = _tree(str(tmp_path / "root"))
    cfg = _cfg(root, "nosuchremote-xsphere:x")
    lines = []
    assert ds.Runner(cfg, out=lines.append, recording=lambda: None).run() == 2
    assert "not signed in" in lines[-1]
    assert json.load(open(os.path.join(root, "_sync", "status.json")))["phase"] == "refused"


def _fake_rclone(tmp_path, monkeypatch, seconds):
    """rclone_cmd -> a python script that counts its starts and runs `seconds` (only the first time)."""
    script = tmp_path / "fake.py"
    marks = tmp_path / "starts"
    script.write_text(
        "import os, sys, time\n"
        f"p = {str(marks)!r}\n"
        "n = len(os.listdir(p)) if os.path.isdir(p) else 0\n"
        "os.makedirs(p, exist_ok=True); open(os.path.join(p, str(n)), 'w').close()\n"
        f"time.sleep({seconds} if n == 0 else 0)\n")
    monkeypatch.setattr(ds, "rclone_cmd", lambda *a, **k: [sys.executable, str(script)])
    return marks


def test_recording_stops_rclone_and_the_job_runs_again(tmp_path, monkeypatch):
    marks = _fake_rclone(tmp_path, monkeypatch, 30)
    cfg = _cfg(str(tmp_path), "dropbox:X")
    seq = iter([None, "record all is running (k/1)", "record all is running (k/1)"])
    lines = []
    r = ds.Runner(cfg, out=lines.append, recording=lambda: next(seq, None), sleep=lambda s: None)
    t0 = time.time()
    assert r.run_job(ds.Job("acquisitions", "s", "d", True), "rclone") == "ok"
    assert time.time() - t0 < 20                                # the 30 s first run was stopped
    assert len(os.listdir(marks)) == 2                          # started, stopped, started again
    text = "\n".join(lines)
    assert "rclone stopped: record all is running (k/1)" in text
    assert "waiting: record all is running (k/1)" in text


def test_pause_file_stops_the_run(tmp_path, monkeypatch):
    _fake_rclone(tmp_path, monkeypatch, 30)
    cfg = _cfg(str(tmp_path), "dropbox:X")
    r = ds.Runner(cfg, out=lambda s: None, recording=lambda: None)
    threading.Timer(0.5, lambda: open(cfg.path("PAUSE"), "w").close()).start()
    t0 = time.time()
    assert r.run_job(ds.Job("acquisitions", "s", "d", True), "rclone") == "paused"
    assert time.time() - t0 < 20


class _Panel(http.server.BaseHTTPRequestHandler):
    acquire = {"recording": False}
    cameras = [{"name": "zelux-1", "rec_state": "idle"}]

    def do_GET(self):
        body = self.acquire if self.path.startswith("/acquire/api/status") else self.cameras
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def test_recording_now_holds_for_the_drive_lock(tmp_path, monkeypatch):
    lock = tmp_path / "driving.lock"
    monkeypatch.setattr(ds, "DRIVE_LOCK", str(lock))
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    lock.write_text("23:48 y drive\n")
    assert ds.recording_now(f"http://127.0.0.1:{port}") == "an AI drive cycle is running (runs/xe_hold/driving.lock)"
    old = time.time() - ds.DRIVE_LOCK_STALE_S - 60      # a lock left behind by a crash is ignored
    os.utime(lock, (old, old))
    assert ds.recording_now(f"http://127.0.0.1:{port}") is None


def test_recording_now_reads_the_panel(tmp_path, monkeypatch):
    monkeypatch.setattr(ds, "DRIVE_LOCK", str(tmp_path / "no.lock"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Panel)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    try:
        assert ds.recording_now(url) is None
        _Panel.acquire = {"recording": True, "run": {"rel": "11-18-2026/krypton/3"}}
        assert ds.recording_now(url) == "record all is running (11-18-2026/krypton/3)"
        _Panel.acquire = {"recording": False}
        _Panel.cameras = [{"name": "zelux-1", "rec_state": "recording"}, {"name": "ids-2", "rec_state": "idle"}]
        assert ds.recording_now(url) == "recording on zelux-1"
    finally:
        srv.shutdown()
        _Panel.acquire, _Panel.cameras = {"recording": False}, [{"name": "zelux-1", "rec_state": "idle"}]

    # No panel at all: nothing can be recording. (Windows takes ~2 s to refuse a localhost connection.)
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    assert ds.recording_now(f"http://127.0.0.1:{port}") is None

    # A panel that takes the connection but never answers: wait (it may be busy recording).
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(5)
    try:
        why = ds.recording_now(f"http://127.0.0.1:{s.getsockname()[1]}", timeout=0.5)
        assert why == "the panel is not answering"
    finally:
        s.close()


def test_one_run_at_a_time(tmp_path):
    cfg = _cfg(str(tmp_path), "dropbox:X")
    os.makedirs(cfg.sync_dir, exist_ok=True)
    assert ds.take_lock(cfg)
    assert not ds.take_lock(cfg)                                # this process holds it
    ds.drop_lock(cfg)
    with open(cfg.path("run.lock"), "w") as f:
        f.write("999999")                                       # a run that was killed
    assert ds.take_lock(cfg)
    ds.drop_lock(cfg)
