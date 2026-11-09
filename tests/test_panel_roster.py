"""The panel's camera roster: added and removed on the dashboard, kept on disk.

The dock owns the add / remove endpoints (its own tests cover them); what this
repo owns is the seam around them:

- the panel mounts them where the dashboard calls them (/cameras/...);
- with a roster file, every change is saved, and a restart brings up the
  file's cameras, not the command line's (which only seeds a missing file).
  "No file" and "an empty list" must stay different: the second means the
  operator removed every camera, and a restart must not bring them back;
- a camera that a capture is using right now cannot be pulled out from under
  it (rig.action_lock, held by bursts, watches and run-list steps).

Hardware-free: sim cameras, the simulated cryostat, no generator, no scope.
"""
import json
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq.panel import create_panel, load_roster, roster_tokens, save_roster
from camera_dock import presets, webapp  # noqa: E402  (panel wires sys.path on import)


@pytest.fixture(autouse=True)
def preset_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(presets, "_dir", lambda: str(tmp_path / "presets"))


@pytest.fixture
def sessions():
    s = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}
    yield s
    webapp.stop_all(s)


def _mounted(app, path):
    for r in app.routes:
        if getattr(r, "path", None) == path:
            return r.app
    raise LookupError(path)


def test_add_and_remove_are_served_where_the_dashboard_calls_them(sessions, tmp_path):
    client = TestClient(create_panel(sessions, rigol="off", scope="off"))
    r = client.post("/cameras/cameras/add", params={"token": "sim:2"})
    assert r.status_code == 200, r.text
    assert [c["name"] for c in client.get("/cameras/cameras").json()] == ["sim", "sim-2"]
    assert client.post("/cameras/cam/sim-2/remove").status_code == 200
    assert [c["name"] for c in client.get("/cameras/cameras").json()] == ["sim"]


def test_every_change_is_saved_to_the_roster_file(sessions, tmp_path):
    path = str(tmp_path / "cameras.json")
    client = TestClient(create_panel(sessions, rigol="off", scope="off", roster_file=path))
    assert not os.path.exists(path), "building the panel must not write the roster"
    client.post("/cameras/cameras/add", params={"token": "sim:2"})
    assert load_roster(path) == ["sim", "sim:2"]
    client.post("/cameras/cam/sim/remove")
    assert load_roster(path) == ["sim:2"]
    assert not os.path.exists(path + ".tmp"), "the atomic write left its temp file"


def test_without_a_roster_file_nothing_is_written(sessions, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = TestClient(create_panel(sessions, rigol="off", scope="off"))
    r = client.post("/cameras/cameras/add", params={"token": "sim:2"})
    assert "saved" not in r.json()          # the dashboard says "until restart"
    assert not [n for n in os.listdir(tmp_path) if n.endswith(".json")]


def test_the_command_line_only_seeds_a_missing_file(tmp_path):
    path = str(tmp_path / "cameras.json")
    assert roster_tokens(["zelux:1", "sim"], path) == ["zelux:1", "sim"]
    save_roster(path, ["ids:7"])
    assert roster_tokens(["zelux:1", "sim"], path) == ["ids:7"]
    assert roster_tokens(["zelux:1"], "") == ["zelux:1"]     # no --roster: as before


def test_an_emptied_roster_stays_empty(tmp_path):
    # The operator removed every camera: a restart must not bring them back.
    path = str(tmp_path / "cameras.json")
    save_roster(path, [])
    assert load_roster(path) == []
    assert roster_tokens(["zelux:1"], path) == []


@pytest.mark.parametrize("body", ["{not json", '{"cameras": "sim"}', '["sim"]',
                                  '{"cameras": [1, 2]}'])
def test_an_unreadable_file_falls_back_to_the_command_line(tmp_path, body, capsys):
    path = str(tmp_path / "cameras.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    with pytest.raises(Exception):
        load_roster(path)
    # ...but the panel still starts, and says why.
    assert roster_tokens(["sim"], path) == ["sim"]
    assert "unreadable" in capsys.readouterr().out


def test_the_saved_file_is_one_the_panel_reads_back(tmp_path):
    path = str(tmp_path / "cameras.json")
    save_roster(path, ["zelux:32943", "ids:4103060588"])
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    assert doc["cameras"] == ["zelux:32943", "ids:4103060588"]
    assert "launch_daq.bat" in doc["note"]   # says how to go back


def test_a_camera_in_a_running_capture_cannot_be_removed(sessions):
    app = create_panel(sessions, rigol="off", scope="off", slow="sim", roles="closeup=sim")
    rig = _mounted(app, "/experiment").state.rig
    client = TestClient(app)
    client.post("/cameras/cameras/add", params={"token": "sim:2"})   # plays no role
    assert rig.action_lock.acquire(blocking=False)
    try:
        r = client.post("/cameras/cam/sim/remove")
        assert r.status_code == 409 and "closeup" in r.json()["detail"]
        assert "sim" in sessions
        # A camera no role points at is never in a capture: it may go.
        assert client.post("/cameras/cam/sim-2/remove").status_code == 200
    finally:
        rig.action_lock.release()
    assert client.post("/cameras/cam/sim/remove").status_code == 200
