"""The thermal model package and the Thermal page's server (xsphere_daq/thermal)."""
import json
import os

import numpy as np
import pytest

from xsphere_daq.thermal import CAD
from xsphere_daq.thermal import sim as S
from xsphere_daq.thermal.live import LiveTwin, measure, flatten

XENON_TRUE = {"top": 168.3, "bottom": 167.4, "nozzle": 169.2}


# --------------------------------------------------------------------------- the model

def test_xenon_operating_point_matches_the_report():
    op = S.operating_point(130.0, XENON_TRUE)
    W = op["heater_W"]
    assert W["top"] == pytest.approx(15.1, abs=0.2)
    assert W["bottom"] == pytest.approx(8.8, abs=0.2)
    assert W["nozzle"] == pytest.approx(6.6, abs=0.2)
    b = op["budget"]
    assert b["heaters_W"] == pytest.approx(30.6, abs=0.3)
    assert b["to_tree_W"] == pytest.approx(b["heaters_W"] + b["from_room_W"], abs=0.3)


def test_trap_stands_on_the_bottom_flange():
    s = S.ThermalSim("held", 130.0)
    assert S.PARAMS["trap_face"] == "bot"
    assert "glass_bot" not in s.net.index and "vp_my.face_a" in s.net.index
    assert s.sensor_idx["bottom_flange"] == s.net.i("trap.flange")


def test_heaters_are_36W_cartridges_at_21_5V():
    for k in ("P_top_W", "P_bot_W", "P_noz_W"):
        assert S.PARAMS[k] == pytest.approx(21.5 ** 2 / 16.0)


def test_pi_loops_hold_the_setpoints():
    s = S.from_preset("xenon_held")
    s.run(1800, every=300)
    for z in S.ZONES:
        assert s.sensor(S.SENSOR_OF_ZONE[z]) == pytest.approx(S.true_from_raw(z, S.XENON[z]), abs=0.05)


def test_step_reaches_the_walls_and_the_trap_lags():
    s = S.from_preset("step")
    rows = s.run(3 * 3600, every=60)
    t = np.array([r["t_s"] for r in rows])
    wall = np.array([r["T:t_cube_bottom"] for r in rows])
    trap = np.array([r["T:trap_upper"] for r in rows])
    assert wall[-1] - wall[5] == pytest.approx(1.0, abs=0.05)

    def t63(y):
        d = (y - y[5]) / (y[-1] - y[5])
        return t[np.argmax((d > 0.632) & (t > 600))] - 600

    assert t63(trap) > t63(wall) + 300          # the upper poles lag the bottom wall by minutes


def test_large_steps_are_stable():
    s = S.from_preset("xenon_held")
    s.step(4 * 3600)                           # one call, many internal steps
    assert np.all(np.isfinite(s.T)) and 60 < s.sensor("t_cube_top") < 320


def test_krypton_keeps_the_tree_on_the_bath():
    s = S.from_preset("krypton")
    s.run(3600, every=600)
    assert 92 < s.sensor("t_lnvessel_base") < 100
    assert s.level_L > 0.5


def test_thermostat_opens_xv3_when_the_tree_warms():
    s = S.from_preset("xenon_sawtooth")
    s.run(3600, every=120)
    assert any("XV3 opened" in e[2] for e in s.events)
    assert 140 < s.sensor("t_lnvessel_base") < 150


def test_settle_pins_one_zone_at_a_time():
    s = S.from_preset("xenon_held")
    r = S.settle(s, {"top": 175.0, "bottom": S.XENON["bottom"], "nozzle": S.XENON["nozzle"]})
    assert 0 <= r["heater_W"]["top"] <= s.full["top"] + 1e-6
    assert r["heater_W"]["bottom"] == 0.0
    assert any("bottom" in n for n in r["notes"])
    assert r["sensors"]["t_cube_top"] == pytest.approx(175.0 - S.RAW_MINUS_TRUE["top"], abs=0.05)


def test_settle_treats_a_parked_zone_as_off():
    s = S.from_preset("xenon_held")
    r = S.settle(s, {"top": 3.0, "bottom": 3.0, "nozzle": 3.0})
    assert all(r["heater_W"][z] == 0.0 for z in S.ZONES)
    assert sum("parked" in n for n in r["notes"]) == 3


def test_actions_are_checked():
    s = S.from_preset("xenon_held")
    with pytest.raises(ValueError):
        S.act(s, "xv3", True)                  # no LN2 when the tree is held
    with pytest.raises(ValueError):
        S.act(s, "sp:top", 1000)
    with pytest.raises(KeyError):
        S.act(s, "sp:middle", 160)
    with pytest.raises(KeyError):
        S.act(s, "open everything")
    assert "manual" in S.act(s, "out:top", 40)
    assert s.zones["top"].watts() == pytest.approx(0.4 * s.full["top"])


def test_clone_is_independent():
    s = S.from_preset("xenon_sawtooth")
    c = s.clone()
    c.step(1800)
    assert s.t == 0.0 and c.t == pytest.approx(1800.0)
    S.act(c, "heaters_off")
    assert s.zones["top"].mode == "auto"


# --------------------------------------------------------------------------- the live model

def _regs(walls=(168.0, 167.2, 169.0), tree=130.0, out=(50.0, 30.0, 23.0), sp=(168.8, 167.7, 169.6)):
    def row(i, v, **kw):
        return {"id": i, "value": v, "freshness": "fresh", "age_s": 0.5, **kw}
    t = [row("t_cube_top_cal", walls[0]), row("t_cube_bottom_cal", walls[1]), row("t_cube_nozzle_cal", walls[2]),
         row("t_lnvessel_base", tree), row("t_top_clamp", walls[0] - 0.5), row("t_bottom_clamp", 122.15)]
    pid = []
    for z, o, s in zip(S.ZONES, out, sp):
        kp, ki = S.PLC_GAINS[z]
        pid += [row(f"pid_{z}_output", o), row(f"pid_{z}_mode", "auto"), row(f"pid_{z}_setpoint", s),
                row(f"pid_{z}_kp", kp), row(f"pid_{z}_ki", ki), row(f"pid_{z}_pv_expr", "rtd")]
    return {"slow": {"ok": True, "kind": "test"},
            "groups": {"temperature": t, "pid": pid,
                       "level": [row("level_cryostat_probe", 0.93)], "valve": [row("valve_cryostat", False)]}}


def test_measure_reads_the_registers():
    m = measure(flatten(_regs()))
    assert m["sensors"]["t_cube_bottom"] == 167.2
    assert m["zones"]["top"]["W"] == pytest.approx(0.5 * S.PARAMS["P_top_W"])
    assert m["zones"]["top"]["W_source"].startswith("PID output")
    assert m["ln2"]["frac"] == pytest.approx(0.0)


def test_twin_starts_on_the_walls_and_advances():
    clock = [1000.0]
    tw = LiveTwin(lambda: _regs(), clock=lambda: clock[0])
    tw.tick()
    assert tw.sim.sensor("t_cube_bottom") == pytest.approx(167.2, abs=0.01)
    clock[0] += 60
    tw.tick()
    assert tw.sim.t == pytest.approx(60.0)
    st = tw.state()
    assert len(st["rows"]) == 2 and "trap_lower" in st["model"]["sensors"]
    clock[0] += 3600                             # a gap: it starts again
    tw.tick()
    assert "no reading" in tw.sync_why


def test_twin_forecast_and_settle():
    clock = [0.0]
    tw = LiveTwin(lambda: _regs(), clock=lambda: clock[0])
    tw.tick()
    r = tw.settle({"bottom": 168.7})
    assert r["sensors"]["t_cube_bottom"] == pytest.approx(168.7 - S.RAW_MINUS_TRUE["bottom"], abs=0.05)
    f = tw.forecast([{"ref": "sp:bottom", "value": 168.7, "at_min": 0}], 2 * 3600)
    assert f["summary"]["t_cube_bottom"]["change"] > 0.5
    with pytest.raises(KeyError):
        tw.forecast([{"ref": "nope", "value": 1}], 600)


# --------------------------------------------------------------------------- the CAD mesh

def test_mesh_parts_map_onto_model_nodes():
    with open(os.path.join(CAD, "mesh.json"), encoding="utf-8") as fh:
        meta = json.load(fh)
    assert os.path.getsize(os.path.join(CAD, meta.get("bin", "mesh.bin"))) == meta["bytes"]
    assert not any(p["id"] == 68 for p in meta["parts"])          # the trap's blank replaced the bottom viewport
    names = set(S.ThermalSim("held", 130.0).node_temps()) | set(S.ThermalSim("ln2", 130.0).node_temps())
    for p in meta["parts"]:
        for n in p["nodes"]:
            assert n in names, (p["label"], n)
        assert p["nv"] < 65536
    for m in meta["markers"].values():
        assert m["node"] in names


# --------------------------------------------------------------------------- the page's server

@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from xsphere_daq.thermal import web
    return TestClient(web.create_app(lambda: _regs(), start_twin=False))


def test_api_read_states(client):
    lay = client.get("/api/layout").json()
    assert lay["zones"]["top"]["full_W"] == pytest.approx(28.890625)
    assert len(client.get("/api/mesh.bin").content) == lay["mesh"]["bytes"]
    live = client.get("/api/live").json()
    assert live["meas"]["sensors"]["t_cube_top"] == 168.0
    assert live["settle"]["heater_W"]["top"] > 0
    r = client.post("/api/settle", json={"sp": {"top": 169.0}})
    assert r.status_code == 200
    r = client.post("/api/forecast", json={"actions": [{"ref": "sp:top", "value": 169.0, "at_min": 0}],
                                           "horizon_min": 60})
    assert r.status_code == 200 and r.json()["rows"]
    assert client.post("/api/forecast", json={"actions": [{"ref": "bogus"}]}).status_code == 400
    assert client.get("/").status_code == 200


def test_api_demo(client):
    pr = client.get("/api/presets").json()["presets"]
    assert {"xenon_held", "xenon_sawtooth", "krypton", "cooldown", "live"} <= {p["id"] for p in pr}
    d = client.post("/api/demo", json={"preset": "xenon_sawtooth", "speed": 600}).json()
    sid = d["sid"]
    assert d["view"]["ln2"] is not None
    assert client.post(f"/api/demo/{sid}/act", json={"ref": "xv3", "value": True}).json()["done"] == "XV3 open"
    assert client.post(f"/api/demo/{sid}/act", json={"ref": "tree", "value": 120}).status_code == 400
    assert client.post(f"/api/demo/{sid}/clock", json={"step_s": 600}).status_code == 200
    g = client.get(f"/api/demo/{sid}").json()
    assert g["view"]["t_s"] >= 600
    assert client.post(f"/api/demo/{sid}/settle", json={}).status_code == 200
    assert client.post(f"/api/demo/{sid}/forecast", json={"horizon_min": 30}).status_code == 200
    assert client.get("/api/demo/nope").status_code == 404
    assert client.post("/api/demo", json={"preset": "nope"}).status_code == 404
    live = client.post("/api/demo", json={"preset": "live"})
    assert live.status_code == 200 and live.json()["view"]["tree_mode"] == "held"


def test_panel_builds_the_thermal_app():
    from fastapi.testclient import TestClient
    from xsphere_daq import panel
    app = panel._thermal_app(lambda: None)
    c = TestClient(app)
    assert c.get("/api/presets").status_code == 200
    live = c.get("/api/live").json()                 # no rig: a status, not a crash
    assert live["slow"]["ok"] is False
