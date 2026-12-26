"""The laser table's netlist, the optics model, its live comparison and the /optics app (xsphere_daq/optics).

The reading, drawing and physics are optics-suite's (opticnet) and are tested there. Pins here:
- the rig's netlist passes opticnet's checks, light reaches every part, and params.json only names parts that are in it;
- the model gives back what the rig measured in December: the pick-off against the waveplate, the light against the
  current, the readout with an empty trap, and how far the IR pushed droplets of four sizes;
- the droplet answers a drive at its own frequency, and the traces and the sweep agree;
- the live comparison says plainly when a QPD sees nothing, and finds the waveplate's angle from its log after a
  power-up; one instrument failing never stops the rest;
- the API refuses settings outside the rig's range; the page only posts to the model.
"""
import json
import os
import re

import numpy as np
import pytest
from fastapi.testclient import TestClient

from xsphere_daq.optics import PAGE, RIG, OpticsModel  # puts optics-suite on the path
from xsphere_daq.optics.live import Live, angle_from_log
from xsphere_daq.optics.model import liquid_xenon_index
from xsphere_daq.optics.web import PRESETS, create_app

from opticnet import physics
from opticnet.cli import main as opticnet


@pytest.fixture(scope="module")
def m():
    return OpticsModel()


# ---------------------------------------------------------------- the netlist
def test_opticnet_accepts_the_netlist(capsys):
    """Its checks (every beam legal, every end terminated, the drawing agrees with the netlist) find nothing."""
    assert opticnet(["check", os.path.join(RIG, "xsphere.opro"), "--strict"]) == 0, capsys.readouterr().out


def test_light_reaches_every_part(m):
    b = m.light(.5, 1.0, .1, .1)
    assert {f.cls for f in b.findings} <= {"sim.responsivity"}          # the green QPD's A/W is not on the sheet; no volts come from it
    assert len(m.net.sheet.components) == 30
    assert all(v.power_w > 0 and not v.why for beam in b.beams.values() for v in beam.values())
    assert all(set(b.beams[e.key]) == set(e.colours) for e in m.net.edges)
    shared = [e for e in m.net.edges if e.colours == (1064, 532)]
    assert shared[0].src_ref == "DC1" and shared[-1].dst_ref == "DC2"
    assert {c.props["known"] for c in m.net.sheet.components} == {"log", "netlist", "assumed"}


def test_open_questions_come_out_of_the_comments(m):
    c = {c["ref"]: c for c in m.layout()["components"]}
    assert c["L1"]["ask"] == ["f", "is this the lens on the Z stage"] and c["L1"]["note"] == ""
    assert c["PK1"]["note"].startswith("after TT1") and c["PK1"]["ask"] == ["part and ratio"]


def test_params_only_name_parts_of_the_netlist(m):
    assert set(m.p["electronics"]) <= {c.ref for c in m.net.sheet.components}


# ---------------------------------------------------------------- the model against the rig
@pytest.mark.parametrize("deg, volts", [(61, 1.90), (65, 2.10), (69, 2.57), (73, 3.50), (74, 3.83), (75, 4.17)])
def test_pickoff_against_the_waveplate(m, deg, volts):
    assert m.solve({"laser_a": 2, "plate_deg": deg, "drop_um": 0})["pickoff"]["A_v"] == pytest.approx(volts, abs=.07)


def test_light_at_two_amps_and_at_one(m):
    r = m.solve({"laser_a": 2, "plate_deg": 75, "drop_um": 0})
    assert r["ir_mw"] == pytest.approx(100) and r["green_mw"] == pytest.approx(4)
    assert r["readout"]["F_v"] == pytest.approx(2.65) and r["readout"]["x"] == pytest.approx(0, abs=1e-9)
    assert m.solve({"laser_a": 2, "plate_deg": 65, "drop_um": 0})["ir_mw"] == pytest.approx(50, abs=2)
    low = m.solve({"laser_a": 1, "plate_deg": 75, "drop_um": 0})
    assert low["green_mw"] == 0 and 10 < low["ir_mw"] < 14


@pytest.mark.parametrize("d, um", [(45, 18.7), (60, 12.6), (80, 5.4), (95, 2.6)])
def test_push_moves_droplets_as_far_as_measured_at_50_mw(m, d, um):
    """12-04, waveplate 65 deg: the push per volt of pick-off times the volts at 2 A."""
    z = m.solve({"laser_a": 2, "plate_deg": 65, "drop_um": d})["push"]["move_um"]["z"]
    assert z == pytest.approx(um, rel=.15)


def test_xenon_and_its_ripple():
    n = liquid_xenon_index()
    assert n == pytest.approx(1.374, abs=.001)
    assert physics.ripple_um(n, 1.064) == pytest.approx(.273, abs=.005)      # theory against the measured spacing


def test_no_power_is_made_on_the_way(m):
    r = m.solve({"laser_a": 2, "plate_deg": 75, "drop_um": 65})
    for c in m.net.sheet.components:
        for col in ("1064", "532"):
            into = sum(r["beams"][str(e)].get(col, 0) for e in m.net.edges if e.dst_ref == c.ref)
            out = sum(r["beams"][str(e)].get(col, 0) for e in m.net.edges if e.src_ref == c.ref)
            if c.type != "laser":
                assert out <= into * (1 + 1e-9), (c.ref, col)
    trap = str(m.at_trap)
    assert r["beams"][trap]["1064"] == pytest.approx(r["ir_mw"]) and r["beams"][trap]["532"] == pytest.approx(r["green_mw"])


def test_closed_chopper_stops_the_ir_only(m):
    r = m.solve({"laser_a": 2, "chopper": "closed", "drop_um": 65})
    assert r["ir_mw"] == 0 and r["pickoff"]["A_v"] == 0 and r["push"]["along_pn"] == 0 and r["readout"]["F_v"] > 1


def test_shadow_shrinks_the_sum_and_follows_the_droplet(m):
    whole = 1 - np.exp(-2 * (65 / 2) ** 2 / 61 ** 2)
    assert physics.blocked(65, 61) == pytest.approx(whole, rel=.002)
    f = [m.solve({"laser_a": 2, "drop_um": d})["readout"]["passed"] for d in (0, 40, 65, 100)]
    assert f[0] == pytest.approx(1) and f == sorted(f, reverse=True)
    right = m.solve({"laser_a": 2, "drop_um": 65, "drop_x": 10})["readout"]
    assert right["x"] < -.01 and abs(right["y"]) < 1e-3       # the light left over is on the other side


def test_mirror_moves_the_ir_and_turns_the_push(m):
    r = m.solve({"laser_a": 2, "drop_um": 65, "tt_y": 64.4})
    assert r["ir_offset_um"] == pytest.approx([0, 12], abs=.1)
    assert r["push"]["y_pn"] > 1 and abs(r["push"]["x_pn"]) < 1e-9        # towards the beam
    assert r["pickoff"]["y"] - .1 == pytest.approx(30 * .00457, rel=.01)


# ---------------------------------------------------------------- in time
def test_traces_and_sweep_agree_and_peak_at_the_droplets_frequency(m):
    s = {"laser_a": 1.5, "drop_um": 65, "drive": "laser", "drive_amp": .1, "drive_hz": 11.09}
    z = np.array(m.traces(s, periods=1)["traces"]["z"])
    sw = m.sweep(s)
    f, a = np.array(sw["f_hz"]), np.array(sw["um"]["z"])
    first = 2 * abs(np.fft.rfft(z)[1]) / len(z)
    assert first == pytest.approx(np.interp(11.09, f, a), rel=.01)
    assert f[a.argmax()] == pytest.approx(11.09 * np.sqrt(1 - 1 / (2 * 2.59 ** 2)), rel=.05)
    assert z.mean() == pytest.approx(m.solve(dict(s, drive="none"))["push"]["move_um"]["z"], rel=.03)


def test_tilt_drive_shakes_its_own_axis(m):
    t = m.traces({"laser_a": 2, "drop_um": 65, "drive": "tt_y", "drive_amp": 60, "drive_hz": 128.8})["traces"]
    swing = {a: np.ptp(t[a]) for a in "xyz"}
    assert swing["y"] > .5 and swing["x"] < 1e-6 and np.ptp(t["H"]) > .02 and np.ptp(t["G"]) < 1e-3
    assert np.ptp(t["C"]) / t["A"][0] == pytest.approx(60 * .00457, rel=.01)


def test_chopped_light_is_on_half_the_time(m):
    t = m.traces({"laser_a": 2, "drop_um": 65, "drive": "chopper", "drive_hz": 20})["traces"]
    assert np.mean(np.array(t["ir_mw"]) > 0) == .5 and min(t["F"]) > 1


@pytest.mark.parametrize("bad, says", [
    ({"laser_a": 2.5}, "laser current"), ({"laser_a": "x"}, "not a number"), ({"drop_um": 5}, "from 20 to 140"),
    ({"drop_um": 200}, "outside"), ({"nonsense": 1}, "unknown setting"), ({"chopper": "half"}, "open or closed"),
    ({"drive": "laser", "laser_a": 1.8, "drive_amp": .5}, "leaves 0 to 2 A"),
    ({"drive": "tt_x", "tt_x": 10, "drive_amp": 60}, "leaves 0 to 75 V"), ({"plate_deg": float("nan")}, "outside"),
])
def test_settings_outside_the_rig_are_refused(m, bad, says):
    with pytest.raises(ValueError, match=says):
        m.solve(bad)


# ---------------------------------------------------------------- live
def rig(a=1.68, f=0.19, amps=1.3, homed=True, **over):
    """The six states as the panel's pages show them."""
    cube = lambda serial, s: {"serial": serial, "connected": True, "error": "",                      # noqa: E731
                              "reading": {"sum": s, "x_diff": -.26 * s, "y_diff": .1 * s, "t": 1000.0}}
    st = {
        "laser": {"available": True, "current_a": amps, "enabled": True, "modulation": {"on": False}},
        "waveplate": {"connected": True, "homed": homed, "position": 75.0 if homed else 0.0, "moving": False, "error": ""},
        "tiptilt": {"axes": {k: {"bias": v, "read": v, "drive": {"mode": "off", "amplitude": 0.0}}
                             for k, v in (("x", 32.4), ("y", 34.4), ("z", 32.2))}, "age_s": .5, "mdt": {"error": ""}},
        "kcubes": {"t": 1000.1, "cubes": [cube("69254645", a), cube("69254669", f)]},
        "chopper": {"connected": True, "running": False, "chop_hz": {"inner": 20.0}, "error": ""},
        "lens": {"connected": True, "homed": True, "z": {"z1": {"mm": .5}}, "error": ""}}
    st.update(over)
    return {k: (v if callable(v) else (lambda v=v: v)) for k, v in st.items()}


def texts(live, level):
    return " ".join(c["text"] for c in live.get()["checks"] if c["level"] == level)


def test_live_agrees_when_the_light_is_there(m):
    live = Live(m, rig())
    r = live.get()
    assert not texts(live, "bad") and not texts(live, "warn") and r["seen"] == {"1064": True, "532": True}
    assert r["measured"]["ir_mw"] == pytest.approx(r["expected"]["ir_mw"], rel=.02)
    assert r["readings"]["pickoff_qpd"]["x"] == pytest.approx(-.26)


def test_live_says_when_no_light_arrives(m):
    live = Live(m, rig(a=.0002, f=0.0))
    bad = texts(live, "bad")
    assert "No IR on the pick-off QPD" in bad and "No green on the readout QPD" in bad and "blocked" not in bad
    assert "cannot read whether the laser itself is on" in texts(live, "info")
    assert live.get()["seen"] == {"1064": False, "532": False}


def test_live_reads_a_droplet_from_missing_green(m):
    f = 2.65 * m.solve({"laser_a": 2, "drop_um": 65})["readout"]["passed"]
    assert "about 65 um" in texts(Live(m, rig(a=4.14, f=f, amps=2.0)), "info")


def test_live_finds_the_waveplate_after_a_power_up(m, tmp_path):
    lines = [{"action": "home", "time": "2026-11-25T00:07:57", "from_deg": 0.0},
             {"action": "move_to", "target_deg": 65.0, "from_deg": 0.0, "time": "2026-11-25T01:00:00"},
             {"action": "refused", "call": "move_by", "delta_deg": -2.0},
             {"action": "move_by", "delta_deg": 10.0, "from_deg": 65.0, "time": "2026-12-04T22:34:03"}]
    (tmp_path / "2026-11-25.jsonl").write_text("\n".join(map(json.dumps, lines)) + "\nnot json\n", encoding="utf-8")
    # powered up again: the counter starts at 0, and a move from there still adds up
    (tmp_path / "2026-12-22.jsonl").write_text(json.dumps(
        {"action": "move_by", "delta_deg": -5.0, "from_deg": 0.0, "time": "2026-12-22T12:00:00"}), encoding="utf-8")
    assert angle_from_log(str(tmp_path)) == {"deg": 70.0, "time": "2026-12-22T12:00:00"}
    live = Live(m, rig(homed=False), lambda: str(tmp_path))
    assert live.get()["expected"]["state"]["plate_deg"] == 70.0 and "not been homed" in texts(live, "warn")
    assert angle_from_log(str(tmp_path / "none")) is None and angle_from_log(None) is None


def test_one_instrument_failing_leaves_the_rest(m):
    def broken():
        raise OSError("port gone")
    live = Live(m, rig(tiptilt=broken, chopper={"error": "no chopper in this panel"}))
    assert "tip-tilt mirror cannot be read: OSError: port gone" in texts(live, "warn")
    assert "no chopper in this panel" in texts(live, "warn") and "pick-off QPD reads" in texts(live, "ok")
    assert Live(m, {}).get()["expected"]["ir_mw"] == 0                    # nothing at all: still an answer


def test_a_running_chopper_and_a_turned_mirror_are_said(m):
    tilt = {"axes": {k: {"read": v, "drive": {"mode": "off"}} for k, v in (("x", 32.4), ("y", 54.4), ("z", 32.2))}}
    live = Live(m, rig(a=.8, chopper={"connected": True, "running": True, "chop_hz": {"inner": 20.0}}, tiptilt=tilt))
    assert "running at 20 Hz" in texts(live, "info") and "Y +20.0 V" in texts(live, "warn")
    assert "pick-off QPD" not in texts(live, "bad") + texts(live, "ok")


# ---------------------------------------------------------------- the app
@pytest.fixture(scope="module")
def client(m):
    return TestClient(create_app(rig(), m))


def test_api(client, m):
    lay = client.get("/api/layout").json()
    assert len(lay["components"]) == 30 and lay["defaults"]["tt_y"] == 34.4 and lay["panel"] == ""
    assert client.get("/api/live").json()["expected"]["ir_mw"] == pytest.approx(40.7, abs=.2)
    assert "[components]" in client.get("/api/netlist").text
    for p in PRESETS:
        r = client.post("/api/solve", json=p["state"])
        assert r.status_code == 200, (p["id"], r.text)
        if p["state"].get("drive", "none") != "none":
            assert client.post("/api/traces", json=p["state"]).status_code == 200
            assert client.post("/api/sweep", json=p["state"]).status_code == 200
    r = client.post("/api/solve", json={"laser_a": 9})
    assert r.status_code == 422 and "laser current" in r.json()["detail"]
    assert client.post("/api/sweep", json={"drop_um": 0, "drive": "laser"}).status_code == 422
    assert client.get("/").status_code == 200 and client.get("/api/netlist").status_code == 200
    for f in ("page/rig.js", "bench/bench.js"):                # a browser runs a module only if it is called JavaScript
        assert client.get("/" + f).headers["content-type"].startswith("text/javascript"), f
    assert client.get("/bench/bench.css").headers["content-type"].startswith("text/css")
    assert client.get("/page/..%2Fweb.py").status_code == 404 and client.get("/bench/page.html").status_code == 404


def test_the_page_only_posts_to_the_model():
    js = open(os.path.join(PAGE, "rig.js"), encoding="utf-8").read()
    assert set(re.findall(r'api\("(\w+)", s\)', js)) == {"solve", "traces", "sweep"}
    assert js.count("fetch(") == 1 and "XMLHttpRequest" not in js


def test_panel_wrapper_reads_the_panels_objects_and_never_raises():
    from types import SimpleNamespace

    from xsphere_daq.panel import _optics_app
    st = rig()
    obj = lambda k: SimpleNamespace(state=st[k])                                                    # noqa: E731
    app = _optics_app(SimpleNamespace(state=SimpleNamespace(laser=obj("laser"))), SimpleNamespace(cube=obj("waveplate")),
                      obj("tiptilt"), obj("kcubes"), obj("chopper"), None)
    r = TestClient(app).get("/api/live").json()
    assert r["readings"]["laser"]["current_a"] == 1.3 and r["seen"]["1064"] is True
    assert r["readings"]["lens"]["error"] == "no lens stage in this panel"
    assert TestClient(_optics_app(None, None, None, None, None, None)).get("/api/live").status_code == 200


def test_every_number_has_a_source():
    p = json.load(open(os.path.join(RIG, "params.json"), encoding="utf-8"))
    for k in ("laser", "waveplate", "ir_at_trap", "ir_beam", "pickoff_qpd", "green_at_trap", "readout_qpd", "droplet"):
        assert p[k]["known"] in ("measured", "log", "assumed") and len(p[k]["source"]) > 30
