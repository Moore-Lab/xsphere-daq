"""The data catalog and sphere register (xsphere_daq/dataindex.py), on synthetic data in a temp folder: a
recording bundle with per-frame timestamps, a timelapse folder, a scope run, an archive camera-day, runs\\ logs
and the journal; incremental rebuilds; the `at`, `find` and `sphere` queries."""
import csv
import json
import os
import time

import numpy as np
import pytest

from xsphere_daq import dataindex as di

REC_STEM = "cs165mu_20261105_182859_258952"
TL_DIR = os.path.join("timelapse_20261105_1840_test", "closeup_zelux-32943")


def write_recording(root, stem=REC_STEM, n=101, fps=10.0, serial="32943", shift=0.0):
    rec = os.path.join(root, "camera", "recordings")
    os.makedirs(rec, exist_ok=True)
    start = di.name_time(stem) + 0.012 + shift          # the first frame comes just after the file is named
    with open(os.path.join(rec, stem + ".mp4"), "wb") as f:
        f.write(b"\0" * 1000)
    np.save(os.path.join(rec, stem + "_timestamps.npy"), 90913.2 + np.arange(n) / fps)   # monotonic clock
    np.savez(os.path.join(rec, stem + "_hwclock.npz"), hw_count=np.arange(n))
    meta = {"video_file": stem + ".mp4", "n_frames": n, "start_unix": start,
            "stop_unix": start + (n - 1) / fps + 0.3, "camera": {"model": "CS165MU", "serial": serial},
            "width": 1440, "height": 1080, "roi": [0, 0, 1440, 1080], "binning": [1, 1], "hw_measured_fps": fps,
            "schema": "mastqg.video_sidecar.v2", "um_per_px": 0.79}
    with open(os.path.join(rec, stem + ".json"), "w") as f:
        json.dump(meta, f)
    return start


def write_timelapse(root, t0_name="20261105_184000", n=5, every=10):
    import cv2
    d = os.path.join(root, "camera", "captures", TL_DIR)
    os.makedirs(d, exist_ok=True)
    t0 = di.name_time(t0_name)
    names = []
    for i in range(n):
        name = "cs165mu_" + time.strftime("%Y%m%d_%H%M%S", time.localtime(t0 + i * every)) + "_123456.png"
        cv2.imwrite(os.path.join(d, name), np.zeros((4, 6), np.uint8))
        names.append(name)
    return t0 + 0.123456, names


def write_scope(root, run="sphere_20261105_184600", t_end0=None, n_files=3, n=1000, fs=1000.0):
    import h5py
    d = os.path.join(root, "scope", "recordings", run)
    os.makedirs(d, exist_ok=True)
    t_end0 = t_end0 or di.name_time("20261105_184601")
    for i in range(n_files):
        with h5py.File(os.path.join(d, f"sphere_{i}.h5"), "w") as h:
            ds = h.create_dataset("beads/data/pos_data", data=np.zeros((32, n), np.int16))
            ds.attrs["Fsamp"] = fs
            ds.attrs["Time"] = t_end0 + i * n / fs        # written at the END of each file's capture
            ps = h.create_dataset("beads/data/PicoScope", data=np.zeros(0))
            ps.attrs["channel_labels"] = ["F", "G", "H"]
            ps.attrs["channel_ranges_volts"] = [2.0, 0.2, 0.2]
    return t_end0 - n / fs, t_end0 + (n_files - 1) * n / fs


def write_archive(root, day="2026-11-08", cam="zelux-32943"):
    d = os.path.join(root, "camera", "archive", day, cam)
    os.makedirs(os.path.join(d, "13"), exist_ok=True)
    t0 = di.parse_when(f"{day} 13:00:00")
    rows = []
    for i in range(3):
        u = t0 + i
        fn = f"13/{cam}_{time.strftime('%Y%m%d_%H%M%S', time.localtime(u))}_000000.png"
        with open(os.path.join(d, fn), "wb") as f:
            f.write(b"x" * 10)
        rows.append({"unix_s": f"{u:.6f}", "local_time": di.unix_to_local(u), "file": fn, "width": 1440,
                     "height": 1080, "exposure_us": 5000, "gain": 0, "frame_index": i, "role": "closeup",
                     "roi": "0,0,1440,1080", "orientation": "", "bit_depth": 8, "scale": "view",
                     "resolution": "full"})
    with open(os.path.join(d, "frames.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return t0, t0 + 2


def write_runs(runs):
    os.makedirs(runs, exist_ok=True)
    t = di.parse_when("2026-11-05 18:46:00")
    with open(os.path.join(runs, "journal.jsonl"), "w", encoding="utf-8") as f:
        f.write(json.dumps({"t": "2026-11-05T18:46:00-05:00", "ts": t, "kind": "note", "by": "ai",
                            "text": "pump-down started on the grown sphere"}) + "\n")
        f.write(json.dumps({"t": "2026-11-05T18:50:00-05:00", "ts": t + 240, "kind": "burst", "by": "ai",
                            "obs": "burst_20261105_185000", "nebulize_s": 1.0, "text": "check burst"}) + "\n")
    with open(os.path.join(runs, "pressure_1s_20261105.csv"), "w", newline="") as f:
        f.write("t,iso,p4_true,p_xe_cube\n")
        for i in range(1800):                                                     # 18:25 to 18:55
            u = t - 1260 + i
            f.write(f"{u:.1f},{time.strftime('%H:%M:%S', time.localtime(u))},{1130 - i * 0.1:.1f},1120.0\n")
    with open(os.path.join(runs, "ln2_keeper_20261105.log"), "w") as f:      # crosses midnight
        f.write("23:58:00 keeper: start\n23:59:30 OPEN #1\n00:01:10 close #1\n")
    obs = os.path.join(runs, "obs", "burst_20261105_185000")
    os.makedirs(obs, exist_ok=True)
    with open(os.path.join(obs, "shot.json"), "w") as f:
        json.dump({"id": "burst_20261105_185000", "kind": "burst", "started": "2026-11-05T18:50:00.000-05:00",
                   "spec": {"pre_s": 1.5, "nebulize_s": 1.0, "post_s": 12.0, "sample_hz": 20.0},
                   "timeline_s": {"nebulizer_on": 1.5, "nebulizer_off": 2.5, "end": 14.5},
                   "cameras": {"closeup": {"camera": "zelux-32943", "film_frames": 145,
                                           "recording": f"C:\\x\\recordings\\{REC_STEM}.mp4"},
                               "scatter": {"camera": "ids-4103060588", "film_frames": 100}},
                   "note": "check burst"}, f)
    return t


@pytest.fixture
def world(tmp_path):
    root = str(tmp_path / "data")
    runs = str(tmp_path / "runs")
    os.makedirs(root)
    info = {"root": root, "runs": runs, "rec_start": write_recording(root)}
    info["tl_start"], info["tl_names"] = write_timelapse(root)
    info["scope"] = write_scope(root)
    info["archive"] = write_archive(root)
    info["t_note"] = write_runs(runs)
    return info


def by_kind(root):
    conn = di.connect(root)
    rows = [dict(r) for r in conn.execute("SELECT * FROM datasets")]
    conn.close()
    out = {}
    for r in rows:
        out.setdefault(r["kind"], []).append(r)
    return out


def test_parse_when_forms():
    a = di.parse_when("2026-11-05 18:46:10")
    assert di.parse_when("2026-11-05T18:46:10") == a
    assert di.parse_when("20261105_184610") == a
    assert di.parse_when(str(a)) == a
    assert di.unix_to_local(a) == "2026-11-05 18:46:10"
    # The repeated hour when the clocks go back: an explicit zone picks which.
    assert di.parse_when("2026-11-01 01:30:00 EST") - di.parse_when("2026-11-01 01:30:00 -04:00") == 3600
    assert di.parse_when("2026-11-05", end_of_day=True) - di.parse_when("2026-11-05") == pytest.approx(86400, abs=1e-3)
    with pytest.raises(ValueError):
        di.parse_when("yesterday")


def test_build_catalogs_every_kind(world):
    res = di.build(world["root"], runs=world["runs"], log=lambda s: None)
    assert not res["errors"]
    k = by_kind(world["root"])

    rec = k["recording"][0]
    assert rec["cameras"] == "zelux-32943"
    assert rec["start_unix"] == pytest.approx(world["rec_start"])
    assert rec["end_unix"] == pytest.approx(world["rec_start"] + 10.0)           # 101 frames at 10 fps
    assert "timestamps.npy" in rec["time_source"]
    assert rec["frames"] == 101 and rec["n_files"] == 4
    assert "roi [0, 0, 1440, 1080]" in rec["settings"]
    assert rec["roles"] == "closeup" and "bench capture" in rec["role_source"]   # from the burst's shot.json

    tl = k["timelapse"][0]
    assert tl["cameras"] == "zelux-32943" and tl["roles"] == "closeup"
    assert tl["frames"] == 5
    assert tl["start_unix"] == pytest.approx(world["tl_start"])
    assert tl["end_unix"] == pytest.approx(world["tl_start"] + 40)
    assert tl["rate"] == "every 10 s"
    assert tl["settings"].startswith("6x4")

    sc = k["scope_run"][0]
    assert sc["start_unix"] == pytest.approx(world["scope"][0])                  # Time - n/Fsamp of file 0
    assert sc["end_unix"] == pytest.approx(world["scope"][1])                    # Time of the last file
    assert sc["n_files"] == 3 and sc["frames"] == 3000 and sc["rate"] == "Fsamp 1 kHz"
    assert "ch F,G,H" in sc["settings"]

    ar = k["archive_day"][0]
    assert (ar["start_unix"], ar["end_unix"]) == pytest.approx(world["archive"])
    assert ar["frames"] == 3 and ar["n_files"] == 3 and ar["roles"] == "closeup"

    pl = k["pressure_log"][0]
    assert pl["start_unix"] == pytest.approx(world["t_note"] - 1260)
    assert pl["frames"] == 1800 and pl["rate"] == "every 1.0 s"

    lg = k["log"][0]                                                             # 23:58 on 11-05 to 00:01 on 11-06
    assert lg["start_unix"] == pytest.approx(di.parse_when("2026-11-05 23:58:00"))
    assert lg["end_unix"] == pytest.approx(di.parse_when("2026-11-06 00:01:10"))

    b = k["burst"][0]
    assert b["start_unix"] == pytest.approx(world["t_note"] + 240)
    assert b["duration_s"] == pytest.approx(14.5)
    assert b["roles"] == "closeup,scatter"

    idx = di.index_dir(world["root"])
    for name in (di.DB_NAME, di.CATALOG_CSV, di.EVENTS_CSV, di.SPHERES_CSV):
        assert os.path.exists(os.path.join(idx, name))
    with open(os.path.join(idx, di.EVENTS_CSV), encoding="utf-8-sig") as f:
        ev = list(csv.DictReader(f))
    assert [e["kind"] for e in ev] == ["note", "burst"]
    assert ev[1]["text"].startswith("[1 s burst]")


def test_incremental_rebuild_skips_unchanged_and_drops_vanished(world):
    first = di.build(world["root"], runs=world["runs"], log=lambda s: None)["stats"]
    assert first["new"] == first["total"] and first["unchanged"] == 0
    again = di.build(world["root"], runs=world["runs"], log=lambda s: None)["stats"]
    assert again["unchanged"] == first["total"] and again.get("new", 0) == 0 and again.get("updated", 0) == 0

    # One recording grows a sidecar (a copy still arriving), one timelapse frame vanishes, a new recording appears.
    p = os.path.join(world["root"], "camera", "recordings", REC_STEM + ".mp4")
    with open(p, "ab") as f:
        f.write(b"\0" * 10)
    os.remove(os.path.join(world["root"], "camera", "captures", TL_DIR, world["tl_names"][-1]))
    write_recording(world["root"], stem="c1285r12m_20261105_190000_000001", serial="4103060588")
    third = di.build(world["root"], runs=world["runs"], log=lambda s: None)["stats"]
    assert third["new"] == 1 and third["updated"] == 2 and third["removed"] == 0
    assert by_kind(world["root"])["timelapse"][0]["frames"] == 4

    import shutil
    shutil.rmtree(os.path.join(world["root"], "scope"))
    fourth = di.build(world["root"], runs=world["runs"], log=lambda s: None)["stats"]
    assert fourth["removed"] == 1 and "scope_run" not in by_kind(world["root"])

    full = di.build(world["root"], runs=world["runs"], full=True, log=lambda s: None)["stats"]
    assert full["updated"] == full["total"] and full.get("unchanged", 0) == 0


def test_at_finds_what_covers_a_moment_and_where_in_it(world):
    di.build(world["root"], runs=world["runs"], log=lambda s: None)
    t = world["rec_start"] + 5.0
    res = di.query_at(world["root"], t)
    rec = [d for d in res["covering"] if d["kind"] == "recording"]
    assert rec and rec[0]["where"] == "+5.00 s, frame 50 of 101"
    pl = [d for d in res["covering"] if d["kind"] == "pressure_log"][0]
    assert pl["where"].startswith("row 18:29:04 (-0.3 s): p4_true ")                # the nearest 1 s row
    assert [e["kind"] for e in di.query_at(world["root"], world["t_note"] + 1)["events"]] == ["note", "burst"]

    t2 = world["scope"][0] + 1.5                                                 # inside the second h5 file
    res2 = di.query_at(world["root"], t2)
    sc = [d for d in res2["covering"] if d["kind"] == "scope_run"][0]
    assert sc["where"].startswith("sphere_1.h5 +0.500 s, sample 500")
    tl = [d for d in di.query_at(world["root"], world["tl_start"] + 21)["covering"] if d["kind"] == "timelapse"]
    assert tl[0]["where"].startswith(world["tl_names"][2]) and "(-1.0 s)" in tl[0]["where"]

    lg = [d for d in di.query_at(world["root"], di.parse_when("2026-11-05 23:59:40"))["covering"]
          if d["kind"] == "log"]
    assert lg[0]["where"] == "(-10 s) 23:59:30 OPEN #1"                         # the nearest timed line

    far = di.query_at(world["root"], di.parse_when("2026-11-04 12:00:00"))
    assert not far["covering"] and not far["nearby"] and far["nearest"]
    gaps = [abs(d["gap_s"]) for d in far["nearest"]]
    assert gaps == sorted(gaps)


def test_find_and_the_sphere_register(world):
    idx = di.index_dir(world["root"])
    os.makedirs(idx, exist_ok=True)
    with open(os.path.join(idx, di.SPHERES_CSV), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=di.SPHERE_COLUMNS)
        w.writeheader()
        w.writerow({"sphere_id": "S20261105-01", "first_seen": di.unix_to_local(world["rec_start"] + 2),
                    "last_seen": di.unix_to_local(world["rec_start"] + 4), "how_made": "grown",
                    "max_diameter_um": "119", "fate": "left as core", "confidence": "from notes"})
        w.writerow({"sphere_id": "S20261104-01", "first_seen": "2026-11-04 03:30:00", "how_made": "merge",
                    "confidence": "guess"})
    res = di.build(world["root"], runs=world["runs"], log=lambda s: None)
    assert res["stats"]["spheres"] == 2 and not res["problems"]
    rec = by_kind(world["root"])["recording"][0]
    assert rec["spheres"] == "S20261105-01"

    s = di.query_sphere(world["root"], "S20261105-01", pad=0)
    kinds = {d["kind"] for d in s["datasets"]}
    assert {"recording", "pressure_log"} <= kinds and "timelapse" not in kinds
    assert di.query_at(world["root"], world["rec_start"] + 3)["spheres"][0]["sphere_id"] == "S20261105-01"
    rows, problems = di.query_spheres(world["root"], confidence="guess")
    assert [r["sphere_id"] for r in rows] == ["S20261104-01"] and not problems

    found = di.query_find(world["root"], di.parse_when("2026-11-05 18:00"), di.parse_when("2026-11-05 19:00"),
                          kinds=["recording", "timelapse"], camera="closeup")
    assert {d["kind"] for d in found} == {"recording", "timelapse"}
    assert di.query_find(world["root"], text="sphere_2026")
    assert not di.query_find(world["root"], kinds=["recording"], camera="ids")
    assert [d["kind"] for d in di.query_find(world["root"], sphere="S20261105-01")
            if d["kind"] == "recording"] == ["recording"]

    # The register is the source of truth: build never rewrites it.
    with open(os.path.join(idx, di.SPHERES_CSV), encoding="utf-8-sig") as f:
        assert "S20261104-01" in f.read()


def test_nested_scope_runs_and_imported_folders(world):
    write_scope(world["root"], run=os.path.join("impulse_20261103", "i1"), n_files=1)
    imp = os.path.join(world["root"], "imported", "Documents")
    for sub, name in (("HAYEAR", "hy-1136_20260612_141141.avi"), ("Waveforms", "notes.txt")):
        os.makedirs(os.path.join(imp, sub))
        with open(os.path.join(imp, sub, name), "wb") as f:
            f.write(b"x" * 5)
    with open(os.path.join(imp, "loose.csv"), "w") as f:
        f.write("a\n")
    di.build(world["root"], runs=None, log=lambda s: None)
    k = by_kind(world["root"])
    assert {d["name"] for d in k["scope_run"]} == {"sphere_20261105_184600", "impulse_20261103/i1"}
    imported = {d["key"].split(":", 1)[1]: d for d in k["imported"]}
    assert set(imported) == {"imported/Documents/HAYEAR", "imported/Documents/Waveforms",
                             "imported/Documents/(loose files)"}
    assert imported["imported/Documents/HAYEAR"]["start_unix"] == pytest.approx(di.name_time("20260612_141141"))
    assert imported["imported/Documents/HAYEAR"]["time_source"].startswith("file names")


def test_bad_register_rows_are_reported_not_fatal(world):
    idx = di.index_dir(world["root"])
    os.makedirs(idx, exist_ok=True)
    with open(os.path.join(idx, di.SPHERES_CSV), "w", newline="") as f:
        f.write("sphere_id,first_seen,last_seen\nS1,2026-11-05 18:00:00,\nS20261105-02,not a time,\n"
                "S20261105-03,2026-11-05 18:00:00,2026-11-05 17:00:00\n")
    res = di.build(world["root"], runs=world["runs"], log=lambda s: None)
    assert len(res["problems"]) == 3


def test_summary_and_cli(world, capsys):
    di.build(world["root"], runs=world["runs"], log=lambda s: None)
    s = di.query_summary(world["root"])
    kinds = {k["kind"]: k["n"] for k in s["kinds"]}
    assert kinds["recording"] == 1 and kinds["scope_run"] == 1
    assert s["total"]["first"].startswith("2026-11-05")
    assert di.main(["--root", world["root"], "at", "2026-11-05", "18:29:04"]) == 0
    out = capsys.readouterr().out
    assert "COVERING THIS MOMENT" in out and REC_STEM in out
    assert di.main(["--root", world["root"], "--json", "summary"]) == 0
    assert json.loads(capsys.readouterr().out)["total"]["n"] == s["total"]["n"]
