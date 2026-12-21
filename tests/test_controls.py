"""The controls lock (xsphere_daq/controls.py): one holder at a time."""
import json
import os
from datetime import datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from xsphere_daq import controls as cm

KEY = "operator-key-for-tests"


class Clock:
    def __init__(self):
        self.t = 1_000_000.0

    def __call__(self):
        return self.t


def _ctl(tmp_path, clock=None):
    return cm.Controls(is_operator=lambda k: k == KEY, token=cm.token_for(KEY),
                       log_dir=str(tmp_path), clock=clock or Clock())


def _log(tmp_path, clock):
    day = datetime.fromtimestamp(clock.t).strftime("%Y-%m-%d")
    with open(tmp_path / f"{day}.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def test_what_counts_as_a_control():
    c = cm.classify
    assert c("POST", "/wfg/api/laser/current") == "control"
    assert c("POST", "/experiment/api/burst") == "control"
    assert c("POST", "/cameras/cam/zelux-32943/roi") == "control"
    assert c("POST", "/rigol2/api/ch/1/set") == "control"
    assert c("POST", "/laserpower/waveplate/api/move") == "control"
    # Stops the AI may always send, so nothing it started is left running.
    for p in ("/tiptilt/api/stop", "/wfg/api/laser/unmodulate", "/scope/api/daq-stop",
              "/cameras/cam/x/record/stop", "/laserpower/waveplate/api/stop",
              "/chopper/api/stop", "/acquire/api/stop"):
        assert c("POST", p) == "safe", p
    # Not controls: reads, notes, slow control, K-Cubes, stills for the record.
    assert c("GET", "/wfg/api/laser/state") == ""
    assert c("POST", "/experiment/api/journal") == ""
    assert c("POST", "/experiment/api/stop") == ""
    assert c("POST", "/slow/api/anything") == ""
    assert c("POST", "/kcube/api/x") == ""
    assert c("POST", "/cameras/cam/x/snapshot/save") == ""
    assert c("POST", "/controls/api/take") == ""
    # /laser/ is the old laser page, not a prefix of /laserpower/.
    assert c("POST", "/laser/api/current") == "control"


def test_one_holder_at_a_time(tmp_path):
    c = _ctl(tmp_path)
    assert c.decide("ai", "control") == (True, "")
    c.take("size the video, record, laser off")
    ok, why = c.decide("ai", "control")
    assert not ok and "operator has the controls" in why and "size the video" in why
    assert c.decide("ai", "safe")[0]
    assert c.decide("operator", "control")[0]
    with pytest.raises(cm.Refused):
        c.resume()                            # the AI cannot take them back
    c.give_back()
    # Returning means resume (the operator, 11-26 02:59): no held state.
    assert c.holder == "ai" and c.decide("ai", "control")[0] and c.ai_gate()[0]
    ev = c.events()["events"]
    assert [e["kind"] for e in ev] == ["take", "return"] and ev[-1]["to"] == "ai"
    assert c.state()["note"] == ""


def test_the_first_design_held_the_ai_until_it_resumed(tmp_path):
    c = cm.Controls(is_operator=lambda k: k == KEY, log_dir=str(tmp_path), clock=Clock(),
                    resume_on_return=False)
    c.take()
    c.give_back()
    ok, why = c.decide("ai", "control")
    assert not ok and "resume" in why and not c.ai_gate()[0]
    c.resume("looked at the new crop")
    assert c.decide("ai", "control")[0]
    assert [e["kind"] for e in c.events()["events"]] == ["take", "return", "resume"]


def test_idle_return_warning_and_lock(tmp_path):
    clk = Clock()
    c = _ctl(tmp_path, clk)
    c.take()
    clk.t += 24 * 60
    c.tick()
    assert [e["kind"] for e in c.events()["events"]] == ["take"]
    clk.t += 60
    c.tick()
    assert c.events()["events"][-1]["kind"] == "warning"
    c.record("operator", "POST", "/lens/api/step", "", b"{}", 200)   # activity
    clk.t += 29 * 60
    c.tick()
    assert c.holder == "operator"
    clk.t += 61
    c.tick()
    assert c.holder == "ai" and c.returned_how == "idle"
    assert c.events()["events"][-1]["by"] == "panel"
    c.take()
    c.set_lock(True)
    clk.t += 5 * 3600
    c.tick()
    s = c.state()
    assert s["holder"] == "operator" and s["locked"] and s["idle_left_s"] is None
    c.set_lock(False)
    assert c.state()["idle_left_s"] == 30 * 60
    c.give_back()
    with pytest.raises(cm.Refused):
        c.set_lock(True)                      # only the holder locks them


def test_the_log_keeps_what_matters_and_counts_repeats(tmp_path):
    clk = Clock()
    c = _ctl(tmp_path, clk)
    c.record("ai", "POST", "/lens/api/move", "", b"", 200)        # AI holding: not kept
    c.take("chirp by hand")
    for _ in range(5):
        c.record("operator", "POST", "/scope/api/capture", "", b"{}", 200)
        clk.t += 0.5
    clk.t += 5
    c.tick()
    c.record("ai", "POST", "/lens/api/move", "", b'{"mm": 1}', 409, refused=True)
    c.record("ai", "POST", "/tiptilt/api/stop", "", b"", 200, "safe")
    lines = _log(tmp_path, clk)
    assert [x["kind"] for x in lines] == ["take", "action", "repeat", "refused", "ai-stop"]
    assert lines[2]["n"] == 4 and lines[1]["path"] == "/scope/api/capture"
    assert lines[0]["note"] == "chirp by hand" and "time" in lines[0]


def test_a_restart_keeps_the_holder(tmp_path):
    c = _ctl(tmp_path)
    c.take("pump-down")
    c2 = _ctl(tmp_path)
    assert c2.holder == "operator" and c2.note == "pump-down"
    assert c2.events()["events"][-1]["kind"] == "restart"
    c2.give_back()
    c3 = _ctl(tmp_path)
    assert c3.holder == "ai" and c3.ai_may_write()
    # A state saved under the first design ("returned") loads as the AI's.
    with open(tmp_path / "state.json", "w", encoding="utf-8") as f:
        json.dump({"holder": "returned", "since": 1.0}, f)
    assert _ctl(tmp_path).holder == "ai"


def test_no_data_root_no_files(tmp_path):
    c = cm.Controls(is_operator=lambda k: k == KEY, log_dir=None, clock=Clock())
    c.take()
    c.give_back()
    assert c.holder == "ai" and not os.listdir(tmp_path)


def _http(c):
    root = FastAPI()
    lens = FastAPI()

    @lens.post("/api/move")
    def move():
        return {"moved": True}

    @lens.post("/api/stop")
    def stop():
        return {"stopped": True}

    @lens.get("/api/state")
    def state():
        return {"ok": True}

    root.mount("/lens", lens)
    root.mount("/controls", cm.create_app(c))
    root.add_middleware(cm.ControlsMiddleware, controls=c)
    return root


def test_the_lock_over_http(tmp_path):
    c = _ctl(tmp_path)
    app = _http(c)
    ai, op = TestClient(app), TestClient(app)
    assert ai.post("/lens/api/move").json() == {"moved": True}
    assert op.post("/controls/api/take").status_code == 401        # no key
    r = op.post("/controls/api/take", headers={"X-Operator-Key": KEY},
                json={"note": "size the video"})
    assert r.status_code == 200 and r.json()["holder"] == "operator"
    assert op.cookies.get(cm.COOKIE) == cm.token_for(KEY)           # derived, not the key
    r = ai.post("/lens/api/move", json={"mm": 2})
    assert r.status_code == 409 and cm.is_controls_refusal(409, r.json())
    assert "size the video" in r.json()["detail"]
    assert ai.get("/lens/api/state").status_code == 200            # reads stay open
    assert ai.post("/lens/api/stop").json() == {"stopped": True}   # stops pass
    assert op.post("/lens/api/move").json() == {"moved": True}     # the cookie alone
    assert op.get("/controls/api/state").json()["you"] == "operator"
    assert ai.get("/controls/api/state").json()["you"] == "ai"
    assert ai.post("/controls/api/return").status_code == 401
    assert ai.post("/controls/api/lock", json={"on": True}).status_code == 401
    assert ai.post("/controls/api/resume").status_code == 409
    assert ai.get("/controls/api/wait?timeout=0").json()["ai_may_write"] is False
    assert op.post("/controls/api/lock", json={"on": True}).json()["locked"] is True
    assert op.post("/controls/api/return").json()["holder"] == "ai"   # return = resume
    assert ai.post("/lens/api/move").status_code == 200
    assert ai.get("/controls/api/wait?timeout=0").json()["ai_may_write"] is True
    assert ai.post("/controls/api/resume", json={"note": "ok"}).json()["holder"] == "ai"
    ev = ai.get("/controls/api/events?after=0").json()["events"]
    kinds = [e["kind"] for e in ev]
    assert kinds[0] == "take" and "refused" in kinds and "ai-stop" in kinds
    assert "action" in kinds and kinds[-1] == "return"
    log = ai.get("/controls/api/log", params={
        "day": datetime.fromtimestamp(c._clock()).strftime("%Y-%m-%d")}).json()
    assert len(log["entries"]) >= len(kinds)


def test_watch_lines_say_what_to_do():
    take = cm._line({"t": 0, "kind": "take", "text": "the operator took the controls"})
    assert "CONTROLS TAKEN" in take and "document" in take and "ask them" in take
    ret = cm._line({"t": 0, "kind": "return", "text": "returned", "to": "ai"})
    assert "CONTROLS RETURNED" in ret and "no need to ask" in ret and "log" in ret
    held = cm._line({"t": 0, "kind": "return", "text": "returned", "to": "returned"})
    assert "/controls/api/resume" in held
    act = cm._line({"t": 0, "kind": "action", "method": "POST",
                    "path": "/wfg/api/laser/off", "status": 200, "repeats": 2})
    assert "operator: POST /wfg/api/laser/off -> 200 (x3)" in act


def test_the_panel_carries_the_lock(tmp_path):
    from xsphere_daq import bench as benchmod
    from xsphere_daq.panel import create_panel
    app = create_panel({}, rigol="off", scope="off", slow="sim", runs_dir=str(tmp_path))
    exp = [r for r in app.routes if getattr(r, "path", None) == "/experiment"][0].app
    with open(exp.state.operator_key_file, encoding="utf-8") as f:
        key = f.read().strip()
    op, ai = TestClient(app), TestClient(app)
    assert ai.get("/controls/api/state").json()["holder"] == "ai"
    assert op.post("/controls/api/take", headers={"X-Operator-Key": key},
                   json={"note": "t"}).status_code == 200
    r = ai.post("/wfg/api/laser/current", json={"amps": 1.0})
    assert r.status_code == 409 and r.json()["controls"]["holder"] == "operator"
    with pytest.raises(benchmod.NotArmed, match="operator has the controls"):
        exp.state.bench._check_ai_burst(1.0)  # in-process AI bursts and run lists too
    assert os.path.isdir(tmp_path / "controls")        # beside the sim panel's runs
    page = op.get("/").text
    assert "data-controls" in page and "static/controls.js" in page
    assert op.get("/static/controls.js").status_code == 200
    assert "data-controls-standalone" in op.get("/static/dashboard.html").text
    op.post("/controls/api/return")
    assert exp.state.bench.controls_gate()[0]            # back to the AI at once
