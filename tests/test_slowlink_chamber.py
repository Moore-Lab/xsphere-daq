"""The slow link's chamber-gauge register (Setra #4), built from the Pi's raw MQTT topic (2026-11-25)."""
from xsphere_daq import slowlink


def _link():
    l = slowlink.HttpSlowLink(url="http://127.0.0.1:9")
    l._k4 = 1.03455
    return l


def test_raw_setra4_becomes_a_fresh_register_in_true_mbar():
    l = _link()
    raw = {slowlink.CHAMBER_TOPIC: {"payload": {"value": 1000.0}, "ts": 100.0}}
    st = l._chamber_state(raw, now_pi=101.0, stale=False)
    assert st["id"] == slowlink.CHAMBER_ID and st["freshness"] == "fresh"
    assert abs(st["value"] - 1034.55) < 1e-6 and st["unit"] == "mbar"
    assert abs(st["avg"]["avg_60s"] - 1034.55) < 1e-6


def test_the_60s_mean_and_staleness():
    l = _link()
    for ts, v in ((0.0, 1000.0), (30.0, 1010.0), (70.0, 1020.0)):
        st = l._chamber_state({slowlink.CHAMBER_TOPIC: {"payload": {"value": v}, "ts": ts}}, now_pi=ts + 1, stale=False)
    assert abs(st["avg"]["avg_60s"] - 1.03455 * 1015.0) < 1e-6      # the 0 s sample has left the window
    old = l._chamber_state({slowlink.CHAMBER_TOPIC: {"payload": {"value": 1020.0}, "ts": 70.0}}, now_pi=200.0, stale=False)
    assert old["freshness"] == "stale"
    assert l._chamber_state({slowlink.CHAMBER_TOPIC: {"payload": {"value": 1020.0}, "ts": 70.0}}, now_pi=71.0,
                            stale=True)["freshness"] == "stale"


def test_no_reading_gives_no_register():
    l = _link()
    assert l._chamber_state({}, now_pi=1.0, stale=False) is None
    assert l._chamber_state({slowlink.CHAMBER_TOPIC: {"payload": {"value": None}, "ts": 1.0}}, 1.0, False) is None


def test_the_sim_link_has_the_register():
    snap = slowlink.SimSlowLink().snapshot() if hasattr(slowlink, "SimSlowLink") else None
    if snap is not None:
        assert slowlink.CHAMBER_ID in snap["states"]
