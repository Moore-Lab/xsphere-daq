"""The Laser power tab: the laser's pump current and the IR waveplate, together (2026-11-21).

Lucas, 11-21: a PRM1-Z8 motorized rotation mount holding a half-wave plate now sits in the IR beam before a PBS
(half the beam is dumped), driven by KDC101 K-Cube 27006288 on USB. Two knobs set the light at the trap:
  - the laser current (DG1022Z CH1 on the Mephisto's MOD IN, rigol_dg1022z.laser): green AND IR together;
  - the waveplate angle: the IR alone. Through the PBS the IR goes as
        T(theta) = Tmin + (1 - Tmin) * cos^2(2 (theta - theta_max))
    (period 90 deg; theta_max is the angle of most IR, a calibration Lucas sets on this tab).

This module owns the waveplate (a :class:`kdc101.KDC101`) and the calibration. The laser stays with the DG1022Z's
laser view, which the page drives through ``/wfg/api/laser/*`` exactly as the dashboard's Laser power card does.

Routes, mounted at /laserpower:
    GET  /                       the tab
    GET  /api/state              {laser: the DG1022Z laser view's state, waveplate: the cube's state + ir_fraction,
                                  calibration}
    POST /api/ir {fraction}      turn the waveplate to the nearest angle giving this fraction of the most IR
                                 (0-1; needs the stage homed and theta_max set). {percent} also works.
    POST /api/calibration {max_deg?, min_fraction?, here?}   set theta_max (here: the present angle) and Tmin
    /waveplate/...               the KDC101's own front panel and API (kdc101.webapp): move, step, home, stop,
                                 enable, identify, connect, release

Every waveplate command and refusal is logged to ``<data root>\\waveplate\\<day>.jsonl``; the calibration lives
in ``<data root>\\waveplate\\calibration.json``. Nothing here moves the stage on its own: not on connect, not at
shutdown (the handle is only let go).
"""

from __future__ import annotations

import json
import math
import os
import time
from datetime import datetime
from typing import Callable, Optional

WAVEPLATE_SERIAL = "27006288"     # the rig's KDC101 (plugged in 2026-11-21)
PERIOD_DEG = 90.0                 # a half-wave plate before a polarizer: T repeats every 90 deg


class Refused(Exception):
    pass


def data_dir() -> Optional[str]:
    """``<data root>/waveplate``, or None if the data root is not there (never C:)."""
    root = os.environ.get("XSPHERE_DATA_ROOT") or r"D:\xsphere-data"
    if not os.path.isdir(root):
        return None
    return os.path.join(root, "waveplate")


def transmission(deg: float, max_deg: float, min_fraction: float = 0.0) -> float:
    c = math.cos(math.radians(2.0 * (deg - max_deg)))
    return min_fraction + (1.0 - min_fraction) * c * c


def angle_for(fraction: float, max_deg: float, min_fraction: float, near_deg: float,
              lo: float = 0.0, hi: float = 360.0) -> float:
    """The angle in [lo, hi] closest to ``near_deg`` where transmission() == fraction."""
    if not min_fraction - 1e-9 <= fraction <= 1.0 + 1e-9:
        raise ValueError(f"the IR fraction must be between {min_fraction:.3f} (the minimum) and 1")
    g = (fraction - min_fraction) / (1.0 - min_fraction) if min_fraction < 1 else 1.0
    g = min(1.0, max(0.0, g))
    half = math.degrees(math.acos(math.sqrt(g))) / 2.0       # 0..45: offset from theta_max
    best = None
    k0 = math.floor((lo - max_deg) / PERIOD_DEG) - 1
    k1 = math.ceil((hi - max_deg) / PERIOD_DEG) + 1
    for k in range(k0, k1 + 1):
        for sgn in (1, -1):
            a = max_deg + k * PERIOD_DEG + sgn * half
            if lo - 1e-9 <= a <= hi + 1e-9 and (best is None or abs(a - near_deg) < abs(best - near_deg)):
                best = a
    if best is None:
        raise ValueError("no angle in the travel gives that fraction")
    return round(min(hi, max(lo, best)), 3)


class LaserPower:
    def __init__(self, cube=None, laser_state: Optional[Callable[[], dict]] = None, *,
                 log_dir: Optional[Callable[[], Optional[str]]] = data_dir, reason: str = ""):
        self.cube = cube
        # The DG1022Z laser view's state, as GET /wfg/api/laser gives it (the panel builds this).
        self.laser_state = laser_state or (lambda: {"available": False, "reason": "no DG1022Z in this panel"})
        self._log_dir = log_dir
        self.reason = reason                 # why there is no cube
        self.calibration = {"max_deg": None, "min_fraction": 0.0, "set": None}
        self._load_calibration()
        if cube is not None:
            cube.on_action = self._log

    # --- logging and calibration ------------------------------------------------------------------------------
    def _log(self, action: str, **fields) -> None:
        entry = {"t": round(time.time(), 3), "time": datetime.now().isoformat(timespec="milliseconds"),
                 "action": action, **fields}
        d = self._log_dir() if self._log_dir else None
        if not d:
            return
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, datetime.now().strftime("%Y-%m-%d") + ".jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

    def _cal_path(self) -> Optional[str]:
        d = self._log_dir() if self._log_dir else None
        return os.path.join(d, "calibration.json") if d else None

    def _load_calibration(self) -> None:
        p = self._cal_path()
        if not p or not os.path.isfile(p):
            return
        try:
            with open(p, encoding="utf-8") as f:
                c = json.load(f)
            if isinstance(c, dict):
                self.calibration.update({k: c[k] for k in ("max_deg", "min_fraction", "set") if k in c})
        except Exception:
            pass

    def set_calibration(self, payload: dict) -> dict:
        cal = dict(self.calibration)
        if payload.get("here"):
            if self.cube is None or self.cube.position is None:
                raise Refused("no waveplate angle to take")
            if not self.cube.homed:
                raise Refused("home the waveplate first: before homing the angle counts from power-up")
            cal["max_deg"] = round(self.cube.position, 3)
        elif payload.get("max_deg") is not None:
            v = float(payload["max_deg"])
            if not math.isfinite(v):
                raise ValueError("max_deg must be finite")
            cal["max_deg"] = round(v % 360.0, 3)
        elif "max_deg" in payload:                   # null: forget it
            cal["max_deg"] = None
        if payload.get("min_fraction") is not None:
            m = float(payload["min_fraction"])
            if not 0.0 <= m < 1.0:
                raise ValueError("min_fraction is the IR left at the darkest angle, as a fraction of the most: 0 to <1")
            cal["min_fraction"] = m
        cal["set"] = datetime.now().isoformat(timespec="seconds")
        self.calibration = cal
        self._log("calibration", **cal)
        p = self._cal_path()
        if p:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(cal, f, indent=1)
            os.replace(tmp, p)
        return self.state()

    # --- reading ----------------------------------------------------------------------------------------------
    def ir_fraction(self) -> Optional[float]:
        c, cal = self.cube, self.calibration
        if c is None or c.position is None or not c.homed or cal.get("max_deg") is None:
            return None
        return round(transmission(c.position, cal["max_deg"], cal.get("min_fraction") or 0.0), 4)

    def state(self) -> dict:
        try:
            laser = self.laser_state()
        except Exception as exc:
            laser = {"available": False, "reason": f"{type(exc).__name__}: {exc}"}
        if self.cube is None:
            wp = {"connected": False, "available": False, "error": self.reason or "no waveplate in this panel"}
        else:
            wp = self.cube.state()
            wp["available"] = True
        wp["ir_fraction"] = self.ir_fraction()
        return {"laser": laser, "waveplate": wp, "calibration": dict(self.calibration), "period_deg": PERIOD_DEG}

    def snapshot(self) -> dict:
        """For acquisition.json (the laser's own state is recorded beside it as "laser")."""
        c = self.cube
        if c is None:
            return {"waveplate": None, "reason": self.reason}
        return {"waveplate": {"serial": c.serial, "connected": c.connected, "deg": c.position, "homed": c.homed,
                              "moving": c.moving, "enabled": c.enabled, "ir_fraction": self.ir_fraction(),
                              "error": c.error},
                "calibration": dict(self.calibration)}

    # --- acting -----------------------------------------------------------------------------------------------
    def set_ir(self, payload: dict) -> dict:
        if payload.get("fraction") is not None:
            f = float(payload["fraction"])
        elif payload.get("percent") is not None:
            f = float(payload["percent"]) / 100.0
        else:
            raise ValueError("give fraction (0-1) or percent (0-100)")
        if not math.isfinite(f):
            raise ValueError("the fraction must be finite")
        c, cal = self.cube, self.calibration
        if c is None:
            raise Refused(self.reason or "no waveplate in this panel")
        if cal.get("max_deg") is None:
            raise Refused("set the angle of most IR first (calibration)")
        if not c.homed:
            raise Refused("home the waveplate first: before homing the angle counts from power-up")
        st = c.stage
        target = angle_for(f, cal["max_deg"], cal.get("min_fraction") or 0.0,
                           c.position if c.position is not None else cal["max_deg"], st.min_pos, st.max_pos)
        self._log("ir", fraction=f, target_deg=target)
        c.move_to(target)
        return self.state()


def create_app(lp: LaserPower, waveplate_app=None):
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import FileResponse

    try:
        from kdc101.device import Refused as CubeRefused
    except Exception:                                  # the package missing: nothing can raise it
        class CubeRefused(Exception):
            pass

    app = FastAPI(title="laser power")
    app.state.laserpower = lp
    page = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "laserpower.html")

    @app.get("/")
    def index():
        return FileResponse(page, headers={"Cache-Control": "no-cache"})

    def call(fn, *args):
        try:
            return fn(*args)
        except (Refused, CubeRefused) as exc:
            lp._log("refused", call=getattr(fn, "__name__", "?"), detail=str(exc))
            raise HTTPException(409, str(exc))
        except ValueError as exc:
            raise HTTPException(422, str(exc))
        except Exception as exc:
            raise HTTPException(503, f"{type(exc).__name__}: {exc}")

    @app.get("/api/state")
    def state():
        return lp.state()

    @app.post("/api/ir")
    def ir(payload: dict = Body(default_factory=dict)):
        return call(lp.set_ir, payload)

    @app.post("/api/calibration")
    def calibration(payload: dict = Body(default_factory=dict)):
        return call(lp.set_calibration, payload)

    if waveplate_app is not None:
        app.mount("/waveplate", waveplate_app)
    return app
