"""The panel's tip-tilt mirror: MDT693A DC levels + generator modulation + QPD.

Pins the seam this repo owns (thorlabs-mdt693a tests its own driver):

- create_panel's default is "off", so no test reaches for the real MDT693A or
  the X/Y DG822; "--laser auto" no longer opens that DG822 (it drove the laser
  until 11-03 and now drives the piezo's X and Y inputs);
- coming up only READS: no DC level and no generator output changes;
- everything is in piezo volts: a sine of A Vpp on X is A/gain Vpp from DG822
  CH1, and anything that would clip at 0 or at the range switch is refused;
- a running sine is updated live (no output off/on, so no kick);
- DC levels are ramped, never stepped;
- stop and shutdown switch the modulation off on X, Y and Z, leaving each
  piezo at its DC level;
- every write is logged under the data root, and record all's manifest
  carries the mirror's state.

Hardware-free: the simulated MDT693A, DG822, DG1022Z and K-Cubes.
"""
import json
import os

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import panel as panel_mod, tiptilt
from xsphere_daq.panel import _laser_app, _mdt_port, create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


@pytest.fixture
def panel():
    app = create_panel(_sessions(), rigol="off", scope="off", slow="off", wfg="sim",
                       kcube="sim", tiptilt="sim")
    # Only the DC-level ramp's own waits: patching time.sleep itself would set
    # every simulator thread in the panel spinning.
    app.state.tiptilt._sleep = lambda s: None
    return app


def _xy(app):
    return app.state.tiptilt.gens["xy"].s


def test_the_default_never_reaches_for_the_real_instruments():
    app = create_panel(_sessions(), rigol="off", scope="off")
    assert app.state.tiptilt is None
    with TestClient(app) as client:
        r = client.get("/tiptilt/")
        assert r.status_code == 503 and "disabled with --tiptilt off" in r.text
        assert client.get("/tiptilt/api/state").status_code == 503


def test_laser_auto_no_longer_opens_the_tiptilt_generator():
    for spec in ("auto", panel_mod.TIPTILT_GEN_SERIAL):
        app, session, link = _laser_app(spec)
        assert session is None and link is None, spec
    assert panel_mod.TIPTILT_GEN_SERIAL == "DG8A253704064"


def test_coming_up_only_reads(panel):
    tt = panel.state.tiptilt
    with TestClient(panel) as client:
        st = client.get("/tiptilt/api/state").json()
        assert st["mdt"]["connected"] and st["range_v"] == 75 and st["gain"] == 7.5
        assert all(a["drive"]["mode"] == "off" for a in st["axes"].values())
        assert st["generators"] == {"xy": {"connected": True, "error": ""},
                                    "z": {"connected": True, "error": ""}}
        sent = tt.mdt.sim.sent
        assert sent and all(c.endswith("?") or c in ("I", "%") for c in sent), sent


def test_a_sine_in_piezo_volts_and_live_updates(panel):
    with TestClient(panel) as client:
        assert client.post("/tiptilt/api/bias", json={"axis": "x", "volts": 37.5}).status_code == 200
        r = client.post("/tiptilt/api/drive", json={"axis": "x", "mode": "sine", "amplitude": 6,
                                                    "frequency": 40})
        assert r.status_code == 200, r.text
        x = r.json()["axes"]["x"]
        gen = x["generator"]["state"]
        assert gen["on"] and gen["function"] == "sine" and gen["high_z"]
        assert gen["vpp"] == pytest.approx(0.8) and gen["frequency"] == pytest.approx(40)
        # No offset given: half the amplitude, so the generator stays at 0..0.8 V
        # and the sine rises from the DC level.
        assert gen["offset"] == pytest.approx(0.4)
        assert x["drive"]["amplitude"] == pytest.approx(6) and x["span"] == pytest.approx([37.5, 43.5])
        # Live: amplitude and frequency change with the output left on.
        xy = _xy(panel)
        calls = []
        real = xy.set_output
        xy.set_output = lambda *a, **k: calls.append(a) or real(*a, **k)
        r = client.post("/tiptilt/api/drive", json={"axis": "x", "mode": "sine", "amplitude": 10,
                                                    "frequency": 45, "offset": 7})
        assert r.status_code == 200, r.text
        assert calls == [], "a live update switched the output"
        assert r.json()["axes"]["x"]["span"] == pytest.approx([39.5, 49.5], abs=1e-3)


def test_negative_generator_levels_are_refused(panel):
    """The MDT693A's modulation inputs clamp near -0.7 V (measured 11-17)."""
    with TestClient(panel) as client:
        client.post("/tiptilt/api/bias", json={"axis": "x", "volts": 37.5})
        for body in ({"mode": "sine", "amplitude": 6, "offset": 0, "frequency": 10},
                     {"mode": "sine", "amplitude": 6, "offset": 2.9, "frequency": 10},
                     {"mode": "dc", "offset": -3}):
            r = client.post("/tiptilt/api/drive", json=dict(body, axis="x"))
            assert r.status_code == 409 and "positive" in r.json()["detail"], body
        assert client.post("/tiptilt/api/drive", json={"axis": "x", "mode": "sine", "amplitude": 6,
                                                       "offset": 3, "frequency": 10}).status_code == 200
        r = client.post("/tiptilt/api/drive", json={"axis": "x", "mode": "dc", "offset": 40})
        assert r.status_code == 409 and "clip" in r.json()["detail"]   # 77.5 V > 75 V


def test_clipping_and_bad_requests_are_refused(panel):
    with TestClient(panel) as client:
        client.post("/tiptilt/api/bias", json={"axis": "y", "volts": 37.5})
        r = client.post("/tiptilt/api/drive", json={"axis": "y", "mode": "sine", "amplitude": 80,
                                                    "frequency": 10})
        assert r.status_code == 409 and "clip" in r.json()["detail"]
        assert client.post("/tiptilt/api/drive", json={"axis": "w", "mode": "sine"}).status_code == 422
        assert client.post("/tiptilt/api/drive", json={"axis": "y", "mode": "sine", "amplitude": 2,
                                                       "frequency": 5000}).status_code == 422
        assert client.post("/tiptilt/api/bias", json={"axis": "y", "volts": 80}).status_code == 422
        # A DC level that would push a running sine past the range.
        client.post("/tiptilt/api/drive", json={"axis": "y", "mode": "sine", "amplitude": 10,
                                                "frequency": 10})
        r = client.post("/tiptilt/api/bias", json={"axis": "y", "volts": 72})
        assert r.status_code == 409
        st = client.get("/tiptilt/api/state").json()
        assert st["axes"]["y"]["bias"] == pytest.approx(37.5)


def test_dc_levels_are_ramped(panel):
    tt = panel.state.tiptilt
    with TestClient(panel) as client:
        tt.mdt.sim.sent.clear()
        client.post("/tiptilt/api/bias", json={"axis": "z", "volts": 30})
        steps = [float(c[2:]) for c in tt.mdt.sim.sent if c.startswith("ZV")]
        assert len(steps) == 30 and steps[-1] == 30
        assert max(b - a for a, b in zip([0.0] + steps, steps)) <= tiptilt.BIAS_STEP_V + 1e-9


def test_z_is_the_dg1022z_channel_2_and_the_laser_channel_is_untouched(panel):
    with TestClient(panel) as client:
        client.post("/tiptilt/api/bias", json={"axis": "z", "volts": 30})
        r = client.post("/tiptilt/api/drive", json={"axis": "z", "mode": "dc", "offset": 3})
        assert r.status_code == 200, r.text
        z = r.json()["axes"]["z"]
        assert z["generator"]["state"]["offset"] == pytest.approx(0.4)
        assert z["bias"] == pytest.approx(30, abs=0.1)
        wfg = client.get("/wfg/api/state").json()
        ch = {c["channel"]: c for c in wfg["channels"]}
        assert ch[2]["output_on"] and ch[2]["function"].startswith("DC")


def test_stop_and_shutdown_leave_each_piezo_at_its_dc_level(panel):
    tt = panel.state.tiptilt
    with TestClient(panel) as client:
        for a in ("x", "y", "z"):
            client.post("/tiptilt/api/bias", json={"axis": a, "volts": 37.5})
            r = client.post("/tiptilt/api/drive", json={"axis": a, "mode": "sine", "amplitude": 4,
                                                        "frequency": 20})
            assert r.status_code == 200, r.text
        r = client.post("/tiptilt/api/stop", json={"axis": "x"})
        modes = {a: v["drive"]["mode"] for a, v in r.json()["axes"].items()}
        assert modes == {"x": "off", "y": "sine", "z": "sine"}
        seen = []
        for g in tt.gens.values():                    # record what shutdown switches off
            real = g.output
            g.output = lambda n, on, _r=real, _g=g: seen.append((_g, n, on)) or _r(n, on)
    # Shutdown: every modulation off (X, Y on the DG822, Z on the DG1022Z), DC levels kept.
    offs = {(type(g).__name__, n) for g, n, on in seen if on is False}
    assert offs == {("DG822Channels", 1), ("DG822Channels", 2), ("DG1022ZChannel", 2)}
    assert not any(on for _, _, on in seen)
    assert tt.mdt.sim.volts == {"x": 37.5, "y": 37.5, "z": 37.5}
    assert not tt.mdt.connected


def test_writes_are_logged_and_recorded_in_acquisitions(panel):
    with TestClient(panel) as client:
        client.post("/tiptilt/api/bias", json={"axis": "x", "volts": 20})
        client.post("/tiptilt/api/drive", json={"axis": "x", "mode": "dc", "offset": 1.5})
        snap = panel.state.acquirer.tiptilt()
        assert snap["axes"]["x"]["mode"] == "dc" and snap["axes"]["x"]["offset"] == pytest.approx(1.5)
    d = tiptilt.data_dir()
    logs = [os.path.join(d, f) for f in os.listdir(d)]
    lines = [json.loads(l) for p in logs for l in open(p, encoding="utf-8")]
    assert [l["action"] for l in lines][-2:] == ["bias", "drive"]
    assert lines[-1]["generator"]["offset"] == pytest.approx(0.2)


def test_the_qpd_is_served_with_its_trace(panel):
    with TestClient(panel) as client:
        q = client.get("/tiptilt/api/qpd?since=0").json()
        assert q["connected"] and q["serial"] == "69900001"
        assert q["trace"] and len(q["trace"][0]) == 4


def test_each_instrument_has_its_front_panel(panel):
    with TestClient(panel) as client:
        assert client.get("/rigol2/").status_code == 200
        assert client.get("/rigol2/api/state").json()["connected"]
        assert client.get("/piezo/").status_code == 200
        st = client.get("/piezo/api/state").json()
        assert st["connected"] and set(st["volts"]) == {"x", "y", "z"}
        r = client.post("/piezo/api/set", json={"axis": "y", "volts": 12})
        assert r.status_code == 200 and r.json()["read"] == pytest.approx(12)
        assert client.post("/piezo/api/set", json={"axis": "y", "volts": 99}).status_code == 422
        r = client.post("/piezo/api/command", json={"command": "YR?"})
        assert "12.0" in r.json()["reply"]
        # The tip-tilt sees a level set on the front panel at its next read.
        panel.state.tiptilt.refresh()
        assert client.get("/tiptilt/api/state").json()["axes"]["y"]["bias"] == pytest.approx(12)


def test_dg822_2_powers_up_at_dc_zero_not_its_default_sine(panel):
    xy = _xy(panel)
    with TestClient(panel):
        for n in (1, 2):
            c = xy.read_channel(n)
            assert c["function"] == "dc" and c["offset"] == pytest.approx(0) and not c["output"]


def test_off_mounts_stubs_for_the_front_panels():
    app = create_panel(_sessions(), rigol="off", scope="off")
    with TestClient(app) as client:
        assert client.get("/piezo/").status_code == 503
        assert client.get("/rigol2/").status_code == 503


def test_refusals_are_logged(panel):
    with TestClient(panel) as client:
        client.post("/tiptilt/api/drive", json={"axis": "x", "mode": "sine", "amplitude": 80,
                                                "frequency": 10})
    d = tiptilt.data_dir()
    last = [json.loads(l) for f in os.listdir(d) for l in open(os.path.join(d, f), encoding="utf-8")][-1]
    assert last["action"] == "refused" and last["status"] == 409 and "clip" in last["detail"]


def test_a_named_port_is_taken_as_is():
    assert _mdt_port("COM7") == "COM7"


def test_the_rail_and_dashboard_carry_it():
    static = os.path.join(os.path.dirname(panel_mod.__file__), "static")
    shell = open(os.path.join(static, "shell.js"), encoding="utf-8").read()
    dash = open(os.path.join(static, "dashboard.js"), encoding="utf-8").read()
    html = open(os.path.join(static, "dashboard.html"), encoding="utf-8").read()
    assert 'id: "tiptilt"' in shell and "makeTiptiltPanel();" in dash
    assert html.index('<script src="qpdplot.js">') < html.index('<script src="dashboard.js">')


# --- jogging (2026-11-18): steps are relative to the SETPOINT, not the read-back ---
def test_a_step_moves_the_output_by_exactly_the_step_whatever_the_knob(panel):
    tt = panel.state.tiptilt
    with TestClient(panel) as client:
        tt.mdt.sim.knob["y"] = 2.4                       # the rig's Y knob
        st = client.post("/tiptilt/api/bias", json={"axis": "y", "volts": 30}).json()
        y = st["axes"]["y"]
        assert y["setpoint"] == 30 and y["read"] == pytest.approx(32.4) and y["knob"] == pytest.approx(2.4)
        y = client.post("/tiptilt/api/step", json={"axis": "y", "volts": 1}).json()["axes"]["y"]
        assert y["setpoint"] == 31 and y["read"] == pytest.approx(33.4)
        y = client.post("/tiptilt/api/step", json={"axis": "y", "volts": -10}).json()["axes"]["y"]
        assert y["setpoint"] == 21 and y["read"] == pytest.approx(23.4)
        writes = [float(c[2:]) for c in tt.mdt.sim.sent if c.startswith("YV")]
        assert all(20.99 <= w <= 31.01 for w in writes[writes.index(31.0):])   # never via the read-back
    d = tiptilt.data_dir()
    lines = [json.loads(l) for f in sorted(os.listdir(d)) for l in open(os.path.join(d, f), encoding="utf-8")]
    assert lines[-1]["action"] == "step" and lines[-1]["delta"] == -10 and lines[-1]["volts"] == 21


def test_a_step_needs_a_known_setpoint_and_stays_in_range(panel):
    tt = panel.state.tiptilt
    with TestClient(panel) as client:
        tt.mdt.setpoint["x"] = None                      # e.g. after the /piezo page's raw command
        r = client.post("/tiptilt/api/step", json={"axis": "x", "volts": 1})
        assert r.status_code == 409 and "not known" in r.json()["detail"]
        client.post("/tiptilt/api/bias", json={"axis": "x", "volts": 74.5})
        r = client.post("/tiptilt/api/step", json={"axis": "x", "volts": 1})
        assert r.status_code == 409 and "would pass 75 V" in r.json()["detail"]
        assert client.post("/tiptilt/api/step", json={"axis": "x", "volts": 25}).status_code == 422
        assert client.post("/tiptilt/api/step", json={"axis": "x"}).status_code == 422
        assert client.get("/tiptilt/api/state").json()["axes"]["x"]["setpoint"] == 74.5


def test_after_a_restart_the_setpoint_comes_from_the_log_if_nothing_moved(tmp_path):
    from mdt693a import MDT693A
    (tmp_path / "2026-11-18.jsonl").write_text("\n".join(json.dumps(e) for e in [
        {"time": "2026-11-18T12:10:24", "action": "bias", "axis": "x", "volts": 32.0, "read": 32.4},
        {"time": "2026-11-18T12:10:25", "action": "bias", "axis": "y", "volts": 32.0, "read": 34.4},
        {"time": "2026-11-18T12:10:26", "action": "refused", "axis": "z", "volts": 9.0},
    ]) + "\n", encoding="utf-8")
    m = MDT693A(simulate=True)
    m.sim.volts.update(x=32.0, y=32.0, z=32.0)
    m.sim.knob.update(x=0.4, y=4.0, z=0.2)               # Y's knob was turned since
    tt = tiptilt.TipTilt(m, log_dir=lambda: str(tmp_path))
    tt.start(poll=False)
    st = tt.state()["axes"]
    assert st["x"]["setpoint"] == 32.0 and st["x"]["knob"] == pytest.approx(0.4)
    assert st["x"]["setpoint_from"].startswith("log")
    assert st["y"]["setpoint"] is None                    # read 36.0, not 34.4: unknown
    assert st["z"]["setpoint"] is None                    # never written
    tt.stop()


def test_the_jog_is_on_the_tab_and_the_dashboard_through_the_api():
    static = os.path.join(os.path.dirname(panel_mod.__file__), "static")
    read = lambda n: open(os.path.join(static, n), encoding="utf-8").read()
    jog = read("ttjog.js")
    assert "window.makeTtJog" in jog and '"step"' in jog and '"bias"' in jog
    assert 'data-n="-10"' in jog and 'data-n="1"' in jog
    assert '<script src="../static/ttjog.js"></script>' in read("tiptilt.html")
    assert '<script src="ttjog.js"></script>' in read("dashboard.html")
    assert "makeTtJog(q(\".tt-jog\")" in read("dashboard.js")
