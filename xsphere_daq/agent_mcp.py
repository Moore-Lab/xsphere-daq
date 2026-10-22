"""MCP server: the AI at the bench, an extra pair of eyes on the experiment.

Speaks the Model Context Protocol over stdio (newline-delimited JSON-RPC 2.0)
with the standard library only, so it runs from any Python 3.8+ on any machine
that can reach the panel. It is a thin client of the panel's /experiment API;
every limit and every safety decision lives in the panel, not here.

What the AI can do through it:

    see       rig_status, look (camera frames as images), history, manifest
    bench     nebulize_and_watch (one short burst while every camera is sampled,
              only while the operator has armed it, within their budget),
              watch (the same capture with nothing fired), filmstrip (any
              moments of a capture, as images), note and journal (the shared
              record of bursts, conditions and comments)
    run lists check_run_list, submit_run_list (waits for the operator's
              approval), list_runs, get_run, shot_images: for scripted
              sequences, when the operator asks for one
    stop      abort_run (stopping is always allowed)

There is deliberately no tool to arm bursts, approve a run or open a hand-over
window: those are the operator's, on the Experiment tab.

Register it with Claude Code (the repo's .mcp.json already does)::

    claude mcp add xsphere -- python xsphere_daq/agent_mcp.py

Environment: XSPHERE_PANEL_URL (default http://127.0.0.1:8000).
"""

from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

PANEL = os.environ.get("XSPHERE_PANEL_URL", "http://127.0.0.1:8000").rstrip("/")
API = PANEL + "/experiment/api"
TIMEOUT = float(os.environ.get("XSPHERE_MCP_TIMEOUT", "30"))
VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")

INSTRUCTIONS = """\
You are an extra pair of eyes at the xsphere rig, sitting beside the operator.
The rig: four cameras on a xenon trap (roles: closeup = trap close-up, wide =
wide view, topdown = top-down, scatter = trapping beam scattered off a
droplet), a nebulizer that makes xenon mist (DG822 CH1), and read access to the
cryostat's slow control (cube pressure, wall temperatures, gradients).

The open problem: keeping droplets. Nebulized mist falls and evaporates almost
at once. The aim is conditions (pressure, temperature, vertical and longitudinal
gradients) where the vapour around the trap is saturated, so a droplet survives.

The operator runs the experiment. They set temperatures and pressure, and do
procedures only a person at the rig knows (for example, recovering xenon that
collects on the walls after nebulizing). You do not plan or change conditions;
you watch, interpret, and suggest in words.

FIRST, ALWAYS: is there anything to nebulize? The nebulizer makes mist only
with liquid xenon on it. Liquid exists only above the 816 mbar triple point
and below the 289.7 K critical temperature, in a cold cube. rig_status starts
with a READINESS verdict: the panel's own check of that, of whether the
readings are believable, and of the operator's thresholds. If it says NOT
READY, do not ask to burst: say what is missing in one or two lines and stop.
Readings listed under IMPLAUSIBLE (interlock placeholders such as PID PV 500 K
/ setpoint 3 K, sensors stuck at one value) are not measurements: never reason
from them.

Your loop, once READY:
1. rig_status (readiness, conditions, saturation, whether you are armed) and look.
2. nebulize_and_watch: one short burst (start with 1-2 s) while every camera is
   sampled. It works only while the operator has armed you and the rig is
   READY, within their per-burst maximum and total budget. Nebulizing too long
   puts xenon on the walls, so spend the budget deliberately and say how much
   is left.
3. Read the result: per-camera timings and the contact sheets (frames, and
   |frame - pre-roll| where faint mist stands out). Use filmstrip to look
   closer, e.g. the wide view from 0 to 2 s after off in 0.1 s steps.
4. Say what you see and what it suggests physically, and file your reading
   with note so it sits beside the burst and its conditions. Then ask: "give it
   another go", or "try the nozzle zone 1 K lower and burst again".
5. journal shows earlier bursts with their conditions; compare across them.
Use watch when the operator nebulizes by hand, or to watch something evolve.
Use run lists only when the operator asks for a scripted sequence; their
nebulizing shots obey the same readiness and arming rules.
Operator-only actions (arming, approving, hand-over, the operator's own burst)
need the operator's key. You have no tool for them and must not obtain the key
by any other means: ask the operator.

Physics anchors (order of magnitude, xenon near 165 K and 1 bar):
- rig_status gives the dew point T_sat(P) and each wall's superheat
  (T_wall - T_sat). Positive means droplets evaporate there. A closed cell is
  pinned to P_sat of its coldest wall, so saturation everywhere needs
  near-isothermal walls at T_sat. Within about 0.5 K is inside the gauge and
  RTD uncertainty.
- In pure vapour, evaporation is limited by heat conduction from the gas:
  lifetime ~ rho_l L r^2 / (2 k dT). With rho_l = 2.94 g/cm^3, L = 96 kJ/kg and
  k_gas ~ 3.3 mW/m/K, a 10 um droplet lives ~1 s at 1 K superheat (scales as
  d^2/dT).
- Stokes settling for a 10 um droplet in Xe gas (eta ~ 13 uPa s) is ~1 cm/s
  (scales as d^2). Mist falling faster than its size allows suggests a sinking,
  evaporatively cooled plume or convection, not single droplets.
Never claim a burst happened until its result came back.
"""


# ---------------------------------------------------------------- http ------
def _req(method: str, path: str, body=None, raw: bool = False,
         timeout: float = TIMEOUT):
    url = API + path
    data = None
    headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            payload = r.read()
            return r.status, (payload if raw else json.loads(payload.decode("utf-8") or "null"))
    except urllib.error.HTTPError as exc:
        payload = exc.read()
        try:
            return exc.code, json.loads(payload.decode("utf-8"))
        except Exception:
            return exc.code, {"detail": payload.decode("utf-8", "replace")[:500]}
    except urllib.error.URLError as exc:
        raise ToolError(f"cannot reach the DAQ panel at {PANEL} ({exc.reason}). "
                        f"Is it running? (XSPHERE_PANEL_URL sets the address)")


class ToolError(Exception):
    pass


def _text(s: str) -> dict:
    return {"type": "text", "text": s}


def _image(jpg: bytes) -> dict:
    return {"type": "image", "data": base64.b64encode(jpg).decode("ascii"),
            "mimeType": "image/jpeg"}


def _json(obj) -> str:
    # One line: a model reads it as well as an indented one, for far fewer tokens.
    return json.dumps(obj, ensure_ascii=False, default=str)


# --------------------------------------------------------------- tools ------
def t_rig_status(args):
    code, st = _req("GET", "/state")
    if code != 200:
        raise ToolError(f"state: HTTP {code}: {st}")
    sat = st.get("saturation") or {}
    lines = []
    rd = st.get("readiness") or {}
    lines.append(rd.get("summary") or "READINESS: unknown")
    for i in rd.get("items") or []:
        mark = {True: "ok ", False: "NO ", None: "?? "}[i.get("ok")]
        lines.append(f"  {mark}{i.get('id'):10s} {i.get('msg')}")
    fl = st.get("flags") or []
    if fl:
        lines.append("IMPLAUSIBLE readings (not measurements; do not reason from them):")
        for f in fl:
            lines.append(f"  [{f.get('severity')}] {f.get('msg')}")
    if sat.get("ok"):
        if sat.get("liquid_possible") is not False:  # absent on an older panel
            lines.append(f"Saturation ({sat.get('gas')}): P = {sat.get('p_mbar')} mbar, "
                         f"dew point T_sat = {sat.get('tsat_k')} K "
                         f"(dP_sat/dT ~ {sat.get('dpsat_dt_mbar_per_k')} mbar/K)")
        else:
            lines.append(f"Saturation ({sat.get('gas')}): P = {sat.get('p_mbar')} mbar; "
                         f"NO LIQUID POSSIBLE, so no dew point or superheat applies")
        for name, w in (sat.get("walls") or {}).items():
            if w.get("t_k") is None:
                lines.append(f"  {name:7s} no reading")
            elif w.get("superheat_k") is None:
                lines.append(f"  {name:7s} T = {w['t_k']:.3f} K")
            else:
                lines.append(f"  {name:7s} T = {w['t_k']:.3f} K  superheat {w['superheat_k']:+.3f} K"
                             f"  P/P_sat = {w['ratio']:.3f}")
        lines.append(f"  -> {sat.get('summary', '')}")
    else:
        lines.append(f"Saturation: unknown ({sat.get('reason', 'no data')})")
    slow = st.get("slow") or {}
    sig = slow.get("signals") or {}

    def v(k):
        return (sig.get(k) or {}).get("value")
    lines.append(f"Slow control: {'ok' if slow.get('ok') else 'NOT OK: ' + str(slow.get('error'))}"
                 f" ({slow.get('kind')} {slow.get('url', '')})")
    lines.append(f"  gradient mode {v('gradient_mode')}: base {v('gradient_base')} K, "
                 f"dv {v('gradient_dv')} K, dl {v('gradient_dl')} K; measured dv "
                 f"{v('dt_vertical_meas')} K, dl {v('dt_longitudinal_meas')} K")
    parked = any(f.get("id") == "pid_surrogate" for f in fl)
    lines.append(f"  PID errors: top {v('pid_top_error')}, bottom {v('pid_bottom_error')}, "
                 f"nozzle {v('pid_nozzle_error')} K"
                 + ("  (MEANINGLESS: interlock placeholders, see above)" if parked else ""))
    lines.append(f"  LN2 vessel base {v('t_lnvessel_base')} K, cryostat level probe "
                 f"{v('level_cryostat_probe')} V")
    neb = st.get("nebulizer") or {}
    lines.append(f"Nebulizer: {'available' if neb.get('available') else 'UNAVAILABLE'}"
                 f"{' (SIMULATED)' if neb.get('sim') else ''}, output "
                 f"{'ON' if neb.get('output') else 'off'}, {neb.get('function')} "
                 f"{neb.get('frequency')} Hz {neb.get('amplitude')} Vpp "
                 f"offset {neb.get('offset')} V {neb.get('error') or ''}")
    for c in st.get("cameras") or []:
        state = ("not in this panel" if not c.get("present") else
                 f"{'ok' if c.get('ok') else 'DOWN ' + str(c.get('error'))}, "
                 f"{c.get('fps')} fps, {c.get('rec_state')}")
        lines.append(f"Camera {c['role']:8s} ({c.get('camera')}): {state}")
    run = st.get("run")
    lines.append(f"Running: {run['id']} '{run['title']}' step {run.get('step')}/{run.get('n_steps')}"
                 if run else "Running: nothing")
    pend = st.get("pending") or []
    lines.append(f"Awaiting approval: {len(pend)}" +
                 "".join(f"\n  {p['id']} '{p['title']}'" for p in pend))
    b = st.get("bench") or {}
    if b.get("armed"):
        lines.append(f"AI bursts: ARMED for {b.get('minutes_left')} min more, up to "
                     f"{b.get('max_burst_s')} s each, {b.get('budget_left_s')} of "
                     f"{b.get('budget_s')} s budget left, next burst "
                     + ("allowed now" if not b.get("next_burst_in_s") else
                        f"in {b.get('next_burst_in_s')} s"))
    else:
        lines.append("AI bursts: not armed (ask the operator to arm them on the "
                     "Experiment tab if you want to nebulize)")
    if b.get("capturing"):
        lines.append(f"Capturing now: {b['capturing']}")
    ho = st.get("handover") or {}
    lines.append(f"Hand-over: {'ACTIVE, ' + str(ho.get('minutes_left')) + ' min left (your run lists run on submit)' if ho.get('active') else 'off (the operator approves each run list)'}")
    lines.append("Signals (value unit; freshness shown when not fresh):")
    for sid, s in sig.items():
        fr = s.get("freshness")
        lines.append(f"  {sid} = {s.get('value')} {s.get('unit') or ''}"
                     + ("" if fr == "fresh" else f"  [{fr}]"))
    return [_text("\n".join(lines))]


def t_look(args):
    width = int(args.get("width") or 640)
    roles = args.get("roles")
    if not roles:
        code, man = _req("GET", "/manifest")
        if code != 200:
            raise ToolError(f"manifest: HTTP {code}")
        roles = [c["role"] for c in man.get("cameras", [])]
    out = []
    for role in roles:
        code, jpg = _req("GET", f"/look/{urllib.parse.quote(role)}?width={width}", raw=True)
        if code == 200 and isinstance(jpg, (bytes, bytearray)):
            out.append(_text(f"{role}:"))
            out.append(_image(bytes(jpg)))
        else:
            out.append(_text(f"{role}: no image ({jpg.get('detail') if isinstance(jpg, dict) else code})"))
    return out


def t_history(args):
    minutes = float(args.get("minutes") or 60)
    code, h = _req("GET", f"/history?minutes={minutes}")
    if code != 200:
        raise ToolError(f"history: HTTP {code}")
    rows = h.get("rows") or []
    if not rows:
        return [_text("No history yet (it samples every 5 s from panel start).")]
    step = max(1, len(rows) // int(args.get("max_rows") or 240))
    rows = rows[::step]
    cols = list(rows[-1].keys())
    lines = [f"every {5 * step} s, {len(rows)} rows; t is unix time", ",".join(cols)]
    for r in rows:
        lines.append(",".join("" if r.get(c) is None else str(r.get(c)) for c in cols))
    return [_text("\n".join(lines))]


def t_manifest(args):
    code, man = _req("GET", "/manifest")
    if code != 200:
        raise ToolError(f"manifest: HTTP {code}")
    return [_text(_json(man))]


def _plan_arg(args):
    plan = args.get("run_list")
    if isinstance(plan, str):
        try:
            plan = json.loads(plan)
        except ValueError as exc:
            raise ToolError(f"run_list is not valid JSON: {exc}")
    if not isinstance(plan, dict):
        raise ToolError("run_list must be an object with 'title' and 'steps'")
    return plan


def t_check(args):
    code, v = _req("POST", "/validate", _plan_arg(args))
    if code != 200:
        raise ToolError(f"validate: HTTP {code}: {v}")
    head = ("VALID" if v.get("ok") else "INVALID") + \
        f", at least {v.get('estimate_s', 0) / 60:.1f} min"
    return [_text(head + "\n" + _json({k: v.get(k) for k in
                                       ("errors", "warnings", "start_values", "trajectory",
                                        "steps")}))]


def t_submit(args):
    code, r = _req("POST", "/runs?source=ai", _plan_arg(args))
    if code == 422:
        return [_text("REFUSED, nothing was queued:\n" + _json(r.get("validation") or r))], True
    if code != 200:
        raise ToolError(f"submit: HTTP {code}: {r}")
    if r.get("status") == "approved":
        msg = (f"Accepted as {r['id']} and AUTO-APPROVED under the operator's hand-over: "
               f"it is queued to run now. Follow it with get_run.")
    else:
        msg = (f"Submitted as {r['id']}: waiting for the operator to approve it on the "
               f"Runs tab. Nothing has moved yet.")
    return [_text(msg + "\n" + _json({k: r.get(k) for k in ("id", "status", "n_steps",
                                                           "estimate_s")}))]


def t_list(args):
    code, rs = _req("GET", f"/runs?limit={int(args.get('limit') or 20)}")
    if code != 200:
        raise ToolError(f"runs: HTTP {code}")
    if not rs:
        return [_text("No runs yet.")]
    return [_text("\n".join(
        f"{r['id']}  {r['status']:<11s} {r.get('n_steps')} steps  '{r.get('title')}'"
        f"  from {r.get('source') or r.get('author')}"
        + (f"  error: {r['error']}" if r.get("error") else "")
        for r in rs))]


def t_get(args):
    rid = str(args.get("run_id") or "")
    code, run = _req("GET", f"/runs/{urllib.parse.quote(rid)}")
    if code != 200:
        raise ToolError(f"run {rid!r}: HTTP {code}: {run}")
    run = dict(run)
    run.pop("plan", None)                       # the steps carry it, normalized
    v = run.get("validation") or {}
    run["validation"] = {k: v.get(k) for k in ("ok", "errors", "warnings", "estimate_s")}
    return [_text(_json(run))]


def t_shot_images(args):
    rid = str(args.get("run_id") or "")
    step = int(args.get("step"))
    kind = args.get("kind") or "both"
    code, run = _req("GET", f"/runs/{urllib.parse.quote(rid)}")
    if code != 200:
        raise ToolError(f"run {rid!r}: HTTP {code}")
    steps = run.get("steps") or []
    if not 0 <= step < len(steps) or steps[step].get("do") != "shot":
        raise ToolError(f"step {step} of {rid} is not a shot")
    res = steps[step].get("result") or {}
    if not res:
        raise ToolError(f"step {step} has no results yet ({steps[step].get('state')})")
    want = args.get("roles") or list((res.get("cameras") or {}).keys())
    out = []
    for role in want:
        c = (res.get("cameras") or {}).get(role)
        if not c:
            out.append(_text(f"{role}: not in this shot"))
            continue
        out.append(_text(f"{role}: " + _json({k: c.get(k) for k in
                                               ("detected", "persisting", "diffuse", "spot")})))
        files = c.get("files") or {}
        for k in (("sheet", "diff") if kind == "both" else (kind,)):
            if k not in files:
                continue
            code, jpg = _req("GET", f"/runs/{urllib.parse.quote(rid)}/files/"
                                    f"{res['dir']}/{files[k]}", raw=True)
            if code == 200:
                out.append(_text(f"{role} {'frames' if k == 'sheet' else '|frame - baseline|'}:"))
                out.append(_image(bytes(jpg)))
    return out


def t_abort(args):
    rid = args.get("run_id")
    if not rid:
        code, r = _req("POST", "/stop?by=ai")
        if code != 200:
            raise ToolError(f"stop: HTTP {code}: {r}")
        stopped = r.get("stopped") or []
        return [_text("Stopped " + ", ".join(stopped) + "; nebulizer off." if stopped
                      else "Nothing was running; nebulizer switched off anyway.")]
    code, r = _req("POST", f"/runs/{urllib.parse.quote(str(rid))}/abort?by=ai")
    if code != 200:
        raise ToolError(f"abort: HTTP {code}: {r}")
    return [_text(f"Abort requested for {rid}: now {r.get('status')}.")]


# ----------------------------------------------------------------- bench ----
def _f(v, fmt="{:.2f}", none="-"):
    return none if v is None else fmt.format(v)


def _conditions_text(c: dict) -> str:
    if not c or c.get("p_mbar") is None:
        return "Conditions: slow control unavailable"
    walls = ", ".join(f"{k} {_f(w.get('t_k'))} K ({_f(w.get('superheat_k'), '{:+.2f}')})"
                      for k, w in (c.get("walls") or {}).items())
    g = c.get("gradient") or {}
    return (f"Conditions: P {_f(c['p_mbar'], '{:.1f}')} mbar, dew point "
            f"{_f(c.get('tsat_k'))} K; walls (superheat): {walls}; spread "
            f"{_f(c.get('spread_k'))} K; gradient {g.get('gradient_mode')} base "
            f"{g.get('gradient_base')} dv {g.get('gradient_dv')} dl {g.get('gradient_dl')} K")


def _metrics_lines(metrics: dict, nebulized: bool) -> list:
    out = []
    for role, m in (metrics or {}).items():
        if not m.get("seen"):
            out.append(f"  {role}: nothing above the noise ({m.get('curve')} curve)")
            continue
        ref = "off" if nebulized else "start"
        out.append(
            f"  {role} ({m.get('curve')}): rise {_f(m.get('t_rise'))} s, peak "
            f"{_f(m.get('t_peak'))} s after on; 1/e {_f(m.get('t_decay_1e'), none='> end')} s, "
            f"clear {_f(m.get('t_clear'), none='> end')} s after {ref}; left at end "
            f"{_f(None if m.get('end_fraction') is None else 100 * m['end_fraction'], '{:.0f}%')}"
            + ("; PERSISTING" if m.get("persisting") else "")
            + f" (contrast {_f(m.get('contrast'))} DN)")
    return out


def _obs_images(obs_id: str, files: dict, show, kinds=("sheet", "diff")) -> list:
    out = []
    for role in show:
        f = (files or {}).get(role) or {}
        for k in kinds:
            if k not in f:
                continue
            code, jpg = _req("GET", f"/obs/{urllib.parse.quote(obs_id)}/files/{f[k]}",
                             raw=True)
            if code == 200:
                out.append(_text(f"{role} {'frames' if k == 'sheet' else '|frame - pre-roll|'}:"))
                out.append(_image(bytes(jpg)))
    return out


def _obs_reply(r: dict, show) -> list:
    neb = (r.get("spec") or {}).get("nebulize_s") or 0
    tl = r.get("timeline_s") or {}
    n = r.get("nebulizer") or {}
    head = (f"{r.get('kind')} {r.get('id')}: "
            + (f"nebulized {neb:g} s ({_f(n.get('frequency'), '{:.0f}')} Hz, "
               f"{n.get('amplitude')} Vpp)" if neb else "no nebulizing")
            + f"; on at {tl.get('nebulizer_on')} s, off at {tl.get('nebulizer_off')} s, "
              f"end at {tl.get('end')} s (shot time)"
            + (" -- ABORTED" if r.get("aborted") else ""))
    lines = [head, _conditions_text(r.get("conditions") or {}),
             "Per camera:"] + _metrics_lines(r.get("metrics"), bool(neb))
    a = r.get("arming") or {}
    if r.get("kind") == "burst" and r.get("by") == "ai":
        lines.append(f"Budget: {a.get('budget_left_s')} of {a.get('budget_s')} s left; "
                     f"armed {a.get('minutes_left')} min more; next burst in "
                     f"{a.get('min_gap_s')} s at the earliest")
    for w in r.get("warnings") or []:
        lines.append(f"warning: {w}")
    lines.append(f"Look closer: filmstrip(obs_id='{r.get('id')}', role='wide', "
                 f"t_from=0, t_to=2, frames=11, rel='off', diff=true)")
    return [_text("\n".join(lines))] + _obs_images(r.get("id"), r.get("files"), show)


def _capture_error(code: int, r) -> list:
    detail = r.get("detail") if isinstance(r, dict) else r
    if code == 409 and isinstance(r, dict) and r.get("readiness"):
        rd = r["readiness"]
        lines = ["NOT READY, nothing was fired. The rig is not fit to nebulize:"]
        for i in rd.get("items") or []:
            if i.get("ok") is not True:
                lines.append(f"  {'NO' if i.get('ok') is False else '??'} {i.get('id')}: {i.get('msg')}")
        lines.append("Tell the operator what is missing; do not retry until rig_status says READY.")
        return [_text("\n".join(lines))]
    what = {403: "NOT ALLOWED", 409: "BUSY", 422: "REFUSED", 503: "FAILED"}.get(code, f"HTTP {code}")
    return [_text(f"{what}: {detail}")]


def t_burst(args):
    neb = float(args.get("nebulize_s") or 0)
    pre, post = float(args.get("pre_s") or 1.5), float(args.get("post_s") or 12)
    body = {"nebulize_s": neb, "pre_s": pre, "post_s": post, "by": "ai",
            "record": bool(args.get("record", True)), "note": args.get("note") or ""}
    if args.get("cameras"):
        body["cameras"] = args["cameras"]
    # The capture itself, plus up to two minutes waiting for the previous
    # burst's recordings to finish encoding.
    code, r = _req("POST", "/burst", body, timeout=pre + neb + post + 180)
    if code != 200:
        return _capture_error(code, r), True
    return _obs_reply(r, args.get("show") or ["wide", "closeup"])


def t_watch(args):
    sec = float(args.get("seconds") or 10)
    body = {"seconds": sec, "by": "ai", "record": bool(args.get("record", False)),
            "note": args.get("note") or ""}
    if args.get("cameras"):
        body["cameras"] = args["cameras"]
    code, r = _req("POST", "/watch", body, timeout=sec + 60)
    if code != 200:
        return _capture_error(code, r), True
    return _obs_reply(r, args.get("show") or ["wide", "closeup"])


def t_filmstrip(args):
    oid = str(args.get("obs_id") or "")
    q = {"role": args.get("role") or "wide",
         "t_from": float(args.get("t_from", -0.5)), "t_to": float(args.get("t_to", 3.0)),
         "n": int(args.get("frames") or 12), "diff": "true" if args.get("diff") else "false",
         "rel": args.get("rel") or "off", "tile": int(args.get("tile_width") or 320),
         "cols": int(args.get("columns") or 4)}
    code, jpg = _req("GET", f"/obs/{urllib.parse.quote(oid)}/filmstrip?"
                            + urllib.parse.urlencode(q), raw=True)
    if code != 200:
        detail = jpg.get("detail") if isinstance(jpg, dict) else code
        raise ToolError(f"filmstrip: {detail}")
    return [_text(f"{oid} {q['role']}: {q['n']} frames from {q['t_from']:+g} to "
                  f"{q['t_to']:+g} s relative to nebulizer {q['rel']}"
                  + (", as |frame - pre-roll|" if q["diff"] == "true" else "")),
            _image(bytes(jpg))]


def t_note(args):
    text = str(args.get("text") or "").strip()
    if not text:
        raise ToolError("a note needs text")
    body = {"text": text, "by": "ai"}
    if args.get("obs_id"):
        body["obs"] = args["obs_id"]
    code, r = _req("POST", "/journal", body)
    if code != 200:
        raise ToolError(f"note: HTTP {code}: {r}")
    return [_text("Noted in the journal" + (f" against {args['obs_id']}" if args.get("obs_id") else "") + ".")]


def t_journal(args):
    code, rows = _req("GET", f"/journal?limit={int(args.get('limit') or 30)}")
    if code != 200:
        raise ToolError(f"journal: HTTP {code}")
    if not rows:
        return [_text("The journal is empty.")]
    lines = []
    for e in rows:
        t = (e.get("t") or "")[11:19]
        who = e.get("by")
        if e.get("kind") in ("burst", "watch"):
            c = e.get("conditions") or {}
            walls = "/".join(_f(w.get("superheat_k"), "{:+.1f}") for w in (c.get("walls") or {}).values())
            m = "; ".join(
                f"{r}: " + ("not seen" if not v.get("seen") else
                            f"1/e {_f(v.get('t_decay_1e'), none='>end')} s clear "
                            f"{_f(v.get('t_clear'), none='>end')} s"
                            + (" PERSIST" if v.get("persisting") else ""))
                for r, v in (e.get("metrics") or {}).items())
            rd = e.get("readiness") or {}
            lines.append(f"{t} {e['kind']} {e.get('obs')} by {who}"
                         + (f" {e.get('nebulize_s'):g} s" if e.get("nebulize_s") else "")
                         + (" OVERRIDING NOT-READY (" + ", ".join(rd.get("failing") or []) + ")"
                            if rd.get("override") else "")
                         + f" | P {_f(c.get('p_mbar'), '{:.0f}')} mbar"
                         + (" (no liquid possible)" if c.get("liquid_possible") is False else
                            f" Tsat {_f(c.get('tsat_k'))} K superheat {walls} K")
                         + f" | {m}"
                         + (f" | {e['text']}" if e.get("text") else ""))
        else:
            lines.append(f"{t} {e.get('kind')} by {who}"
                         + (f" on {e['obs']}" if e.get("obs") else "")
                         + f": {e.get('text', '')}")
    return [_text("\n".join(lines))]


_RUN_LIST_SCHEMA = {
    "type": "object",
    "description": "A run list: {title, author?, rationale?, steps: [...]}. Each step "
                   "has 'do' in set|settle|wait|shot|snapshot|note; see manifest.",
    "properties": {
        "title": {"type": "string"},
        "author": {"type": "string"},
        "rationale": {"type": "string"},
        "steps": {"type": "array", "items": {"type": "object"}},
    },
    "required": ["title", "steps"],
}

_ROLES = {"type": "array", "items": {"type": "string"},
          "description": "closeup, wide, topdown, scatter (default: all)"}
_SHOW = {"type": "array", "items": {"type": "string"},
         "description": "cameras whose contact sheets to return as images "
                        "(default wide, closeup); metrics come for all"}

TOOLS = {
    "rig_status": (t_rig_status, "Call first. READINESS to nebulize (with reasons), "
                   "implausible readings, vapour saturation (whether liquid is possible; dew "
                   "point, per-wall superheat), gradients, LN2, nebulizer, cameras, whether AI "
                   "bursts are armed and the budget left, any run.",
                   {"type": "object", "properties": {}}),
    "nebulize_and_watch": (
        t_burst, "One short nebulizer burst while every camera is sampled; returns when "
        "the capture is done (pre_s + nebulize_s + post_s, ~15 s): conditions at the "
        "burst, per-camera mist timings, and contact sheets. Only when rig_status says "
        "READY (liquid xenon possible, believable readings, the operator's thresholds "
        "met) and the operator has armed AI bursts, within their per-burst maximum and "
        "total budget. Refused, with the reasons, otherwise.",
        {"type": "object", "properties": {
            "nebulize_s": {"type": "number", "description": "seconds of nebulizing; start with 1-2"},
            "post_s": {"type": "number", "description": "seconds to keep watching after off (default 12)"},
            "pre_s": {"type": "number", "description": "baseline before (default 1.5)"},
            "cameras": _ROLES, "show": _SHOW,
            "record": {"type": "boolean", "description": "also save the full-rate videos (default true)"},
            "note": {"type": "string", "description": "why this burst; filed in the journal"}},
         "required": ["nebulize_s"]}),
    "watch": (
        t_watch, "Capture every camera for N seconds without nebulizing (the operator "
        "nebulizes by hand, or to watch something evolve). Same results as a burst.",
        {"type": "object", "properties": {
            "seconds": {"type": "number", "description": "2-120, default 10"},
            "cameras": _ROLES, "show": _SHOW,
            "record": {"type": "boolean", "description": "also save videos (default false)"},
            "note": {"type": "string"}}}),
    "filmstrip": (
        t_filmstrip, "Frames from a burst or watch at any moments, as one image: evenly "
        "spaced from t_from to t_to seconds relative to nebulizer off (or on, or the "
        "capture start). The film is ~10 frames/s per camera.",
        {"type": "object", "properties": {
            "obs_id": {"type": "string"}, "role": {"type": "string"},
            "t_from": {"type": "number"}, "t_to": {"type": "number"},
            "frames": {"type": "integer", "description": "1-30, default 12"},
            "rel": {"type": "string", "enum": ["off", "on", "start"]},
            "diff": {"type": "boolean", "description": "show |frame - pre-roll| (faint mist)"},
            "tile_width": {"type": "integer", "description": "px per frame, default 320"},
            "columns": {"type": "integer"}},
         "required": ["obs_id", "role"]}),
    "note": (
        t_note, "Write your reading of a burst, a suggestion, or what the operator changed "
        "into the journal, next to the bursts and their conditions.",
        {"type": "object", "properties": {
            "text": {"type": "string"},
            "obs_id": {"type": "string", "description": "the burst/watch it is about"}},
         "required": ["text"]}),
    "journal": (
        t_journal, "The session so far: every burst and watch with its conditions and "
        "mist timings, and every note, oldest first.",
        {"type": "object", "properties": {"limit": {"type": "integer", "description": "default 30"}}}),
    "look": (t_look, "Current frame from each camera (or the given roles) as images.",
             {"type": "object", "properties": {
                 "roles": {"type": "array", "items": {"type": "string"},
                           "description": "closeup, wide, topdown, scatter (default: all)"},
                 "width": {"type": "integer", "description": "pixels, default 640"}}}),
    "history": (t_history, "Conditions over the last N minutes (pressure, wall temperatures, "
                "dew point, superheat, gradient setpoints, nebulizer, run), sampled every 5 s.",
                {"type": "object", "properties": {
                    "minutes": {"type": "number", "description": "default 60, up to 1440"},
                    "max_rows": {"type": "integer", "description": "default 240"}}}),
    "manifest": (t_manifest, "Camera roles, curated signals, the controls a run list may "
                 "set with their hard limits, zone limits, shot defaults, step reference.",
                 {"type": "object", "properties": {}}),
    "check_run_list": (t_check, "Validate a run list against the limits and the live rig. "
                       "Changes nothing. Returns errors, warnings, the setpoint trajectory "
                       "and a minimum duration.",
                       {"type": "object", "properties": {"run_list": _RUN_LIST_SCHEMA},
                        "required": ["run_list"]}),
    "submit_run_list": (t_submit, "Submit a run list to the DAQ. It waits for the operator's "
                        "approval on the Runs tab (or runs at once if they have handed over). "
                        "Refused, with reasons, if it does not validate.",
                        {"type": "object", "properties": {"run_list": _RUN_LIST_SCHEMA},
                         "required": ["run_list"]}),
    "list_runs": (t_list, "Recent runs, newest first, with status.",
                  {"type": "object", "properties": {"limit": {"type": "integer"}}}),
    "get_run": (t_get, "One run's full record: steps with state and results (shot metrics, "
                "settle times, readbacks), events, errors.",
                {"type": "object", "properties": {"run_id": {"type": "string"}},
                 "required": ["run_id"]}),
    "shot_images": (t_shot_images, "A finished shot's contact sheets: frames at pre-roll, "
                    "during, nebulizer off, off +0.5/1/2/5/10 s and end; and the same as "
                    "|frame - pre-roll| so the mist stands out. Plus its metrics.",
                    {"type": "object", "properties": {
                        "run_id": {"type": "string"},
                        "step": {"type": "integer", "description": "index of the shot step"},
                        "roles": {"type": "array", "items": {"type": "string"}},
                        "kind": {"type": "string", "enum": ["sheet", "diff", "both"]}},
                     "required": ["run_id", "step"]}),
    "abort_run": (t_abort, "Stop now: without run_id, whatever is capturing or running "
                  "(burst, watch or run list); with run_id, that run (or cancel it if "
                  "queued). The nebulizer is switched off; setpoints stay where they are.",
                  {"type": "object", "properties": {"run_id": {"type": "string",
                   "description": "default: the running one"}}}),
}


# ------------------------------------------------------------ protocol ------
def _send(msg: dict) -> None:
    sys.stdout.buffer.write(json.dumps(msg, ensure_ascii=False).encode("utf-8") + b"\n")
    sys.stdout.buffer.flush()


def _log(*a) -> None:
    print("[xsphere-mcp]", *a, file=sys.stderr, flush=True)


def handle(msg: dict):
    """One JSON-RPC message -> response dict, or None for a notification."""
    mid = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    if mid is None:
        return None                                   # notifications need no reply
    if method == "initialize":
        want = params.get("protocolVersion")
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": want if want in VERSIONS else VERSIONS[0],
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "xsphere-daq", "version": "0.1.0"},
            "instructions": INSTRUCTIONS}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": n, "description": d, "inputSchema": s}
            for n, (_, d, s) in TOOLS.items()]}}
    if method == "tools/call":
        name = params.get("name")
        if name not in TOOLS:
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32602, "message": f"unknown tool {name!r}"}}
        try:
            out = TOOLS[name][0](params.get("arguments") or {})
            is_err = False
            if isinstance(out, tuple):
                out, is_err = out
            return {"jsonrpc": "2.0", "id": mid,
                    "result": {"content": out, "isError": is_err}}
        except ToolError as exc:
            return {"jsonrpc": "2.0", "id": mid,
                    "result": {"content": [_text(str(exc))], "isError": True}}
        except Exception as exc:
            _log("tool", name, "failed:", repr(exc))
            return {"jsonrpc": "2.0", "id": mid,
                    "result": {"content": [_text(f"{type(exc).__name__}: {exc}")],
                               "isError": True}}
    return {"jsonrpc": "2.0", "id": mid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def main() -> None:
    _log("serving", API)
    for line in sys.stdin.buffer:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line.decode("utf-8"))
        except ValueError:
            _send({"jsonrpc": "2.0", "id": None,
                   "error": {"code": -32700, "message": "parse error"}})
            continue
        batch = msg if isinstance(msg, list) else [msg]
        replies = [r for r in (handle(m) for m in batch if isinstance(m, dict)) if r]
        if isinstance(msg, list):
            if replies:
                _send(replies)  # type: ignore[arg-type]
        elif replies:
            _send(replies[0])


if __name__ == "__main__":
    main()
