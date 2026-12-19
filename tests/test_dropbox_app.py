"""The Dropbox uploader's window: the parts that read rclone's and schtasks' output."""

from xsphere_daq import dropbox_app as app

# rclone v1.76.0's own dry-run lines (from a local test run on 2026-12-03)
DRY_LOG = """\
2026/12/03 10:58:29 SYNC  : run start (1 jobs, dry run); rclone rclone.exe
2026/12/03 10:58:29 NOTICE: a.bin: Skipped copy as --dry-run is set (size 1.431Mi)
2026/12/03 10:58:29 NOTICE: c.dat: Skipped copy as --dry-run is set (size 2.930Ki)
2026/12/03 10:58:29 NOTICE: sub/b.txt: Skipped copy as --dry-run is set (size 3)
2026/12/03 10:58:29 NOTICE: sub: Skipped set directory modification time as --dry-run is set
2026/12/03 10:58:30 ERROR : d.bin: Failed to copy: too_many_requests
2026/12/03 10:58:29 NOTICE:     1.433 MiB / 1.433 MiB, 100%, 0 B/s, ETA -
"""


def test_dry_run_lists_the_files_it_would_copy():
    r = app.parse_dry_run(DRY_LOG)
    assert r["files"] == ["a.bin", "c.dat", "sub/b.txt"]          # not the directory line
    assert abs(r["bytes"] - (1.431 * 1024 ** 2 + 2.930 * 1024 + 3)) < 1
    assert len(r["errors"]) == 1 and "d.bin" in r["errors"][0]


def test_dry_run_of_nothing():
    assert app.parse_dry_run("2026/12/03 SYNC  : run end: done\n") == {"files": [], "bytes": 0.0, "errors": []}


def test_human_bytes():
    assert app.human_bytes(3) == "3 B"
    assert app.human_bytes(1_500_000) == "1.5 MB"
    assert app.human_bytes(294e9) == "294.0 GB"


TASK_CSV = ('"HostName","TaskName","Next Run Time","Status","Last Run Time","Last Result","Scheduled Task State"\n'
            '"PC","\\xsphere dropbox sync","12/3/2026 11:08:00 AM","Ready","12/3/2026 10:08:01 AM","2","Enabled"\n')


def test_task_row_and_description():
    row = app.parse_task_csv(TASK_CSV)
    assert row["Next Run Time"] == "12/3/2026 11:08:00 AM"
    text = app.describe_task(row)
    assert "next run 12/3/2026 11:08:00 AM" in text and "refused" in text
    assert "ok" in app.describe_task(dict(row, **{"Last Result": "0"}))
    assert "disabled" in app.describe_task(dict(row, **{"Scheduled Task State": "Disabled"}))
    assert "not registered" in app.describe_task(app.parse_task_csv(""))


def test_count_files_skips_windows_litter(tmp_path):
    (tmp_path / "a").mkdir()
    for name in ("x.mp4", "a/y.json", "Thumbs.db", "a/desktop.ini", "~$lock"):
        (tmp_path / name).write_text("1")
    assert app.count_files(str(tmp_path)) == 2
