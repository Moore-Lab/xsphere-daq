"""The Laser power tab: the DG1022Z laser current and the IR waveplate (KDC101 + PRM1-Z8) together.

Pins the seam this repo owns (thorlabs-kdc101 tests its own driver):

- create_panel's default is "off", so no test reaches for the real KDC101 27006288;
- coming up only READS the cube, and shutting down only lets it go: nothing turns the waveplate on its own;
- the IR through the PBS goes as cos^2(2(theta - theta_max)), period 90 deg; an IR fraction turns the waveplate to
  the nearest angle that gives it, and needs the stage homed and theta_max set;
- the calibration survives a restart (it lives under the data root);
- every command and refusal is logged under the data root, and record all's manifest carries the waveplate;
- the tab, the rail entry and the dashboard card are there.

Hardware-free: the simulated KDC101 and DG1022Z.
"""
import json
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import laserpower, panel as panel_mod
from xsphere_daq.panel import create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


@pytest.fixture
def panel():
    app = create_panel(_sessions(), rigol="off", scope="off", slow="off", wfg="sim", waveplate="sim")
    app.state.laserpower.cube.sim.speed = 60
    return app


def _wait(cube, timeout=10):
    assert cube.wait(timeout)


def test_the_default_never_reaches_for_the_real_cube():
    app = create_panel(_sessions(), rigol="off", scope="off")
    assert app.state.laserpower.cube is None
    with TestClient(app) as client:
        s = client.get("/laserpower/api/state").json()
        assert s["waveplate"]["available"] is False and "--waveplate off" in s["waveplate"]["error"]
        assert client.get("/laserpower/").status_code == 200               # the laser half still works
        assert client.get("/laserpower/waveplate/").status_code == 503


def test_transmission_and_the_angle_for_a_fraction():
    t = laserpower.transmission
    assert t(30, 30) == pytest.approx(1.0) and t(75, 30) == pytest.approx(0.0, abs=1e-12)
    assert t(52.5, 30) == pytest.approx(0.5) and t(120, 30) == pytest.approx(1.0)        # period 90
    assert t(75, 30, min_fraction=0.02) == pytest.approx(0.02)
    a = laserpower.angle_for(0.5, 30, 0.0, near_deg=30)
    assert a in (7.5, 52.5) and t(a, 30) == pytest.approx(0.5)
    assert laserpower.angle_for(0.5, 30, 0.0, near_deg=200) == pytest.approx(187.5)
    assert laserpower.angle_for(1.0, 30, 0.0, near_deg=100) == pytest.approx(120.0)
    a0 = laserpower.angle_for(0.0, 30, 0.0, near_deg=0)
    assert t(a0, 30) == pytest.approx(0.0, abs=1e-9) and 0 <= a0 <= 360
    with pytest.raises(ValueError):
        laserpower.angle_for(1.2, 30, 0.0, near_deg=0)
    with pytest.raises(ValueError):
        laserpower.angle_for(0.01, 30, 0.05, near_deg=0)                # below the darkest


def test_coming_up_only_reads_and_shutdown_only_lets_go(panel):
    sim = panel.state.laserpower.cube.sim
    writes = {0x0443, 0x0453, 0x0448, 0x0465, 0x0210}
    with TestClient(panel) as client:
        s = client.get("/laserpower/api/state").json()
        assert s["waveplate"]["connected"] and s["waveplate"]["mismatch"] == []
        assert s["laser"]["available"] is True and s["laser"]["current_a"] == pytest.approx(1.0)
        n = len(sim.received)
    assert not set(sim.received) & writes
    assert not set(sim.received[n:]) & writes and not sim.attached


def test_ir_needs_homing_and_calibration_then_goes_to_the_nearest_angle(panel):
    cube = panel.state.laserpower.cube
    with TestClient(panel) as client:
        r = client.post("/laserpower/api/ir", json={"percent": 50})
        assert r.status_code == 409 and "angle of most IR" in r.json()["detail"]
        assert client.post("/laserpower/api/calibration", json={"max_deg": 30}).status_code == 200
        r = client.post("/laserpower/api/ir", json={"percent": 50})
        assert r.status_code == 409 and "home" in r.json()["detail"]
        assert client.post("/laserpower/api/calibration", json={"here": True}).status_code == 409
        assert client.post("/laserpower/waveplate/api/home", json={"confirm": True}).status_code == 200
        _wait(cube)
        r = client.post("/laserpower/api/ir", json={"fraction": 0.5})
        assert r.status_code == 200 and r.json()["waveplate"]["target"] == pytest.approx(7.5)
        _wait(cube)
        s = client.get("/laserpower/api/state").json()
        assert s["waveplate"]["ir_fraction"] == pytest.approx(0.5, abs=1e-3)
        assert client.post("/laserpower/api/ir", json={}).status_code == 422
        assert client.post("/laserpower/api/ir", json={"percent": 150}).status_code == 422


def test_the_calibration_survives_a_restart(panel):
    with TestClient(panel) as client:
        client.post("/laserpower/api/calibration", json={"max_deg": 401.5, "min_fraction": 0.03})
    again = create_panel(_sessions(), rigol="off", scope="off", wfg="off", waveplate="sim")
    cal = again.state.laserpower.calibration
    assert cal["max_deg"] == pytest.approx(41.5) and cal["min_fraction"] == pytest.approx(0.03)
    with TestClient(panel) as client:
        assert client.post("/laserpower/api/calibration", json={"min_fraction": 1.0}).status_code == 422
        client.post("/laserpower/api/calibration", json={"max_deg": None})
        assert client.get("/laserpower/api/state").json()["calibration"]["max_deg"] is None


def test_commands_and_refusals_are_logged_and_recorded_in_acquisitions(panel):
    cube = panel.state.laserpower.cube
    with TestClient(panel) as client:
        client.post("/laserpower/waveplate/api/move", json={"deg": 10})          # refused: not homed
        client.post("/laserpower/waveplate/api/step", json={"deg": 3})
        _wait(cube)
        snap = panel.state.acquirer.waveplate()
        assert snap["waveplate"]["deg"] == pytest.approx(3.0, abs=0.01) and snap["waveplate"]["homed"] is False
    d = laserpower.data_dir()
    lines = [json.loads(l) for f in sorted(os.listdir(d)) if f.endswith(".jsonl")
             for l in open(os.path.join(d, f), encoding="utf-8")]
    acts = [l["action"] for l in lines]
    assert acts[-2:] == ["refused", "move_by"] and lines[-2]["call"] == "move_to"


def test_the_tab_the_rail_and_the_dashboard_carry_it():
    static = os.path.join(os.path.dirname(panel_mod.__file__), "static")
    shell = open(os.path.join(static, "shell.js"), encoding="utf-8").read()
    dash = open(os.path.join(static, "dashboard.js"), encoding="utf-8").read()
    html = open(os.path.join(static, "dashboard.html"), encoding="utf-8").read()
    page = open(os.path.join(static, "laserpower.html"), encoding="utf-8").read()
    assert 'const LASER_URL = ROOT + "/laserpower/"' in shell and 'id: "kdc101"' in shell
    assert "makeWaveplate" in dash and "/laserpower/api" in dash
    assert html.index('<script src="waveplate.js">') < html.index('<script src="dashboard.js">')
    assert '../static/waveplate.js' in page and "/wfg/api/laser" in page
    js = open(os.path.join(static, "waveplate.js"), encoding="utf-8").read()
    for route in ("/step", "/move", "/home", "/stop", "/ir"):
        assert route in js


def test_auto_prefers_the_rig_cube(monkeypatch):
    import kdc101
    monkeypatch.setattr(kdc101.device, "find_serials", lambda prefix="27": [])
    app, lp, cube = panel_mod._laserpower_app("auto")
    assert cube.serial == laserpower.WAVEPLATE_SERIAL and not cube.connected      # building opens nothing
    monkeypatch.setattr(kdc101.device, "find_serials", lambda prefix="27": ["27000123"])
    app, lp, cube = panel_mod._laserpower_app("auto")
    assert cube.serial == "27000123"
