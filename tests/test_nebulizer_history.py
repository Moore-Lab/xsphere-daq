"""The history and the status report the generator's own output, not a cache.

Runs and lab-book entries time the mist by the history's ``nebulizer_on``. It
used to log the DG822 session's cached state, which only learns of an output
switched at the generator's front panel when a page polls /rigol/api/state: on
2026-10-29 the mist was stopped at 03:46:32 and the history said "on" until
03:47:40. conditions() (rig_status, the Experiment tab) showed the same cache.
Here the cached and live states are made to differ, and every row and status
must follow the live one, read with one query under the session's lock; when
the generator cannot be asked, the output is unknown, not the cache.

Hardware-free: a fake generator session, then the real DG822Session on its
simulator with the "front panel" switched behind its back. Safe to run while
the rig is live.
"""
import threading
import time

import xsphere_daq.panel  # noqa: F401  (first: it puts rigol_dg822 on sys.path)
from xsphere_daq import agent_mcp, slowlink
from xsphere_daq import rig as rigmod
from xsphere_daq.rig import Rig, load_config


class _OwnedLock:
    """A re-entrant lock that knows when it is held, so the fake can insist the
    output is only ever queried under the session's lock."""

    def __init__(self):
        self._lock = threading.RLock()
        self.depth = 0

    def __enter__(self):
        self._lock.acquire()
        self.depth += 1
        return self

    def __exit__(self, *exc):
        self.depth -= 1
        self._lock.release()


class FrontPanelRigol:
    """A DG822 session whose cache and instrument disagree, as they do after the
    output is switched at the generator's own front panel.

    ``cached`` is what the session last read; ``live`` is what the instrument
    answers to :OUTPut1:STATe? (None: no answer; an exception: raised)."""

    def __init__(self, cached=True, live=True):
        self.lock = _OwnedLock()
        self.cached = {"output": cached, "frequency": 113000.0, "amplitude": 10.0,
                       "offset": -5.0, "function": "sine", "off_at": None}
        self.live = live
        self.connected = True
        self.queries = 0
        self.full_reads = 0

    def channel(self, n):
        return dict(self.cached)

    def state(self, refresh=True):
        if refresh:
            self.full_reads += 1               # every setting of both channels
        return {"connected": self.connected, "sim": True, "error": ""}

    def require(self):
        return None, self                      # (waveform, output): output is us

    def get_state(self, n):
        assert self.lock.depth > 0, "output queried outside the session's lock"
        self.queries += 1
        if isinstance(self.live, Exception):
            raise self.live
        return self.live


def _rig(gen):
    return Rig({}, gen, slowlink.SimSlowLink(), load_config())


def _wait(pred, timeout=5.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout:
        if pred():
            return True
        time.sleep(0.02)
    return False


def test_the_history_row_follows_the_generator_not_its_cache():
    gen = FrontPanelRigol(cached=True, live=True)
    rig = _rig(gen)
    assert rig._compact()["nebulizer_on"] is True
    gen.live = False                           # switched off at the front panel
    assert rig._compact()["nebulizer_on"] is False
    gen.cached["output"], gen.live = False, True    # on there, the cache saying off
    assert rig._compact()["nebulizer_on"] is True
    # One query a tick, and never a read of the whole instrument.
    assert gen.queries == 3 and gen.full_reads == 0


def test_an_output_the_generator_cannot_report_is_unknown_not_the_cache():
    gen = FrontPanelRigol(cached=True, live=None)   # the query went unanswered
    rig = _rig(gen)
    assert rig._compact()["nebulizer_on"] is None
    gen.live = OSError("VI_ERROR_CONN_LOST")
    assert rig._compact()["nebulizer_on"] is None
    gen.live, gen.connected = True, False           # the session let go of it
    assert rig._compact()["nebulizer_on"] is None
    assert gen.queries == 2                         # nothing to ask once let go


class _DeadVisaSession:
    """The generator's VISA resource after it re-arrived on USB: every call
    fails, as pyvisa's do with VI_ERROR_CONN_LOST."""

    timeout, read_termination, write_termination = 5000, "\n", "\n"

    def _gone(self, *a):
        raise OSError("VI_ERROR_CONN_LOST (-1073807194)")

    write = write_raw = query = clear = close = _gone


def test_a_lost_link_closes_the_session_and_a_reconnect_brings_it_back():
    """11-12: the DG822 re-arrived on USB; with no /rigol page polling, the
    panel kept reporting it connected. The nebulizer check now lets the
    session find the dead link and close itself, and connect recovers it."""
    from rigol_dg822.sim import reset_simulated_instrument
    from rigol_dg822.webapp import DG822Session, start, stop

    reset_simulated_instrument()
    s = DG822Session(simulate=True)
    start(s)
    assert s.ok, s.error
    rig = _rig(s)
    try:
        s.controller.connection._instrument = _DeadVisaSession()     # pulled
        neb = rig.conditions()["nebulizer"]
        assert neb["available"] is False and neb["output"] is None
        assert "lost the DG822" in neb["error"] and "press connect" in neb["error"]
        assert not s.ok and s.state(refresh=False)["connected"] is False
        assert "lost the DG822" in _generator_item(rig.conditions())["msg"]
        s.connect(simulate=True)                                     # the page's connect
        neb = rig.conditions()["nebulizer"]
        assert neb["available"] is True and neb["output"] is False
    finally:
        stop(s)


def _generator_item(cond):
    return next(i for i in cond["readiness"]["items"] if i["id"] == "generator")


def test_the_status_follows_the_generator_not_its_cache():
    gen = FrontPanelRigol(cached=True, live=False)  # switched off at the front panel
    rig = _rig(gen)
    cond = rig.conditions()
    assert cond["nebulizer"]["output"] is False
    assert _generator_item(cond)["msg"] == "generator connected, nebulizer output off"
    gen.cached["output"], gen.live = False, True    # on there, the cache saying off
    cond = rig.conditions()
    assert cond["nebulizer"]["output"] is True
    assert _generator_item(cond)["msg"] == "nebulizer output is already ON"
    assert gen.queries == 2 and gen.full_reads == 0


def test_rig_status_says_unknown_when_the_generator_cannot_be_asked(monkeypatch):
    gen = FrontPanelRigol(cached=True, live=None)   # no answer; the cache says on
    rig = _rig(gen)
    cond = rig.conditions()
    assert cond["nebulizer"]["output"] is None and not cond["nebulizer"]["available"]
    assert "could not read CH1" in _generator_item(cond)["msg"]    # not "already ON"
    monkeypatch.setattr(agent_mcp, "_req", lambda *a, **k: (200, cond))
    text = agent_mcp.t_rig_status({})[0]["text"]
    assert "Nebulizer: UNAVAILABLE" in text and "output unknown" in text
    gen.live = False
    monkeypatch.setattr(agent_mcp, "_req", lambda *a, **k: (200, rig.conditions()))
    text = agent_mcp.t_rig_status({})[0]["text"]
    assert "Nebulizer: available" in text and "output off" in text


def test_the_sampler_logs_a_front_panel_switch_within_a_tick(monkeypatch):
    monkeypatch.setattr(rigmod, "HISTORY_EVERY_S", 0.05)
    gen = FrontPanelRigol(cached=True, live=True)
    rig = _rig(gen)
    rig.start()
    try:
        assert _wait(lambda: [r["nebulizer_on"] for r in rig.history(1)][-1:] == [True])
        gen.live = False                       # the cache still says on
        assert _wait(lambda: rig.history(1)[-1]["nebulizer_on"] is False)
    finally:
        rig.stop()


def test_a_front_panel_switch_reaches_history_and_status_through_the_real_session():
    from rigol_dg822.sim import reset_simulated_instrument
    from rigol_dg822.webapp import DG822Session, start, stop

    reset_simulated_instrument()
    s = DG822Session(simulate=True)
    start(s)
    assert s.ok, s.error
    inst = s.controller.connection._instrument      # the simulated DG822 itself
    rig = _rig(s)
    n = rig.neb_channel

    def cached():
        return s.state(refresh=False)["channels"][str(n)]["output"]

    try:
        s.set_output(n, True)                  # a continuous run, as on 10-29
        assert rig._compact()["nebulizer_on"] is True
        inst.channels[n].output = False        # Output pressed on the DG822 itself
        assert cached() is True                # the session has not noticed...
        assert rig._compact()["nebulizer_on"] is False      # ...the history has
        assert rig.conditions()["nebulizer"]["output"] is False     # ...and the status
        s.set_output(n, False)
        inst.channels[n].output = True         # and switched on there
        assert cached() is False
        assert rig._compact()["nebulizer_on"] is True
        assert rig.conditions()["nebulizer"]["output"] is True
        assert inst.unanswered == []           # nothing the DG822 would leave hanging
    finally:
        stop(s)
