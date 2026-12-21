"""Record all: every camera and the scope into <day>/<base>/<N> (acquire.py).

What Lucas asked for (11-14): one button that records all the cameras and the
PicoScope's enabled channels into a folder named after the day and a base
name he types, numbered for him (krypton -> 11-14-2026/krypton/1, then /2), and
one click to stop.

Hardware-free: sim cameras, the simulated scope and cryostat, the data root
in tmp (conftest and the fixture below), so nothing here touches D:.
"""
import json
import os
import time
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import acquire
from xsphere_daq.panel import create_panel
from camera_dock import presets, webapp  # noqa: E402  (panel wires sys.path on import)


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(presets, "_dir", lambda: str(tmp_path / "presets"))
    (tmp_path / "data").mkdir()
    monkeypatch.setenv("XSPHERE_DATA_ROOT", str(tmp_path / "data"))
    monkeypatch.delenv("XSPHERE_ACQ_ROOT", raising=False)


@pytest.fixture
def sessions():
    s = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim"),
         "sim-2": webapp.CameraSession("sim-2", webapp.make_camera("sim:2"), token="sim:2")}
    yield s
    webapp.stop_all(s)


def wait_for(pred, timeout=30.0):
    end = time.time() + timeout
    while time.time() < end:
        if pred():
            return True
        time.sleep(0.1)
    raise AssertionError("condition not met in time")


def panel(sessions, tmp_path, scope="sim"):
    app = create_panel(sessions, rigol="off", scope=scope, slow="sim",
                       roles="closeup=sim", runs_dir=str(tmp_path / "runs"))
    return app


def short_scope_records(app):
    """2^12 samples at 50 kHz: 82 ms a record, so a test's run has files."""
    app.state.acquirer.scope.daq.configure(n_bits=12, sample_rate=50_000.0)


def record(client, base="krypton", seconds=1.5):
    r = client.post("/acquire/api/start", json={"base": base})
    assert r.status_code == 200, r.text
    st = r.json()
    assert st["phase"] == "recording"
    time.sleep(seconds)
    r = client.post("/acquire/api/stop")
    assert r.status_code == 200, r.text
    wait_for(lambda: client.get("/acquire/api/status").json()["phase"] == "done")
    return client.get("/acquire/api/status").json()


def test_record_all_into_day_base_number(sessions, tmp_path):
    app = panel(sessions, tmp_path)
    day = datetime.now().strftime("%m-%d-%Y")
    root = tmp_path / "data" / "acquisitions"
    with TestClient(app) as client:
        short_scope_records(app)
        nxt = client.get("/acquire/api/status", params={"base": "krypton"}).json()["next"]
        assert nxt == {"base": "krypton", "day": day, "number": 1,
                       "rel": f"{day}/krypton/1"}

        # The dashboard sends the scope card's rate and record length.
        r = client.post("/acquire/api/start",
                        json={"base": "krypton", "scope": {"rate": 50_000, "bits": 11}})
        assert r.status_code == 200, r.text
        run = r.json()["run"]
        assert run["scope"]["bits"] == 11 and run["scope"]["rate_hz"] == 50_000
        assert run["rel"] == f"{day}/krypton/1"
        assert run["folder"] == str(root / day / "krypton" / "1")
        assert set(run["cameras"]) == {"sim", "sim-2"}
        assert run["scope"]["started"] and run["scope"]["channels"] == ["A"]
        # Every camera is recording, and the dock sees it as its record-all.
        assert all(sessions[c].rec_state == "recording" for c in ("sim", "sim-2"))
        assert client.get("/cameras/all/record/status").json()["running"]
        # A second start while recording is refused.
        assert client.post("/acquire/api/start", json={"base": "x"}).status_code == 409
        time.sleep(1.5)

        st = client.post("/acquire/api/stop").json()
        assert st["phase"] in ("finalizing", "done")
        wait_for(lambda: client.get("/acquire/api/status").json()["phase"] == "done")
        st = client.get("/acquire/api/status").json()
        folder = root / day / "krypton" / "1"
        cams = sorted(os.listdir(folder / "cameras"))
        videos = [f for f in cams if f.endswith((".mp4", ".mkv", ".avi"))]
        assert len(videos) == 2, cams
        assert any(f.startswith("closeup_sim_") for f in videos), "named by role"
        assert any(f.startswith("sim-2_") for f in videos)
        h5 = sorted(f for f in os.listdir(folder / "scope") if f.endswith(".h5"))
        assert h5 and h5[0] == "krypton-1_0.h5"
        assert st["run"]["scope"]["files"] == len(h5)
        assert all(sessions[c].rec_state == "idle" for c in ("sim", "sim-2"))

        man = json.loads((folder / "acquisition.json").read_text(encoding="utf-8"))
        assert man["base"] == "krypton" and man["number"] == 1
        assert man["cameras"]["sim"]["role"] == "closeup"
        assert man["stopped"] and man["ended_by"] == "stop"
        assert man["scope"]["files"] == len(h5)
        assert "conditions" in man["rig_at_start"] and "conditions" in man["rig_at_stop"]
        listed = {f["file"] for f in man["files"]}
        assert f"scope/{h5[0]}" in listed and len(listed) >= 2 + len(h5)

        # The next one goes into /2, with no number to keep track of.
        st2 = record(client, "krypton", seconds=0.8)
        assert st2["run"]["rel"] == f"{day}/krypton/2"
        assert os.listdir(root / day / "krypton" / "2" / "scope")
        # A deleted folder never brings its number back.
        os.rename(root / day / "krypton" / "1", tmp_path / "moved")
        assert client.get("/acquire/api/status",
                          params={"base": "krypton"}).json()["next"]["number"] == 3


def test_refusals(sessions, tmp_path):
    app = panel(sessions, tmp_path)
    with TestClient(app) as client:
        assert client.post("/acquire/api/stop").status_code == 409     # nothing on
        for bad in ("", "a/b", "..", "kr:1", "x" * 61):
            r = client.post("/acquire/api/start", json={"base": bad})
            assert r.status_code == 422, (bad, r.text)
        bad = client.get("/acquire/api/status", params={"base": "a/b"}).json()
        assert "error" in bad["next"]
        # Spaces become underscores rather than a refusal.
        assert client.get("/acquire/api/status",
                          params={"base": "kr run"}).json()["next"]["base"] == "kr_run"
    assert not any(os.scandir(tmp_path / "data" / "acquisitions")) \
        if (tmp_path / "data" / "acquisitions").exists() else True


def test_a_missing_data_drive_records_nothing(sessions, tmp_path, monkeypatch):
    monkeypatch.setenv("XSPHERE_DATA_ROOT", str(tmp_path / "unplugged"))
    app = panel(sessions, tmp_path)
    with TestClient(app) as client:
        r = client.post("/acquire/api/start", json={"base": "krypton"})
        assert r.status_code == 409 and "is not there" in r.json()["detail"]
    assert not (tmp_path / "unplugged").exists(), "the data root is never created"
    assert all(s.rec_state == "idle" for s in sessions.values())


def test_with_no_scope_the_cameras_still_record_and_it_says_so(sessions, tmp_path):
    app = panel(sessions, tmp_path, scope="off")
    with TestClient(app) as client:
        st = record(client, "cams", seconds=0.8)
        assert set(st["run"]["cameras"]) == {"sim", "sim-2"}
        assert not st["run"]["scope"].get("started")
        assert "scope" in st["run"]["skipped"]


def test_scope_with_no_channel_on_is_skipped_and_said(sessions, tmp_path):
    app = panel(sessions, tmp_path)
    with TestClient(app) as client:
        ctrl = app.state.acquirer.scope
        assert ctrl.set_channel("A", False)["ok"]
        st = record(client, "nochan", seconds=0.5)
        assert "no channels are enabled" in st["run"]["skipped"]["scope"]
        assert len(st["run"]["cameras"]) == 2


def test_nothing_to_record_is_refused_and_leaves_no_folder(tmp_path):
    app = panel({}, tmp_path, scope="off")
    with TestClient(app) as client:
        r = client.post("/acquire/api/start", json={"base": "empty"})
        assert r.status_code == 409 and "nothing could record" in r.json()["detail"]
    day = datetime.now().strftime("%m-%d-%Y")
    assert not (tmp_path / "data" / "acquisitions" / day / "empty").exists()


def test_next_number_and_names():
    assert acquire.clean_name(" kr  run ") == "kr_run"
    with pytest.raises(ValueError):
        acquire.clean_name("...")
    assert acquire.next_number("Z:/does/not/exist") == 1
