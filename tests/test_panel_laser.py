"""The panel's ownership of the Mephisto laser's pump current.

The laser is driven through a SECOND DG822, on the channel cabled to its
"Current Laser Diode" MOD IN (+/-10 V at 0.1 A/V). What these pin is the seam
this repo owns, and above all the one property that makes this generator unlike
every other output on the rig:

**Zero volts is not off.** With the front-panel dial at 1.000 A, MOD IN at 0 V
is 1.0 A. So an output that stops -- switched off, unplugged, a panel shutting
down the way it shuts the nebulizer down -- turns the laser ON at half power.
Several tests here exist only to stop that being quietly reintroduced:

- the channel is reserved with ``on_violation="restore_dc"``, so the watchdog
  puts the level back rather than switching the output off;
- the panel's laser teardown parks at -10 V and leaves the output DRIVING,
  the opposite of ``_rigol_safe_stop``;
- ``--rigol auto`` can never pick the laser's generator, because a nebulizer
  burst on a pump-current input is not a mistake you get to undo.

Plus the arithmetic the operator relies on (1.5 A is +5 V), the arming gate,
and the slew limit.

Hardware-free: the simulated generator throughout, or the "off" stub.
"""
import os
import time

import pytest
from fastapi.testclient import TestClient

from xsphere_daq import laser_link, panel
from xsphere_daq.laser_link import (LaserLink, current_for_volts, current_span,
                                    volts_for_current)
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"), token="sim")}


def _mounted(app, path):
    for r in app.routes:
        if getattr(r, "path", None) == path:
            return r.app
    raise LookupError(path)


def _settle(lk, timeout=8.0):
    """Wait for any ramp in flight. prepare() returns while one is running."""
    deadline = time.time() + timeout
    while lk.ramping and time.time() < deadline:
        time.sleep(0.02)
    return lk.present_volts()


@pytest.fixture
def link():
    """A LaserLink on a simulated generator, brought up at its off level."""
    from rigol_dg822.webapp import DG822Session
    session = DG822Session(simulate=True)
    session.start()
    lk = LaserLink(session)
    lk.prepare()
    _settle(lk)
    yield lk
    try:
        session.stop()
    except Exception:
        pass


# --- the arithmetic the operator types ------------------------------------

def test_current_to_volts_matches_the_front_panel_arithmetic():
    """I = 1.000 A + 0.1 A/V * V, which is what the operator reasons in."""
    assert volts_for_current(1.0) == 0.0          # dial setting itself
    assert volts_for_current(1.5) == 5.0          # the operator's own example
    assert volts_for_current(0.0) == -10.0        # laser off
    assert volts_for_current(2.0) == 10.0         # the cap
    for v in (-10.0, -3.3, 0.0, 4.5, 10.0):
        assert current_for_volts(volts_for_current(current_for_volts(v))) == \
            pytest.approx(current_for_volts(v))


def test_span_follows_the_dial_and_never_exceeds_the_cap():
    assert current_span(1.0) == (0.0, 2.0)
    # A dial set higher narrows the top against MAX_CURRENT_A rather than
    # raising it: the cap is about the diode, not about the arithmetic.
    lo, hi = current_span(1.5)
    assert hi == laser_link.MAX_CURRENT_A
    assert lo == pytest.approx(0.5)


# --- zero volts is not off -------------------------------------------------

def test_prepare_leaves_the_output_driving_at_minus_ten(link):
    """The laser's off state is the output ON holding -10 V, not off."""
    s = link.state()
    assert s["volts"] == -10.0
    assert s["current_a"] == pytest.approx(0.0)
    assert s["output_on"] is True, "an output that stops is the front-panel current"
    assert s["reserved"] is True


def test_prepare_takes_over_without_stepping_the_laser():
    """Switch-on must not be a current step: come up at 0 V, then ramp.

    With the output off MOD IN reads 0 V — no modulation, the laser at the
    front-panel dial. Applying -10 V before switching on would make the
    instant of switch-on a 1 A step down, which is exactly what the manual's
    soft-start exists to avoid.
    """
    from rigol_dg822.webapp import DG822Session
    session = DG822Session(simulate=True)
    session.start()
    lk = LaserLink(session)
    try:
        lk.prepare()
        # The moment the output goes on, the channel is at 0 V, not -10 V.
        assert lk.present_volts() == pytest.approx(0.0, abs=0.6), (
            "the channel must come up neutral and ramp, not step to -10 V")
        assert lk.state()["output_on"] is True
        assert _settle(lk) == pytest.approx(-10.0, abs=0.05)
    finally:
        session.stop(keep_on=(lk.channel,))


def test_prepare_can_take_over_and_change_nothing():
    """target_v=0 claims the channel and leaves the laser where it was."""
    from rigol_dg822.webapp import DG822Session
    session = DG822Session(simulate=True)
    session.start()
    lk = LaserLink(session)
    try:
        lk.prepare(target_v=0.0)
        _settle(lk)
        assert lk.present_volts() == pytest.approx(0.0)
        assert lk.state()["output_on"] is True
        assert lk.state()["reserved"] is True
    finally:
        session.stop(keep_on=(lk.channel,))


def test_the_reservation_restores_rather_than_switching_off(link):
    res = link._rigol.reservation(link.channel)
    assert res["dc_level"] is True
    assert res["on_violation"] == "restore_dc", (
        "switching this channel off is how you turn the laser ON")


def test_state_warns_when_the_output_is_off(link):
    link._rigol.set_output(link.channel, False)
    notes = " ".join(link.state()["notes"])
    assert "0 V" in notes and "not laser off" in notes


def test_safe_stop_parks_dark_and_keeps_the_output(link):
    """panel._laser_safe_stop is the opposite of _rigol_safe_stop, on purpose."""
    link.enable()
    link.request_current(1.6)
    deadline = time.time() + 5
    while link.ramping and time.time() < deadline:
        time.sleep(0.02)
    assert link.present_volts() == pytest.approx(6.0, abs=0.05)

    panel._laser_safe_stop(link._rigol, link)
    # The session is released by now, so read the last state the link holds.
    assert link.state()["target_volts"] == -10.0


def test_stop_can_keep_a_channel_driving():
    """DG822Session.stop(keep_on=...) is what lets the laser stay dark.

    Asserted on the calls stop() makes, not on a readback: by the time it
    returns the instrument is released, so there is nothing left to ask.
    """
    from rigol_dg822.webapp import DG822Session
    s = DG822Session(simulate=True)
    s.start()
    out = s.controller.output
    disabled = []
    real_disable = out.disable
    out.disable = lambda n: (disabled.append(n), real_disable(n))[1]

    s.stop(keep_on=(1,))
    assert 2 in disabled, "the unused channel must still be switched off"
    assert 1 not in disabled, (
        "CH1 drives the laser's MOD IN: switching it off is how the laser "
        "comes ON at the front-panel current")


# --- arming ----------------------------------------------------------------

def test_control_is_locked_until_enabled_but_off_never_is(link):
    """The gas-valve lock, applied to a laser."""
    assert link.enabled is False, "a panel must never come up drivable"
    with pytest.raises(PermissionError):
        link.request_current(1.5)
    with pytest.raises(PermissionError):
        link.request_current(0.2)          # even lowering needs the unlock

    # ...but off does not, ever.
    link.off()
    assert link.state()["target_volts"] == -10.0

    link.enable()
    link.request_current(1.2)
    assert link.state()["target_current_a"] == pytest.approx(1.2)


def test_locking_again_does_not_move_the_laser(link):
    link.enable()
    link.request_current(1.4)
    _settle(link)
    before = link.present_volts()
    link.disable()
    assert link.enabled is False
    assert link.present_volts() == before, (
        "re-locking is about who may command, not about darkening a run")


def test_out_of_range_current_is_refused(link):
    link.enable()
    with pytest.raises(ValueError):
        link.request_current(2.5)
    with pytest.raises(ValueError):
        link.request_current(-0.5)


# --- guard rails -----------------------------------------------------------

def test_guard_rails_bound_what_can_be_commanded(link):
    link.enable()
    link.set_limits_amps(min_amps=0.5, max_amps=1.5)
    assert link.current_limits() == (pytest.approx(0.5), pytest.approx(1.5))

    link.request_current(1.4)              # inside
    with pytest.raises(ValueError):
        link.request_current(1.8)          # above the ceiling
    with pytest.raises(ValueError):
        link.request_current(0.2)          # below the floor


def test_the_ceiling_reaches_the_channel_reservation(link):
    """A rail the instrument session does not know is only half a rail."""
    link.set_limits_amps(max_amps=1.5)
    res = link._rigol.reservation(link.channel)
    assert res["vmax"] == pytest.approx(5.0), "1.5 A is +5 V"
    assert res["vmin"] == pytest.approx(-10.0), (
        "the floor must stay at the hardware minimum or OFF becomes unreachable")


def test_off_ignores_the_guard_rails(link):
    """A rail that stops you turning the laser off is not a rail."""
    link.enable()
    link.request_current(1.2)
    _settle(link)
    link.set_limits_amps(min_amps=0.8, max_amps=1.5)
    link.off()
    assert _settle(link) == pytest.approx(-10.0, abs=0.05)


def test_a_ceiling_below_the_present_level_takes_effect_at_once(link):
    link.enable()
    link.request_current(1.8)
    _settle(link)
    assert link.present_volts() == pytest.approx(8.0, abs=0.05)
    link.set_limits_amps(max_amps=1.2)
    assert _settle(link) == pytest.approx(2.0, abs=0.05), (
        "a new ceiling must pull the laser down, not wait to be typed at")


def test_limits_must_be_ordered_and_inside_the_hardware_range(link):
    with pytest.raises(ValueError):
        link.set_limits(min_volts=5.0, max_volts=-5.0)
    with pytest.raises(ValueError):
        link.set_limits(max_volts=25.0)


# --- the ramp --------------------------------------------------------------

def test_the_ramp_is_slew_limited_and_never_steps_hard(link):
    """Rate roughly as configured, and no single step above MAX_STEP_V."""
    link.set_slew(20.0)
    link.enable()
    seen = []
    t0 = time.time()
    link.request_current(2.0)                      # -10 V -> +10 V, 20 V swing
    while link.ramping and time.time() - t0 < 8:
        v = link.present_volts()
        if v is not None:
            seen.append(v)
        time.sleep(0.01)
    elapsed = time.time() - t0
    assert link.present_volts() == pytest.approx(10.0, abs=0.05)
    # 20 V at 20 V/s is 1 s; allow generously for SCPI latency, but it must not
    # be anywhere near instant.
    assert 0.6 < elapsed < 6.0, f"20 V swing took {elapsed:.2f}s"
    jumps = [abs(b - a) for a, b in zip(seen, seen[1:])]
    assert jumps, "the ramp produced no intermediate levels"
    assert max(jumps) <= laser_link.MAX_STEP_V + 1e-6, (
        f"largest step {max(jumps):.3f} V exceeds the "
        f"{laser_link.MAX_STEP_V} V cap")


def test_a_new_target_mid_ramp_turns_around_without_jumping(link):
    link.set_slew(20.0)
    link.enable()
    link.request_current(2.0)
    time.sleep(0.25)
    midway = link.present_volts()
    assert -10.0 < midway < 10.0, "should still be on its way"
    link.off()
    t0 = time.time()
    while link.ramping and time.time() - t0 < 8:
        time.sleep(0.02)
    assert link.present_volts() == pytest.approx(-10.0, abs=0.05)


def test_slew_outside_the_allowed_band_is_refused(link):
    with pytest.raises(ValueError):
        link.set_slew(0.0)
    with pytest.raises(ValueError):
        link.set_slew(laser_link.MAX_SLEW_V_PER_S * 2)


def test_the_dial_setting_shifts_current_without_moving_the_laser(link):
    before = _settle(link)
    link.set_front_panel_current(1.2)
    assert link.present_volts() == before, "changing the dial must send nothing"
    # -10 V now reads as 0.2 A, because that is what the dial would make it.
    assert link.state()["current_a"] == pytest.approx(0.2)


# --- the panel seam --------------------------------------------------------

def test_rigol_auto_never_picks_the_laser_generator(monkeypatch):
    """A nebulizer burst on a pump-current input is unrecoverable."""
    laser_res = f"USB0::0x1AB1::0x0643::{laser_link.LASER_SERIAL}::INSTR"
    neb_res = f"USB0::0x1AB1::0x0643::{panel.NEBULIZER_SERIAL}::INSTR"

    class _RM:
        def __init__(self, listing):
            self._listing = listing

        def list_resources(self):
            return tuple(self._listing)

    def _patch(listing):
        import pyvisa
        monkeypatch.setattr(pyvisa, "ResourceManager",
                            lambda *a, **k: _RM(listing))

    # Both present: the nebulizer's own serial wins.
    _patch([laser_res, neb_res])
    assert panel._pick_generator(exclude=laser_link.LASER_SERIAL) == neb_res

    # Laser's listed first: still not chosen.
    _patch([laser_res])
    assert panel._pick_generator(exclude=laser_link.LASER_SERIAL) is \
        panel._NO_SAFE_GENERATOR, "auto must refuse rather than take the laser"

    # Nothing on the bus: discovery as before.
    _patch([])
    assert panel._pick_generator(exclude=laser_link.LASER_SERIAL) is None


def test_laser_off_mounts_a_stub_that_explains_itself():
    app, session, link = panel._laser_app("off")
    assert session is None and link is None
    client = TestClient(app)
    r = client.get("/api/state")
    assert r.status_code == 200
    assert r.json()["available"] is False


def test_mounted_panel_serves_the_laser_and_its_generator_page():
    app = panel.create_panel(_sessions(), rigol="sim", scope="off", slow="off",
                             chopper="off", laser="sim")
    laser_app = _mounted(app, "/laser")
    client = TestClient(laser_app)

    r = client.get("/api/state")
    assert r.status_code == 200
    assert r.json()["available"] is True
    # The second generator's own DG822 page is nested under it.
    assert _mounted(laser_app, "/generator") is not None


def _operator_headers():
    from xsphere_daq import experiment
    key = experiment.load_operator_key(os.environ["XSPHERE_OPERATOR_KEY_FILE"])
    return {"X-Operator-Key": key}


def _panel(**kw):
    kw.setdefault("rigol", "sim")
    kw.setdefault("scope", "off")
    kw.setdefault("slow", "off")
    kw.setdefault("chopper", "off")
    kw.setdefault("laser", "sim")
    return panel.create_panel(_sessions(), **kw)


def test_the_panel_comes_up_at_zero_volts_changing_nothing():
    """Graceful startup: take the channel over, disturb no running laser."""
    app = _panel()
    with TestClient(app) as client:
        s = client.get("/laser/api/state").json()
        assert s["prepared"] is True
        assert s["output_on"] is True
        assert s["volts"] == pytest.approx(0.0), (
            "startup must leave MOD IN where it already was, not drive -10 V")
        assert s["enabled"] is False, "and it must come up locked"


def test_http_refuses_a_level_until_control_is_enabled():
    """Driven through the WHOLE panel, because that is what opens the laser.

    Starlette does not run a mounted sub-app's lifespan, so a TestClient on
    /laser alone would never reach _laser_connect and every call would be a
    503 "not up yet". The panel owning the lifecycle is the design; the test
    has to exercise it the same way.
    """
    app = _panel()
    op = _operator_headers()
    with TestClient(app) as client:
        # Locked: 409, and Enable is named as the fix.
        r = client.post("/laser/api/current", json={"amps": 1.5}, headers=op)
        assert r.status_code == 409 and "locked" in r.json()["detail"].lower()

        assert client.post("/laser/api/enable", json={}, headers=op).status_code == 200
        assert client.post("/laser/api/current", json={"amps": 1.5},
                           headers=op).status_code == 200

        # off is never gated, with or without the lock or the key
        client.post("/laser/api/disable", json={})
        assert client.post("/laser/api/off", json={}).status_code == 200


def test_enabling_and_the_guard_rails_are_operator_only():
    """A lock the AI can open, or a rail it can widen, is neither."""
    app = _panel()
    with TestClient(app) as client:
        assert client.post("/laser/api/enable", json={}).status_code == 403
        assert client.post("/laser/api/limits",
                           json={"max_amps": 2.0}).status_code == 403
        assert client.post("/laser/api/slew", json={"v_per_s": 90}).status_code == 403
        assert client.post("/laser/api/front-panel",
                           json={"amps": 1.5}).status_code == 403
        # ...but anyone may lock it again, and anyone may turn the laser off.
        assert client.post("/laser/api/disable", json={}).status_code == 200
        assert client.post("/laser/api/off", json={}).status_code == 200


def test_the_laser_is_closed_to_the_ai_until_the_one_arm_is_on():
    """The operator's single AI-access arm covers the nebulizer AND the laser."""
    app = _panel()
    op = _operator_headers()
    with TestClient(app) as client:
        client.post("/laser/api/enable", json={}, headers=op)   # operator unlocks

        # No key = the AI. AI access is off, so the laser is closed to it.
        r = client.post("/laser/api/current", json={"amps": 1.2})
        assert r.status_code == 403
        assert "AI access" in r.json()["detail"]

        # The operator's one button, on the Experiment surface.
        assert client.post("/experiment/api/access", json={"on": True},
                           headers=op).status_code == 200

        # Same keyless call now goes through: one arm, both instruments.
        assert client.post("/laser/api/current",
                           json={"amps": 1.2}).status_code == 200

        # Turning access off closes it again.
        client.post("/experiment/api/access", json={"on": False})
        assert client.post("/laser/api/current",
                           json={"amps": 1.3}).status_code == 403
        # ...and off still works for anyone.
        assert client.post("/laser/api/off", json={}).status_code == 200


def test_convert_endpoint_reports_the_operators_arithmetic():
    app = panel.create_panel(_sessions(), rigol="sim", scope="off", slow="off",
                             chopper="off", laser="sim")
    client = TestClient(_mounted(app, "/laser"))
    assert client.get("/api/convert", params={"amps": 1.5}).json()["volts"] == 5.0
    assert client.get("/api/convert", params={"volts": -10}).json()["amps"] == 0.0
