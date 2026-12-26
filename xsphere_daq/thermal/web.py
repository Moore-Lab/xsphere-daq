"""The Thermal page: the cryostat's CAD painted with the thermal model's temperatures, the RTDs
and heaters on it, and a Demo of the model.

Mounted by the DAQ panel at /thermal (panel.py), or run on its own beside a running panel:

    python -m xsphere_daq.thermal serve --port 8021      # reads the panel's registers at :8000

Two modes, one drawing (like the Gas handling page):

- **Read states**: the RTDs, heaters, PID zones and LN2 as the slow control reads them, and the
  model kept beside the rig (live.py), driven by the measured heater watts and tree: its walls
  against the RTDs, the trap (which has no sensor), where the cryostat settles for the present
  setpoints, and what-ifs ("if the bottom setpoint went to 168 K..."). The setpoint controls
  write through the panel's /slow/api/set (the dashboard's door to slow control, for signed-in
  people only); this app itself writes nothing to the rig.
- **Demo**: a simulator of its own (sim.py) from a preset, on a clock (1x to 3600x): change the
  setpoints, the PID modes, the tree or the LN2 fills and watch the cryostat follow.

API (JSON): GET api/layout, api/mesh.bin, api/live, api/presets, api/demo/{sid}; POST
api/resync, api/forecast, api/settle, api/demo, api/demo/{sid}/act, api/demo/{sid}/clock,
api/demo/{sid}/settle, api/demo/{sid}/forecast.
"""

# No `from __future__ import annotations`: FastAPI must resolve the endpoint annotations.

import json
import math
import os
import secrets
import threading
import time
from typing import Callable, Dict, List, Optional

from . import CAD, STATIC
from . import sim as S
from .live import LiveTwin, run_forecast, utc

SPEEDS = (1, 10, 60, 300, 1800, 3600)


def _clean(o):
    """JSON-safe: numpy scalars to floats, inf and nan to None."""
    if isinstance(o, bool) or o is None or isinstance(o, str):
        return o
    if isinstance(o, int):
        return o
    try:
        import numpy as np
        if isinstance(o, np.generic):
            o = o.item()
        elif isinstance(o, np.ndarray):
            return [_clean(v) for v in o.tolist()]
    except ImportError:                             # pragma: no cover
        pass
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    return o


# --------------------------------------------------------------------------- demo sessions

class Demo:
    """One page's simulator on a clock of its own: it advances when the page asks, by the wall
    time since then times the speed (at most 2 s of wall time per ask, so a hidden page does not
    make it race)."""

    def __init__(self, sim: S.ThermalSim, title: str, preset: str, speed: float = 60.0):
        self.sim = sim
        self.title = title
        self.preset = preset
        self.speed = float(speed)
        self.running = True
        self.lock = threading.Lock()
        self.last = time.monotonic()
        self.touched = time.monotonic()
        self.rows: List[dict] = []
        self.next_rec = 0.0
        self._record()

    def rec_every(self) -> float:
        return max(15.0, self.speed / 4.0)

    def _record(self) -> None:
        self.rows.append(self.sim.record())
        if len(self.rows) > 4000:
            self.rows = self.rows[::2]
        self.next_rec = self.sim.t + self.rec_every()

    def advance(self) -> None:
        now = time.monotonic()
        wall = min(now - self.last, 2.0)
        self.last = now
        self.touched = now
        if not self.running or wall <= 0:
            return
        end = self.sim.t + wall * self.speed
        while self.sim.t < end - 1e-9:
            self.sim.step(min(end - self.sim.t, max(self.next_rec - self.sim.t, 1e-3)))
            if self.sim.t >= self.next_rec - 1e-9:
                self._record()

    def act(self, ref: str, value) -> str:
        done = S.act(self.sim, ref, value)
        self.sim.event("act", done)
        self._record()
        return done


class DemoStore:
    MAX = 12
    IDLE_S = 3600.0

    def __init__(self):
        self.lock = threading.Lock()
        self.demos: Dict[str, Demo] = {}

    def add(self, demo: Demo) -> str:
        with self.lock:
            now = time.monotonic()
            for sid in [s for s, d in self.demos.items() if now - d.touched > self.IDLE_S]:
                self.demos.pop(sid, None)
            while len(self.demos) >= self.MAX:
                oldest = min(self.demos, key=lambda s: self.demos[s].touched)
                self.demos.pop(oldest)
            sid = secrets.token_urlsafe(9)
            self.demos[sid] = demo
            return sid

    def get(self, sid: str) -> Optional[Demo]:
        with self.lock:
            return self.demos.get(sid)


# --------------------------------------------------------------------------- the app

def http_registers(url: str, timeout: float = 3.0) -> Callable[[], dict]:
    """A register source that asks a running panel (its experiment API) for the matrix."""
    import urllib.request

    def get() -> dict:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    return get


def load_mesh_meta() -> dict:
    with open(os.path.join(CAD, "mesh.json"), encoding="utf-8") as fh:
        return json.load(fh)


def create_app(registers: Callable[[], dict], start_twin: bool = True):
    """The Thermal page's FastAPI app. ``registers()`` returns the register matrix
    (rig.registers() in the panel, or http_registers(...) beside one)."""
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import FileResponse, JSONResponse

    app = FastAPI(title="Thermal (cryostat model)")
    twin = LiveTwin(registers)
    demos = DemoStore()
    app.state.twin = twin
    app.state.demos = demos
    app.state.start = twin.start
    app.state.stop = twin.stop
    meta_box: dict = {}

    def ok(data) -> JSONResponse:
        return JSONResponse(_clean(data))

    def _page(path):
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    def ensure_twin():
        if start_twin:
            twin.start()

    @app.get("/")
    def page():
        ensure_twin()
        return _page(os.path.join(STATIC, "thermal.html"))

    @app.get("/static/{fname}")
    def static(fname: str):
        path = os.path.join(STATIC, os.path.basename(fname))
        if not os.path.isfile(path):
            raise HTTPException(404, fname)
        return _page(path)

    @app.get("/api/mesh.bin")
    def mesh_bin():
        if "meta" not in meta_box:
            meta_box["meta"] = load_mesh_meta()
        path = os.path.join(CAD, os.path.basename(meta_box["meta"].get("bin", "mesh.bin")))
        if not os.path.isfile(path):
            raise HTTPException(404, "no CAD mesh: run python -m xsphere_daq.thermal mesh")
        return FileResponse(path, media_type="application/octet-stream",
                            headers={"Cache-Control": "no-cache"})

    @app.get("/api/layout")
    def layout():
        if "meta" not in meta_box:
            meta_box["meta"] = load_mesh_meta()
        p = S.PARAMS
        return ok({
            "mesh": meta_box["meta"],
            "zones": {z: {"label": S.ZONE_LABEL[z], "sensor": S.SENSOR_OF_ZONE[z],
                          "raw_minus_true": S.RAW_MINUS_TRUE[z],
                          "full_W": {"top": p["P_top_W"], "bottom": p["P_bot_W"], "nozzle": p["P_noz_W"]}[z],
                          "plc_gains": S.PLC_GAINS[z]} for z in S.ZONES},
            "sensors": S.SENSORS, "speeds": SPEEDS, "xe_triple_K": S.XE_TRIPLE_K,
            "model": {"nodes": 87, "fit": "params.json (adopted 2026-12-21 22:20)",
                      "kp_per_unit": S.KP_PER_UNIT, "ti_per_unit": S.TI_PER_UNIT}})

    # ----------------------------------------------------------------- read states
    @app.get("/api/live")
    def live(since: float = 0.0):
        ensure_twin()
        if twin.sim is None and twin._thread is None:
            twin.tick()
        st = twin.state(since)
        st["settle"] = twin.settle()
        return ok(st)

    @app.post("/api/resync")
    def resync():
        twin.resync("asked for on the page")
        twin.tick()
        return ok({"synced_at": twin.synced_at})

    @app.post("/api/settle")
    def settle(body: dict = Body(default={})):
        sp = {z: float(v) for z, v in (body.get("sp") or {}).items() if z in S.ZONES and v is not None}
        res = twin.settle(sp or None)
        if res is None:
            raise HTTPException(503, "the model has not read the rig yet")
        return ok(res)

    @app.post("/api/forecast")
    def forecast(body: dict = Body(...)):
        horizon = float(body.get("horizon_s") or 60.0 * float(body.get("horizon_min", 120)))
        try:
            res = twin.forecast(body.get("actions") or [], horizon, body.get("tree"))
        except (ValueError, KeyError) as exc:
            raise HTTPException(400, str(exc).strip("'\""))
        return ok(res)

    # ----------------------------------------------------------------- demo
    @app.get("/api/presets")
    def presets():
        out = [{"id": k, "title": v["title"], "about": v["about"], "tree": v["tree"]}
               for k, v in S.PRESETS.items()]
        out.append({"id": "live", "title": "The rig as it reads now",
                    "about": "a copy of the model kept beside the rig, its PID loops set as the "
                             "registers say, the tree held where RTD4 reads", "tree": "held"})
        return ok({"presets": out, "speeds": SPEEDS})

    @app.post("/api/demo")
    def new_demo(body: dict = Body(default={})):
        pid = body.get("preset") or "xenon_held"
        if pid == "live":
            ensure_twin()
            if twin.sim is None:
                twin.tick()
            if twin.sim is None:
                raise HTTPException(503, "the model has not read the rig yet")
            with twin.lock:
                sim = twin._sim_with_pid(twin.sim)
            sim.t = 0.0
            sim.next_ctl = 0.0
            sim.events.clear()
            title = "The rig as it read at " + utc()
            sim.event("start", title)
        else:
            try:
                sim = S.from_preset(pid)
            except KeyError as exc:
                raise HTTPException(404, str(exc).strip("'\""))
            title = S.PRESETS[pid]["title"]
        d = Demo(sim, title, pid, speed=float(body.get("speed", 60)))
        sid = demos.add(d)
        return ok({"sid": sid, "title": title, "preset": pid, "view": sim.view(), "rows": d.rows,
                   "clock": {"speed": d.speed, "running": d.running}})

    def _demo(sid) -> Demo:
        d = demos.get(sid)
        if d is None:
            raise HTTPException(404, "that demo has ended (idle for an hour, or the server "
                                     "restarted): start another")
        return d

    @app.get("/api/demo/{sid}")
    def get_demo(sid: str, since_t: float = -1.0, since_ev: int = 0):
        d = _demo(sid)
        with d.lock:
            d.advance()
            rows = [r for r in d.rows if r["t_s"] > since_t]
            return ok({"title": d.title, "view": d.sim.view(since_ev), "rows": rows,
                       "clock": {"speed": d.speed, "running": d.running}})

    @app.post("/api/demo/{sid}/act")
    def act(sid: str, body: dict = Body(...)):
        d = _demo(sid)
        with d.lock:
            d.advance()
            try:
                done = d.act(str(body.get("ref", "")), body.get("value"))
            except (ValueError, KeyError) as exc:
                raise HTTPException(400, str(exc).strip("'\""))
            return ok({"done": done})

    @app.post("/api/demo/{sid}/clock")
    def clock(sid: str, body: dict = Body(...)):
        d = _demo(sid)
        with d.lock:
            d.advance()
            if "speed" in body:
                d.speed = float(max(0.1, min(float(body["speed"]), 36000.0)))
            if "running" in body:
                d.running = bool(body["running"])
            if body.get("step_s"):
                d.sim.run(min(float(body["step_s"]), 48 * 3600.0), every=d.rec_every(),
                          rec=lambda r: d.rows.append(r))
                d._record()
            return ok({"speed": d.speed, "running": d.running})

    @app.post("/api/demo/{sid}/settle")
    def demo_settle(sid: str, body: dict = Body(default={})):
        d = _demo(sid)
        with d.lock:
            sim = d.sim
            sp = {z: float((body.get("sp") or {}).get(z, sim.zones[z].sp_raw)) for z in S.ZONES}
            modes = {z: sim.zones[z].mode if z not in (body.get("sp") or {}) else "auto"
                     for z in S.ZONES}
            manual = {z: sim.zones[z].watts() for z in S.ZONES}
            res = S.settle(sim, sp, modes, manual)
        res["sp_raw"] = sp
        return ok(res)

    @app.post("/api/demo/{sid}/forecast")
    def demo_forecast(sid: str, body: dict = Body(...)):
        """A what-if from the demo's state, leaving the demo as it is."""
        d = _demo(sid)
        with d.lock:
            c = d.sim.clone()
        horizon = float(body.get("horizon_s") or 60.0 * float(body.get("horizon_min", 120)))
        try:
            return ok(run_forecast(c, body.get("actions") or [], horizon, body.get("tree")))
        except (ValueError, KeyError) as exc:
            raise HTTPException(400, str(exc).strip("'\""))

    return app


def serve(port: int = 8021, panel: str = "http://127.0.0.1:8000", host: str = "127.0.0.1") -> None:
    """Run the Thermal page on its own, reading a running panel's registers (read-only; the
    setpoint controls need the page served by the panel, where /slow/api/set lives)."""
    import uvicorn
    url = panel.rstrip("/") + "/experiment/api/registers"
    app = create_app(http_registers(url))
    print(f"[thermal] Thermal page on http://{host}:{port}/  (registers from {url})")
    uvicorn.run(app, host=host, port=port, log_level="warning")
