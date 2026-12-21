"""The lens Z stage: two steppers that move the lens along the beam, from the Tip-tilt tab.

Hardware (pololu-a4988, a submodule at <repo>/pololu-a4988; Lucas, 2026-11-24)::

    Arduino Mega 2560 (USB 2341:0042, COM4 on 11-24) running firmware lens_z
      -> Pololu A4988 carriers (1/8 microstep) -> PK243M-02BA steppers
      -> Newport 423 stages, SM micrometers (0.5 mm per turn) -> the lens
    two NC limit switches per axis: MIN and MAX
    6400 microsteps per mm: 0.156 um per microstep, 1.25 um per full step

Z1 is wired; Z2 (the second motor, for tilt) is not yet: the firmware is
built with Z2_FITTED 0 and reports ``axes 1``. The page shows Z2 once the
firmware reports two axes.

COORDINATES ARE MM FROM THE MIN SWITCH. Homing finds MIN twice (fast, then a
slow approach) and the slow trip is 0; + runs toward MAX. Homing then parks at
0.5 mm, which is also the lowest a move may go (the soft minimum). Before
homing the board's count is only "since power-up", so absolute moves are
refused, and the page says so.

THE RANGE. Z1's MAX switch trips at 11.2725 mm (Lucas, 2026-11-25: stepped up
in 100 um until a move stopped on it). Moves are allowed up to 0.5 mm short
of it, 10.7725 mm, the same margin the firmware keeps (and homing keeps off
MIN). The board itself still assumes 25 mm until ``travel`` measures it, and
forgets that when it restarts, so the panel holds the range: KNOWN_TRAVEL_MM,
replaced by any ``travel`` measurement, which is kept in
``<data root>/lens/travel.json`` across restarts. The MIN and MAX buttons go
to the two ends of the allowed range (``POST /api/move {"z": "min"|"max"}``).

Connecting never resets the board (the port is opened with DTR low) and never
moves anything, so restarting the panel keeps the homing. Shutting the panel
down only lets the port go: a move in progress finishes on the board, which
stops on its own switches. To reflash the Mega (pololu-a4988/tools/flash.ps1),
press **release** first, or the upload finds COM4 in use.

Every command and every outcome is appended to
``<data root>/lens/<YYYY-MM-DD>.jsonl``.

The HTTP API under /lens (the Tip-tilt page uses only this, so a script or the
AI session can do everything it does):

    GET  /api/state                 position (mm from MIN), switches, homed,
                                    moving, soft limits, last outcome
    POST /api/move   {z} | {z1, z2} move TO mm from MIN; z may be "min" or "max"
    POST /api/step   {axis, mm}     move BY mm: axis z1, z2 or both (|mm| <= 5)
    POST /api/home                  find MIN, zero there, park at 0.5 mm
    POST /api/travel                measure MIN -> MAX (crawls the whole range)
    POST /api/stop                  stop now (always obeyed)
    POST /api/speed  {mm_s}         move speed, up to 0.625 mm/s
    POST /api/release | /api/reconnect
"""

from __future__ import annotations

import json
import math
import os
import threading
import time
from collections import deque
from datetime import datetime
from typing import Callable, Optional

#: The largest relative move one /step accepts. The arrows use microns; this
#: stops a typo of 500 for 0.5 from crossing the stage.
MAX_STEP_MM = 5.0
POLL_IDLE_S = 1.0
POLL_MOVING_S = 0.25
#: Firmware defaults (lens_z 1.3): until `speed` is sent, moves run at this.
DEFAULT_SPEED_MM_S = 0.5
#: Where each axis's MAX switch trips, in mm from MIN, until `travel` measures
#: it again. Z1: Lucas, 2026-11-25 (a move stopped on MAX at 11.2725 mm).
KNOWN_TRAVEL_MM = {"z1": 11.2725}
KNOWN_TRAVEL_FROM = {"z1": "MAX tripped at 11.2725 mm (Lucas, 2026-11-25)"}
#: Moves stop this far short of MAX: the firmware's own margin after `travel`,
#: and the distance homing parks off MIN.
MAX_CLEARANCE_MM = 0.5
#: A target within this of a limit is taken as on it (the board rounds to steps).
LIMIT_TOLERANCE_MM = 1e-4


class Refused(Exception):
    """Well formed but not possible now (HTTP 409)."""


class Unavailable(Exception):
    """The board is not connected (HTTP 503)."""


def data_dir() -> Optional[str]:
    """``<data root>/lens``, or None if the data root is not there (never C:)."""
    root = os.environ.get("XSPHERE_DATA_ROOT") or r"D:\xsphere-data"
    if not os.path.isdir(root):
        return None
    return os.path.join(root, "lens")


def _num(payload: dict, key: str) -> Optional[float]:
    v = payload.get(key)
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a number, got {v!r}")
    if not math.isfinite(f):
        raise ValueError(f"{key} must be finite, got {v!r}")
    return f


class Lens:
    """The link to the Mega, a poll thread, the log, and the actions the page offers."""

    def __init__(self, link, *, log_dir: Optional[Callable[[], Optional[str]]] = data_dir,
                 poll: bool = True):
        self.link = link
        self._log_dir = log_dir
        self._poll_enabled = poll
        self.lock = threading.RLock()
        self.status: Optional[dict] = None
        self.t_status = 0.0
        self.error = ""
        self.released = False
        self.speed_mm_s: Optional[float] = None       # None: whatever the board has (0.5 from boot)
        self.travel_mm = dict(KNOWN_TRAVEL_MM)        # where MAX trips, per axis
        self.travel_from = dict(KNOWN_TRAVEL_FROM)
        self._load_travel()
        self.last_action: Optional[dict] = None
        self.outcomes = deque(maxlen=20)
        self._stop = threading.Event()
        self._wake = threading.Event()
        self._thread: Optional[threading.Thread] = None
        link.on_event = self._on_event

    # --- lifecycle --------------------------------------------------------------
    def start(self) -> None:
        """Open the port (no reset, nothing moves) and start polling. Never raises."""
        self._connect()
        if self._poll_enabled and self._thread is None:
            self._stop.clear()
            self._thread = threading.Thread(target=self._poll, name="lens", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        """Stop polling and let the port go. The board is NOT stopped: a move in
        progress finishes, against its own switches. Never raises."""
        self._stop.set()
        self._wake.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=3.0)
        try:
            self.link.close()
        except Exception:
            pass

    def _connect(self) -> bool:
        with self.lock:
            try:
                self.link.open()
                # Lines queued before we connected (a boot banner, an old
                # outcome) are in the log; they are not news for the page.
                self.outcomes.clear()
                self.status = self.link.last_status
                self.t_status = time.time()
                self.error = ""
                self.released = False
                self._log("connect", port=self.link.port, firmware=self.link.firmware,
                          status=self.status)
                return True
            except Exception as exc:
                self.error = str(exc) or type(exc).__name__
                return False

    def _poll(self) -> None:
        while not self._stop.is_set():
            moving = bool(self.status and self.status.get("moving"))
            self._wake.wait(POLL_MOVING_S if moving else POLL_IDLE_S)
            self._wake.clear()
            if self._stop.is_set():
                return
            if self.released or not self.link.connected:
                continue
            try:
                self.refresh()
            except Exception:
                pass

    def refresh(self) -> dict:
        with self.lock:
            try:
                s = self.link.status()
            except Exception as exc:
                self.error = str(exc) or type(exc).__name__
                raise
            self.status, self.t_status, self.error = s, time.time(), ""
            return s

    def _on_event(self, ev: dict) -> None:
        """An outcome line from the board: a move ended, homing finished, a limit..."""
        if ev.get("kind") == "travel" and ev.get("travel_mm"):
            self._keep_travel(ev["travel_mm"])
        if ev.get("kind") == "reset":
            # The board forgot its speed. The range is the switches', not the
            # board's, and the panel keeps it.
            self.speed_mm_s = None
        self.outcomes.append(ev)
        self._log("outcome", **{k: v for k, v in ev.items() if k != "t"})

    def _travel_file(self) -> Optional[str]:
        d = self._log_dir() if self._log_dir else None
        return os.path.join(d, "travel.json") if d else None

    def _load_travel(self) -> None:
        """A `travel` measured earlier replaces KNOWN_TRAVEL_MM."""
        path = self._travel_file()
        if not path or not os.path.isfile(path):
            return
        try:
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
            for a, v in (doc.get("travel_mm") or {}).items():
                if a in ("z1", "z2") and isinstance(v, (int, float)) and v > 2 * MAX_CLEARANCE_MM:
                    self.travel_mm[a] = float(v)
                    self.travel_from[a] = f"measured by travel, {doc.get('time', '?')}"
        except Exception:
            pass

    def _keep_travel(self, measured: dict) -> None:
        axes = (self.status or {}).get("axes", 1)
        keep = {a: float(v) for a, v in measured.items()
                if a == "z1" or (a == "z2" and axes >= 2)}
        when = datetime.now().isoformat(timespec="seconds")
        for a, v in keep.items():
            self.travel_mm[a] = v
            self.travel_from[a] = f"measured by travel, {when}"
        path = self._travel_file()
        if not path:
            return
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"time": when, "travel_mm": keep,
                           "note": "where each MAX switch trips, mm from MIN (lens_z travel)"}, f)
        except Exception:
            pass

    def range_mm(self, axis: str) -> list:
        """[lowest, highest] an absolute move may go on ``axis``, mm from MIN."""
        soft = ((self.status or {}).get("soft") or {}).get(axis) or [0.5, 24.5]
        lo, hi = float(soft[0]), float(soft[1])
        t = self.travel_mm.get(axis)
        if t:
            hi = min(hi, t - MAX_CLEARANCE_MM)
        return [lo, hi]

    def _check_target(self, axis: str, target: float, frm: Optional[float] = None) -> None:
        """Refuse a target outside the range; a step from outside it may still
        head back in (``frm``: where it starts)."""
        if not (self.status or {}).get("homed"):
            return                                    # the board refuses: not_homed
        lo, hi = self.range_mm(axis)
        t = self.travel_mm.get(axis)
        why = ""
        if target > hi + LIMIT_TOLERANCE_MM and (frm is None or target > frm):
            where = f" (MAX trips at {t:.4f})" if t else ""
            why = f"{axis.upper()} can go up to {hi:.4f} mm from MIN{where}: {target:.4f} is past it"
        elif target < lo - LIMIT_TOLERANCE_MM and (frm is None or target < frm):
            why = (f"{axis.upper()} can go down to {lo:.4f} mm from MIN (0 is the MIN switch): "
                   f"{target:.4f} is past it")
        if why:
            # Logged like the board's refusals: what was asked and why not.
            self._log("refused", axis=axis, target=round(target, 4), detail=why)
            raise Refused(why)

    # --- log --------------------------------------------------------------------
    def _log(self, action: str, **fields) -> None:
        entry = {"t": round(time.time(), 3), "time": datetime.now().isoformat(timespec="milliseconds"),
                 "action": action, **fields}
        if action != "outcome":
            self.last_action = entry
        d = self._log_dir() if self._log_dir else None
        if not d:
            return
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, datetime.now().strftime("%Y-%m-%d") + ".jsonl"), "a",
                      encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

    # --- state ------------------------------------------------------------------
    def state(self) -> dict:
        lk = self.link
        s = self.status or {}
        axes = s.get("axes", 1)
        pos, sw, soft = s.get("pos", {}), s.get("sw", {}), s.get("soft", {})
        per_axis = {}
        for a in ("z1", "z2"):
            fitted = a == "z1" or axes >= 2
            per_axis[a] = {"fitted": fitted, "mm": pos.get(a),
                           "min": (sw.get(a) or {}).get("min"), "max": (sw.get(a) or {}).get("max"),
                           "soft": soft.get(a),
                           "range": self.range_mm(a) if fitted else None,
                           "travel_mm": self.travel_mm.get(a),
                           "travel_from": self.travel_from.get(a)}
        last = self.outcomes[-1] if self.outcomes else None
        connected = bool(lk.connected and not self.released)
        return {
            "connected": connected,
            "released": self.released,
            "port": lk.port or lk.spec,
            "error": ("released: the port is free for flashing; press reconnect to take it back"
                      if self.released else
                      self.error or ("" if connected else (lk.error or "not connected"))),
            "firmware": lk.firmware,
            "axes": axes,
            "unit": "mm from the MIN switch (0 = MIN trips on the slow approach; + toward MAX)",
            "homed": s.get("homed"),
            "moving": s.get("moving"),
            "activity": lk.activity if s.get("moving") else "",
            "motors": s.get("motors"),
            "z": per_axis,
            "speed_mm_s": self.speed_mm_s,
            "default_speed_mm_s": DEFAULT_SPEED_MM_S,
            "max_speed_mm_s": _max_speed(),
            "steps_per_mm": _steps_per_mm(),
            "max_step_mm": MAX_STEP_MM,
            "last_outcome": last,
            "last_action": self.last_action,
            "t_status": self.t_status,
            "t": time.time(),
        }

    def snapshot(self) -> dict:
        """Compact, from the cache: what the acquisition manifest records."""
        s = self.state()
        return {"connected": s["connected"], "homed": s["homed"], "moving": s["moving"],
                "unit": "mm from MIN",
                "z": {a: v["mm"] for a, v in s["z"].items() if v["fitted"]},
                "travel_mm": {a: v["travel_mm"] for a, v in s["z"].items() if v["fitted"]}}

    # --- actions ----------------------------------------------------------------
    def _need(self):
        if self.released:
            raise Unavailable("released (for flashing): press reconnect to take the port back")
        if not self.link.connected:
            raise Unavailable(self.error or self.link.error or "the lens Mega is not connected")
        return self.link

    def _run(self, action: str, fn, *args, **fields) -> dict:
        from a4988 import Refused as BoardRefused
        with self.lock:
            lk = self._need()
            try:
                reply = fn(*args)
            except BoardRefused as exc:
                self._log("refused", request=action, **fields, line=exc.line, detail=str(exc))
                raise Refused(str(exc)) from None
            except Exception as exc:
                self.error = str(exc) or type(exc).__name__
                raise Unavailable(self.error) from None
            self._log(action, **fields, reply=reply if isinstance(reply, (str, int, float)) else None)
            try:
                self.refresh()
            except Exception:
                pass
        self._wake.set()                      # poll fast from now on
        return self.state()

    def _fitted_axes(self) -> int:
        return (self.status or {}).get("axes", 1)

    def _fitted(self) -> list:
        return ["z1", "z2"] if self._fitted_axes() >= 2 else ["z1"]

    def move_to(self, payload: dict) -> dict:
        """TO a position: {"z": mm} moves every fitted axis there, {"z1", "z2"} each.
        z "min" / "max": the lowest / highest the range allows (the page's buttons)."""
        end = str(payload.get("z")).strip().lower() if isinstance(payload.get("z"), str) else ""
        if end in ("min", "max"):
            ends = {a: self.range_mm(a)[0 if end == "min" else 1] for a in self._fitted()}
            if len(ends) == 1 or len(set(ends.values())) == 1:
                z = ends["z1"]
                return self._run("move", self.link.move, z, z=z, to=end)
            return self._run("move", self.link.move, ends["z1"], ends["z2"],
                             z1=ends["z1"], z2=ends["z2"], to=end)
        z, z1, z2 = _num(payload, "z"), _num(payload, "z1"), _num(payload, "z2")
        if z is not None:
            for a in self._fitted():
                self._check_target(a, z)
            return self._run("move", self.link.move, z, z=z)
        if z1 is None:
            raise ValueError("give z (mm from MIN, or \"min\" / \"max\"), or z1 (and z2)")
        if z2 is None:
            if self._fitted_axes() >= 2:
                raise ValueError("two axes are fitted: give both z1 and z2, or z for both")
            self._check_target("z1", z1)
            return self._run("move", self.link.move, z1, z1=z1)
        if self._fitted_axes() < 2:
            raise Refused("Z2 is not fitted: this firmware drives Z1 alone (Z2_FITTED 0)")
        self._check_target("z1", z1)
        self._check_target("z2", z2)
        return self._run("move", self.link.move, z1, z2, z1=z1, z2=z2)

    def step(self, payload: dict) -> dict:
        """BY ``mm``: the arrows. axis z1, z2 or both (default: both, i.e. Z1 on one motor)."""
        mm = _num(payload, "mm")
        if mm is None:
            raise ValueError("give mm (+ away from MIN, - toward it)")
        if abs(mm) > MAX_STEP_MM:
            raise ValueError(f"a step is at most {MAX_STEP_MM:g} mm; use move for a longer one")
        axis = str(payload.get("axis") or "both").lower()
        if axis not in ("z1", "z2", "both"):
            raise ValueError("axis must be z1, z2 or both")
        if axis == "both" and self._fitted_axes() < 2:
            axis = "z1"
        pos = (self.status or {}).get("pos") or {}
        for a in (self._fitted() if axis == "both" else [axis]):
            if pos.get(a) is not None:
                self._check_target(a, pos[a] + mm, frm=pos[a])
        return self._run("step", self.link.jog, axis, mm, axis=axis, mm=mm)

    def home(self) -> dict:
        return self._run("home", self.link.home)

    def travel(self) -> dict:
        return self._run("travel", self.link.travel)

    def halt(self) -> dict:
        return self._run("stop", self.link.stop)

    def set_speed(self, payload: dict) -> dict:
        v = _num(payload, "mm_s")
        if v is None or v <= 0:
            raise ValueError("mm_s must be a positive number")
        with self.lock:
            st = self._run("speed", self.link.speed, v, mm_s=v)
            got = (self.last_action or {}).get("reply")     # what the board set (clamped)
            self.speed_mm_s = float(got) if isinstance(got, (int, float)) else min(v, _max_speed())
            st["speed_mm_s"] = self.speed_mm_s
            return st

    def release(self) -> dict:
        """Let the port go (for flashing) and stay off it until reconnect."""
        with self.lock:
            self.released = True
            self.link.close()
            self._log("release", port=self.link.port)
        return self.state()

    def reconnect(self) -> dict:
        ok = self._connect()
        self._wake.set()
        if not ok:
            raise Unavailable(self.error)
        return self.state()


def _steps_per_mm() -> float:
    try:
        from a4988 import STEPS_PER_MM
        return STEPS_PER_MM
    except Exception:
        return 6400.0


def _max_speed() -> float:
    try:
        from a4988 import MAX_MM_S
        return MAX_MM_S
    except Exception:
        return 0.625


# --------------------------------------------------------------------- app --
def create_app(lens: Optional[Lens], reason: str = ""):
    """The /lens sub-app: the API (the page is the Tip-tilt tab's lens card)."""
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import RedirectResponse

    app = FastAPI(title="lens z")
    app.state.lens = lens

    @app.get("/")
    def index():
        return RedirectResponse("../tiptilt/")

    def need() -> Lens:
        if lens is None:
            raise HTTPException(503, reason or "the lens stage is not in this panel")
        return lens

    def call(fn, *args):
        try:
            return fn(*args)
        except HTTPException:
            raise
        except ValueError as exc:
            raise HTTPException(422, str(exc))
        except Refused as exc:
            raise HTTPException(409, str(exc))
        except Unavailable as exc:
            raise HTTPException(503, str(exc))
        except Exception as exc:
            raise HTTPException(503, f"{type(exc).__name__}: {exc}")

    @app.get("/api/state")
    def get_state():
        if lens is None:
            return {"connected": False, "available": False,
                    "error": reason or "the lens stage is not in this panel"}
        return lens.state()

    @app.post("/api/move")
    def post_move(payload: dict = Body(default_factory=dict)):
        return call(need().move_to, payload)

    @app.post("/api/step")
    def post_step(payload: dict = Body(default_factory=dict)):
        return call(need().step, payload)

    @app.post("/api/home")
    def post_home():
        return call(need().home)

    @app.post("/api/travel")
    def post_travel():
        return call(need().travel)

    @app.post("/api/stop")
    def post_stop():
        return call(need().halt)

    @app.post("/api/speed")
    def post_speed(payload: dict = Body(default_factory=dict)):
        return call(need().set_speed, payload)

    @app.post("/api/release")
    def post_release():
        return call(need().release)

    @app.post("/api/reconnect")
    def post_reconnect():
        return call(need().reconnect)

    return app
