"""A small window for the Dropbox uploader (2026-12-03).

Lucas asked for "a simple desktop app that will launch and allow me to run the dropbox commands". It runs the
same commands as the command line (``python -m xsphere_daq.dropbox_sync ...``) and shows their output:

  Sign in to Dropbox   opens a console running ``rclone config create dropbox dropbox`` (a browser sign-in)
  Test run             ``run --job camera/recordings --dry-run``: rclone lists what it would copy, nothing is
                       uploaded; the window then counts the files it would send against the folder
  Status               ``status``
  Pause / Resume       ``pause`` / ``resume``
  Open today's log     the uploader's log for today in Notepad

At the top it shows what the hourly task needs: rclone signed in, the Dropbox desktop app not running, not
paused, and the task's next run and last result. Start it with ``pythonw -m xsphere_daq.dropbox_app`` (the
desktop shortcut "xsphere Dropbox" does that).
"""

from __future__ import annotations

import csv
import io
import os
import queue
import re
import subprocess
import sys
import threading
from typing import Dict, List, Optional

from xsphere_daq import dropbox_sync as ds

TEST_JOB = "camera/recordings"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
NEW_CONSOLE = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# schtasks "Last Result" codes worth naming; the uploader's own exit codes are 0/1/2.
TASK_RESULTS = {"0": "ok", "1": "a job failed (retried next run)", "2": "refused",
                "267009": "running now", "267011": "has not run yet", "267014": "stopped"}


# --- pure helpers (tested) ----------------------------------------------------------------------------------

_DRY = re.compile(r"NOTICE: (.*?): Skipped copy as --dry-run is set(?: \(size ([\d.]+)\s*([KMGTP]i)?B?\))?")
_UNITS = {None: 1, "": 1, "Ki": 1024, "Mi": 1024 ** 2, "Gi": 1024 ** 3, "Ti": 1024 ** 4, "Pi": 1024 ** 5}


def parse_dry_run(log_text: str) -> Dict[str, object]:
    """What a dry run's rclone log says it would copy: the file names, their total size, and any errors."""
    files: List[str] = []
    total = 0.0
    errors: List[str] = []
    for line in log_text.splitlines():
        m = _DRY.search(line)
        if m:
            files.append(m.group(1))
            if m.group(2):
                total += float(m.group(2)) * _UNITS.get(m.group(3), 1)
        elif " ERROR " in line or "ERROR :" in line:
            errors.append(line.strip())
    return {"files": files, "bytes": total, "errors": errors}


def human_bytes(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1000 or unit == "TB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1000.0
    return f"{n:.1f} TB"


def parse_task_csv(text: str) -> Dict[str, str]:
    """The first task row of ``schtasks /Query /FO CSV /V`` as a dict (header -> value), or {}."""
    rows = list(csv.reader(io.StringIO(text.strip())))
    if len(rows) < 2:
        return {}
    return dict(zip(rows[0], rows[1]))


def describe_task(row: Dict[str, str]) -> str:
    if not row:
        return f'hourly task "{ds.TASK_NAME}" is not registered (python -m xsphere_daq.dropbox_sync install-task)'
    state = row.get("Scheduled Task State", "")
    if state and state.lower() != "enabled":
        return f"hourly task is {state.lower()}"
    last = row.get("Last Result", "").strip()
    what = TASK_RESULTS.get(last, f"exit code {last}") if last else "?"
    return f"hourly task: next run {row.get('Next Run Time', '?')}; last run {row.get('Last Run Time', '?')}: {what}"


def count_files(path: str) -> int:
    skip = {"thumbs.db", "desktop.ini"}
    n = 0
    for _dir, _dirs, names in os.walk(path):
        n += sum(1 for f in names if f.lower() not in skip and not f.startswith("~$"))
    return n


# --- checks -------------------------------------------------------------------------------------------------

def signed_in(cfg: ds.Config) -> Optional[bool]:
    """True/False whether rclone has the remote the uploader writes to; None if rclone is missing."""
    rc = ds.find_rclone(cfg)
    name = ds.configured_remote(str(cfg.remote))
    if not rc:
        return None
    if not name:
        return True
    try:
        out = subprocess.run([rc, "listremotes"], capture_output=True, text=True, timeout=30,
                             creationflags=NO_WINDOW).stdout.split()
    except (OSError, subprocess.SubprocessError):
        return None
    return name + ":" in out


def task_row() -> Dict[str, str]:
    try:
        r = subprocess.run(["schtasks", "/Query", "/TN", ds.TASK_NAME, "/FO", "CSV", "/V"], capture_output=True,
                           text=True, timeout=30, creationflags=NO_WINDOW)
    except (OSError, subprocess.SubprocessError):
        return {}
    return parse_task_csv(r.stdout) if r.returncode == 0 else {}


def checks(cfg: ds.Config) -> Dict[str, object]:
    return {"signed_in": signed_in(cfg), "desktop_app": ds.desktop_app_running(),
            "paused": os.path.exists(cfg.path("PAUSE")), "task": describe_task(task_row()),
            "rclone": ds.find_rclone(cfg)}


def console_python() -> str:
    """python.exe next to this interpreter (pythonw.exe has no stdout to read)."""
    d = os.path.dirname(sys.executable)
    p = os.path.join(d, "python.exe")
    return p if os.path.isfile(p) else sys.executable


# --- the window ---------------------------------------------------------------------------------------------

def main() -> int:
    import tkinter as tk
    from tkinter import messagebox, scrolledtext

    cfg = ds.load_config()
    q: "queue.Queue[tuple]" = queue.Queue()
    busy = {"cmd": None}

    root = tk.Tk()
    root.title("xsphere Dropbox upload")
    root.geometry("860x600")
    root.minsize(640, 420)
    ico = os.path.join(REPO, "xsphere-camera-dock", "camera_dock", "static", "xsphere.ico")
    if os.path.isfile(ico):
        try:
            root.iconbitmap(ico)
        except tk.TclError:
            pass

    tk.Label(root, text=f"{cfg.root}  →  {cfg.remote}", anchor="w", font=("Segoe UI", 10, "bold")).pack(
        fill="x", padx=10, pady=(10, 4))

    checks_frame = tk.Frame(root)
    checks_frame.pack(fill="x", padx=10)
    rows = {}
    for key in ("signed_in", "desktop_app", "paused", "task"):
        f = tk.Frame(checks_frame)
        f.pack(fill="x")
        dot = tk.Label(f, text="●", fg="#999", font=("Segoe UI", 11))
        dot.pack(side="left")
        lab = tk.Label(f, text="checking…", anchor="w", font=("Segoe UI", 10))
        lab.pack(side="left", fill="x")
        rows[key] = (dot, lab)

    btns = tk.Frame(root)
    btns.pack(fill="x", padx=10, pady=8)
    out = scrolledtext.ScrolledText(root, font=("Consolas", 9), wrap="word", state="disabled")
    out.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def write(text: str) -> None:
        out.configure(state="normal")
        out.insert("end", text.rstrip("\n") + "\n")
        out.see("end")
        out.configure(state="disabled")

    def set_row(key: str, ok: Optional[bool], text: str) -> None:
        dot, lab = rows[key]
        dot.configure(fg={True: "#2e9d4f", False: "#d23c3c", None: "#d6a100"}[ok])
        lab.configure(text=text)

    def show_checks(c: Dict[str, object]) -> None:
        si = c["signed_in"]
        set_row("signed_in", si, "signed in to Dropbox (rclone)" if si else
                ("rclone is not installed (winget install Rclone.Rclone)" if si is None else
                 "not signed in: press “Sign in to Dropbox”"))
        app = bool(c["desktop_app"])
        set_row("desktop_app", not app, "Dropbox desktop app is running: quit it from the tray icon (uploads "
                "refuse while it runs)" if app else "Dropbox desktop app is not running")
        p = bool(c["paused"])
        set_row("paused", None if p else True, "PAUSED: press Resume to upload again" if p else "not paused")
        task = str(c["task"])
        set_row("task", None if ("refused" in task or "not registered" in task or "disabled" in task) else True,
                task)
        sign_btn.configure(text="Sign in again" if si else "Sign in to Dropbox")

    def refresh() -> None:
        threading.Thread(target=lambda: q.put(("checks", checks(cfg))), daemon=True).start()

    def run_cli(args: List[str], label: str, after=None) -> None:
        if busy["cmd"]:
            write(f"(still running: {busy['cmd']})")
            return
        busy["cmd"] = label
        write(f"\n> python -m xsphere_daq.dropbox_sync {' '.join(args)}")

        def work():
            state = {}
            if after:
                state = after("before")
            try:
                p = subprocess.Popen([console_python(), "-u", "-m", "xsphere_daq.dropbox_sync"] + args, cwd=REPO,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                     encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
                for line in p.stdout:
                    q.put(("line", line))
                rc = p.wait()
            except OSError as exc:
                q.put(("line", f"could not start: {exc}"))
                rc = -1
            if after:
                for line in after("after", state):
                    q.put(("line", line))
            q.put(("done", label, rc))

        threading.Thread(target=work, daemon=True).start()

    def dry_run_summary(phase: str, state: Optional[dict] = None):
        log = cfg.path("logs", f"{ds._now():%Y-%m-%d}.log")
        if phase == "before":
            try:
                return {"log": log, "pos": os.path.getsize(log)}
            except OSError:
                return {"log": log, "pos": 0}
        try:
            with open(state["log"], "rb") as f:
                f.seek(state["pos"])
                text = f.read().decode("utf-8", "replace")
        except OSError:
            return ["(could not read the log)"]
        if "Skipped copy as --dry-run" not in text and "refused" in text:
            return []
        r = parse_dry_run(text)
        files = r["files"]
        src = os.path.join(cfg.root, *TEST_JOB.split("/"))
        total = count_files(src)
        lines = ["", f"TEST RUN: would upload {len(files)} of the {total} files in {src} "
                     f"({human_bytes(r['bytes'])}); {max(0, total - len(files))} are already in Dropbox or too new"]
        lines += [f"  {f}" for f in files[:25]]
        if len(files) > 25:
            lines.append(f"  … and {len(files) - 25} more (see the log)")
        if r["errors"]:
            lines.append(f"{len(r['errors'])} rclone errors, e.g.: {r['errors'][0]}")
        return lines

    def sign_in() -> None:
        c_rclone = ds.find_rclone(cfg)
        if not c_rclone:
            messagebox.showerror("rclone", "rclone is not installed (winget install Rclone.Rclone)")
            return
        name = ds.configured_remote(str(cfg.remote)) or "dropbox"
        if sign_btn.cget("text") == "Sign in again" and not messagebox.askyesno(
                "Sign in again?", "rclone is already signed in to Dropbox. Sign in again (replaces the saved "
                                  "sign-in)?"):
            return
        cmd = subprocess.list2cmdline([c_rclone, "config", "create", name, "dropbox"])
        write(f"\n> {cmd}\n(a console and a browser open: sign in to Dropbox there and press Allow; "
              f"close the console when it says it is done)")
        subprocess.Popen(f"cmd /k {cmd}", creationflags=NEW_CONSOLE)
        root.after(20000, refresh)

    def open_log() -> None:
        log = cfg.path("logs", f"{ds._now():%Y-%m-%d}.log")
        if os.path.isfile(log):
            subprocess.Popen(["notepad.exe", log])
        else:
            write(f"(no log yet today: {log})")

    sign_btn = tk.Button(btns, text="Sign in to Dropbox", command=sign_in, width=18)
    sign_btn.pack(side="left", padx=(0, 6))
    tk.Button(btns, text="Test run (uploads nothing)", width=22,
              command=lambda: run_cli(["run", "--job", TEST_JOB, "--dry-run"], "test run",
                                      after=dry_run_summary)).pack(side="left", padx=6)
    tk.Button(btns, text="Status", width=10, command=lambda: run_cli(["status"], "status")).pack(side="left", padx=6)
    tk.Button(btns, text="Pause", width=10, command=lambda: run_cli(["pause"], "pause")).pack(side="left", padx=6)
    tk.Button(btns, text="Resume", width=10, command=lambda: run_cli(["resume"], "resume")).pack(side="left",
                                                                                               padx=6)
    tk.Button(btns, text="Open today's log", width=16, command=open_log).pack(side="left", padx=6)

    def pump() -> None:
        try:
            while True:
                msg = q.get_nowait()
                if msg[0] == "line":
                    write(msg[1])
                elif msg[0] == "checks":
                    show_checks(msg[1])
                elif msg[0] == "done":
                    busy["cmd"] = None
                    write(f"({msg[1]} finished, exit code {msg[2]})")
                    refresh()
        except queue.Empty:
            pass
        root.after(200, pump)

    def tick() -> None:
        refresh()
        root.after(30000, tick)

    if not os.path.isdir(cfg.root):
        write(f"data root {cfg.root} is missing")
    tick()
    pump()
    run_cli(["status"], "status")
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
