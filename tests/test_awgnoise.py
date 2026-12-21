"""Band-limited noise for the AWGs (xsphere_daq.awgnoise and its /awgnoise page).

Pins:

- the buffer is a flat band of lines and nothing else, periodic in the buffer
  (the seam is like the interior), peak 1, reproducible from its seed;
- optimized phases give well under half the crest of random ones (the point:
  more RMS in the same window);
- the grid respects each generator (the DG822's 2 kSa/s floor, Nyquist);
- the limits are the drivers' own (a test pins the copies equal);
- an upload goes only to a channel whose output is off, leaves it off, and
  lands at the levels asked; it is saved and logged;
- the laser's CH1 is refused while the laser holds it, and never switched;
- the piezo windows follow the MDT693A's DC level; output on re-checks;
- the controls lock covers the page; record-all carries what was loaded.

Hardware-free: the simulated DG1022Z, DG822, MDT693A and K-Cubes.
"""
import json
import os

import numpy as np
import pytest
from fastapi.testclient import TestClient

from xsphere_daq import awgnoise as an
from xsphere_daq import controls, tiptilt
from xsphere_daq.panel import create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


# ------------------------------------------------------------- synthesis --
def _spectrum(noise):
    s = np.abs(np.fft.rfft(noise.samples))
    g = noise.grid
    band = s[g["k_lo"]:g["k_hi"] + 1]
    out = np.delete(s, np.arange(g["k_lo"], g["k_hi"] + 1))
    return band, out


@pytest.mark.parametrize("phases", ["optimized", "random"])
def test_a_flat_band_of_lines_and_nothing_else(phases):
    n = an.synthesize(100, 200, phases=phases, seed=3)
    band, out = _spectrum(n)
    assert band.max() / band.min() - 1 < 1e-9            # every line the same
    assert out.max() < 1e-9 * band.max()                 # nothing outside the band
    assert abs(np.max(np.abs(n.samples)) - 1) < 1e-12    # full scale
    assert abs(np.mean(n.samples)) < 1e-12               # no DC: the offset is the mean
    assert all(v < 5 for v in n.detail["seam"].values()), n.detail["seam"]
    g = n.grid
    assert g["band_hz"][0] >= 100 and g["band_hz"][1] <= 200
    assert g["lines"] == g["k_hi"] - g["k_lo"] + 1 == band.size


def test_optimized_phases_buy_rms():
    for lo, hi in ((100, 200), (120, 150), (0, 1000)):
        opt = an.synthesize(lo, hi, seed=1)
        rnd = an.synthesize(lo, hi, phases="random", seed=1)
        assert opt.crest < 1.9 and rnd.crest > 2.5, (lo, hi, opt.crest, rnd.crest)
        assert opt.rms > 1.8 * rnd.rms
        assert opt.detail["rms_gain_vs_random"] > 1.8


def test_the_seed_reproduces_the_buffer():
    a = an.synthesize(60, 190, phases="random", seed=11)
    b = an.synthesize(60, 190, phases="random", seed=11)
    c = an.synthesize(60, 190, phases="random", seed=12)
    assert np.array_equal(a.samples, b.samples) and not np.array_equal(a.samples, c.samples)
    d = an.synthesize(60, 190, seed=11)
    e = an.synthesize(60, 190, seed=11)
    assert np.array_equal(d.samples, e.samples)
    assert isinstance(an.synthesize(60, 190, phases="random").seed, int)   # drawn and reported


def test_the_grid():
    g = an.plan_grid(100, 200)                           # 10x the top over 8192 points
    assert g["points"] == 8192 and g["sample_rate_hz"] == pytest.approx(2000)
    assert g["line_hz"] == pytest.approx(2000 / 8192)
    assert g["period_s"] == pytest.approx(8192 / 2000)
    g = an.plan_grid(5, 30, gen="dg822")                 # 300 Sa/s is below the DG822's floor
    assert g["sample_rate_hz"] == pytest.approx(2000) and g["notes"]
    g = an.plan_grid(5, 30)                              # the DG1022Z goes that low
    assert g["sample_rate_hz"] == pytest.approx(300) and not g["notes"]
    g = an.plan_grid(60, 190, line_hz=0.25)
    assert g["sample_rate_hz"] == pytest.approx(2048) and g["k_lo"] == 240 and g["k_hi"] == 760
    with pytest.raises(ValueError, match="Nyquist"):
        an.plan_grid(100, 1000, line_hz=0.1)             # 819.2 Sa/s: 1 kHz is past 409.6 Hz
    with pytest.raises(ValueError, match="no line"):
        an.plan_grid(100.1, 100.2, line_hz=1.0)
    with pytest.raises(ValueError, match="below"):
        an.plan_grid(5, 30, gen="dg822", line_hz=0.01)
    with pytest.raises(ValueError, match="above"):
        an.plan_grid(1e6, 5e6, gen="dg822", oversample=10)   # 50 MSa/s on the DG822's 30
    with pytest.raises(ValueError):
        an.plan_grid(200, 100)
    with pytest.raises(ValueError):
        an.plan_grid(100, 200, points=16384)


def test_levels_arithmetic():
    n = an.synthesize(100, 200, seed=2)
    lv = an.levels(n, 0.5, 5.0)
    assert lv["half_v"] == pytest.approx(0.5 / n.rms)
    assert lv["vpp"] == pytest.approx(2 * lv["half_v"])
    assert lv["envelope_v"] == pytest.approx([5 - lv["half_v"], 5 + lv["half_v"]])
    v = 5.0 + lv["half_v"] * n.samples                   # what the generator plays
    assert np.sqrt(np.mean((v - 5.0) ** 2)) == pytest.approx(0.5)
    assert lv["asd_v_per_rthz"] == pytest.approx(0.5 / np.sqrt(n.grid["bandwidth_hz"]))


def test_the_limits_are_the_drivers_own():
    from rigol_dg1022z import device as d1, waveforms as w1
    from rigol_dg822 import arbitrary as a2
    g = an.GENERATORS
    assert g["dg1022z"]["max_points"] == w1.MAX_POINTS and g["dg1022z"]["min_points"] == w1.MIN_POINTS
    assert g["dg1022z"]["srate_min"] == d1.SRATE_MIN and g["dg1022z"]["srate_max"] == d1.SRATE_MAX
    assert g["dg1022z"]["vmax"] == d1.MAX_DC_V and g["dg1022z"]["vpp_max"] == d1.MAX_AMPLITUDE_VPP
    assert g["dg822"]["max_points"] == a2.DG822_MAX_POINTS and g["dg822"]["min_points"] == a2.DG822_MIN_POINTS
    assert g["dg822"]["srate_min"] == a2.DG822_MIN_SAMPLE_RATE
    assert g["dg822"]["srate_max"] == a2.DG822_MAX_SAMPLE_RATE
    assert an.LASER_MAX_DEV_V == pytest.approx(2.0)
    assert (an.GEN_MIN_V, an.GEN_MAX_V) == (tiptilt.GEN_MIN_V, tiptilt.GEN_MAX_V)
    from rigol_dg1022z import laser as lz
    assert an.LASER_MAX_HZ == lz.MAX_MOD_HZ and an.LASER_MAX_A == lz.MAX_CURRENT_A
    assert an.LASER_A_PER_V == lz.MOD_IN_A_PER_V
    assert an.LASER_MAX_STEP_V == lz.MAX_STEP_V


# ----------------------------------------------------------------- panel --
def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


@pytest.fixture
def panel(tmp_path):
    app = create_panel(_sessions(), rigol="off", scope="off", slow="off", wfg="sim",
                       kcube="sim", tiptilt="sim")
    app.state.tiptilt._sleep = lambda s: None
    app.state.tiptilt._log_dir = None                    # never the real data drive
    app.state.awgnoise.record_dir = str(tmp_path / "awg")
    return app


def _xy(app):
    return app.state.tiptilt.gens["xy"].s


def _build(client, **kw):
    body = {"target": "dg822:1", "f_lo": 100, "f_hi": 200, "seed": 5, **kw}
    r = client.post("/awgnoise/api/build", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def _target(client, tid):
    st = client.get("/awgnoise/api/state").json()
    return next(t for t in st["targets"] if t["id"] == tid)


def test_a_sim_panel_records_nothing():
    app = create_panel(_sessions(), rigol="off", scope="off", slow="off", wfg="sim",
                       kcube="sim", tiptilt="sim")
    assert app.state.awgnoise.record_dir is None


def test_state_lists_the_four_channels(panel):
    with TestClient(panel) as client:
        st = client.get("/awgnoise/api/state").json()
        assert [t["id"] for t in st["targets"]] == ["dg1022z:1", "dg1022z:2", "dg822:1", "dg822:2"]
        assert st["generators"]["dg1022z"]["connected"] and st["generators"]["dg822"]["connected"]
        x = next(t for t in st["targets"] if t["id"] == "dg822:1")
        w = x["window"]
        assert not w["error"] and w["max_hz"] == tiptilt.MAX_FREQUENCY_HZ
        assert 0 <= w["lo_v"] < w["hi_v"] <= 10
        laser = st["targets"][0]
        assert laser["role"] == "laser" and not laser["output_control"]
        assert laser["window"]["max_half_v"] == pytest.approx(2.0)
        r = client.get("/awgnoise/")
        assert r.status_code == 200 and "AWG noise" in r.text


def test_upload_leaves_the_output_off_at_the_levels_asked(panel):
    with TestClient(panel) as client:
        b = _build(client)
        w = _target(client, "dg822:1")["window"]
        off = (w["lo_v"] + w["hi_v"]) / 2
        rms = 0.9 * min(off - w["lo_v"], w["hi_v"] - off) * b["rms"]
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:1",
                                                       "rms_v": rms, "offset_v": off})
        assert r.status_code == 200, r.text
        ch = r.json()["channel"]
        assert ch["function"] == "arbitrary" and not ch["on"]
        assert ch["vpp"] == pytest.approx(2 * rms / b["rms"], abs=2e-3)
        assert ch["offset"] == pytest.approx(off, abs=2e-3)
        c = _xy(panel).channel(1)
        assert not c["output"] and c["points"] == 8192
        assert np.allclose(_xy(panel).arb_buffer(1), _np_samples(panel, b["id"]))
        files = r.json()["files"]
        assert os.path.isfile(files["npz"]) and os.path.isfile(files["json"])
        z = np.load(files["npz"])
        meta = json.loads(str(z["meta"]))
        assert meta["levels"]["rms_v"] == pytest.approx(rms) and meta["seed"] == 5
        assert np.array_equal(z["samples"], _np_samples(panel, b["id"]))
        day = os.listdir(panel.state.awgnoise.record_dir)
        log = [f for f in day if f.endswith(".jsonl")]
        assert log and '"action": "upload"' in open(
            os.path.join(panel.state.awgnoise.record_dir, log[0]), encoding="utf-8").read()


def _np_samples(app, wid):
    return app.state.awgnoise._builds[wid].samples


def test_the_dg822_gets_signed_16_bit_points(panel):
    """The wire format the DG822 actually plays (measured 12-04: the guide's
    unsigned 0..0x3FFF came out at 1/4 amplitude, Vpp/8 high)."""
    from rigol_dg822 import waveform as dgw
    assert dgw.DAC16_FULL_SCALE == 32767
    sent = []
    with TestClient(panel) as client:
        inst = _xy(panel).controller._connection._instrument
        real = inst.write_raw
        inst.write_raw = lambda data: (sent.append(bytes(data)), real(data))[1]
        b = _build(client)
        w = _target(client, "dg822:1")["window"]
        off = (w["lo_v"] + w["hi_v"]) / 2
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:1",
                                                       "rms_v": 0.1, "offset_v": off})
        assert r.status_code == 200, r.text
        x = _np_samples(panel, b["id"])
        block = sent[-1].split(b",", 2)[2]
        nd = int(block[1:2])
        codes = np.frombuffer(block[2 + nd:2 + nd + int(block[2:2 + nd])], dtype="<i2")
        assert codes.size == x.size
        assert np.array_equal(codes, np.round(x * 32767).astype("<i2"))
        assert codes.min() < -30000 and codes.max() > 30000      # both halves, full scale
        # and the simulated instrument decodes it back to the buffer
        assert np.allclose(inst.channels[1].arb_data, x, atol=1 / 32767)


# ------------------------------------------------------------- the laser --
def _laser_settle(app, timeout=20.0):
    import time
    lp = app.state.awgnoise.laser_view
    end = time.time() + timeout
    while lp.ramping and time.time() < end:
        time.sleep(0.02)
    assert not lp.ramping, "the laser worker did not finish"
    return lp


def _laser_at(client, app, amps):
    assert client.post("/wfg/api/laser/enable", json={}).status_code == 200
    r = client.post("/wfg/api/laser/current", json={"amps": amps})
    assert r.status_code == 200, r.text
    _laser_settle(app)


def _allow_hold(monkeypatch):
    # The range hold is off on the rig since the 12-04 12:18 check (it clamped
    # CH1); these tests exercise the noise walk, which needs it, so turn it on.
    from rigol_dg1022z import laser as lz
    monkeypatch.setattr(lz, "RANGE_HOLD_AUTO", True)


def _unblock(client):
    # Blocked by default since the 12-04 scope check (43 ms blanks); these
    # tests hold the path itself to its rules, so they lift it for the run.
    r = client.post("/awgnoise/api/laser", json={"unblock": True, "why": "test"})
    assert r.status_code == 200, r.text


def test_laser_noise_is_blocked_until_the_switch_is_clean(panel):
    with TestClient(panel) as client:
        _laser_at(client, panel, 1.5)
        b = _build(client, target="dg1022z:1", f_lo=100, f_hi=2000, oversample=50)
        t = _target(client, "dg1022z:1")
        assert t["laser_blocked"] and "43 ms" in t["laser_blocked"]
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.2})
        assert r.status_code == 409 and "43 ms" in r.text
        assert client.post("/awgnoise/api/laser", json={"on": False}).status_code == 200
        r = client.get("/awgnoise/")
        assert "laser_blocked === null" in r.text        # the page plays only on an explicit None
        # lifted for this run, then put back; neither moves the laser
        sim = panel.state.awgnoise.laser_view._s.gen._dev
        mark = len(sim.trace)
        _unblock(client)
        assert _target(client, "dg1022z:1")["laser_blocked"] is None
        r = client.post("/awgnoise/api/laser", json={"block": True})
        assert r.status_code == 200 and "43 ms" in r.json()["laser_blocked"]
        assert len(sim.trace) == mark
        assert client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"],
                                                        "rms_v": 0.2}).status_code == 409


def test_the_laser_plays_noise_walked_in_and_out(panel, monkeypatch):
    _allow_hold(monkeypatch)
    with TestClient(panel) as client:
        _unblock(client)
        _laser_at(client, panel, 1.5)
        b = _build(client, target="dg1022z:1", f_lo=100, f_hi=2000, oversample=50)
        t = _target(client, "dg1022z:1")
        assert t["laser_control"] is True and t["laser"]["enabled"] is True
        assert t["laser_blocked"] is None
        w = t["window"]
        assert w["max_hz"] == an.LASER_MAX_HZ
        assert w["default_offset_v"] == pytest.approx(5.0)      # 1.5 A on a 1.0 A dial
        assert w["max_half_v"] == pytest.approx(2.0)
        assert w["max_step_v"] == pytest.approx(an.LASER_MAX_STEP_V)
        sim = panel.state.awgnoise.laser_view._s.gen._dev
        mark = len(sim.trace)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.5})
        assert r.status_code == 200, r.text
        assert os.path.isfile(r.json()["files"]["npz"])
        lp = _laser_settle(panel)
        m = lp.state()["modulation"]
        assert m["kind"] == "noise"
        assert m["noise"]["rms_a"] == pytest.approx(0.05, rel=1e-3)
        assert m["amplitude_a"] == pytest.approx(0.05 / b["rms"], rel=1e-3)
        assert lp.state()["current_a"] == pytest.approx(1.5)
        tr = sim.trace[mark - 1:]
        assert all(st[1]["output"] for _, st in tr), "the laser output stopped"
        sw = [(a[1][1]["offset"], b2[1][1]["offset"]) for a, b2 in zip(tr, tr[1:])
              if (a[1][1]["function"] == "USER") != (b2[1][1]["function"] == "USER")]
        assert sw and all(abs(u) <= 1e-6 and abs(v) <= 1e-6 for u, v in sw), sw
        assert np.array_equal(sim.uploaded[1].size, 8192) or sim.uploaded[1].size == b["grid"]["points"]
        t = _target(client, "dg1022z:1")
        assert t["loaded"]["laser"] is True and t["laser"]["modulation"]["kind"] == "noise"
        # the steady current cannot move under it
        assert client.post("/wfg/api/laser/current", json={"amps": 1.6}).status_code == 409
        r = client.post("/awgnoise/api/laser", json={"on": False})
        assert r.status_code == 200, r.text
        lp = _laser_settle(panel)
        st = lp.state()
        assert st["modulation"]["on"] is False and st["current_a"] == pytest.approx(1.5)
        assert all(s[1]["output"] for _, s in sim.trace[mark - 1:])
        d = panel.state.awgnoise.record_dir
        log = open(os.path.join(d, [f for f in os.listdir(d) if f.endswith(".jsonl")][0]),
                   encoding="utf-8").read()
        assert '"action": "laser_play"' in log and '"action": "laser_stop"' in log


def test_the_laser_refuses_what_it_should(panel, monkeypatch):
    _allow_hold(monkeypatch)
    with TestClient(panel) as client:
        _unblock(client)
        b = _build(client, target="dg1022z:1", f_lo=100, f_hi=2000, oversample=50)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.2})
        assert r.status_code == 409 and "locked" in r.text          # card not enabled
        _laser_at(client, panel, 1.5)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": "nope", "rms_v": 0.2})
        assert r.status_code == 409 and "build it again" in r.text  # not held
        wide = _build(client, target="dg1022z:1", f_lo=100, f_hi=6000)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": wide["id"], "rms_v": 0.2})
        assert r.status_code == 409 and "MOD IN" in r.text
        too = 2.1 * b["rms"]                                        # half 2.1 V > 2 V
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": too})
        assert r.status_code == 409
        # near the 2 A ceiling the room above the level is what binds
        _laser_at(client, panel, 1.95)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"],
                                                     "rms_v": 1.0 * b["rms"]})   # +1 V > +0.5 V room
        assert r.status_code == 409
        # a held sample may not step the laser more than 50 mA: a coarse rate
        # at full scale would (100-200 Hz at 2 kSa/s steps ~0.6 x full scale)
        _laser_at(client, panel, 1.5)
        coarse = _build(client, target="dg1022z:1", f_lo=100, f_hi=200)
        assert coarse["grid"]["sample_rate_hz"] == pytest.approx(2000)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": coarse["id"],
                                                     "rms_v": 1.5 * coarse["rms"]})
        assert r.status_code == 409 and "sample to the next" in r.text, r.text
        # a sine blocks it
        assert client.post("/wfg/api/laser/modulate", json={"amps": 0.02, "hz": 100}).status_code == 200
        _laser_settle(panel)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.1})
        assert r.status_code == 409 and "sine" in r.text
        client.post("/wfg/api/laser/unmodulate", json={})
        _laser_settle(panel)
        # it goes in and out at 0 V (the 1.0 A dial): rails that exclude it refuse
        lp = panel.state.awgnoise.laser_view
        _laser_at(client, panel, 1.5)
        lp.set_limits_amps(1.2, 2.0)
        assert _target(client, "dg1022z:1")["window"]["switch_inside_rails"] is False
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.1})
        assert r.status_code == 409 and "rails" in r.text
        lp.set_limits_amps(0.0, 2.0)
        # stopping is never gated, and the upload path stays shut on CH1
        assert client.post("/wfg/api/laser/disable", json={}).status_code == 200
        assert client.post("/awgnoise/api/laser", json={"on": False}).status_code == 200
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg1022z:1",
                                                      "rms_v": 0.1, "offset_v": 0.0})
        assert r.status_code == 409


def test_upload_refused_while_the_output_is_on(panel):
    with TestClient(panel) as client:
        b = _build(client)
        _xy(panel).apply(1, {"waveform": "dc", "offset": 1.0})
        _xy(panel).set_output(1, True)
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:1",
                                                       "rms_v": 0.5, "offset_v": 5})
        assert r.status_code == 409 and "ON" in r.json()["detail"]
        c = _xy(panel).channel(1)
        assert c["output"] and c["function"] == "dc" and c["offset"] == pytest.approx(1.0)


def test_the_laser_channel_is_never_touched(panel):
    with TestClient(panel) as client:
        wfg = panel.state.tiptilt.gens["z"].s
        before = wfg.gen.channel_state(1)
        assert before["output_on"] and before.get("reservation")     # the laser holds it
        b = _build(client, target="dg1022z:1")
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg1022z:1",
                                                       "rms_v": 0.1, "offset_v": 0.0})
        assert r.status_code == 409 and "laser" in r.json()["detail"]
        for on in (True, False):
            r = client.post("/awgnoise/api/output", json={"target": "dg1022z:1", "on": on})
            assert r.status_code == 409 and "laser" in r.json()["detail"]
        after = wfg.gen.channel_state(1)
        assert after["raw_apply"] == before["raw_apply"] and after["output_on"]


def test_the_windows_refuse_too_much(panel):
    with TestClient(panel) as client:
        b = _build(client)
        w = _target(client, "dg822:1")["window"]
        off = (w["lo_v"] + w["hi_v"]) / 2
        too = 1.05 * min(off - w["lo_v"], w["hi_v"] - off) * b["rms"]
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:1",
                                                       "rms_v": too, "offset_v": off})
        assert r.status_code == 409 and "outside" in r.json()["detail"]
        # below zero: the piezo inputs follow only positive volts
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:1",
                                                       "rms_v": 0.5, "offset_v": 0.2})
        assert r.status_code == 409
        # a band past the piezo's 1 kHz
        hb = _build(client, f_lo=500, f_hi=2000)
        r = client.post("/awgnoise/api/upload", json={"id": hb["id"], "target": "dg822:1",
                                                       "rms_v": 0.1, "offset_v": 5})
        assert r.status_code == 409 and "1000" in r.json()["detail"]
        assert _xy(panel).channel(1)["function"] != "arbitrary"


def test_the_piezo_window_follows_the_dc_level(panel):
    with TestClient(panel) as client:
        assert client.post("/tiptilt/api/bias", json={"axis": "x", "volts": 60}).status_code == 200
        w = _target(client, "dg822:1")["window"]
        knob = (panel.state.tiptilt.state()["axes"]["x"]["knob"] or 0.0)
        assert w["hi_v"] == pytest.approx((75 - 60 - knob) / 7.5, abs=0.02)
        assert w["lo_v"] == pytest.approx(0.0)


def test_a_build_for_the_other_generator_is_refused(panel):
    with TestClient(panel) as client:
        b = _build(client, target="dg1022z:2", f_lo=1, f_hi=10)      # 100 Sa/s on the DG1022Z
        assert b["grid"]["sample_rate_hz"] == pytest.approx(100)
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:1",
                                                       "rms_v": 0.1, "offset_v": 5})
        assert r.status_code == 409 and "build it again" in r.json()["detail"]
        r = client.post("/awgnoise/api/upload", json={"id": "nope", "target": "dg822:1",
                                                       "rms_v": 0.1, "offset_v": 5})
        assert r.status_code == 409


def test_z_on_the_dg1022z_and_output_on_off(panel):
    with TestClient(panel) as client:
        wfg = panel.state.tiptilt.gens["z"].s
        b = _build(client, target="dg1022z:2")
        w = _target(client, "dg1022z:2")["window"]
        off = (w["lo_v"] + w["hi_v"]) / 2
        rms = 0.5 * min(off - w["lo_v"], w["hi_v"] - off) * b["rms"]
        r = client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg1022z:2",
                                                       "rms_v": rms, "offset_v": off})
        assert r.status_code == 200, r.text
        st = wfg.gen.channel_state(2)
        assert st["function"].upper().startswith("USER") and not st["output_on"]
        assert client.get("/wfg/api/state").status_code == 200
        r = client.post("/awgnoise/api/output", json={"target": "dg1022z:2", "on": True})
        assert r.status_code == 200 and r.json()["channel"]["on"]
        assert wfg.gen.channel_state(2)["output_on"]
        # the tip-tilt sees an arbitrary drive with its full-scale span
        panel.state.tiptilt.refresh()
        ax = panel.state.tiptilt.state()["axes"]["z"]
        assert ax["drive"]["mode"] not in ("off", "dc", "sine")
        assert ax["drive"]["amplitude"] == pytest.approx(7.5 * 2 * rms / b["rms"], rel=1e-3)
        r = client.post("/awgnoise/api/output", json={"target": "dg1022z:2", "on": False})
        assert r.status_code == 200 and not wfg.gen.channel_state(2)["output_on"]
        assert panel.state.awgnoise.snapshot()["dg1022z:2"]["output"] is False


def test_output_on_rechecks_what_the_channel_holds(panel):
    with TestClient(panel) as client:
        r = client.post("/awgnoise/api/output", json={"target": "dg822:2", "on": True})
        assert r.status_code == 409 and "nothing has been uploaded" in r.json()["detail"]
        b = _build(client, target="dg822:2")
        w = _target(client, "dg822:2")["window"]
        off = (w["lo_v"] + w["hi_v"]) / 2
        rms = 0.5 * min(off - w["lo_v"], w["hi_v"] - off) * b["rms"]
        assert client.post("/awgnoise/api/upload", json={"id": b["id"], "target": "dg822:2",
                                                          "rms_v": rms, "offset_v": off}).status_code == 200
        _xy(panel).set_params(2, {"amplitude": 0.123})               # changed behind its back
        r = client.post("/awgnoise/api/output", json={"target": "dg822:2", "on": True})
        assert r.status_code == 409 and "no longer holds" in r.json()["detail"]
        assert not _xy(panel).channel(2)["output"]


def test_the_controls_lock_covers_it():
    assert controls.classify("POST", "/awgnoise/api/upload") == "control"
    assert controls.classify("POST", "/awgnoise/api/output") == "control"
    assert controls.classify("GET", "/awgnoise/api/state") == ""


def test_the_laser_range_hold_and_the_switch_route(panel, monkeypatch):
    _allow_hold(monkeypatch)
    with TestClient(panel) as client:
        _unblock(client)
        assert client.post("/wfg/api/laser/enable", json={}).status_code == 200
        b = _build(client, target="dg1022z:1", f_lo=100, f_hi=2000, oversample=50)
        # bring-up at 0 V (the sim's power-on level): not held, so no play and no level route
        t = _target(client, "dg1022z:1")
        assert t["laser"]["range_held"] is False
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.1})
        assert r.status_code == 409 and "range" in r.text
        r = client.post("/awgnoise/api/laser", json={"switch": "level"})
        assert r.status_code == 409 and "range held" in r.text
        assert client.post("/awgnoise/api/laser", json={"switch": "sideways"}).status_code == 400
        # past 2.5 V once: held
        _laser_at(client, panel, 1.5)
        assert _target(client, "dg1022z:1")["laser"]["range_held"] is True
        r = client.post("/awgnoise/api/laser", json={"switch": "level"})
        assert r.status_code == 200 and r.json()["laser"]["modulation"]["switch_at_zero"] is False
        sim = panel.state.awgnoise.laser_view._s.gen._dev
        mark = len(sim.trace)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.1})
        assert r.status_code == 200, r.text
        _laser_settle(panel)
        assert client.post("/awgnoise/api/laser", json={"on": False}).status_code == 200
        _laser_settle(panel)
        tr = sim.trace[mark - 1:]
        assert min(abs(st[1]["offset"]) for _, st in tr) >= 5.0 - 1e-6   # never went to 0 V
        assert all(st[1]["output"] for _, st in tr)
        d = panel.state.awgnoise.record_dir
        log = open(os.path.join(d, [f for f in os.listdir(d) if f.endswith(".jsonl")][0]),
                   encoding="utf-8").read()
        assert '"action": "laser_switch"' in log


def test_on_the_rig_the_laser_never_holds_so_noise_cannot_play(panel):
    """12-04 12:18: the hold clamped CH1 and drove MOD IN to -13 V; it is off."""
    with TestClient(panel) as client:
        _unblock(client)
        _laser_at(client, panel, 1.5)
        t = _target(client, "dg1022z:1")
        assert t["laser"]["range_held"] is False
        b = _build(client, target="dg1022z:1", f_lo=100, f_hi=2000, oversample=50)
        r = client.post("/awgnoise/api/laser", json={"on": True, "id": b["id"], "rms_v": 0.1})
        assert r.status_code == 409 and "range" in r.text
