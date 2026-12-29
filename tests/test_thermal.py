"""The Thermal page on this panel (xsphere_daq/thermal): the registers in, the page out. The model itself
is tested where it lives: thermal-suite (python -m pytest thermal-suite)."""
import os
import sys

import pytest

pytest.importorskip("scipy")
pytest.importorskip("httpx")
if not os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "thermal-suite", "src")):
    pytest.skip("the thermal-suite submodule is not here", allow_module_level=True)

from fastapi.testclient import TestClient  # noqa: E402

from xsphere_daq import panel, slowpanel, thermal  # noqa: E402
from xsphere_daq.thermal import web  # noqa: E402
from xsphere_daq.thermal.__main__ import main  # noqa: E402

GAINS = {"top": (35.0, 311.0), "bottom": (41.0, 158.0), "nozzle": (14.0, 565.0)}


def regs(walls=(168.0, 167.2, 169.0), tree=130.0, out=(50.0, 30.0, 23.0), sp=(168.8, 167.7, 169.6)):
    def row(i, v, **kw):
        return {"id": i, "value": v, "freshness": "fresh", "age_s": 0.5, **kw}
    t = [row("t_cube_top_cal", walls[0]), row("t_cube_bottom_cal", walls[1]), row("t_cube_nozzle_cal", walls[2]),
         row("t_lnvessel_base", tree), row("t_top_clamp", walls[0] - 0.5), row("t_bottom_clamp", 122.15)]
    pid = []
    for z, o, s in zip(GAINS, out, sp):
        pid += [row(f"pid_{z}_output", o), row(f"pid_{z}_mode", "auto"), row(f"pid_{z}_setpoint", s),
                row(f"pid_{z}_kp", GAINS[z][0]), row(f"pid_{z}_ki", GAINS[z][1]), row(f"pid_{z}_pv_expr", "rtd")]
    return {"slow": {"ok": True, "kind": "test"},
            "groups": {"temperature": t, "pid": pid,
                       "level": [row("level_cryostat_probe", 0.93)], "valve": [row("valve_cryostat", False)]}}


@pytest.fixture(scope="module")
def client():
    return TestClient(web.create_app(regs, start_twin=False))


def test_the_page_reads_the_registers(client):
    live = client.get("/api/live").json()
    assert live["meas"]["sensors"]["t_cube_top"] == 168.0
    assert live["meas"]["zones"]["bottom"]["W"] == pytest.approx(0.30 * 28.890625)
    assert abs(live["model"]["sensors"]["t_cube_bottom"] - 167.2) < 0.05
    assert live["settle"]["heater_W"]["top"] > 0
    f = client.post("/api/forecast", json={"actions": [{"ref": "sp:top", "value": 169.0}], "horizon_min": 60})
    assert f.status_code == 200 and f.json()["summary"]["t_cube_top"]["change"] > 0.1


def test_the_page_and_its_drawing_are_served(client):
    lay = client.get("/api/layout").json()
    assert lay["zones"]["top"]["full_W"] == pytest.approx(28.890625)
    assert len(client.get("/api/mesh.bin").content) == lay["mesh"]["bytes"]
    assert client.get("/").status_code == 200 and client.get("/static/page.js").status_code == 200


def test_its_buttons_name_what_slow_control_takes(client):
    """The page writes only through /slow/api/set: every id it can send must be settable there."""
    c = client.get("/api/layout").json()["control"]
    assert c["base"] == "../slow/api/"
    for z in client.get("/api/layout").json()["zones"]:
        assert c["setpoint"].replace("{zone}", z) in slowpanel.SETTABLE
    assert c["valve"] in slowpanel.SETTABLE


def test_a_demo_from_the_rig_as_it_reads(client):
    d = client.post("/api/demo", json={"preset": "live"}).json()
    assert d["view"]["sink_held"] and d["view"]["sensors"]["t_lnvessel_base"] == pytest.approx(130.0)
    act = client.post(f"/api/demo/{d['sid']}/act", json={"ref": "tree", "value": 120})
    assert act.status_code == 200 and "120.0 K" in act.json()["done"]


def test_the_panel_builds_it_and_says_when_there_is_no_rig():
    c = TestClient(panel._thermal_app(lambda: None))
    assert c.get("/api/presets").status_code == 200
    assert c.get("/api/live").json()["status"]["ok"] is False


def test_without_the_suite_the_panel_says_what_to_do(monkeypatch):
    for m in [m for m in sys.modules if m == "xsphere_daq.thermal" or m.startswith("xsphere_daq.thermal.")]:
        monkeypatch.delitem(sys.modules, m)
    monkeypatch.delattr("xsphere_daq.thermal", raising=False)
    monkeypatch.setitem(sys.modules, "thermalnet", None)           # as if it could not be imported
    r = TestClient(panel._thermal_app(lambda: None)).get("/api/layout")
    assert r.status_code == 503 and "git submodule update --init --checkout thermal-suite" in r.json()["detail"]


def test_the_command_line_is_on_the_cryostat(capsys):
    assert main(["steady"]) == 0
    assert "tree 130 K" in capsys.readouterr().out
    assert os.path.samefile(thermal.system().folder, thermal.PROJECT)
