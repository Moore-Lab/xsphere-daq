# The Dropbox backup: how it works, and how to set it up on another machine

Written 2026-12-19. The code is `xsphere_daq/dropbox_sync.py` (the uploader) and
`xsphere_daq/dropbox_app.py` (an optional window for it). Its full design notes are in
the docstring at the top of `dropbox_sync.py`.

## What it does

Every hour a Windows scheduled task, **"xsphere dropbox sync"**, runs
`pythonw -m xsphere_daq.dropbox_sync run`. That copies the data drive
(`D:\xsphere-data`) to Dropbox at `dropbox:Microspheres/Xenon/xsphere-data` with
**rclone**, keeping the same folder layout. The Dropbox desktop app is not involved:
Lucas found it laggy, so this replaced it on 2026-11-18.

- **It only copies.** It never syncs, moves or deletes anything in Dropbox. A file
  changed on D: is uploaded again, and Dropbox keeps the old version in its history.
- **It is gentle.**
  - The whole run lives in one Windows job object, pinned to one logical CPU (27, an
    E-core of the i7-14700) at idle priority.
  - rclone also gets very low I/O priority and `GOMAXPROCS=1`.
  - Uploads are capped at 20 MiB/s, four files at a time.
  - Files changed in the last 15 minutes are skipped until a later run, since they may
    still be being written.
- **It steps aside for experiments.** rclone is stopped, and the run waits, while:
  - the DAQ panel records (record all, or any camera recording);
  - the AI driver's lock `runs\xe_hold\driving.lock` exists. A lock older than 40 min
    counts as stale.

  A panel that isn't running doesn't block uploads, since nothing records without it.
  A panel that doesn't answer does block them. After the recording, the job runs again,
  and rclone skips what's already up.
- **It refuses while the Dropbox desktop app runs**, because the app would download
  everything uploaded back onto C:. Exit code 2 means refused.

### What goes up

- **Quick jobs, every run:** one `rclone copy` per folder, in this order: the root's own
  files, `acquisitions`, `camera\recordings`, `scope`, `tiptilt`, `index`.
- **The full pass, when the last complete one is over 20 h old:** every other folder.
  - Order: `camera\captures`, `camera\archive`, `camera\legacy`, `daq-recordings`,
    `imported`, `_migration`, then any other folder, then `bench` last (about 1.1 M
    small files).
  - A new top-level folder joins the full pass automatically.
  - During a long full pass the quick jobs re-run every hour between folders.
- **Left out:**
  - the full-rate camera archive: a `camera\archive\<day>` goes up only once
    `archive_reduce.py` has thinned it and written `REDUCED.json`;
  - `_sync` itself;
  - `Thumbs.db`, `desktop.ini`, `~$*` lock files.
- **`camera\recordings`** is compared by name and size with the copy the desktop app
  uploaded on 11-05 (`Microspheres/Xenon/XSphere_DAQ_recordings`). Anything already
  there isn't sent again.

### Where its state lives: `<data root>\_sync\`

| File | What |
|---|---|
| `logs\<YYYY-MM-DD>.log` | rclone's log: every file copied, errors, a stats line every 5 min |
| `state.json` | per job: last start, last success, exit code; last complete quick and full pass |
| `status.json` | what it is doing right now, and why it is waiting if it is |
| `PAUSE` | if present, it stops uploading (a running rclone stops within ~20 s) |
| `config.json` | optional overrides of the defaults below |
| `run.lock` | the running instance's process id (a second copy exits at once) |
| `task.xml` | the scheduled task's definition, written by `install-task` |

The rclone sign-in (a Dropbox token) is in `%APPDATA%\rclone\rclone.conf`, not in
`_sync`.

### Commands

```powershell
python -m xsphere_daq.dropbox_sync status          # what it is doing, each job's last result, rclone's last stats
python -m xsphere_daq.dropbox_sync plan            # the jobs, and the rclone command for each
python -m xsphere_daq.dropbox_sync pause           # stop uploading (creates PAUSE)
python -m xsphere_daq.dropbox_sync resume
python -m xsphere_daq.dropbox_sync run --job scope --dry-run   # what one job would copy; uploads nothing
python -m xsphere_daq.dropbox_sync run --quick     # quick jobs now
python -m xsphere_daq.dropbox_sync install-task    # (re)register the hourly task
```

Run these from the folder that contains `xsphere_daq` (the repo root here). The desktop
shortcut **"xsphere Dropbox"** opens the window (`pythonw -m xsphere_daq.dropbox_app`),
which offers:
- Sign in;
- Test run (a dry run of `camera\recordings`);
- Status;
- Pause / Resume;
- Open today's log.

### Defaults (override any of them in `_sync\config.json`)

| Key | Default | Meaning |
|---|---|---|
| `remote` | `dropbox:Microspheres/Xenon/xsphere-data` | where it copies to |
| `old_recordings` | `dropbox:Microspheres/Xenon/XSphere_DAQ_recordings` | the old copy `camera\recordings` is compared with; `""` turns that off |
| `rclone` | `""` | path to `rclone.exe`; empty means PATH, then the winget package folder |
| `cpu` | `27` | the logical CPU to pin to; out of range means the last CPU |
| `bwlimit` | `"20M"` | rclone `--bwlimit` (MiB/s); a timetable like `"08:00,10M 20:00,40M"` works too |
| `transfers` / `checkers` | `4` / `4` | parallel uploads / checks |
| `min_age` | `"15m"` | skip files changed more recently than this |
| `chunk_size` | `"32M"` | Dropbox upload chunk (one per transfer, held in memory) |
| `full_every_s` | `72000` | a full pass is due when the last complete one is older than this (20 h) |
| `quick_every_s` | `3600` | how often the quick jobs re-run during a long full pass |
| `panel` | `"http://127.0.0.1:8000"` | the DAQ panel asked "is anything recording?" |
| `allow_desktop_app` | `false` | upload even while Dropbox.exe runs (see step 6 below) |
| `log_level` | `"INFO"` | `INFO` logs every file copied |

The data root itself is `XSPHERE_DATA_ROOT` if that environment variable is set, else
`D:\xsphere-data`. It can't be set in `config.json`, because that file lives inside the
root.

## Setting it up on another machine (Windows)

1. **Get the code.** It is on GitHub on the xsphere-daq branch **`dropbox-backup`** (not
   on `main` yet, as of 2026-12-19):
   ```powershell
   git clone -b dropbox-backup https://github.com/Moore-Lab/xsphere-daq.git
   ```
   You don't need the submodules. Or copy a folder named `xsphere_daq` holding just these
   three files:
   - `__init__.py` (it only has a docstring);
   - `dropbox_sync.py`;
   - `dropbox_app.py` (only for the window).

   The uploader uses only the Python standard library.
2. **Python 3.9 or newer, with `pythonw.exe`** (Anaconda, or python.org). Then:
   ```powershell
   python -m pip install psutil
   ```
   Without `psutil` the Dropbox-desktop-app check can't see the app and lets uploads
   run anyway. The window also needs Tkinter, which both of those Pythons include.
3. **rclone:**
   ```powershell
   winget install Rclone.Rclone
   ```
   The uploader finds a winget install even before it is on PATH. Elsewhere, set
   `"rclone"` in `config.json`.
4. **Sign in to Dropbox on that machine** (the account owner does this):
   ```powershell
   rclone config create dropbox dropbox
   ```
   It opens a browser: sign in and allow rclone. Don't copy `rclone.conf` from the rig;
   that file is the rig's own access token. Until the sign-in is done, every run stops at
   once with "not signed in" (exit code 2).
5. **Point it at that machine's data.**
   - If the data isn't in `D:\xsphere-data`, set `XSPHERE_DATA_ROOT` as a user
     environment variable, then sign out and back in so the scheduled task sees it:
     ```powershell
     setx XSPHERE_DATA_ROOT "E:\my-data"
     ```
   - Then create `<root>\_sync\config.json`. At least give the machine **its own
     destination**, so its files never overwrite or mix with the rig's (`copy`
     overwrites a same-named file). Also turn off the rig-only comparison:
     ```json
     {
       "remote": "dropbox:Microspheres/Xenon/<this-machine>-data",
       "old_recordings": "",
       "cpu": 3,
       "bwlimit": "20M"
     }
     ```
   - For `cpu`, pick a core the machine can spare. The default 27 is the rig's
     E-core; on a smaller machine it falls back to the last CPU, which is also fine.
6. **The Dropbox desktop app.** If that machine runs it, either quit it, or use its
   Selective Sync to exclude the destination folder and set `"allow_desktop_app": true`.
   Otherwise the uploader refuses (exit code 2), and the app would download everything
   back.
7. **Try it** from the folder that contains `xsphere_daq`:
   ```powershell
   python -m xsphere_daq.dropbox_sync plan
   python -m xsphere_daq.dropbox_sync run --job <a small folder> --dry-run
   python -m xsphere_daq.dropbox_sync status
   ```
   `plan` lists the jobs it would run. The dry run lists what rclone would copy without
   copying.
8. **Register the hourly task** from the same folder, with the Python that should run
   it:
   ```powershell
   python -m xsphere_daq.dropbox_sync install-task
   ```
   - The task uses the `pythonw.exe` next to that Python, with that folder as its
     working directory, and starts five minutes later.
   - It then runs every hour as the logged-on user, only while that user is logged on,
     only with a network.
   - It skips a start while the previous run is still going, and stops a run after
     72 h.
   - Re-running `install-task` replaces it. To remove it:
     `schtasks /Delete /TN "xsphere dropbox sync" /F`.
9. **The window (optional):** make a desktop shortcut to
   `<python folder>\pythonw.exe -m xsphere_daq.dropbox_app`, with "Start in" set to the
   folder that contains `xsphere_daq`.

What is rig-specific, and quietly does nothing on another machine:
- The recording check asks `http://127.0.0.1:8000`. With no DAQ panel there the
  connection is refused, which counts as "not recording", so uploads never pause. Point
  `panel` at a panel if that machine runs one.
- `runs\xe_hold\driving.lock` is looked for next to the code; it won't exist.
- The `camera\archive` reduced-day rule only applies if that folder exists.
- The quick-job folder names: any folder not in the list just goes in the full pass.

## The rig's state on 2026-12-19

The first full pass is in its last job, `bench` (about 1.1 M small files), running since
2026-12-18 17:20. All other jobs have succeeded. Small files are slow through the
Dropbox API: about 26 KiB/s for this batch at 16:15.

While that long run continues, Task Scheduler skips the hourly starts, and shows
**Last Result -2147020576 (0x800710E0)** for them. That is harmless, and expected until
the pass ends. `status` says "last complete quick pass: never" until a whole pass has
finished.

## Rules that came with it

- Never delete anything in Dropbox. The uploader can't, and no one should "clean up"
  the destination by hand either.
- The Dropbox sign-in belongs to the account owner: the AI never runs it or clicks Allow.
- C: on the rig is nearly full, which is why the desktop app must not sync the
  destination folder there.
