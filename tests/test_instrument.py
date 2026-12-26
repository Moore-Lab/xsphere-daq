"""Instrument On/Off, accounts, the AI's tick boxes (instrument.py, 2026-12-20)."""
import base64
import hashlib
import hmac
import json
import os
import time

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import accounts as accountsmod
from xsphere_daq import instrument as instmod
from xsphere_daq import notify as notifymod

PW = "correct horse"


def _accounts(tmp_path, **kw):
    return accountsmod.Accounts(str(tmp_path), **kw)


def _instrument(tmp_path, sent=None, **kw):
    acc = _accounts(tmp_path)
    mailer = notifymod.Mailer(str(tmp_path),
                              sender=(lambda cfg, msg: sent.append(msg)) if sent is not None else None)
    inst = instmod.Instrument(str(tmp_path), acc, log_dir=str(tmp_path / "log"), mailer=mailer, **kw)
    return inst, acc


def _mail_config(tmp_path):
    (tmp_path / "notify.json").write_text(json.dumps(
        {"smtp_host": "smtp.example.org", "from": "rig <rig@example.org>",
         "panel_url": "http://daq:8000/instrument/"}), encoding="utf-8")


# ----------------------------------------------------------------- accounts --
def test_accounts_sign_up_in_and_out(tmp_path):
    acc = _accounts(tmp_path)
    a = acc.sign_up("Ada Lovelace", "ada@example.org", "+1 (203) 555-0100", PW)
    assert a["phone"] == "+12035550100" and "password" not in a
    with pytest.raises(accountsmod.AccountError, match="already an account"):
        acc.sign_up("Ada Again", "ADA@example.org", "2035550101", PW)
    with pytest.raises(accountsmod.AccountError, match="at least 8"):
        acc.sign_up("Bob", "bob@example.org", "2035550102", "short")
    with pytest.raises(accountsmod.AccountError, match="do not match"):
        acc.sign_in("ada@example.org", "wrong password")
    token, me = acc.sign_in("Ada@Example.org", PW, "10.0.0.5", "test")
    assert acc.person(token)["id"] == a["id"] == me["id"]
    # Only the token's hash is kept: the file cannot be replayed as a cookie.
    raw = (tmp_path / "sessions.json").read_text(encoding="utf-8")
    assert token not in raw and hashlib.sha256(token.encode()).hexdigest() in raw
    assert "scrypt$" in (tmp_path / "accounts.json").read_text(encoding="utf-8")
    # A restart keeps both.
    again = _accounts(tmp_path)
    assert again.person(token)["name"] == "Ada Lovelace"
    ended = []
    again.on_last_sign_out = lambda person, how: ended.append((person["name"], how))
    assert again.sign_out(token)["name"] == "Ada Lovelace"
    assert again.person(token) is None and ended == [("Ada Lovelace", "signed out")]


def test_sign_in_throttling(tmp_path):
    t = [1000.0]
    acc = _accounts(tmp_path, clock=lambda: t[0])
    acc.sign_up("Ada", "ada@example.org", "2035550100", PW)
    for _ in range(accountsmod.MAX_FAILS):
        with pytest.raises(accountsmod.AccountError, match="do not match"):
            acc.sign_in("ada@example.org", "nope", "10.0.0.9")
    with pytest.raises(accountsmod.AccountError, match="too many"):
        acc.sign_in("ada@example.org", PW, "10.0.0.9")    # even the right one, for now
    t[0] += accountsmod.LOCKOUT_S + 1
    assert acc.sign_in("ada@example.org", PW, "10.0.0.9")[1]["name"] == "Ada"


# ------------------------------------------------------------- the gate ----
def test_which_boxes_a_write_needs():
    g = instmod.groups_for
    assert g("GET", "/wfg/api/state") == []
    assert g("POST", "/experiment/api/burst") == ["nebulizer"]
    assert g("POST", "/rigol/api/apply") == ["nebulizer"]
    assert g("POST", "/wfg/api/laser/current") == ["laser"]
    assert g("POST", "/wfg/api/laser/off") == []                  # offs always pass
    assert g("POST", "/wfg/api/laser/unmodulate") == []
    assert g("POST", "/wfg/api/apply", b'{"channel": 1}') == ["laser"]
    assert g("POST", "/wfg/api/apply", b'{"channel": 2}') == ["tiptilt"]
    assert g("POST", "/wfg/api/apply", b"{}") == ["laser", "tiptilt"]
    assert g("POST", "/wfg/api/preview", b'{"channel": 1}') == []   # computes only
    assert g("POST", "/awgnoise/api/upload", b'{"target": "dg822:1"}') == ["awgnoise", "tiptilt"]
    assert g("POST", "/awgnoise/api/upload", b'{"target": "dg1022z:1"}') == ["awgnoise", "laser"]
    assert g("POST", "/awgnoise/api/build", b"{}") == []
    assert g("POST", "/laserpower/api/ir") == ["waveplate"]
    assert g("POST", "/piezo/api/set") == ["tiptilt"]
    assert g("POST", "/lens/api/move") == ["lens"]
    assert g("POST", "/acquire/api/start") == ["cameras"]
    assert g("POST", "/acquire/api/stop") == []
    assert g("POST", "/slow/api/set") == [instmod.OPERATOR_ONLY]
    assert g("POST", "/experiment/api/journal") == []


def test_on_off_and_ticks(tmp_path):
    inst, acc = _instrument(tmp_path)
    assert not inst.on
    ok, why = inst.ai_may("laser")
    assert not ok and "OFF" in why
    with pytest.raises(PermissionError):
        inst.turn_on(None)
    a = acc.sign_up("Ada", "ada@example.org", "2035550100", PW)
    token, _ = acc.sign_in("ada@example.org", PW)
    inst.turn_on(a)
    assert inst.ai_may("laser") == (True, "")
    assert not inst.ai_may("tiptilt")[0]                          # unticked by default
    inst.set_permissions({"daq": {"tiptilt": True, "laser": False}}, by="Ada")
    assert inst.ai_may("tiptilt")[0] and "not ticked" in inst.ai_may("laser")[1]
    with pytest.raises(ValueError, match="no daq box"):
        inst.set_permissions({"daq": {"warp_drive": True}}, by="Ada")
    ok, why, need = inst.gate("POST", "/slow/api/set", b"{}")
    assert not ok and "signed-in people" in why
    # A restart keeps it on while someone is still signed in...
    inst2, acc2 = _instrument(tmp_path)
    assert inst2.on and inst2.state()["permissions"]["daq"]["tiptilt"]
    # ...and the last sign-out turns it off.
    acc2.sign_out(token)
    assert not inst2.on and "last signed-in person" in inst2.state()["off_reason"]
    kinds = [json.loads(line)["kind"] for line in
             (tmp_path / "log").joinpath(time.strftime("%Y-%m-%d") + ".jsonl")
             .read_text(encoding="utf-8").splitlines()]
    assert kinds.count("on") == 1 and "ticks" in kinds and "off" in kinds


def test_on_without_anyone_signed_in_comes_up_off(tmp_path):
    inst, acc = _instrument(tmp_path)
    a = acc.sign_up("Ada", "ada@example.org", "2035550100", PW)
    token, _ = acc.sign_in("ada@example.org", PW)
    inst.turn_on(a)
    (tmp_path / "sessions.json").write_text('{"sessions": {}}', encoding="utf-8")
    inst2, _ = _instrument(tmp_path)
    assert not inst2.on and "nobody was signed in" in inst2.state()["off_reason"]


def test_the_grant_and_the_handoff_are_signed(tmp_path):
    inst, acc = _instrument(tmp_path)
    a = acc.sign_up("Ada", "ada@example.org", "2035550100", PW)
    acc.sign_in("ada@example.org", PW)
    inst.turn_on(a)
    secret = (tmp_path / instmod.SECRET_FILE).read_text(encoding="utf-8").strip().encode()
    g = inst.grant()
    assert g["on"] and g["by"] == "Ada" and g["slow"]["heaters"] and not g["slow"]["pneumatic"]
    assert instmod.verify(g, secret)
    forged = dict(g, slow=dict(g["slow"], pneumatic=True))
    assert not instmod.verify(forged, secret)
    assert "ada@example.org" not in json.dumps(g)                 # no emails or phones
    # The Pi's check, as the prompt describes it: canonical JSON without sig.
    body = {k: v for k, v in g.items() if k != "sig"}
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    assert hmac.new(secret, raw, hashlib.sha256).hexdigest() == g["sig"]
    tok = inst.handoff_token(a)
    p, m = tok.split(".")
    pad = lambda s: s + "=" * (-len(s) % 4)                       # noqa: E731
    raw = base64.urlsafe_b64decode(pad(p))
    assert hmac.compare_digest(hmac.new(secret, raw, hashlib.sha256).digest(),
                               base64.urlsafe_b64decode(pad(m)))
    claims = json.loads(raw)
    assert claims["name"] == "Ada" and claims["aud"] == "xsphere-slow-control"
    assert claims["exp"] - claims["iat"] == instmod.HANDOFF_VALID_S


def test_status_emails(tmp_path):
    sent = []
    inst, acc = _instrument(tmp_path, sent=sent)
    a = acc.sign_up("Ada", "ada@example.org", "2035550100", PW)
    acc.sign_in("ada@example.org", PW)
    res = inst.send_status("status")
    assert not res["sent"] and "not set up" in res["why"]          # no notify.json yet
    _mail_config(tmp_path)
    inst.conditions = lambda: {"slow": {"ok": True, "signals": {
        "p_chamber_setra4": {"value": 1012.3, "freshness": "fresh"},
        "t_cube_bottom_cal": {"value": 167.25, "freshness": "fresh"}}},
        "readiness": {"summary": "READY"}}
    inst.report_extra = lambda: {"controls": {"holder": "ai"},
                                 "nebulized": {"bursts": 3, "used_s": 9, "budget_s": 8640}}
    inst.turn_on(a)
    deadline = time.time() + 5
    while not sent and time.time() < deadline:
        time.sleep(0.02)
    assert sent and sent[0]["To"] == "ada@example.org" and "Instrument ON" in sent[0]["Subject"]
    body = sent[0].get_content()
    for want in ("The instrument is ON", "1012.3 mbar", "167.25 K", "Nebulizer bursts",
                 "3 burst(s)", "held by ai", "http://daq:8000/instrument/"):
        assert want in body, want
    # 12 h later the tick sends the status.
    sent.clear()
    inst._s["last_status"] -= 12 * 3600 + 1
    inst.tick()
    assert sent and "status" in sent[0]["Subject"]
    sent.clear()
    inst.tick()
    assert not sent                                                # not again until the next 12 h


# ---------------------------------------------------------------- the panel --
@pytest.fixture
def panel(tmp_path):
    from xsphere_daq.panel import create_panel
    app = create_panel({}, rigol="off", scope="off", slow="sim", runs_dir=str(tmp_path / "runs"),
                       instrument=str(tmp_path / "acct"))
    exp = [r for r in app.routes if getattr(r, "path", None) == "/experiment"][0].app
    with open(exp.state.operator_key_file, encoding="utf-8") as f:
        key = f.read().strip()
    return app, exp, key


def _refused_by_instrument(r) -> bool:
    return r.status_code == 403 and "instrument" in r.json()


def test_the_panel_gates_the_ai(panel):
    app, exp, key = panel
    person, ai = TestClient(app), TestClient(app)
    bench = exp.state.bench
    # Off: the AI may change nothing, and the old arm is gone.
    r = ai.post("/wfg/api/laser/current", json={"amps": 1.0})
    assert _refused_by_instrument(r) and "OFF" in r.json()["detail"]
    assert not _refused_by_instrument(ai.post("/wfg/api/laser/off"))   # offs pass
    assert not bench.arming()["armed"] and bench.arming()["mode"] == "instrument"
    assert ai.post("/experiment/api/access", json={"on": True},
                   headers={"X-Operator-Key": key}).status_code == 409
    # Making an account takes the operator key, every time.
    form = {"name": "Ada Lovelace", "email": "ada@example.org", "phone": "2035550100",
            "password": PW}
    assert person.post("/instrument/api/signup", json=form).status_code == 401
    r = person.post("/instrument/api/signup", json=dict(form, operator_key=key))
    assert r.status_code == 200 and accountsmod.COOKIE in person.cookies
    # A signed-in browser is the operator: its writes are never the AI's.
    assert not _refused_by_instrument(person.post("/wfg/api/laser/current", json={"amps": 1.0}))
    assert person.post("/controls/api/take", json={"note": "t"}).status_code == 200
    person.post("/controls/api/return")
    # A second account still needs the real key, even from a signed-in browser.
    assert person.post("/instrument/api/signup", json=dict(
        form, email="bob@example.org", name="Bob")).status_code == 401
    # The AI cannot turn it on or change the ticks.
    assert ai.post("/instrument/api/on").status_code == 401
    assert ai.post("/instrument/api/permissions",
                   json={"permissions": {"daq": {"lens": True}}}).status_code == 401
    # On: the ticked boxes open, the unticked stay shut.
    assert person.post("/instrument/api/on").json()["on"]
    assert not _refused_by_instrument(ai.post("/wfg/api/laser/current", json={"amps": 1.0}))
    r = ai.post("/lens/api/move", json={"mm": 0.1})
    assert _refused_by_instrument(r) and "not ticked" in r.json()["detail"]
    assert bench.arming()["armed"] and bench.arming()["indefinite"]
    assert bench.arming()["budget_s"] == pytest.approx(0.10 * 24 * 3600)
    assert bench.arming()["by"] == "Ada Lovelace"
    # Dashboard slow-control writes are for people only.
    r = ai.post("/slow/api/set", json={"id": "valve_cryostat", "value": True})
    assert _refused_by_instrument(r) and "aicontrol" in r.json()["detail"]
    assert not _refused_by_instrument(person.post("/slow/api/set", json={"id": "nope", "value": 1}))
    # Untick the nebulizer: bursts stop at once.
    person.post("/instrument/api/permissions", json={"permissions": {"daq": {"nebulizer": False}}})
    assert not bench.arming()["armed"] and "not ticked" in bench.arming()["why_not"]
    # The grant verifies with the secret beside the accounts.
    g = ai.get("/instrument/api/grant").json()
    secret = open(os.path.join(app.state.instrument.folder, instmod.SECRET_FILE),
                  encoding="utf-8").read().strip().encode()
    assert instmod.verify(g, secret) and g["on"]
    # A hand-over approves the AI's run lists only while the instrument is on.
    assert exp.state.runner.handover_gate()[0]
    app.state.instrument.turn_off("test")
    assert not exp.state.runner.handover_gate()[0]
    person.post("/instrument/api/on")
    # The status text renders from the sim cryostat.
    text = ai.get("/instrument/api/status-text").json()["text"]
    assert "The instrument is ON" in text and "Chamber (Setra #4)" in text
    # Private details only to people signed in.
    assert "people" not in ai.get("/instrument/api/state").json()
    assert person.get("/instrument/api/state").json()["people"][0]["email"] == "ada@example.org"
    # The last sign-out turns it off, and the AI is shut out again.
    person.post("/instrument/api/signout")
    assert not app.state.instrument.on
    assert _refused_by_instrument(ai.post("/wfg/api/laser/current", json={"amps": 1.0}))
    # The page is served.
    assert "Instrument" in ai.get("/instrument/").text
    assert ai.get("/instrument/static/instrument.js").status_code == 200


def test_the_handoff_only_returns_to_slow_control(panel):
    app, exp, key = panel
    person = TestClient(app)
    r = person.get("/instrument/handoff", params={"to": "http://evil.example/"},
                   follow_redirects=False)
    assert r.status_code == 400
    r = person.get("/instrument/handoff", params={"to": "http://xbox-pi:8088/control"},
                   follow_redirects=False)
    assert r.status_code == 303 and "handoff=" in r.headers["location"]   # sign in first
    person.post("/instrument/api/signup", json={"name": "Ada", "email": "ada@example.org",
                                                "phone": "2035550100", "password": PW,
                                                "operator_key": key})
    r = person.get("/instrument/handoff", params={"to": "http://xbox-pi:8088/control"},
                   follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"].startswith("http://xbox-pi:8088/control?xsphere_token=")


def test_a_test_panel_keeps_the_old_rules(tmp_path):
    from xsphere_daq.panel import create_panel
    app = create_panel({}, rigol="off", scope="off", slow="sim", runs_dir=str(tmp_path))
    assert app.state.instrument is None
    r = TestClient(app).post("/wfg/api/laser/current", json={"amps": 1.0})
    assert not _refused_by_instrument(r)


def test_email_setup_writes_gmail_settings_and_sends_a_test(tmp_path):
    sent, said = [], []
    asks = iter(["", ])                       # test goes to the rig address

    def sender(cfg, msg):
        sent.append((cfg, msg))

    rc = notifymod.setup(str(tmp_path), address="rig@example.com",
                         password="abcd efgh ijkl mnop", ask=lambda q: next(asks),
                         out=said.append, sender=sender)
    assert rc == 0
    cfg = json.loads((tmp_path / "notify.json").read_text())
    assert cfg["smtp_host"] == "smtp.gmail.com" and cfg["smtp_port"] == 587
    assert cfg["password"] == "abcdefghijklmnop"          # Google's spaces dropped
    assert cfg["from"] == "xsphere rig <rig@example.com>"
    assert sent[0][1]["To"] == "rig@example.com"
    assert notifymod.Mailer(str(tmp_path)).status()["configured"]
    assert not any("abcd" in s for s in said)             # the password is never printed

    # an existing file is kept unless the person says to replace it
    rc = notifymod.setup(str(tmp_path), address="other@example.com", password="x",
                         ask=lambda q: "n", out=said.append, sender=sender)
    assert rc == 1
    assert json.loads((tmp_path / "notify.json").read_text())["username"] == "rig@example.com"

    def refuses(cfg, msg):
        raise RuntimeError("(535, b'5.7.8 Username and Password not accepted')")

    said.clear()
    rc = notifymod.setup(str(tmp_path), address="rig@example.com", password="wrong",
                         to="me@example.com", overwrite=True, out=said.append,
                         sender=refuses)
    assert rc == 1 and any("app password" in s for s in said)


def test_email_through_an_apps_script(tmp_path, monkeypatch):
    sent, said = [], []
    url = "https://script.google.com/macros/s/AKfyc-test/exec"
    rc = notifymod.setup_google(str(tmp_path), url=url, to="me@example.com",
                                out=said.append, sender=lambda c, m: sent.append((c, m)))
    assert rc == 0
    cfg = json.loads((tmp_path / "notify.json").read_text())
    script = (tmp_path / "rig_mailer.gs").read_text()
    assert cfg["apps_script_url"] == url and len(cfg["secret"]) >= 32
    assert f"const SECRET = '{cfg['secret']}'" in script
    st = notifymod.Mailer(str(tmp_path)).status()
    assert st["configured"] and st["via"] == "apps_script"
    assert sent[0][1]["To"] == "me@example.com"

    # running it again keeps the secret of the script already pasted into Google
    rc = notifymod.setup_google(str(tmp_path), url=url, to="me@example.com", overwrite=True,
                                out=said.append, sender=lambda c, m: None)
    assert json.loads((tmp_path / "notify.json").read_text())["secret"] == cfg["secret"]
    # a URL that is not a web app's is refused
    assert notifymod.setup_google(str(tmp_path), url="https://script.google.com/home",
                                  to="me@example.com", overwrite=True, out=said.append) == 1

    # the real sender: what it posts, and what it makes of Google's answers
    posted, answers = [], iter([b'{"ok": true, "quota_left": 99}',
                                b'{"ok": false, "why": "wrong secret"}',
                                b"<html>sign in</html>"])

    class Resp:
        def __init__(self, raw): self.raw = raw
        def read(self): return self.raw
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def fake_urlopen(req, timeout=None):
        posted.append((req.full_url, json.loads(req.data)))
        return Resp(next(answers))

    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    m = notifymod.Mailer(str(tmp_path))
    assert m.send(["a@example.com", "b@example.com"], "subj", "body")["sent"]
    assert posted[0][0] == url
    assert posted[0][1] == {"secret": cfg["secret"], "to": ["a@example.com", "b@example.com"],
                            "subject": "subj", "body": "body\n", "name": "xsphere rig"}
    r = m.send(["a@example.com"], "s", "b")
    assert not r["sent"] and "wrong secret" in r["why"]
    r = m.send(["a@example.com"], "s", "b")
    assert not r["sent"] and "/exec" in r["why"]
