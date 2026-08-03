"""xsphere-daq fast-control panel — the top-level web surface.

Composes the fast-control subsystems into one app so the whole rig runs from a
single process (one uvicorn, one browser window):

    /            shell — persistent tabs over everything below
    /cameras     camera dock (camera_dock.webapp): live streams, controls,
                 recording, timelapse, presets
    /analysis    droplet analysis (analysis.droplab.server): detect, track,
                 distributions, longitudinal — on the dock's recordings

The shell keeps a tab bar across the top: Home, Analysis, and one tab per
camera, created when that camera connects. Tabs hold their state (each is a
live iframe onto the subsystem), any tab can be popped out into its own
window, and only the visible pane streams video.

The panel owns the lifecycle: it connects the cameras on startup and releases
them on shutdown, mounting the dock with ``manage_lifecycle=False`` so there is
a single, top-level place that brings the rig up and down. Subsystems are
mounted defensively — an analysis stack that fails to import (missing scipy,
say) leaves a tab that explains itself instead of taking the rig down.

Run it::

    python -m xsphere_daq.panel zelux --host 0.0.0.0 --port 8000
    python -m xsphere_daq.panel sim --port 8000        # hardware-free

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


def create_panel(sessions: dict):
    """Build the top-level FastAPI panel: shell at / + subsystems mounted under it."""
    from contextlib import asynccontextmanager

    from fastapi import FastAPI, HTTPException
    from fastapi.responses import FileResponse

    cam_app = webapp.create_app(sessions, manage_lifecycle=False)
    ana_app = _analysis_app()

    @asynccontextmanager
    async def lifespan(app):
        webapp.start_all(sessions)            # bring the rig up
        try:
            yield
        finally:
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
    return app


def serve(camera_names, host: str = "127.0.0.1", port: int = 8000) -> None:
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
    app = create_panel(sessions)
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
                             "zelux:12345, sim). Unknown or paused tokens still "
                             "appear in the panel, marked unavailable.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    serve(args.cameras, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
