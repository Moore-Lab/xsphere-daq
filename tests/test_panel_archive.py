"""The panel's side of the camera archive, timelapse all and record all.

The dock owns the archive (camera_dock/archive.py) and the /all routes; its
tests cover them. What this repo owns is the seam:

- the archive runs for as long as the panel runs: the lifespan starts it after
  the cameras come up and stops it before they go;
- it gets the experiment roles, so frames.csv and the timelapse-all folders
  name each camera's role;
- the Timelapse page is served and listed in the shell, and the routes the
  dashboard's Acquire card calls exist under /cameras.

Hardware-free: sim cameras, the simulated cryostat, the data root in tmp.
"""
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq.panel import create_panel
from camera_dock import presets, webapp  # noqa: E402  (panel wires sys.path on import)

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "xsphere_daq", "static")


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    monkeypatch.setattr(presets, "_dir", lambda: str(tmp_path / "presets"))
    (tmp_path / "data").mkdir()
    monkeypatch.setenv("XSPHERE_DATA_ROOT", str(tmp_path / "data"))


@pytest.fixture
def sessions():
    s = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim"),
         "sim-2": webapp.CameraSession("sim-2", webapp.make_camera("sim:2"), token="sim:2")}
    yield s
    webapp.stop_all(s)


def _mounted(app, path):
    for r in app.routes:
        if getattr(r, "path", None) == path:
            return r.app
    raise LookupError(path)


def test_the_lifespan_runs_the_archive_with_the_experiment_roles(sessions, tmp_path):
    app = create_panel(sessions, rigol="off", scope="off", slow="sim",
                       roles="closeup=sim", runs_dir=str(tmp_path / "runs"))
    arch = _mounted(app, "/cameras").state.archive
    assert arch.root == str(tmp_path / "data")          # never D: in a test
    assert not arch.running                              # building starts nothing
    with TestClient(app) as client:
        st = client.get("/cameras/archive/status").json()
        assert st["running"] and st["root_source"] == "env"
        roles = {c["name"]: c["role"] for c in st["cameras"]}
        assert roles == {"sim": "closeup", "sim-2": ""}
        both = client.get("/cameras/all/status").json()
        assert set(both) == {"archive", "timelapse", "record"}
        assert not both["timelapse"]["running"] and not both["record"]["running"]
    assert not arch.running                              # stopped with the panel


def test_the_timelapse_page_is_served_and_in_the_shell(sessions):
    client = TestClient(create_panel(sessions, rigol="off", scope="off"))
    for f in ("timelapse.html", "timelapse.js", "timelapse.css"):
        assert client.get(f"/static/{f}").status_code == 200
    with open(os.path.join(STATIC, "shell.js"), encoding="utf-8") as fh:
        shell = fh.read()
    assert 'id: "timelapse"' in shell and "/static/timelapse.html" in shell
    # The routes the pages call exist (and answer without a running archive).
    assert client.get("/cameras/archive/config").status_code == 200
    assert client.get("/cameras/archive/days").status_code == 200
    assert client.get("/cameras/all/timelapse/status").status_code == 200
    assert client.get("/cameras/all/record/status").status_code == 200
