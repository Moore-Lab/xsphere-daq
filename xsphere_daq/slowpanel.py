"""The dashboard's slow-control controls: what an operator needs while running.

Slow control (Moore-Lab/xsphere-slow-control, on xbox-pi) has its own control
page, and it stays the place for everything: PID gains, autotune, the PV
interlock band, trackers, the heater supply, the sequencer. The dashboard
carries a short list taken from it, and mounts here at ``/slow``:

    LN2 solenoid valves  XV3 cryostat, XV2 primary Xe, XV1 ballast: open / close,
                         and the PLC autofill arming (auto-open, auto-close)
    pneumatic valves     ballast, pump, bottle: open / close, and the lock in
                         front of them (enable / disable control)
    chamber turbo        the GHS turbo (gas handling + science chamber): on /
                         off / release, and its lock
    temperature          per PID zone, the setpoint and PV expressions

Why a proxy rather than the browser calling the Pi: the Pi's web app sends no
CORS headers, so a page served from this panel cannot read its replies; and a
remote browser may reach this panel but not the lab network. It goes through
the same ``slowlink`` client the experiment surface uses, so there is one
connection to slow control, one cache and one ``--slow`` setting.

Nothing here decides anything about safety. The command for a state is built
from the Pi's own schema (that state's ``control`` block, exactly as its
control page builds it), and the locks are enforced on the Pi by the drivers
that own the valves and the pump: a pneumatic open while control is disabled
is refused there, whoever sends it. What this module adds is a narrow door:
only the states listed in ``SETTABLE`` (plus the two locks) can be written
through it, with values checked for type, so the dashboard cannot set PID
gains or the interlock band even by a hand-made request.

Like every mutating endpoint in the panel this is unauthenticated: with
``--host 0.0.0.0`` anyone who can reach the panel can work these valves —
as anyone who can reach the Pi's control page already can.
"""

from __future__ import annotations

import re

ZONES = ("top", "bottom", "nozzle")
VESSELS = ("cryostat", "primary_xe", "ballast")
PNEUMATIC = ("ballast", "pump", "bottle")
TURBO = "ghs"            # the chamber's pump: gas handling system + science chamber

# What the dashboard reads. Records are trimmed to what it renders.
SHOWN = (
    [f"valve_{v}{s}" for v in VESSELS
     for s in ("", "_desired", "_auto_open", "_auto_close")]
    + [f"pneumatic_{v}{s}" for v in PNEUMATIC for s in ("", "_desired", "_relay")]
    + ["pneumatic_control_enabled", "turbo_control_enabled"]
    + [f"turbo_{TURBO}_{s}" for s in ("connected", "state", "frequency", "setpoint",
                                      "mode", "power", "fault", "warning",
                                      "last_error")]
    + [f"pid_{z}_{s}" for z in ZONES
       for s in ("pv", "setpoint", "output", "mode", "setpoint_expr",
                 "setpoint_expr_value", "pv_expr", "pv_expr_value")]
    + ["gradient_mode", "p_xe_cube", "interlocks_ok", "pv_interlock_tripped",
       "service_alive"]
)

# What the dashboard may write: state id -> the kind of value it takes.
SETTABLE = {}
for _v in VESSELS:
    SETTABLE[f"valve_{_v}"] = "bool"
    SETTABLE[f"valve_{_v}_auto_open"] = "bool"
    SETTABLE[f"valve_{_v}_auto_close"] = "bool"
for _v in PNEUMATIC:
    SETTABLE[f"pneumatic_{_v}"] = "bool"
SETTABLE[f"turbo_{TURBO}_mode"] = ("local", "on", "off")
for _z in ZONES:
    SETTABLE[f"pid_{_z}_setpoint_expr"] = "expr"
    SETTABLE[f"pid_{_z}_pv_expr"] = "expr"

# The two locks are not states with a control block; these are the topics the
# Pi's control page sends for its enable / disable buttons.
LOCKS = {
    "pneumatic_control_enabled": "xsphere/commands/pneumatic_control/enable",
    "turbo_control_enabled": "xsphere/commands/turbo_control/enable",
}

# Raw status payloads the dashboard needs beyond the states: whether turbo
# control is allowed at all (config.yaml), and since when each lock was set.
RAW = {
    "pneumatic_control": "xsphere/status/pneumatic_control",
    "turbo_control": "xsphere/status/turbo_control",
    f"turbo_{TURBO}": f"xsphere/status/turbo/{TURBO}",
}

# An expression is evaluated by slow control over its own aliases (rtd1..6,
# tc1..4, DF<n>, ...). This only keeps out what could not be one. Empty is
# refused too: on the Pi an empty expression clears the zone's, and a stray
# Enter in a blank box must not do that.
_EXPR = re.compile(r"(?:\s*(?:\d+(?:\.\d*)?|\.\d+|rtd[1-6]|tc[1-4]|D[FS]\d+|C\d+"
                   r"|[-+*/()]))+\s*")

_KEEP = ("value", "unit", "label", "freshness", "kind", "values", "age_s")


def _trim(rec: dict) -> dict:
    return {k: rec[k] for k in _KEEP if k in rec}


def _coerce(kind, value):
    """The value for a SETTABLE kind, or ValueError. Strict: no truthy strings."""
    if kind == "bool":
        if isinstance(value, bool):
            return value
        raise ValueError("expected true or false")
    if kind == "expr":
        if not isinstance(value, str):
            raise ValueError("expected an expression, e.g. 165 or rtd3+3")
        value = value.strip()
        if not (0 < len(value) <= 64 and _EXPR.fullmatch(value)):
            raise ValueError("an expression is up to 64 characters of numbers, "
                             "rtd1..rtd6, tc1..tc4, DF<n> / DS<n> / C<n> and "
                             "+ - * / ( )")
        return value
    if isinstance(kind, tuple):
        if value in kind:
            return value
        raise ValueError(f"expected one of {', '.join(kind)}")
    raise ValueError(f"unknown kind {kind!r}")


def build_payload(template: dict, value) -> dict:
    """The Pi's control-page rule: "$value" -> value, "$value01" -> 1 or 0."""
    out = {}
    for k, v in template.items():
        out[k] = value if v == "$value" else (1 if value else 0) if v == "$value01" else v
    return out


def create_app(link):
    """The /slow sub-app over a ``slowlink.SlowLink``."""
    from fastapi import Body, FastAPI, HTTPException

    app = FastAPI(title="slow control (dashboard subset)")
    app.state.link = link

    @app.get("/api/state")
    def state():
        snap = link.snapshot()
        states = snap.get("states") or {}
        raw = snap.get("raw") or {}
        return {
            "ok": bool(snap.get("ok")),
            "error": snap.get("error") or "",
            "age_s": snap.get("age_s"),
            "link": link.describe(),
            "states": {i: _trim(states[i]) for i in SHOWN if i in states},
            "raw": {name: (raw.get(topic) or {}).get("payload")
                    for name, topic in RAW.items()},
        }

    @app.post("/api/set")
    def set_state(payload: dict = Body(default_factory=dict)):
        sid = str(payload.get("id", ""))
        if sid in LOCKS:
            kind = "bool"
        elif sid in SETTABLE:
            kind = SETTABLE[sid]
        else:
            raise HTTPException(403, f"{sid or 'that'} cannot be set from the "
                                     "dashboard — use the slow-control page")
        try:
            value = _coerce(kind, payload.get("value"))
        except ValueError as exc:
            raise HTTPException(422, f"{sid}: {exc}")

        if sid in LOCKS:
            topic, body = LOCKS[sid], {"enabled": value}
        else:
            snap = link.snapshot()
            if not snap.get("ok"):
                raise HTTPException(503, f"slow control: {snap.get('error') or 'unavailable'}")
            control = ((snap.get("states") or {}).get(sid) or {}).get("control")
            if not control or not control.get("topic"):
                raise HTTPException(409, f"slow control offers no control for {sid}")
            topic, body = control["topic"], build_payload(control.get("payload") or {}, value)
        try:
            link.command(topic, body)
        except (RuntimeError, ValueError) as exc:
            raise HTTPException(502, str(exc))
        return {"ok": True, "id": sid, "topic": topic, "payload": body}

    return app
