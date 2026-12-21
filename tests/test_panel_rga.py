"""The panel's SRS RGA200 (srs-rga): --rga, /rga, its interlock and the AI's box.

Pins the seam this repo owns (srs-rga tests its own driver, simulator and page):

- create_panel's default is "off", so no test reaches for the real head on
  COM10; the command line defaults to "auto";
- the interlock reads vac_ghs through the panel's slow link (the sim cryostat's
  1.14 mbar: xenon on the manifold), so the filament is refused, and only a
  signed-in person may override, named in the log;
- the Instrument page's "RGA scans" box is unticked on a fresh install and on an
  instrument.json written before it existed; with it ticked the AI may scan,
  never the filament, multiplier, degas, ionizer, storage, tuning or terminal;
  the stops always pass;
- the controls lock covers /rga/.

Hardware-free: the simulated head, a fast clock.
"""
import inspect
import json
import time

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import accounts as accountsmod
from xsphere_daq import controls as controlsmod
from xsphere_daq import instrument as instmod
from xsphere_daq import panel as panel_mod
from xsphere_daq.panel import create_panel
from srsrga.sim import SimRGA  # noqa: E402  (panel wires sys.path on import)

PW = "correct horse"


def test_default_is_off_and_command_line_is_auto():
    assert inspect.signature(create_panel).parameters["rga"].default == "off"
    assert inspect.signature(panel_mod.serve).parameters["rga"].default == "auto"
    app = create_panel({}, rigol="off", scope="off", slow="off")
    c = TestClient(app)
    assert app.state.rga is None
    r = c.get("/rga/")
    assert r.status_code == 503 and "--rga off" in r.text


def test_which_boxes_rga_writes_need():
    g = instmod.groups_for
    for path in ("/rga/api/scan", "/rga/api/scan/settings", "/rga/api/trend", "/rga/api/single",
                 "/rga/api/total", "/rga/api/masslock", "/rga/api/zero", "/rga/api/connect",
                 "/rga/api/reset-comms", "/rga/api/refresh", "/rga/api/errors/check"):
        assert g("POST", path) == ["rga"], path
    for path in ("/rga/api/filament", "/rga/api/cdem", "/rga/api/degas", "/rga/api/ionizer",
                 "/rga/api/electrometer", "/rga/api/init", "/rga/api/total-flag",
                 "/rga/api/storage", "/rga/api/tuning", "/rga/api/tuning/recalc",
                 "/rga/api/terminal", "/rga/api/release"):
        assert g("POST", path) == [instmod.OPERATOR_ONLY], path
    for path in ("/rga/api/stop", "/rga/api/filament-stop", "/rga/api/cdem-stop",
                 "/rga/api/degas/stop", "/rga/api/masslock-stop"):
        assert g("POST", path) == [], path
        assert controlsmod.classify("POST", path) == "safe"
    assert g("GET", "/rga/api/state") == []
    assert controlsmod.classify("POST", "/rga/api/scan") == "control"
    box = [b for b in instmod.DAQ_GROUPS if b["key"] == "rga"]
    assert box and box[0]["default"] is False


def test_an_older_instrument_json_comes_up_with_rga_unticked(tmp_path):
    (tmp_path / instmod.STATE_FILE).write_text(json.dumps(
        {"on": False, "permissions": {"daq": {"nebulizer": True, "laser": True}, "slow": {}}}),
        encoding="utf-8")
    inst = instmod.Instrument(str(tmp_path), accountsmod.Accounts(str(tmp_path)),
                              log_dir=str(tmp_path / "log"))
    assert inst.state()["permissions"]["daq"]["rga"] is False


@pytest.fixture
def panel(tmp_path, monkeypatch):
    monkeypatch.setenv("XSPHERE_DATA_ROOT", str(tmp_path))
    app = create_panel({}, rigol="off", scope="off", slow="sim", runs_dir=str(tmp_path / "runs"),
                       instrument=str(tmp_path / "acct"), rga="sim")
    exp = [r for r in app.routes if getattr(r, "path", None) == "/experiment"][0].app
    with open(exp.state.operator_key_file, encoding="utf-8") as f:
        key = f.read().strip()
    rga = app.state.rga
    rga.sim = SimRGA(time_scale=0.01, seed=4)
    assert rga.connect(), rga.error
    yield app, key, rga, tmp_path
    rga.close()


def _gated(r):
    return r.status_code == 403 and "instrument" in r.json()


def test_the_page_and_the_interlock_from_slow_control(panel):
    app, key, rga, tmp = panel
    c = TestClient(app)
    assert "SRS RGA200" in c.get("/rga/").text
    s = c.get("/rga/api/state").json()
    assert s["connected"] and s["simulated"] and s["identity"]["model"] == "RGA200"
    il = s["interlock"]
    assert il["source"].startswith("vac_ghs") and il["fresh"]
    assert il["reading_mbar"] == pytest.approx(1.14)        # the sim cryostat: Xe on the manifold
    assert il["verdicts"]["filament"]["ok"] is False


def test_the_ai_box_and_people_only_controls(panel):
    app, key, rga, tmp = panel
    person, ai = TestClient(app), TestClient(app)
    # Off: the AI may not even scan; the stops pass.
    assert _gated(ai.post("/rga/api/scan", json={"mode": "histogram", "mi": 1, "mf": 10}))
    assert not _gated(ai.post("/rga/api/stop", json={}))
    form = {"name": "Ada Lovelace", "email": "ada@example.org", "phone": "2035550100",
            "password": PW, "operator_key": key}
    assert person.post("/instrument/api/signup", json=form).status_code == 200
    assert person.post("/instrument/api/on").json()["on"]
    # On, box unticked: still no scans.
    r = ai.post("/rga/api/scan", json={"mode": "histogram", "mi": 1, "mf": 10})
    assert _gated(r) and "not ticked" in r.json()["detail"]
    person.post("/instrument/api/permissions", json={"permissions": {"daq": {"rga": True}}})
    # Ticked: scans, settings, zero, single masses...
    r = ai.post("/rga/api/scan", json={"mode": "histogram", "mi": 1, "mf": 10, "nf": 7})
    assert r.status_code == 200, r.text
    end = time.monotonic() + 10
    while ai.get("/rga/api/state").json()["busy"] and time.monotonic() < end:
        time.sleep(0.05)
    assert ai.get("/rga/api/scan").json()["scan"]["complete"]
    assert ai.post("/rga/api/zero", json={}).status_code == 200
    assert ai.post("/rga/api/single", json={"mass": 28}).status_code == 200
    # ...never the filament, multiplier, degas, ionizer, storage, tuning, terminal, release.
    for path, body in (("filament", {"ma": 1.0}), ("cdem", {"volts": 1400}),
                       ("degas", {"minutes": 1}), ("ionizer", {"ee": 70}),
                       ("storage", {"sp": 0.1}), ("tuning", {"di": 100}),
                       ("terminal", {"command": "NF?"}), ("release", {})):
        r = ai.post("/rga/api/" + path, json=body)
        assert _gated(r) and "signed-in people" in r.json()["detail"], path
    r = ai.post("/rga/api/filament", json={"ma": 1.0, "override": {"reason": "I am sure, really"}})
    assert _gated(r)
    assert not _gated(ai.post("/rga/api/filament-stop", json={}))
    assert rga.state()["connected"]


def test_people_meet_the_interlock_and_may_override(panel):
    app, key, rga, tmp = panel
    person = TestClient(app)
    person.post("/instrument/api/signup", json={"name": "Ada Lovelace", "email": "ada@example.org",
                                                "phone": "2035550100", "password": PW,
                                                "operator_key": key})
    r = person.post("/rga/api/filament", json={"ma": 1.0})
    assert r.status_code == 409 and r.json()["interlock"]["limit_torr"] == 1e-4
    r = person.post("/rga/api/filament", json={"ma": 1.0, "override": {"reason": "short"}})
    assert r.status_code == 409
    r = person.post("/rga/api/filament", json={"ma": 1.0,
                                               "override": {"reason": "sim test of the override"}})
    assert r.status_code == 200, r.text
    s = r.json()
    assert s["filament"]["on"]
    assert s["interlock"]["sessions"]["filament"]["override"]["person"] == "Ada Lovelace"
    ev = [e for e in rga.events if e["kind"] == "interlock-override"]
    assert ev and ev[0]["person"] == "Ada Lovelace" and ev[0]["reason"] == "sim test of the override"
    # A forged person header from a client that is not signed in does not count.
    stranger = TestClient(app)
    r = stranger.post("/rga/api/cdem", json={"volts": 1400, "override": {"reason": "forged attempt"}},
                      headers={"X-Xsphere-Person": json.dumps("a")})
    assert r.status_code == 403
    assert person.post("/rga/api/filament-stop", json={}).json()["filament"]["on"] is False
