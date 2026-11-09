"""The dashboard's slow-control door (xsphere_daq.slowpanel, mounted at /slow).

What matters here is the narrowness of the door and that it does not invent
safety of its own: only the listed states can be written, values are checked
for type, the command is built from the Pi's own schema, and the Pi's locks
(modelled by SimSlowLink as the real drivers behave) still decide whether a
pneumatic valve or the turbo moves.

Hardware-free and network-free: the simulator, the "off" link, and a fake link.
"""
import json

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import slowlink, slowpanel


@pytest.fixture
def sim():
    return slowlink.SimSlowLink(tau_s=0.2)


@pytest.fixture
def client(sim):
    return TestClient(slowpanel.create_app(sim))


def _set(client, sid, value):
    return client.post("/api/set", json={"id": sid, "value": value})


def _value(client, sid):
    return client.get("/api/state").json()["states"][sid]["value"]


def test_state_carries_every_shown_state_and_the_lock_details(client):
    body = client.get("/api/state").json()
    assert body["ok"] is True
    missing = [i for i in slowpanel.SHOWN if i not in body["states"]]
    assert not missing, f"the simulator lacks states the dashboard reads: {missing}"
    # Trimmed: no control templates or histories go to the browser.
    assert "control" not in body["states"]["pneumatic_pump"]
    assert body["raw"]["turbo_control"]["control_allowed"] is True


def test_a_pneumatic_valve_only_moves_while_its_lock_is_open(client, sim):
    assert _value(client, "pneumatic_pump") is False
    r = _set(client, "pneumatic_pump", True)
    # As on the Pi: the command is accepted and published, and the driver's
    # lock refuses it — nothing here pretends otherwise.
    assert r.status_code == 200
    assert r.json()["payload"] == {"state": 1}
    assert _value(client, "pneumatic_pump") is False
    assert client.get("/api/state").json()["raw"]["pneumatic_control"]["refused"] == 1

    assert _set(client, "pneumatic_control_enabled", True).status_code == 200
    assert _set(client, "pneumatic_pump", True).status_code == 200
    assert _value(client, "pneumatic_pump") is True
    assert _value(client, "pneumatic_pump_relay") is True      # normally closed


def test_the_turbo_only_changes_hands_while_its_lock_is_open(client, sim):
    _set(client, "turbo_ghs_mode", "off")
    assert _value(client, "turbo_ghs_mode") == "on"
    _set(client, "turbo_control_enabled", True)
    r = _set(client, "turbo_ghs_mode", "off")
    assert r.json()["topic"] == "xsphere/commands/turbo/ghs/mode"
    assert _value(client, "turbo_ghs_mode") == "off"


def test_commands_come_from_the_pis_schema(client, sim):
    _set(client, "valve_cryostat", True)
    _set(client, "valve_cryostat_auto_open", True)
    _set(client, "pid_top_setpoint_expr", "rtd3 + 2")
    assert sim.commands[-3:] == [
        ("xsphere/commands/valve/cryostat/state", {"state": 1}),
        ("xsphere/commands/valve/cryostat/auto_open", {"enabled": True}),
        ("xsphere/commands/pid/top/setpoint_expr", {"expr": "rtd3 + 2"}),
    ]
    assert _value(client, "valve_cryostat") is True
    assert _value(client, "pid_top_setpoint_expr") == "rtd3 + 2"


@pytest.mark.parametrize("sid", ["pid_top_kp", "pid_top_mode", "pid_top_output",
                                 "pv_interlock_max_k", "gradient_base",
                                 "nge_ch1_output", "turbo_outer_mode",
                                 "p_xe_cube", "vac_outer", ""])
def test_anything_off_the_list_is_refused(client, sim, sid):
    r = _set(client, sid, 1)
    assert r.status_code == 403
    assert not sim.commands


@pytest.mark.parametrize("sid,value", [
    ("valve_cryostat", "true"),        # strict: a truthy string is not a bool
    ("valve_cryostat", 1),
    ("turbo_ghs_mode", "start"),
    ("pid_top_setpoint_expr", ""),     # an empty expression would clear the zone
    ("pid_top_setpoint_expr", "   "),
    ("pid_top_pv_expr", "import os"),
    ("pid_top_pv_expr", "rtd7"),
    ("pid_top_pv_expr", "x" * 65),
    ("pid_top_setpoint_expr", 165),    # a number must come as text
])
def test_wrong_values_are_refused_before_anything_is_sent(client, sim, sid, value):
    assert _set(client, sid, value).status_code == 422
    assert not sim.commands


def test_a_link_that_is_down_refuses_writes_and_says_why():
    c = TestClient(slowpanel.create_app(slowlink.OffSlowLink()))
    body = c.get("/api/state").json()
    assert body["ok"] is False and "off" in body["error"]
    assert c.post("/api/set", json={"id": "valve_cryostat", "value": True}).status_code == 503
    # The locks have fixed topics, so they reach the link — which refuses.
    assert c.post("/api/set", json={"id": "pneumatic_control_enabled",
                                    "value": True}).status_code == 502


def test_a_state_without_a_control_block_is_not_guessed_at():
    class NoControl(slowlink.SlowLink):
        def snapshot(self):
            return {"ok": True, "error": "", "age_s": 0.0,
                    "states": {"valve_cryostat": {"value": False}}}

        def command(self, topic, payload):
            raise AssertionError("must not be called")

    c = TestClient(slowpanel.create_app(NoControl()))
    assert c.post("/api/set", json={"id": "valve_cryostat", "value": True}).status_code == 409


def test_the_http_link_passes_the_raw_status_through(monkeypatch):
    body = {"mqtt_connected": True, "snapshot_age": 0.2,
            "snapshot": {"states": {"p_xe_cube": {"value": 748.1}}},
            "state": {"xsphere/status/turbo_control": {"payload": {"control_allowed": True}}}}

    class Reply:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            return json.dumps(body).encode()

    monkeypatch.setattr(slowlink.urllib.request, "urlopen", lambda *a, **k: Reply())
    snap = slowlink.HttpSlowLink("http://example.invalid").snapshot()
    assert snap["ok"] and snap["states"]["p_xe_cube"]["value"] == 748.1
    assert snap["raw"]["xsphere/status/turbo_control"]["payload"]["control_allowed"] is True


def test_the_panel_mounts_it_on_the_shared_link():
    from xsphere_daq.panel import create_panel
    from camera_dock import webapp

    sessions = {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"))}
    app = create_panel(sessions, rigol="off", scope="off", slow="sim")
    c = TestClient(app)                 # no lifespan: nothing is opened
    assert c.get("/slow/api/state").json()["ok"] is True
    links = {id(r.app.state.link) for r in app.routes
             if getattr(r, "path", None) == "/slow"}
    assert len(links) == 1


# ----------------------------------------------------------------- history --
def test_history_bins_readings_by_mean_and_valves_by_max(sim):
    import time
    h = slowpanel.History(sim)
    now = time.time()
    # 10 samples, a 2-minute silence (the Pi unreachable, say), 10 more.
    times = [now - 290 + 10 * k for k in range(10)] + [now - 90 + 10 * k for k in range(10)]
    for k, t in enumerate(times):
        if k == 15:
            sim.command("xsphere/commands/valve/cryostat/state", {"state": 1})
        h.sample(now=t)
    s = h.series(minutes=10, points=12)
    assert set(s["series"]) == set(slowpanel.HISTORY_IDS)
    # A record younger than the window spans the plot from its first sample...
    assert abs(s["t0"] - times[0]) < 1
    cube = s["series"]["p_xe_cube"]
    assert cube[0] is not None and cube[-1] is not None
    # ...and a silence inside it stays a gap, not a line drawn across it.
    assert None in cube[3:7]
    valve = s["series"]["valve_cryostat"]
    assert valve[-1] == 1 and valve[0] == 0


def test_a_frozen_snapshot_is_a_gap_not_a_flat_line():
    import time

    class Frozen(slowlink.SlowLink):
        def snapshot(self):
            return {"ok": False, "error": "snapshot is 30 s old",
                    "states": {"p_xe_cube": {"value": 980.0, "freshness": "stale"}}}

    h = slowpanel.History(Frozen())
    h.sample(now=time.time() - 5)
    assert h.series(minutes=1, points=10)["series"]["p_xe_cube"] == [None] * 10


def test_history_endpoint_starts_the_recorder(client):
    s = client.get("/api/history?minutes=5&points=20").json()
    # A record a moment old: at most the bins asked for, and never more bins
    # than the sampling interval can fill.
    assert 10 <= len(s["t"]) <= 20 and set(s["series"]) == set(slowpanel.HISTORY_IDS)
    assert client.app.state.history._thread is not None
    client.app.state.stop()


def test_grafana_links_point_at_the_pis_dashboard(monkeypatch):
    monkeypatch.delenv("XSPHERE_GRAFANA_URL", raising=False)
    links = slowpanel.grafana_links(slowlink.HttpSlowLink("http://xbox-pi:8088"))
    assert links["pressure"].startswith("http://xbox-pi:3000/d/xsphere-slowcontrol?viewPanel=panel-8")
    assert slowpanel.grafana_links(slowlink.SimSlowLink()) == {}
    monkeypatch.setenv("XSPHERE_GRAFANA_URL", "https://example.test/grafana/")
    assert slowpanel.grafana_links(slowlink.SimSlowLink())["valves"].startswith(
        "https://example.test/grafana/d/xsphere-slowcontrol?viewPanel=panel-11")
