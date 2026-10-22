"""xsphere-daq fast-control panel — the top-level web surface.

Composes the fast-control subsystems into one app so the whole rig runs from a
single process (one uvicorn, one browser window):

    /            shell — persistent tabs over everything below
    /dashboard   every camera and the generator on one screen, packed to fit
                 the window (-> static/dashboard.html; built on the subsystems'
                 own APIs)
    /cameras     camera dock (camera_dock.webapp): live streams, controls,
                 recording, timelapse, presets
    /analysis    droplet analysis (analysis.droplab.server): detect, track,
                 distributions, longitudinal — on the dock's recordings
    /rigol       Rigol DG822 signal generator (rigol_dg822.webapp): per-channel
                 waveform setup, arbitrary waveforms, output enable
    /scope       PicoScope 4824A oscilloscope (picoscope_4824a.webapp): channel
                 setup, live min/max envelope, streaming capture to HDF5
    /experiment  the experiment surface (xsphere_daq.experiment): whether the
                 rig is ready to nebulize, slow-control conditions and vapour
                 saturation, nebulizer bursts (the operator's, or the AI's
                 while armed) filed with their conditions in a journal, and
                 run lists the operator approves. The Experiment tab, and the
                 API the AI's tools (xsphere_daq.agent_mcp) talk to
    /slow        the dashboard's slow-control subset (xsphere_daq.slowpanel):
                 valves, chamber turbo, zone setpoint / PV — proxied to the Pi

The shell keeps a tab bar across the top: Home, Analysis, and one tab per
camera, created when that camera connects. Tabs hold their state (each is a
live iframe onto the subsystem), any tab can be popped out into its own
window, and only the visible pane streams video.

The panel owns the lifecycle: it connects the cameras on startup and releases
them on shutdown, mounting the dock with ``manage_lifecycle=False`` so there is
a single, top-level place that brings the rig up and down. The DG822 session is
owned the same way — opened on startup, and on shutdown switched to outputs-off
before the VISA resource is released (see _rigol_safe_stop for why that is the
safe state and not merely the tidy one). The scope is owned the same way, and
its teardown matters more than most: a process that exits while the ps4000a
driver is mid-transfer can leave a thread spinning inside the DLL that survives
taskkill /F and holds the device until it is physically re-plugged (see
_scope_safe_stop). Subsystems are mounted defensively —
an analysis stack that fails to import (missing scipy, say), or a generator with
no VISA backend, leaves a tab that explains itself instead of taking the rig
down.

Run it::

    python -m xsphere_daq.panel zelux --host 0.0.0.0 --port 8000
    python -m xsphere_daq.panel sim --port 8000        # hardware-free
    python -m xsphere_daq.panel sim --port 8000 --rigol sim
    python -m xsphere_daq.panel zelux --rigol USB0::0x1AB1::0x0643::DG8A00::INSTR
    python -m xsphere_daq.panel zelux --rigol off      # cameras only
    python -m xsphere_daq.panel sim --scope sim        # simulated scope too
    python -m xsphere_daq.panel zelux --scope off      # no scope

Then open http://<host>:<port>/.
"""

from __future__ import annotations

import argparse
import os
import sys
import threading

# The camera dock is a submodule at <repo>/xsphere-camera-dock; put it on the path
# so ``camera_dock`` (and the ``analysis`` package beside it) import.
# Dependency direction is top -> subsystems.
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DOCK = os.path.join(_REPO, "xsphere-camera-dock")
if _DOCK not in sys.path:
    sys.path.insert(0, _DOCK)

# The Rigol DG822 is the same arrangement at <repo>/xsphere-rigol-dg822; put it
# on the path so ``rigol_dg822`` imports. Dependency direction is top ->
# subsystems. Unlike the dock it is NOT imported here: it is optional, so the
# import happens inside _rigol_app where a failure becomes a page.
_RIGOL = os.path.join(_REPO, "xsphere-rigol-dg822")
if _RIGOL not in sys.path:
    sys.path.insert(0, _RIGOL)

# The PicoScope 4824A is the same arrangement at <repo>/picoscope-4824a. Also
# optional, also imported inside its _scope_app so a missing ps4000a runtime
# becomes a page rather than a panel that will not start.
_SCOPE = os.path.join(_REPO, "picoscope-4824a")
if _SCOPE not in sys.path:
    sys.path.insert(0, _SCOPE)

from camera_dock import webapp  # noqa: E402  (after sys.path wiring)

_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
_DOCK_STATIC = os.path.join(_DOCK, "camera_dock", "static")


def _unavailable_app(title: str, reason: str):
    """Stand-in for a subsystem that could not be imported.

    Mirrors the dock's never-raise driver policy at the subsystem level: the
    panel still starts, and the tab explains what is missing.
    """
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse

    stub = FastAPI(title=f"{title} (unavailable)")

    @stub.get("/")
    def index():
        return HTMLResponse(
            "<!doctype html><meta charset='utf-8'>"
            "<body style=\"margin:0;background:#111;color:#ddd;"
            "font-family:system-ui,sans-serif;padding:24px\">"
            f"<h2 style='color:#c77'>{title} is unavailable</h2>"
            f"<pre style='white-space:pre-wrap;color:#bbb'>{reason}</pre>"
            "<p style='color:#888'>The rest of the panel is unaffected. "
            "Install the missing dependency and restart.</p></body>",
            status_code=503)

    return stub


def _analysis_app():
    """The droplab analysis app, or a stub explaining why it is missing."""
    try:
        from analysis.droplab.server import create_app as create_analysis
        return create_analysis()
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Droplet analysis", f"{type(exc).__name__}: {exc}")


def _rigol_app(spec: str):
    """The Rigol DG822 app and its session, or a stub explaining what is missing.

    ``spec`` is the --rigol value: a VISA resource string, "sim", "auto" or
    "off". Returns ``(app, session)``; the session is None whenever there is
    nothing for the panel's lifecycle to open and close.

    The object handed to create_app is a ``DG822Session``, not a bare
    DG822Controller: the session is what owns the lock, the last-known state the
    instrument has no getter for, and the timed-output timers, and every endpoint
    calls session methods. Passing the controller instead type-checks nowhere and
    fails at the first request with ``'DG822Controller' object has no attribute
    'state'`` — a 503 on every poll, on a page that otherwise looks fine.

    Same shape as _analysis_app, and for the same reason: a missing pyvisa, an
    absent VISA runtime, or a rigol_dg822 that is mid-rewrite has to become a
    tab that says so, never a panel that will not start.
    """
    if spec == "off":
        # The rail lists this entry unconditionally (static addEntry in
        # shell.js), so "off" still needs something at /rigol: an unmounted
        # prefix puts a bare 404 in the pane, which reads as a broken panel
        # rather than as a deliberate configuration.
        return _unavailable_app("Rigol DG822", "disabled with --rigol off"), None
    try:
        from rigol_dg822.webapp import DG822Session, create_app as create_rigol
        # "auto" leaves the resource unset, which is what makes session.start()
        # discover the bus; "sim" asks for the simulator by name. Constructing
        # the session opens nothing — the instrument is the lifespan's business.
        if spec == "sim":
            session = DG822Session(simulate=True)
        else:
            session = DG822Session(None if spec == "auto" else spec)
        return create_rigol(session, manage_lifecycle=False), session
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Rigol DG822", f"{type(exc).__name__}: {exc}"), None


def _rigol_connect(session) -> None:
    """Open the DG822 session. Never raises.

    An instrument that is unplugged, a machine with no VISA backend installed,
    or a SCPI timeout leaves the session marked not-ok and the tab explaining
    why — exactly what an unreachable camera does. None of it may reach the CLI
    as a traceback.

    Note what "auto" deliberately does NOT do: ``session.start()`` discovers
    hardware and takes the first real instrument, and stops there rather than
    falling through to the simulator. An operator who believes they are driving
    a coil must never be handed a simulation because the USB cable was loose;
    the simulator is chosen on purpose, with --rigol sim or from the page.
    """
    if session is None:
        return
    from rigol_dg822.webapp import start as rigol_start
    rigol_start(session)                      # never raises; records ok/error


def _rigol_safe_stop(session) -> None:
    """Put the generator in its safe state, then release the VISA session.

    SAFE HERE MEANS OUTPUTS OFF, and that is a choice, not housekeeping. The two
    failure modes point opposite ways: an output left driving after the last
    process that could switch it off has exited is a hardware hazard on a rig
    that is often unattended, while cutting an output mid-measurement destroys
    the run. This takes outputs-off because the panel's graceful path (POST
    /shutdown) finalizes recordings first, so by the time this runs the
    measurement is already over — and because a lost run can be repeated whereas
    a hazard with no owner left to clear it cannot. launch_daq.bat tells the
    operator that outputs drop at shutdown so it is never a surprise.

    Waveform, frequency, amplitude and phase are deliberately left alone: they
    are the operator's setup, harmless with the outputs off, and resetting the
    instrument would make every restart begin by re-entering the run.

    Delegated to ``webapp.stop`` rather than reimplemented here, because the
    session owns two things the panel cannot see: the pending timed-output
    timers, which must be cancelled or a live threading.Timer outlives the
    server and fires at a closed session, and the order — outputs off BEFORE the
    resource is released, since releasing first leaves no route to the outputs
    at all.
    """
    if session is None:
        return
    from rigol_dg822.webapp import stop as rigol_stop
    rigol_stop(session)                       # never raises


def _scope_app(spec: str):
    """The PicoScope 4824A app and its controller, or a stub explaining what is missing.

    ``spec`` is the --scope value: a unit serial, "sim", "auto" or "off".
    Returns ``(app, controller)``; the controller is None whenever there is
    nothing for the panel's lifecycle to open and close.

    Same never-sink-the-panel contract as _rigol_app: no ps4000a.dll on the
    machine (the SDK is a separate install) has to become a tab that says so.
    """
    if spec == "off":
        # Same reason as the Rigol: the rail lists the entry unconditionally,
        # so "off" still needs something at /scope or the pane shows a bare 404.
        return _unavailable_app("PicoScope 4824A", "disabled with --scope off"), None
    try:
        from picoscope_4824a.controller import ScopeController
        from picoscope_4824a.webapp import create_app as create_scope
        # Constructing the controller opens nothing — the unit is the
        # lifespan's business, exactly as with the DG822.
        ctrl = ScopeController(simulate=(spec == "sim"))
        return create_scope(ctrl, manage_lifecycle=False), ctrl
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("PicoScope 4824A", f"{type(exc).__name__}: {exc}"), None


def _slow_link(spec: str):
    """The one link to slow control, from the --slow value, or None.

    'auto' for the lab's xbox-pi, a URL, 'sim', or 'off'. Slow control stays a
    separate system; this is a client of its public web API, nothing more (see
    slowlink.py). One per panel, so everything that talks to slow control
    polls the Pi through one cache.
    """
    try:
        from . import slowlink
        return slowlink.make(spec)
    except Exception:                         # never sink the panel
        return None


def _experiment_app(sessions: dict, rig_session, link, runs_dir: str,
                    roles: str = "", key_file: str = None):
    """The experiment surface and its run executor, or a stub saying why not.

    ``link`` is the slow-control link (_slow_link) it reads conditions from
    and, for approved run lists only, writes a few setpoints to.

    Returns ``(app, start, stop)``. Same never-sink-the-panel contract as the
    instruments: a bad experiment.json becomes a tab that explains itself.
    """
    try:
        from . import experiment, rig as rigmod
        if link is None:
            raise RuntimeError("the slow-control link could not be built")
        rig = rigmod.Rig(sessions, rig_session, link)
        rig.override_roles(roles)
        app = experiment.create_app(rig, runs_dir, key_file=key_file)
        # The Experiment tab asks for the key once per browser (operator-only
        # actions: arming AI bursts, approving run lists, your own bursts).
        # Where it is and a fingerprint, never the key itself: an AI that
        # starts a panel reads this console.
        print(f"Experiment tab operator key: in {app.state.operator_key_file}"
              f" (fingerprint {app.state.operator_key_fingerprint})", flush=True)
        return app, app.state.start, app.state.stop
    except Exception as exc:                  # never sink the panel
        stub = _unavailable_app("Experiment / runs", f"{type(exc).__name__}: {exc}")
        return stub, (lambda: None), (lambda: None)


def _slow_app(link):
    """The dashboard's slow-control subset at /slow (slowpanel.py), or a stub.

    The dashboard reads it to draw the valve, turbo and temperature cards, and
    writes through it — only the states slowpanel.SETTABLE lists, with the
    Pi's own locks still in front of the valves and the pump.
    """
    try:
        from . import slowpanel
        if link is None:
            raise RuntimeError("the slow-control link could not be built")
        return slowpanel.create_app(link)
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Slow control", f"{type(exc).__name__}: {exc}")


def _scope_connect(ctrl, spec: str) -> None:
    """Open the scope. Never raises.

    A unit that is unplugged, or an SDK that is not installed, leaves the
    controller closed and the tab marked unavailable — what an unreachable
    camera does. None of it may reach the CLI as a traceback.
    """
    if ctrl is None:
        return
    try:
        # "auto" and "sim" both take the first unit found; any other spec names
        # the serial outright.
        ctrl.open(None if spec in ("auto", "sim") else spec)
    except Exception:
        pass                                  # controller carries its own error state


def _scope_safe_stop(ctrl) -> None:
    """Drop the AWG output, then bring the driver down and release the unit.

    ``ScopeController.shutdown`` is the load-bearing half, and it is not
    tidiness: a process that exits while ps4000a.dll is mid-transfer can leave a
    thread spinning inside the DLL that outlives even taskkill /F, holding the
    device until it is physically re-plugged. It stops the recorder (which
    finalizes the HDF5 file), stops the stream, then closes the unit.

    The siggen-off ahead of it mirrors _rigol_safe_stop's ordering for the same
    reason — an output left driving with no process left to clear it is the one
    failure here that touches hardware — and it must come first because
    ``siggen_off`` needs an open handle. It is belt-and-braces rather than
    strictly required (the 4824A is bus-powered, so its output does not outlive
    the handle the way a mains-powered benchtop generator's does), but it costs
    one call and removes any reliance on what close() happens to do to the AWG.
    """
    if ctrl is None:
        return
    try:
        ctrl.siggen_off()
    except Exception:
        pass                                  # not open, or no AWG in use
    try:
        ctrl.shutdown()
    except Exception:
        pass


def create_panel(sessions: dict, rigol: str = "auto", scope: str = "auto",
                 slow: str = "off", runs_dir: str = "", roles: str = ""):
    """Build the top-level FastAPI panel: shell at / + subsystems mounted under it.

    ``slow`` defaults to "off" here, unlike the instruments: "auto" reaches
    across the network to another system, so a panel built in a test or a
    script must ask for it. The command line (serve/main) defaults to "auto".
    """
    from contextlib import asynccontextmanager

    from fastapi import FastAPI, HTTPException
    from fastapi.responses import FileResponse, RedirectResponse

    cam_app = webapp.create_app(sessions, manage_lifecycle=False)
    ana_app = _analysis_app()
    rig_app, rig_session = _rigol_app(rigol)
    scope_app, scope_ctrl = _scope_app(scope)
    slow_link = _slow_link(slow)
    slow_app = _slow_app(slow_link)
    exp_app, exp_start, exp_stop = _experiment_app(
        sessions, rig_session, slow_link,
        # A simulated cryostat keeps its runs apart, so test runs never land in
        # the real run history the operator and the AI read from.
        runs_dir or os.path.join(_REPO, "runs-sim" if slow == "sim" else "runs"), roles,
        # ...and its own operator key, so a panel started for testing can never
        # load, create or reveal the one that unlocks the rig.
        key_file=os.path.join(_REPO, "runs-sim", "operator.key") if slow == "sim" else None)

    @asynccontextmanager
    async def lifespan(app):
        webapp.start_all(sessions)            # bring the rig up
        _rigol_connect(rig_session)
        _scope_connect(scope_ctrl, scope)
        exp_start()                           # conditions history + run executor
        try:
            yield
        finally:
            # A run list in progress is aborted before anything else goes: its
            # executor switches the nebulizer off as it stops, and must not be
            # left driving instruments that are being torn down under it.
            exp_stop()
            # Outputs off first: it is the only step here that clears a physical
            # hazard, so it must not queue behind another subsystem's teardown.
            _rigol_safe_stop(rig_session)
            # Then the scope: releasing the ps4000a handle cleanly is what keeps
            # the next run from meeting a device held by a zombie thread.
            _scope_safe_stop(scope_ctrl)
            # Starlette does not run a mounted sub-app's lifespan, so the
            # panel runs droplab's cleanup itself (releases open video files).
            for hook in getattr(ana_app.state, "shutdown_hooks", []):
                try:
                    hook()
                except Exception:
                    pass
            webapp.stop_all(sessions)

    app = FastAPI(lifespan=lifespan, title="xsphere-daq fast control")

    # Read from disk per request and edited constantly, so never let a browser
    # cache them: a stale shell.css/js silently reverts fixes and costs an hour
    # of debugging something that is already correct on disk. Matches the dock's
    # own policy (camera_dock/webapp.py `_page`).
    def _page(path: str):
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    @app.get("/")
    def shell():
        return _page(os.path.join(_STATIC, "shell.html"))

    # The dashboard (every camera and the generator on one screen) is a page in
    # static/, served by static_file below like the shell's own assets. That is
    # deliberate: it is read from disk per request, so it reaches a panel that
    # was started before it existed — and restarting this panel switches the
    # generator outputs off, which is not a price to pay for a new page. These
    # are just memorable aliases for it.
    @app.get("/dashboard")
    def dashboard():
        return RedirectResponse(url="static/dashboard.html")

    @app.get("/dashboard/")
    def dashboard_slash():
        return RedirectResponse(url="../static/dashboard.html")

    @app.get("/static/{fname}")
    def static_file(fname: str):
        path = os.path.join(_STATIC, os.path.basename(fname))
        if not os.path.isfile(path):
            raise HTTPException(404)
        return _page(path)

    @app.get("/favicon.ico")
    def favicon():
        path = os.path.join(_DOCK_STATIC, "xsphere.ico")
        if not os.path.isfile(path):
            raise HTTPException(404)
        return FileResponse(path)

    @app.post("/shutdown")
    def shutdown():
        """Bring the rig down gracefully: finalize recordings, then exit.

        Ctrl+C is deliberately an instant kill that discards a running recording
        (camera_dock.webapp._stop_locked), so this is the path that actually
        writes the files. It returns immediately and does the work on a
        background thread — encoding a long recording can take minutes, and the
        browser must not sit on an open request for it.

        NOTE: like every other mutating endpoint here, this is unauthenticated.
        With --host 0.0.0.0 anyone who can reach the port can stop the rig.
        """
        server = getattr(app.state, "server", None)
        if server is None:                    # imported/mounted, not run by serve()
            raise HTTPException(501, "no server to shut down")
        if getattr(app.state, "shutting_down", False):
            return {"shutting_down": True, "finalizing": []}
        app.state.shutting_down = True
        recording = [n for n, s in sessions.items() if s.rec_state == "recording"]

        def run():
            try:
                webapp.finalize_recordings(sessions)
            finally:
                server.should_exit = True     # uvicorn then runs lifespan shutdown
        threading.Thread(target=run, name="shutdown", daemon=True).start()
        return {"shutting_down": True, "finalizing": recording}

    app.mount("/cameras", cam_app)
    app.mount("/analysis", ana_app)
    app.mount("/rigol", rig_app)
    app.mount("/scope", scope_app)
    app.mount("/experiment", exp_app)
    app.mount("/slow", slow_app)
    return app


def serve(camera_names, host: str = "127.0.0.1", port: int = 8000,
          rigol: str = "auto", scope: str = "auto", slow: str = "auto",
          roles: str = "") -> None:
    import uvicorn
    sessions = {}
    for tok in camera_names:
        key = tok.replace(":", "-")           # URL-safe /cameras/cam/{key}
        if key in sessions:
            raise SystemExit(f"duplicate camera '{tok}' — each must be distinct")
        sessions[key] = webapp.CameraSession(key, webapp.make_camera(tok))
    # timeout_graceful_shutdown is load-bearing, not tuning: uvicorn drains open
    # connections BEFORE running lifespan shutdown, and an MJPEG stream only ends
    # when its camera goes away — which is what lifespan shutdown does. Without a
    # bound, Ctrl+C with a browser watching hangs forever and the only way out
    # (a second Ctrl+C) force-exits, skipping camera teardown entirely.
    #
    # Built as a Server rather than uvicorn.run() so POST /shutdown can ask it to
    # exit (server.should_exit) — os.kill(SIGINT) is not reliable on Windows.
    app = create_panel(sessions, rigol=rigol, scope=scope, slow=slow, roles=roles)
    config = uvicorn.Config(app, host=host, port=port, timeout_graceful_shutdown=5)
    server = uvicorn.Server(config)
    app.state.server = server
    server.run()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Launch the xsphere-daq fast-control panel.")
    parser.add_argument("cameras", nargs="+",
                        help="cameras to bring up: a driver token, or "
                             "token:SERIAL for a specific unit (e.g. zelux, "
                             "zelux:12345, ids:4103060588, sim). Unknown or "
                             "paused tokens still "
                             "appear in the panel, marked unavailable.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--rigol", default="auto", metavar="SPEC",
                        help="which DG822 signal generator the /rigol page "
                             "opens with: a VISA resource string (e.g. "
                             "USB0::0x1AB1::0x0643::DG8A00::INSTR), 'sim' for "
                             "the simulated instrument, 'auto' to discover one "
                             "on startup (default), or 'off' to leave the "
                             "subsystem out. A generator that does not answer "
                             "still gets a tab, marked unavailable. NOTE: the "
                             "panel switches both outputs OFF when it shuts "
                             "down.")
    parser.add_argument("--scope", default="auto", metavar="SPEC",
                        help="which PicoScope 4824A the /scope page opens "
                             "with: a unit serial, 'sim' for the simulated "
                             "scope, 'auto' to open the first one found "
                             "(default), or 'off' to leave the subsystem out. "
                             "A scope that does not answer still gets a tab, "
                             "marked unavailable.")
    parser.add_argument("--slow", default="auto", metavar="SPEC",
                        help="the slow-control web app the Experiment tab reads "
                             "conditions from (pressure, cube temperatures, "
                             "gradients): 'auto' for http://xbox-pi:8088 "
                             "(default), a URL, 'sim' for a simulated "
                             "cryostat, or 'off'. An APPROVED run list may "
                             "set the setpoints listed in experiment.json, "
                             "within its limits; the dashboard's slow-control "
                             "cards (LN2 and pneumatic valves, chamber turbo, "
                             "zone setpoint / PV) write through it too, behind "
                             "the Pi's own locks.")
    parser.add_argument("--roles", default="", metavar="ROLE=CAM,...",
                        help="point experiment roles at other cameras than "
                             "experiment.json says, e.g. "
                             "'wide=sim,scatter=sim-2' for a simulated panel.")
    args = parser.parse_args()
    serve(args.cameras, host=args.host, port=args.port, rigol=args.rigol,
          scope=args.scope, slow=args.slow, roles=args.roles)


if __name__ == "__main__":
    main()
