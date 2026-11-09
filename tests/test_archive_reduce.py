"""Tests for xsphere_daq.archive_reduce on synthetic archives in tmp dirs (never the real D:\\xsphere-data)."""

import csv
import datetime as dt
import json
import os
import random
import subprocess
import sys

import pytest

from xsphere_daq import archive_reduce as ar

CAM = "zelux-32943"
CAM2 = "ids-4103060588"
HEADER = ("unix_s,local_time,file,width,height,exposure_us,gain,frame_index,role,roi,orientation,bit_depth,"
          "scale,resolution").split(",")
NOW = dt.datetime(2026, 11, 8, 3, 30)
DAY = dt.date(2026, 10, 1)
SIZE = 17
US = 1_000_000


@pytest.fixture(autouse=True)
def _never_the_real_root(monkeypatch, tmp_path):
    monkeypatch.setenv(ar.ROOT_ENV, str(tmp_path / "no-such-root"))


def quiet(_line):
    pass


# --- building synthetic archives -----------------------------------------------------------------------------

def local_us(day, h, m, s, us=0, fold=0):
    t = dt.datetime(day.year, day.month, day.day, h, m, s, fold=fold)
    return int(t.timestamp()) * US + us


def local_dt(t_us):
    return dt.datetime.fromtimestamp(t_us // US).replace(microsecond=t_us % US)


def archive(root):
    return root / "camera" / "archive"


def frame_key(cam, t_us):
    d = local_dt(t_us)
    return d.strftime("%Y-%m-%d"), f"{d.hour:02d}/{cam}_{d:%Y%m%d_%H%M%S}_{d.microsecond:06d}.png"


def unix_text(t_us):
    return f"{t_us // US}.{t_us % US:06d}"


def write_frames(root, cam, times_us, with_csv=True, csv_skip=(), csv_extra=()):
    """Frames (8-bit 'png' stand-ins of SIZE bytes) at the given unix microseconds; mtime = capture time.

    csv_skip: times written to disk but not listed; csv_extra: times listed but not written."""
    rows = {}
    for i, t in enumerate(sorted(set(times_us) | set(csv_extra))):
        day, key = frame_key(cam, t)
        if t not in csv_extra:
            p = archive(root) / day / cam / key
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"x" * SIZE)
            os.utime(p, (t / US, t / US))
        if t not in csv_skip:
            rows.setdefault(day, []).append([unix_text(t), local_dt(t).isoformat(), key, "1440", "1080", "5000",
                                             "0", str(i), "closeup", "0,0,1440,1080", "normal", "8", "1", "full"])
    if with_csv:
        for day, rs in rows.items():
            p = archive(root) / day / cam / "frames.csv"
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(HEADER)
                w.writerows(rs)
    return rows


def schedule(day, rng):
    """A few hours at 1 Hz with gaps and rate changes (unix microseconds)."""
    ts = []
    t0 = local_us(day, 10, 0, 0, 250_000)
    ts += [t0 + k * US for k in range(25 * 60)]                       # 10:00-10:25 at 1 Hz
    t1 = local_us(day, 11, 13, 20, 999_999)                          # gap to 11:13:21
    ts += [t1 + k * US for k in range(1000)]                         # 1 Hz
    t2 = local_us(day, 11, 30, 0, 0)
    ts += [t2 + k * 7 * US for k in range(15 * 60 // 7)]             # 11:30-11:45 every 7 s
    t3 = local_us(day, 11, 45, 0, 125_000)
    ts += [t3 + k * US // 4 for k in range(5 * 60 * 4)]              # 11:45-11:50 at 4 Hz
    t4 = local_us(day, 11, 55, 0, 0)
    ts += [t4 + k * US + rng.randrange(0, 900_000) for k in range(20 * 60)]   # 11:55-12:15, jittery 1 Hz
    ts += [local_us(day, 12, 40, 0, 0) - 1, local_us(day, 12, 40, 0, 0)]      # either side of a bin edge
    return ts


def expected_kept(times_us, period_s=100):
    first = {}
    for t in sorted(times_us):
        first.setdefault(t // (period_s * US), t)
    return set(first.values())


def on_disk(root, day, cam):
    base = archive(root) / day.isoformat() / cam
    return {p.relative_to(base).as_posix() for p in base.rglob("*.png")}


def csv_rows(root, day, cam):
    with open(archive(root) / day.isoformat() / cam / "frames.csv", newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def snapshot(base):
    out = {}
    for dirpath, dirnames, filenames in os.walk(base):
        for n in dirnames + filenames:
            p = os.path.join(dirpath, n)
            st = os.lstat(p)
            out[os.path.relpath(p, base)] = (st.st_size, st.st_mtime_ns,
                                             open(p, "rb").read() if os.path.isfile(p) and n.endswith(
                                                 (".csv", ".json", ".jsonl")) else None)
    return out


def log_lines(root):
    p = archive(root) / ar.LOG_NAME
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []


def make_junction(link, target):
    if os.name != "nt":
        pytest.skip("junctions are a Windows thing")
    r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.lexists(link):
        pytest.skip(f"cannot make a junction here: {r.stdout} {r.stderr}")


# --- the rule ----------------------------------------------------------------------------------------------------

def test_reduces_one_hz_with_gaps_and_rate_changes_using_frames_csv(tmp_path):
    rng = random.Random(1)
    t_a = schedule(DAY, rng)
    t_b = [t + 333_333 for t in schedule(DAY, rng)][::3]          # a second camera, its own clock and rate
    write_frames(tmp_path, CAM, t_a)
    write_frames(tmp_path, CAM2, t_b)

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)

    assert [d["day"] for d in rep["days"]] == [DAY.isoformat()]
    assert rep["days"][0]["status"] == "reduced", rep["days"][0]["errors"]
    for cam, ts in ((CAM, t_a), (CAM2, t_b)):
        keep = expected_kept(ts)
        assert on_disk(tmp_path, DAY, cam) == {frame_key(cam, t)[1] for t in keep}
        rows = csv_rows(tmp_path, DAY, cam)
        assert rows[0] == HEADER
        assert [r[0] for r in rows[1:]] == [unix_text(t) for t in sorted(keep)]   # kept rows, original order
        c = rep["days"][0]["cameras"][cam]
        assert (c["kept"], c["removed"]) == (len(keep), len(ts) - len(keep))
        assert c["bytes_freed"] == SIZE * (len(ts) - len(keep))
        assert (c["unlisted_files"], c["missing_files"], c["unexpected"]) == (0, 0, 0)
    # one frame per 100 s bin, and the first one
    keep_a = expected_kept(t_a)
    assert len(keep_a) == len({t // (100 * US) for t in t_a})
    edge = local_us(DAY, 12, 40, 0, 0)
    assert {edge - 1, edge} <= keep_a                            # a new bin starts exactly on the edge

    red = json.loads((archive(tmp_path) / DAY.isoformat() / "REDUCED.json").read_text())
    assert red["rule"] == {"keep_every_s": 100, "older_than_days": 14}
    assert red["program"] == "xsphere_daq/archive_reduce.py"
    assert set(red["cameras"]) == {CAM, CAM2}
    for k in ("kept", "removed", "bytes_freed", "unlisted_files", "missing_files"):
        assert red["cameras"][CAM][k] == rep["days"][0]["cameras"][CAM][k]
    dt.datetime.fromisoformat(red["reduced_at"])
    logs = log_lines(tmp_path)
    assert len(logs) == 1 and logs[0]["day"] == DAY.isoformat() and logs[0]["status"] == "reduced"
    # every hour folder still has frames; none removed
    assert sorted(p.name for p in (archive(tmp_path) / DAY.isoformat() / CAM).iterdir()) == \
        ["10", "11", "12", "frames.csv"]


def test_reduces_by_file_names_when_frames_csv_is_absent(tmp_path):
    ts = schedule(DAY, random.Random(2))
    write_frames(tmp_path, CAM, ts, with_csv=False)

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)

    keep = expected_kept(ts)
    assert on_disk(tmp_path, DAY, CAM) == {frame_key(CAM, t)[1] for t in keep}
    assert not (archive(tmp_path) / DAY.isoformat() / CAM / "frames.csv").exists()   # not invented
    c = rep["days"][0]["cameras"][CAM]
    assert c["frames_csv"] is False and c["unlisted_files"] == len(ts) and c["kept"] == len(keep)
    assert (archive(tmp_path) / DAY.isoformat() / "REDUCED.json").exists()


def test_csv_gaps_unlisted_files_and_strays(tmp_path):
    base = local_us(DAY, 9, 0, 0, 500_000)
    ts = [base + k * US for k in range(600)]                         # 09:00-09:10 at 1 Hz
    unlisted = set(ts[150:260])                                      # on disk, not in frames.csv
    missing = [base + 1000 * US + k * US for k in range(30)]         # in frames.csv, not on disk
    write_frames(tmp_path, CAM, ts, csv_skip=unlisted, csv_extra=missing)
    cam_dir = archive(tmp_path) / DAY.isoformat() / CAM
    strays = [
        cam_dir / "09" / "notes.txt",
        cam_dir / "09" / "foo.png",
        cam_dir / "09" / f"{CAM}_20261001_090001_600000.PNG",            # wrong case
        cam_dir / "09" / f"{CAM2}_20261001_090001_700000.png",           # another camera's name
        cam_dir / "09" / f"{CAM}_20261001_100001_500000.png",            # hour 10 in the 09 folder
        cam_dir / "09" / f"{CAM}_20261001_090001_50000.png",             # 5-digit microseconds
        cam_dir / "misc" / f"{CAM}_20261001_090002_500000.png",          # not an hour folder
        cam_dir / "24" / f"{CAM}_20261001_240002_500000.png",
        cam_dir / "notes.md",
        archive(tmp_path) / DAY.isoformat() / "day-notes.txt",
        archive(tmp_path) / "README.txt",
    ]
    for p in strays:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"keep me")
    # a frames.csv row the program does not understand, pointing outside the archive
    victim = tmp_path / "camera" / "captures" / f"{CAM}_20261001_090001_500000.png"
    victim.parent.mkdir(parents=True)
    victim.write_bytes(b"manual")
    with open(cam_dir / "frames.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([unix_text(ts[1] + 1)] + ["x", "../../../captures/" + victim.name] + ["0"] * 11)

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)

    keep = expected_kept(ts)
    for p in strays:
        assert p.read_bytes() == b"keep me", p
    assert victim.read_bytes() == b"manual"
    stray_pngs = {p.relative_to(cam_dir).as_posix() for p in strays
                  if cam_dir in p.parents and p.suffix.lower() == ".png"}
    assert {k.lower() for k in on_disk(tmp_path, DAY, CAM)} == \
        {k.lower() for k in {frame_key(CAM, t)[1] for t in keep} | stray_pngs}
    c = rep["days"][0]["cameras"][CAM]
    assert c["unlisted_files"] == len(unlisted)
    assert c["missing_files"] == len(missing)
    assert c["csv_rows_kept_as_is"] == 1
    assert c["unexpected"] == 9                     # the 6 odd files in 09/, misc/, 24/ and notes.md
    assert rep["days"][0]["unexpected"] == 10       # ... plus day-notes.txt
    assert any("README.txt" in u for u in rep["unexpected"])
    rows = csv_rows(tmp_path, DAY, CAM)
    files = [r[2] for r in rows[1:]]
    assert "../../../captures/" + victim.name in files               # kept as it was
    listed_kept = {frame_key(CAM, t)[1] for t in keep if t not in unlisted}
    assert set(files) - {"../../../captures/" + victim.name} == listed_kept
    # the hour-10 name in the 09 folder is left; no other hour folder appeared or vanished
    assert (cam_dir / "09" / f"{CAM}_20261001_100001_500000.png").exists()


def test_recent_days_are_never_touched(tmp_path):
    now = dt.datetime(2026, 11, 8, 0, 0)            # cutoff: 2026-10-25 00:00
    days = [dt.date(2026, 11, 8), dt.date(2026, 11, 7), dt.date(2026, 10, 26), dt.date(2026, 10, 25),
            dt.date(2026, 10, 24)]
    for d in days:
        write_frames(tmp_path, CAM, [local_us(d, 10, 0, 0) + k * US for k in range(300)])
    before = snapshot(archive(tmp_path))

    rep = ar.reduce_archive(str(tmp_path), now=now - dt.timedelta(microseconds=1), out=quiet)
    assert rep["days"] == [] and len(rep["recent"]) == 5
    assert snapshot(archive(tmp_path)) == before

    rep = ar.reduce_archive(str(tmp_path), now=now, out=quiet)        # 10-24 ended exactly 14 days ago
    assert [d["day"] for d in rep["days"]] == ["2026-10-24"]
    assert len(on_disk(tmp_path, dt.date(2026, 10, 24), CAM)) == 3
    for d in days[:4]:
        assert len(on_disk(tmp_path, d, CAM)) == 300
        assert not (archive(tmp_path) / d.isoformat() / "REDUCED.json").exists()

    with pytest.raises(ValueError):
        ar.reduce_archive(str(tmp_path), older_than_days=0, now=now, out=quiet)


def test_only_day(tmp_path):
    for d in (dt.date(2026, 10, 1), dt.date(2026, 10, 2)):
        write_frames(tmp_path, CAM, [local_us(d, 10, 0, 0) + k * US for k in range(300)])
    rep = ar.reduce_archive(str(tmp_path), only_day="2026-10-02", now=NOW, out=quiet)
    assert [d["day"] for d in rep["days"]] == ["2026-10-02"]
    assert len(on_disk(tmp_path, dt.date(2026, 10, 1), CAM)) == 300
    assert len(on_disk(tmp_path, dt.date(2026, 10, 2), CAM)) == 3
    rep = ar.reduce_archive(str(tmp_path), only_day="2026-11-08", now=NOW, out=quiet)   # no such folder
    assert rep["days"] == [] and "no day folder" in rep["note"]


def test_running_twice_changes_nothing(tmp_path):
    ts = schedule(DAY, random.Random(3))[:3000]
    write_frames(tmp_path, CAM, ts)
    ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    after_first = snapshot(tmp_path)

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert rep["days"] == [] and rep["already_reduced"] == [DAY.isoformat()]
    assert snapshot(tmp_path) == after_first

    # Even without the marker, a reduced day is a fixed point of the rule.
    (archive(tmp_path) / DAY.isoformat() / "REDUCED.json").unlink()
    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert rep["days"][0]["cameras"][CAM]["removed"] == 0
    assert on_disk(tmp_path, DAY, CAM) == {frame_key(CAM, t)[1] for t in expected_kept(ts)}


def test_dry_run_changes_nothing_and_reports_what_it_would_do(tmp_path):
    ts = schedule(DAY, random.Random(4))[:3000]
    write_frames(tmp_path, CAM, ts)
    write_frames(tmp_path, CAM2, ts[::2], with_csv=False)
    before = snapshot(tmp_path)
    lines = []

    dry = ar.reduce_archive(str(tmp_path), dry_run=True, now=NOW, out=lines.append, verbose=True)

    assert snapshot(tmp_path) == before
    assert dry["days"][0]["status"] == "dry-run"
    would = [x for x in lines if x.startswith("  would delete ")]
    real = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    for cam in (CAM, CAM2):
        d, r = dry["days"][0]["cameras"][cam], real["days"][0]["cameras"][cam]
        assert {k: d[k] for k in ("kept", "removed", "bytes_freed", "unlisted_files", "missing_files")} == \
               {k: r[k] for k in ("kept", "removed", "bytes_freed", "unlisted_files", "missing_files")}
    assert len(would) == sum(c["removed"] for c in real["days"][0]["cameras"].values())
    assert all(not os.path.exists(x[len("  would delete "):]) for x in would)   # exactly those went


def test_cli(tmp_path, capsys, monkeypatch):
    day = dt.date.today() - dt.timedelta(days=30)
    write_frames(tmp_path, CAM, [local_us(day, 10, 0, 0) + k * US for k in range(250)])
    before = snapshot(tmp_path)

    assert ar.main(["--root", str(tmp_path), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "DRY RUN" in out and "would remove" in out and day.isoformat() in out
    assert snapshot(tmp_path) == before

    monkeypatch.setenv(ar.ROOT_ENV, str(tmp_path))                # the default root comes from the env
    assert ar.main([]) == 0
    out = capsys.readouterr().out
    assert str(archive(tmp_path)) in out and "removed" in out
    assert len(on_disk(tmp_path, day, CAM)) == 3
    assert ar.main([]) == 0 and "nothing to do" in capsys.readouterr().out

    for bad in (["--older-than-days", "0"], ["--keep-every-s", "0"], ["--only-day", "11/08/2026"]):
        with pytest.raises(SystemExit) as e:
            ar.main(["--root", str(tmp_path)] + bad)
        assert e.value.code == 2


def test_runs_as_a_module_from_the_repo(tmp_path):
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, "-m", "xsphere_daq.archive_reduce", "--root", str(tmp_path), "--dry-run"],
                       cwd=repo, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    assert "no archive folder yet" in r.stdout and not (tmp_path / "camera").exists()


# --- interruptions and errors ---------------------------------------------------------------------------------

def test_an_interrupted_run_is_simply_redone(tmp_path, monkeypatch):
    ts = schedule(DAY, random.Random(5))[:2000]
    write_frames(tmp_path, CAM, ts)
    real_unlink, n = ar.safe_unlink, {"left": 700}

    def dying_unlink(path, arch):
        if n["left"] == 0:
            raise KeyboardInterrupt("power cut")
        n["left"] -= 1
        return real_unlink(path, arch)

    monkeypatch.setattr(ar, "safe_unlink", dying_unlink)
    with pytest.raises(KeyboardInterrupt):
        ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert not (archive(tmp_path) / DAY.isoformat() / "REDUCED.json").exists()
    monkeypatch.setattr(ar, "safe_unlink", real_unlink)

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    keep = expected_kept(ts)
    assert rep["days"][0]["status"] == "reduced"
    assert rep["days"][0]["cameras"][CAM]["missing_files"] == 700      # the ones the first run deleted
    assert on_disk(tmp_path, DAY, CAM) == {frame_key(CAM, t)[1] for t in keep}
    assert [r[0] for r in csv_rows(tmp_path, DAY, CAM)[1:]] == [unix_text(t) for t in sorted(keep)]


def test_csv_write_failure_leaves_the_day_for_next_time(tmp_path, monkeypatch):
    ts = [local_us(DAY, 10, 0, 0) + k * US for k in range(400)]
    write_frames(tmp_path, CAM, ts)
    real_write = ar._atomic_write

    def no_csv(path, data):
        if path.endswith("frames.csv"):
            raise PermissionError("frames.csv is open in Excel")
        return real_write(path, data)

    monkeypatch.setattr(ar, "_atomic_write", no_csv)
    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert rep["days"][0]["status"] == "incomplete"
    assert not (archive(tmp_path) / DAY.isoformat() / "REDUCED.json").exists()
    assert len(csv_rows(tmp_path, DAY, CAM)) == 1 + 400                # frames.csv as it was
    monkeypatch.setattr(ar, "_atomic_write", real_write)
    assert ar.main(["--root", str(tmp_path)]) == 0                     # a later run finishes it
    assert len(csv_rows(tmp_path, DAY, CAM)) == 1 + 4
    assert (archive(tmp_path) / DAY.isoformat() / "REDUCED.json").exists()


def test_unusable_frames_csv_leaves_the_camera_alone(tmp_path):
    ts = [local_us(DAY, 10, 0, 0) + k * US for k in range(300)]
    write_frames(tmp_path, CAM, ts, with_csv=False)
    write_frames(tmp_path, CAM2, ts)
    (archive(tmp_path) / DAY.isoformat() / CAM / "frames.csv").write_text("time,name\n1,2\n")

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert rep["days"][0]["status"] == "incomplete"
    assert len(on_disk(tmp_path, DAY, CAM)) == 300                   # untouched
    assert len(on_disk(tmp_path, DAY, CAM2)) == 3                    # the other camera is still reduced
    assert not (archive(tmp_path) / DAY.isoformat() / "REDUCED.json").exists()
    assert log_lines(tmp_path)[0]["status"] == "incomplete"


# --- never outside the archive --------------------------------------------------------------------------------

def test_never_touches_captures_recordings_or_anything_outside(tmp_path):
    ts = [local_us(DAY, 10, 0, 0) + k * US for k in range(300)]
    write_frames(tmp_path, CAM, ts)
    outside = []
    for base in (tmp_path / "camera" / "captures",
                 tmp_path / "camera" / "captures" / "timelapse_zelux-32943_20261001_100000",
                 tmp_path / "camera" / "recordings",
                 tmp_path / "elsewhere" / "camera" / "archive"):
        for t in ts[:20]:
            day, key = frame_key(CAM, t)
            p = base / day / CAM / key
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"manual")
            outside.append(p)
    before = snapshot(tmp_path / "camera" / "captures"), snapshot(tmp_path / "camera" / "recordings")

    ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)

    assert (snapshot(tmp_path / "camera" / "captures"), snapshot(tmp_path / "camera" / "recordings")) == before
    assert all(p.read_bytes() == b"manual" for p in outside)
    arch = str(archive(tmp_path))
    for p in outside:                                                 # the deleter itself refuses them
        with pytest.raises(ar.Refused):
            ar.safe_unlink(str(p), arch)
    inside = archive(tmp_path) / DAY.isoformat() / CAM / "10"
    for bad in (str(inside / ".." / ".." / ".." / ".." / "captures" / outside[0].name),
                str(inside / "notes.txt"),
                str(archive(tmp_path) / DAY.isoformat() / CAM / "frames.csv"),
                str(archive(tmp_path) / DAY.isoformat() / "REDUCED.json")):
        with pytest.raises(ar.Refused):
            ar.safe_unlink(bad, arch)
    assert all(p.exists() for p in outside)


def test_junctions_are_not_followed(tmp_path):
    ts = [local_us(DAY, 10, 0, 0) + k * US for k in range(300)]
    write_frames(tmp_path, CAM, ts)
    # an hour folder that is a junction to frames somewhere else
    target_hour = tmp_path / "outside" / "11"
    target_hour.mkdir(parents=True)
    t11 = [local_us(DAY, 11, 0, 0) + k * US for k in range(300)]
    for t in t11:
        (target_hour / frame_key(CAM, t)[1].split("/")[1]).write_bytes(b"outside")
    make_junction(archive(tmp_path) / DAY.isoformat() / CAM / "11", target_hour)
    # a whole day folder that is a junction into captures
    old = dt.date(2026, 10, 2)
    cap = tmp_path / "camera" / "captures" / "archive-copy"
    for t in [local_us(old, 10, 0, 0) + k * US for k in range(300)]:
        day, key = frame_key(CAM, t)
        p = cap / CAM / key
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"manual")
    make_junction(archive(tmp_path) / old.isoformat(), cap)

    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)

    assert len(list(target_hour.iterdir())) == 300
    assert len(list(cap.rglob("*.png"))) == 300
    assert os.path.lexists(archive(tmp_path) / DAY.isoformat() / CAM / "11")      # the link itself stays
    assert [d["day"] for d in rep["days"]] == [DAY.isoformat()]
    assert any("2026-10-02" in u and "link" in u for u in rep["unexpected"])
    assert rep["days"][0]["cameras"][CAM]["unexpected"] == 1
    assert len([k for k in on_disk(tmp_path, DAY, CAM) if k.startswith("10/")]) == 3
    with pytest.raises(ar.Refused):                                   # the deleter refuses the path too
        ar.safe_unlink(str(archive(tmp_path) / DAY.isoformat() / CAM / "11" /
                           frame_key(CAM, t11[1])[1].split("/")[1]), str(archive(tmp_path)))
    assert len(list(target_hour.iterdir())) == 300


def test_a_linked_archive_is_refused(tmp_path):
    real = tmp_path / "real-archive"
    real.mkdir()
    (tmp_path / "camera").mkdir()
    make_junction(archive(tmp_path), real)
    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert rep.get("refused") and rep["days"] == []


def test_symlinked_frames_are_not_followed(tmp_path):
    ts = [local_us(DAY, 10, 0, 0) + k * US for k in range(300)]
    write_frames(tmp_path, CAM, ts)
    target = tmp_path / "precious.png"
    target.write_bytes(b"precious")
    link = archive(tmp_path) / DAY.isoformat() / CAM / "10" / frame_key(CAM, ts[5] + 1)[1].split("/")[1]
    try:
        os.symlink(target, link)
    except (OSError, NotImplementedError) as exc:
        pytest.skip(f"cannot make a symlink here: {exc}")
    rep = ar.reduce_archive(str(tmp_path), now=NOW, out=quiet)
    assert target.read_bytes() == b"precious" and os.path.lexists(link)
    assert rep["days"][0]["cameras"][CAM]["unexpected"] == 1


def _ambiguous_hour():
    """A local date whose 01:00-02:00 happens twice (clocks go back), or None."""
    d = dt.date(2025, 1, 1)
    while d.year < 2028:
        t = dt.datetime(d.year, d.month, d.day, 1, 30)
        if t.replace(fold=1).timestamp() != t.timestamp():
            return d
        d += dt.timedelta(days=1)
    return None


def test_the_repeated_hour_when_clocks_go_back(tmp_path):
    d = _ambiguous_hour()
    if d is None:
        pytest.skip("this PC's time zone has no daylight saving")
    first = [local_us(d, 1, 0, 0, 100_000, fold=0) + k * 10 * US for k in range(360)]
    second = [local_us(d, 1, 0, 0, 200_000, fold=1) + k * 10 * US for k in range(360)]
    assert second[0] - first[0] == 3600 * US + 100_000
    write_frames(tmp_path, CAM, first + second, with_csv=False)       # names only; mtime tells which pass

    rep = ar.reduce_archive(str(tmp_path), now=dt.datetime.combine(d, dt.time()) + dt.timedelta(days=30),
                            out=quiet)

    assert rep["days"][0]["cameras"][CAM]["kept"] == 72               # 36 bins in each pass of the hour
    assert on_disk(tmp_path, d, CAM) == {frame_key(CAM, t)[1] for t in expected_kept(first + second)}
