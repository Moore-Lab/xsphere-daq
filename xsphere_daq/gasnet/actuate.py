"""Actuators on the P&ID, for a signed-in person (Lucas, 2026-12-21: "if I am signed in, I want to be
able to click on actuators to toggle them, e.g. the pneumatic valve or solenoid valve, or heaters, or
anything else I can control").

Which slow-control states a part commands is the params file's ``controls`` block (tag -> state ids).
A command is built from the Pi's own control block for that state, as the panel's /slow app and the
Pi's control page build it (``slowpanel.build_payload``), and checked by kind first
(``slowpanel._coerce``, plus numbers here). The two locks are the Pi's enable topics.

Before anything is sent the gas model runs the move from the live state for half an hour. A valve on
the "Don't open" list, a turbo it would damage, a burst disk it would rupture or a relief valve it
would lift stops it: the page shows why and sends only on "Do it anyway". After sending, the state is
read back from slow control (``/api/cmd``'s ok means only "relayed").

Nothing here is reachable by the AI: the gas app lets only a signed-in person through.
"""

from __future__ import annotations

import math
import time
from typing import Dict, List, Optional, Tuple

from ..slowpanel import LOCKS, _coerce, build_payload
from .live import _yes, run_forecast

# Words for the page. The Pi's own label follows each.
HELP = {
    "valve": ("LN2 solenoid", "open", "shut"),
    "auto_open": ("auto-open: the PLC opens it when the flask runs low", "on", "off"),
    "auto_close": ("auto-close: the PLC shuts it when the flask is full", "on", "off"),
    "pneumatic": ("pneumatic valve", "open", "shut"),
    "pneumatic_control_enabled": ("pneumatic control on the Pi (its lock: off refuses every "
                                  "pneumatic move)", "enabled", "disabled"),
    "turbo_control_enabled": ("turbo control on the Pi (its lock: off refuses every turbo "
                              "command)", "enabled", "disabled"),
    "turbo_mode": ("turbo mode (local = its own front panel)", None, None),
    "setpoint_expr": ("setpoint: kelvin, or an expression such as rtd3+3", None, None),
    "pid_mode": ("PID mode (manual: the output below)", None, None),
    "pid_output": ("manual output, %", None, None),
    "nge_output": ("its power-supply channel", "on", "off"),
}
NUMBER_RANGE = {"_output": (0.0, 100.0)}


def _help_key(cid: str) -> str:
    if cid in LOCKS:
        return cid
    if cid.startswith("valve_"):
        return ("auto_open" if cid.endswith("_auto_open") else
                "auto_close" if cid.endswith("_auto_close") else "valve")
    if cid.startswith("pneumatic_"):
        return "pneumatic"
    if cid.startswith("turbo_") and cid.endswith("_mode"):
        return "turbo_mode"
    if cid.endswith("_setpoint_expr"):
        return "setpoint_expr"
    if cid.startswith("pid_") and cid.endswith("_mode"):
        return "pid_mode"
    if cid.startswith("pid_") and cid.endswith("_output"):
        return "pid_output"
    if cid.startswith("nge_") and cid.endswith("_output"):
        return "nge_output"
    return ""


def kind_of(cid: str, state: Optional[dict]):
    """"bool", "expr", "number" or a tuple of choices; None if it cannot be commanded."""
    if cid in LOCKS:
        return "bool"
    if not state or not (state.get("control") or {}).get("topic"):
        return None
    k = state.get("kind")
    if k == "binary":
        return "bool"
    if k == "enum" and state.get("values"):
        return tuple(state["values"])
    if k == "text":
        return "expr"
    if k == "analog":
        return "number"
    return None


def coerce(kind, cid: str, value):
    if kind == "number":
        if isinstance(value, bool) or value is None:
            raise ValueError("expected a number")
        try:
            v = float(value)
        except (TypeError, ValueError):
            raise ValueError("expected a number") from None
        lo, hi = next((r for s, r in NUMBER_RANGE.items() if cid.endswith(s)), (-math.inf, math.inf))
        if not math.isfinite(v) or not lo <= v <= hi:
            raise ValueError(f"expected a number from {lo:g} to {hi:g}")
        return v
    return _coerce(kind, value)


def describe(ref: str, ids: List[str], snap: dict) -> List[dict]:
    """The part's controls as the page shows them: kind, choices, value now, labels."""
    states = snap.get("states") or {}
    out = []
    for cid in ids:
        st = states.get(cid) or {}
        kind = kind_of(cid, st)
        hk = _help_key(cid)
        words, on_word, off_word = HELP.get(hk, ("", None, None))
        out.append({"id": cid, "kind": list(kind) if isinstance(kind, tuple) else kind,
                    "value": st.get("value"), "freshness": st.get("freshness"),
                    "label": words or st.get("label") or cid, "pi_label": st.get("label") or "",
                    "on_word": on_word, "off_word": off_word,
                    "commandable": kind is not None})
    return out


def model_action(ref: str, cid: str, value) -> Optional[Tuple[str, object]]:
    """The same move in the gas model's terms, when the model has it."""
    if cid.startswith(("valve_", "pneumatic_")) and not cid.endswith(("_auto_open", "_auto_close")) \
            and cid not in LOCKS:
        return ref, "open" if value else "closed"
    if cid.startswith("turbo_") and cid.endswith("_mode") and value in ("on", "off"):
        return ref, value
    if cid.endswith("_setpoint_expr"):
        try:
            return ref, float(str(value).strip())
        except ValueError:
            return None                    # an expression: the model cannot follow it
    return None


# What the gas model cannot see but the rig has taught: warnings that hold a move the same way.
CAUTIONS = {
    "turbo_outer_mode": (lambda v: v != "on",
                         "the OVC turbo keeps the cryostat's insulating vacuum: stopped (or on its own "
                         "front panel), the cube warms 4-5x faster (12-06)"),
}


def check_with_model(live, ref: str, cid: str, value) -> dict:
    """Run the move on the gas model from the live state (30 min). Warnings stop it unless the
    person says do it anyway."""
    caution = [text for key, (when, text) in CAUTIONS.items() if cid == key and when(value)]
    act = model_action(ref, cid, value)
    if act is None:
        return {"modelled": False, "warnings": caution, "expects": []}
    sim, info = live.build()
    warnings = list(caution)
    if act[1] == "open":
        warnings += [g["text"] for g in sim.turbo_guards() if g["valve"] == ref]
    r = run_forecast(sim, [{"ref": act[0], "value": act[1]}], 1800.0, info=info)
    for e in r["events"]:
        if e["kind"] in ("damage", "burst", "relief") and e["text"] not in warnings:
            warnings.append(f"at {e['t_s'] / 60:.0f} min: {e['text']}")
    return {"modelled": True, "warnings": warnings, "expects": r["changes"][:5],
            "events": [e["text"] for e in r["events"] if e["kind"] in ("ln2", "warning")][:4]}


def send(link, cid: str, kind, value) -> Tuple[str, dict]:
    """Build and send the command; returns (topic, payload)."""
    if cid in LOCKS:
        topic, body = LOCKS[cid], {"enabled": bool(value)}
    else:
        snap = link.snapshot()
        if not snap.get("ok"):
            raise RuntimeError(f"slow control: {snap.get('error') or 'unavailable'}")
        control = ((snap.get("states") or {}).get(cid) or {}).get("control") or {}
        if not control.get("topic"):
            raise RuntimeError(f"slow control offers no control for {cid}")
        topic, body = control["topic"], build_payload(control.get("payload") or {}, value)
    link.command(topic, body)
    return topic, body


def _same(kind, now, want) -> bool:
    if kind == "bool":
        return _yes(now) is bool(want)
    if kind == "number":
        try:
            return abs(float(now) - float(want)) <= 1e-6 * max(1.0, abs(float(want)))
        except (TypeError, ValueError):
            return False
    return str(now).strip() == str(want).strip()


def read_back(link, cid: str, kind, value, wait_s: float = 6.0) -> Optional[dict]:
    """Poll slow control until the state reads what was sent; the state then, or None."""
    end = time.monotonic() + wait_s
    while time.monotonic() < end:
        time.sleep(0.7)
        try:
            st = ((link.snapshot().get("states") or {}).get(cid)) or {}
        except Exception:
            continue
        if _same(kind, st.get("value"), value):
            return st
    return None


def ids_for(params: dict, ref: str) -> List[str]:
    return list(((params.get("controls") or {}).get(ref)) or [])


def word(kind, cid: str, value) -> str:
    hk = HELP.get(_help_key(cid), ("", None, None))
    if kind == "bool":
        return (hk[1] if value else hk[2]) or ("on" if value else "off")
    return str(value)


def all_controls(params: dict) -> Dict[str, List[str]]:
    return {k: v for k, v in (params.get("controls") or {}).items() if not k.startswith("_")}
