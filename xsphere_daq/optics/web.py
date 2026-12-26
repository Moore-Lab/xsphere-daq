"""The Optics page: the laser table's drawing with the rig's readings on it, and a Demo of the light and the push.

GET only for the rig: nothing here can move, set or switch anything. The POSTs are calculations.

No ``from __future__ import annotations`` in this module (FastAPI reads the route signatures).
"""
import math
import os
from typing import Callable, Dict, Optional

from opticnet.view import STATIC as BENCH

from . import PAGE, RIG
from .live import Live, http_sources
from .model import OpticsModel

PRESETS = [
    {"id": "empty", "name": "Empty trap, 100 mW of IR", "text": "The settings of 4 December: 2 A, waveplate at 75 deg.",
     "state": {"laser_a": 2.0, "plate_deg": 75, "drop_um": 0, "drive": "none"}},
    {"id": "hold", "name": "A 65 um droplet in the beams",
     "text": "The IR pushes it along the slot; it takes about half of the green off the readout QPD.",
     "state": {"laser_a": 2.0, "plate_deg": 75, "drop_um": 65, "drive": "none"}},
    {"id": "z", "name": "z drive: laser current at resonance", "text": "1.5 +- 0.5 A at the droplet's z frequency.",
     "state": {"laser_a": 1.5, "plate_deg": 75, "drop_um": 65, "drive": "laser", "drive_hz": 11, "drive_amp": 0.5}},
    {"id": "y", "name": "y drive: tip-tilt Y at resonance",
     "text": "60 V peak to peak on piezo Y walks the IR up and down across the droplet.",
     "state": {"laser_a": 2.0, "plate_deg": 75, "drop_um": 65, "drive": "tt_y", "drive_hz": 128.8, "drive_amp": 60}},
    {"id": "x", "name": "x drive: tip-tilt X at resonance", "text": "The same across the slot.",
     "state": {"laser_a": 2.0, "plate_deg": 75, "drop_um": 65, "drive": "tt_x", "drive_hz": 120, "drive_amp": 60}},
    {"id": "chop", "name": "Chopped IR", "text": "The chopper switches the push on and off, below resonance.",
     "state": {"laser_a": 2.0, "plate_deg": 75, "drop_um": 65, "drive": "chopper", "drive_hz": 20}},
    {"id": "walk", "name": "IR walked off the droplet", "text": "Tip-tilt Y turned 35 V: the push drops and turns sideways.",
     "state": {"laser_a": 2.0, "plate_deg": 75, "drop_um": 65, "tt_y": 69.4, "drive": "none"}},
    {"id": "nogreen", "name": "1.0 A: IR but no green", "text": "The green starts near 1.1 A; the readout is blind below it.",
     "state": {"laser_a": 1.0, "plate_deg": 75, "drop_um": 65, "drive": "none"}},
]


def _clean(x):
    """JSON-safe: numpy numbers to Python, NaN and infinity to null."""
    if isinstance(x, dict):
        return {str(k): _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    if hasattr(x, "item") and not hasattr(x, "tolist"):
        x = x.item()
    elif hasattr(x, "tolist"):
        return _clean(x.tolist())
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


def create_app(sources: Dict[str, Callable[[], dict]], model: Optional[OpticsModel] = None,
               log_folder: Optional[Callable] = None, panel: str = ""):
    """The Optics page's FastAPI app. ``sources``: see live.py. ``panel``: where the page finds the cameras
    ("" = the panel it is served from)."""
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import FileResponse, JSONResponse

    app = FastAPI(title="Optics (laser table model)")
    m = model or OpticsModel()
    live = Live(m, sources, log_folder)
    app.state.model, app.state.live = m, live

    def ok(data):
        return JSONResponse(_clean(data))

    def calc(fn, given):
        try:
            return ok(fn(given))
        except ValueError as exc:
            raise HTTPException(422, str(exc))

    def page(path, **kw):
        return FileResponse(path, headers={"Cache-Control": "no-cache"}, **kw)

    def script(folder, fname):
        """A file of the page. The type is said here: Windows may call .js plain text, and a browser refuses that
        for a module."""
        path = os.path.join(folder, os.path.basename(fname))
        kind = {".js": "text/javascript", ".css": "text/css"}.get(os.path.splitext(path)[1])
        if kind is None or not os.path.isfile(path):
            raise HTTPException(404, "no such file")
        return page(path, media_type=kind)

    @app.get("/")
    def index():
        return page(os.path.join(PAGE, "index.html"))

    @app.get("/page/{fname}")
    def own(fname: str):
        return script(PAGE, fname)

    @app.get("/bench/{fname}")
    def bench(fname: str):
        """optics-suite's interactive drawing."""
        return script(BENCH, fname)

    @app.get("/api/layout")
    def layout():
        return ok({**m.layout(), "panel": panel})

    @app.get("/api/presets")
    def presets():
        return ok({"presets": PRESETS})

    @app.get("/api/live")
    def get_live():
        return ok(live.get())

    @app.get("/api/netlist")
    def netlist():
        return page(os.path.join(RIG, "xsphere-optics.osch"), media_type="text/plain; charset=utf-8")

    @app.post("/api/solve")
    def solve(state: dict = Body(default_factory=dict)):
        return calc(m.solve, state)

    @app.post("/api/traces")
    def traces(state: dict = Body(default_factory=dict)):
        return calc(m.traces, state)

    @app.post("/api/sweep")
    def sweep(state: dict = Body(default_factory=dict)):
        return calc(m.sweep, state)

    return app


def serve(port: int = 8023, panel: str = "http://127.0.0.1:8000", host: str = "127.0.0.1"):
    """The page on its own, reading a running panel."""
    import uvicorn

    from ..laserpower import data_dir
    uvicorn.run(create_app(http_sources(panel), log_folder=data_dir, panel=panel.rstrip("/")),
                host=host, port=port, log_level="warning")
