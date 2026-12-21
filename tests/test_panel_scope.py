"""The panel's ownership of the PicoScope 4824A.

The scope subsystem has its own tests; these cover the seam this repo owns —
that mounting it in the panel does not change what it can do, and that the
panel's lifespan opens and, above all, *releases* the device.

The teardown assertions are the point. A process that exits while ps4000a.dll
is mid-transfer can leave a thread spinning inside the DLL that survives
taskkill /F and holds the scope until it is physically unplugged, so
"shutdown released the handle" is a property worth pinning down rather than
assuming.

Hardware-free by construction: everything here runs the simulator, the "off"
stub, or a controller whose open() has been made to fail. Nothing loads the
native driver or reaches for an attached scope, so this is safe to run while
the rig is live.
"""
import asyncio
import time

import pytest

from xsphere_daq.panel import _scope_app, create_panel
from camera_dock import webapp  # noqa: E402  (panel wires sys.path on import)


def _sessions():
    return {"sim": webapp.CameraSession("sim", webapp.make_camera("sim"))}


def _controller(app):
    for r in app.routes:
        if getattr(r, "path", None) == "/scope":
            return r.app.state.controller
    return None


@pytest.fixture
def panel():
    """A panel with a simulated scope, and no generator to slow the test down."""
    return create_panel(_sessions(), rigol="off", scope="sim")


def test_building_the_panel_opens_nothing(panel):
    """Construction must be inert: the device is the lifespan's business.

    Same contract as the DG822 — if merely importing or mounting grabbed the
    scope, two panels could not coexist even long enough to report the clash.
    """
    assert _controller(panel).scope.is_open is False


def test_lifespan_opens_then_releases(panel):
    ctrl = _controller(panel)

    async def run():
        async with panel.router.lifespan_context(panel):
            assert ctrl.scope.is_open, "startup did not open the scope"
            assert ctrl.simulated, "test reached for real hardware"
        assert not ctrl.scope.is_open, "shutdown did not release the handle"

    asyncio.run(run())


def test_shutdown_releases_the_handle_with_a_stream_running(panel):
    """The case that actually happens: the panel goes down mid-acquisition.

    Stopping a stream is what the driver needs before the handle is closed, so
    a teardown that only works from idle is the one that strands the device.
    """
    ctrl = _controller(panel)

    async def run():
        async with panel.router.lifespan_context(panel):
            ctrl.start_stream(rate=250_000)
            await asyncio.sleep(0.6)
            assert ctrl.session.running, "stream never started; test proves nothing"
            stats = ctrl.stream_status()["stream"]["stats"]
            assert (stats.get("samples_per_channel") or 0) > 0
        assert not ctrl.session.running, "stream left running after shutdown"
        assert not ctrl.scope.is_open, "handle not released after shutdown"
        assert not ctrl.recorder.recording, "recorder left running after shutdown"

    asyncio.run(run())


def test_shutdown_releases_a_scope_waiting_forever_for_a_trigger(panel):
    """The worst teardown case scope mode adds: a normal-mode capture parked in
    the driver on a trigger that will never come. No timeout ends that wait —
    only the panel's teardown releasing it, before the handle is closed."""
    ctrl = _controller(panel)

    async def run():
        async with panel.router.lifespan_context(panel):
            # 3 V never crosses the simulator's 1.5 V tone: waits forever.
            assert ctrl.start_sweep(mode="normal", level=3.0,
                                    time_per_div=1e-3)["ok"]
            await asyncio.sleep(0.4)
            state = ctrl.sweep.state()
            assert state["running"] and state["indicator"] == "wait", (
                "scope never reached its endless wait; test proves nothing")
        assert not ctrl.sweep.running, "sweep thread left running after shutdown"
        assert not ctrl.scope.is_open, "handle not released after shutdown"

    started = time.perf_counter()
    asyncio.run(run())
    assert time.perf_counter() - started < 3.0, "teardown waited on the trigger"


def test_scope_off_mounts_a_stub_rather_than_leaving_a_404():
    """--scope off still needs something at /scope.

    The rail lists the entry unconditionally, so an unmounted prefix puts a
    bare 404 in the pane, which reads as a broken panel rather than as a
    deliberate configuration.
    """
    from fastapi.testclient import TestClient

    app, ctrl = _scope_app("off")
    assert ctrl is None, "off must give the lifespan nothing to open"

    with TestClient(app) as client:
        resp = client.get("/")
    assert resp.status_code == 503
    assert "disabled with --scope off" in resp.text


def test_a_scope_that_will_not_open_does_not_sink_the_panel(panel, monkeypatch):
    """An unreachable scope is a tab that says so, never a panel that will not start.

    open() is forced to fail rather than pointed at a bogus serial, so this
    never loads the native driver or touches an attached unit.
    """
    ctrl = _controller(panel)

    def boom(*a, **kw):
        raise RuntimeError("no scope here")

    monkeypatch.setattr(ctrl, "open", boom)

    async def run():
        async with panel.router.lifespan_context(panel):
            assert not ctrl.scope.is_open, "left half-open after a failed connect"
            assert isinstance(ctrl.status(), dict), "status must still answer for the tab"

    asyncio.run(run())          # must not raise, coming up or going down


def test_mounting_preserves_the_whole_command_surface(panel):
    """Mounting must not narrow what the scope can do.

    The CLI and the web page are both generated from the registry, and the
    scope repo's own parity test pins those two together. This pins the third
    surface: the same commands, reached through the panel's /scope mount.
    """
    from picoscope_4824a.registry import COMMANDS

    scope_app = next(r.app for r in panel.routes
                     if getattr(r, "path", None) == "/scope")
    mounted = {r.path for r in scope_app.routes}
    missing = [c.route for c in COMMANDS if c.route not in mounted]

    assert not missing, f"{len(missing)} command(s) lost when mounted: {missing}"
    # 29 until 2026-09-16 (the five sweep-* commands, scope mode), then 34
    # until 2026-10-14 (daq-* and the files library, eight more), then 42
    # until 2026-10-25 (sweep-run, from the scope-mode audit fixes: start or
    # re-arm in one step), then 43 until 2026-11-14 (daq-finish: end a run
    # without dropping the record under way, for the dashboard's record all).
    assert len(COMMANDS) == 44, (
        "the registry changed size; update this number deliberately so the "
        "CLI/page/panel parity claim stays honest")
