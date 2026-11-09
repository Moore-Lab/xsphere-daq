"""The /laser subsystem: the Mephisto's pump current, and the generator behind it.

One rail entry with two pages, which is what "a second page on the Rigol tab"
means once the second generator turned out to need laser-shaped controls rather
than generator-shaped ones:

    /laser              laser power - current in amps, arm, ramp, off
    /laser/generator    the full DG822 page for that second unit, unchanged

The laser page talks in **amps**, because that is what the operator and the
laser's own front panel talk in; :mod:`xsphere_daq.laser_link` owns the
conversion to MOD IN volts and the slew limiting. The generator page underneath
talks in volts and is there for when something looks wrong and you want to see
what the instrument actually reports.

Mounted by :mod:`xsphere_daq.panel`, which owns the lifecycle: this app never
opens or closes the instrument itself (Starlette does not run a mounted
sub-app's lifespan), and publishes cleanup on ``app.state.shutdown_hooks``.

Every mutating route is unauthenticated, like the rest of the panel. The arming
gate is a guard against a mis-click, not against a person: anything that can
reach the port can arm and then raise the current.
"""

from __future__ import annotations

import os
from typing import Optional

from .laser_link import (DEFAULT_ARM_SECONDS, MAX_SLEW_V_PER_S,
                         MIN_SLEW_V_PER_S, LaserLink, current_for_volts,
                         volts_for_current)

_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


def create_app(link: Optional[LaserLink], generator_app=None,
               reason: str = "", ai_gate=None, is_operator=None):
    """Build the /laser app.

    ``link`` is None when there is no second generator; the page then explains
    itself rather than 404ing, the same contract every other subsystem keeps.

    ``ai_gate`` and ``is_operator`` are how "the laser is not reachable by the
    AI unless the operator has armed it" is enforced, on the SAME arm that
    covers the nebulizer (``bench.arming()``) — one arm, both instruments:

    - ``is_operator(key)`` -> True when the caller presented the operator key,
      exactly as the Experiment tab's routes judge it. A browser the operator
      is sitting at has the key; a tool call does not.
    - ``ai_gate()`` -> ``(allowed, why)``. Consulted only for callers that are
      not the operator. Refusals are 403 and name the one button that fixes it.

    Both default to "no AI, operator only", so a panel built without them is
    the strict case rather than the open one.
    """
    from fastapi import Body, FastAPI, Header, HTTPException
    from fastapi.responses import FileResponse, JSONResponse

    app = FastAPI(title="Mephisto laser power")
    app.state.link = link
    app.state.shutdown_hooks = []

    def _caller_ok(key: str) -> None:
        """Raise 403 unless this caller may command the laser.

        The operator always may. Anyone else — which in practice means the AI,
        since the page sends the key — may only while AI access is armed.
        """
        if is_operator is not None and is_operator(key):
            return
        if ai_gate is None:
            raise HTTPException(
                403, "the laser takes operator-key requests only in this panel")
        allowed, why = ai_gate()
        if not allowed:
            raise HTTPException(
                403, why or ("the laser is not available to the AI: AI access is "
                             "off. The operator's one AI access button on the "
                             "dashboard arms the nebulizer and the laser together."))

    def _page(path: str):
        # Never cached: a stale laser.js silently reverts a fix, and this is
        # the page that commands pump-diode current. Same policy as the dock.
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    @app.get("/", include_in_schema=False)
    def index():
        return _page(os.path.join(_STATIC, "laser.html"))

    @app.get("/static/{fname}", include_in_schema=False)
    def static_file(fname: str):
        path = os.path.join(_STATIC, os.path.basename(fname))
        if not os.path.isfile(path):
            raise HTTPException(404)
        return _page(path)

    def _require():
        if link is None:
            raise HTTPException(
                503, reason or "no laser generator is configured "
                               "(start the panel with --laser)")
        return link

    def _result(state: dict, status: int = 200):
        return JSONResponse(state, status_code=status)

    @app.get("/api/state")
    def state():
        if link is None:
            return JSONResponse(
                {"available": False,
                 "reason": reason or "no laser generator is configured"},
                status_code=200)
        s = link.state()
        s["available"] = True
        return s

    @app.post("/api/enable")
    def enable(payload: dict = Body(default_factory=dict),
               x_operator_key: str = Header(default="")):
        """Unlock the controls. The operator's own act — no AI path to it.

        Deliberately operator-only even while AI access is armed: arming lets
        the AI *use* a laser the operator has unlocked, not unlock one.
        """
        lk = _require()
        if is_operator is not None and not is_operator(x_operator_key):
            raise HTTPException(
                403, "enabling laser control takes the operator key. AI access "
                     "lets the AI drive a laser you have enabled; it cannot "
                     "enable one.")
        return lk.enable(by="operator")

    @app.post("/api/disable")
    def disable():
        """Lock the controls again. Anyone may lock; it moves nothing."""
        return _require().disable()

    # Older spelling the first version of the page used.
    @app.post("/api/arm")
    def arm(payload: dict = Body(default_factory=dict),
            x_operator_key: str = Header(default="")):
        return enable(payload, x_operator_key)

    @app.post("/api/disarm")
    def disarm():
        return _require().disable()

    @app.post("/api/limits")
    def limits(payload: dict = Body(default_factory=dict),
               x_operator_key: str = Header(default="")):
        """Set the guard rails, in volts or amps. Operator-only.

        A rail the AI could widen is not a rail.
        """
        lk = _require()
        if is_operator is not None and not is_operator(x_operator_key):
            raise HTTPException(403, "changing the laser's guard rails takes the "
                                     "operator key")
        try:
            if payload.get("min_amps") is not None or payload.get("max_amps") is not None:
                return lk.set_limits_amps(payload.get("min_amps"),
                                          payload.get("max_amps"))
            if payload.get("min_volts") is None and payload.get("max_volts") is None:
                raise HTTPException(400, "give min_volts/max_volts or "
                                         "min_amps/max_amps")
            return lk.set_limits(payload.get("min_volts"), payload.get("max_volts"))
        except (ValueError, TypeError) as exc:
            raise HTTPException(400, str(exc))

    def _command(fn):
        """Shared error mapping for the two "move the laser" routes."""
        try:
            return fn()
        except PermissionError as exc:
            # 409, not 403: the request is legitimate, the state is wrong, and
            # Enable is the thing that makes it go through.
            raise HTTPException(409, str(exc))
        except (ValueError, TypeError) as exc:
            raise HTTPException(400, str(exc))
        except RuntimeError as exc:
            raise HTTPException(503, str(exc))

    @app.post("/api/current")
    def set_current(payload: dict = Body(default_factory=dict),
                    x_operator_key: str = Header(default="")):
        """Ramp to an injection current, in amps. Needs the controls enabled."""
        lk = _require()
        _caller_ok(x_operator_key)
        if payload.get("amps") is None:
            raise HTTPException(400, "give amps")
        return _command(lambda: lk.request_current(
            float(payload["amps"]), reason=str(payload.get("reason") or "")))

    @app.post("/api/volts")
    def set_volts(payload: dict = Body(default_factory=dict),
                  x_operator_key: str = Header(default="")):
        """Ramp to a MOD IN voltage directly, for when volts are what you mean."""
        lk = _require()
        _caller_ok(x_operator_key)
        if payload.get("volts") is None:
            raise HTTPException(400, "give volts")
        return _command(lambda: lk.request_volts(
            float(payload["volts"]), reason=str(payload.get("reason") or "")))

    @app.post("/api/off")
    def off():
        """Ramp to -10 V.

        Gated by nothing at all — not the enable lock, not the guard rails, not
        AI arming, not the operator key. Turning a laser off is the one action
        that must work for whoever can reach the panel.
        """
        lk = _require()
        try:
            return lk.off(reason="off from the laser page")
        except RuntimeError as exc:
            raise HTTPException(503, str(exc))

    @app.post("/api/slew")
    def slew(payload: dict = Body(default_factory=dict),
             x_operator_key: str = Header(default="")):
        lk = _require()
        if is_operator is not None and not is_operator(x_operator_key):
            raise HTTPException(403, "changing the laser's slew rate takes the "
                                     "operator key")
        if payload.get("v_per_s") is None:
            raise HTTPException(400, f"give v_per_s "
                                     f"({MIN_SLEW_V_PER_S:g}..{MAX_SLEW_V_PER_S:g})")
        try:
            lk.set_slew(float(payload["v_per_s"]))
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        return lk.state()

    @app.post("/api/front-panel")
    def front_panel(payload: dict = Body(default_factory=dict),
                    x_operator_key: str = Header(default="")):
        """Tell the link what the unreadable front-panel dial is set to.

        Shifts the current scale; does not move the laser. See
        LaserLink.set_front_panel_current. Operator-only: it is a statement
        about the hardware that only someone looking at the dial can make.
        """
        lk = _require()
        if is_operator is not None and not is_operator(x_operator_key):
            raise HTTPException(403, "the front-panel dial reading takes the "
                                     "operator key: only someone looking at the "
                                     "laser can state it")
        if payload.get("amps") is None:
            raise HTTPException(400, "give amps")
        try:
            lk.set_front_panel_current(float(payload["amps"]))
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        return lk.state()

    @app.get("/api/convert")
    def convert(amps: Optional[float] = None, volts: Optional[float] = None):
        """The arithmetic on its own, so the page can preview without commanding."""
        lk = _require()
        fp = lk.front_panel_a
        if amps is not None:
            return {"amps": amps, "volts": volts_for_current(amps, fp),
                    "front_panel_a": fp}
        if volts is not None:
            return {"volts": volts, "amps": current_for_volts(volts, fp),
                    "front_panel_a": fp}
        raise HTTPException(400, "give amps or volts")

    if generator_app is not None:
        # The second unit's ordinary DG822 page, one level down. Its client
        # derives its API base from window.location, so a nested prefix works.
        app.mount("/generator", generator_app)

    return app
