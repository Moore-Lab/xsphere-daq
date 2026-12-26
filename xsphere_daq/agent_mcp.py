"""MCP server: the AI at the bench, an extra pair of eyes on the experiment.

Speaks the Model Context Protocol over stdio (newline-delimited JSON-RPC 2.0)
with the standard library only, so it runs from any Python 3.8+ on any machine
that can reach the panel. It is a thin client of the panel's /experiment API;
every limit and every safety decision lives in the panel, not here.

What the AI can do through it:

    see       rig_status, look (camera frames as images), history, manifest
    bench     nebulize_and_watch (one short burst while every camera is sampled,
              only while the operator's AI access is on, within its budget),
              watch (the same capture with nothing fired), filmstrip (any
              moments of a capture, as images), note and journal (the shared
              record of bursts, conditions and comments)
    watching  glance (every camera now in one picture, with each camera's
              activity), finish (end the running capture now), monitor
              (snapshots every ~20 s for runs of minutes or more, no video)
    run lists check_run_list, submit_run_list (waits for the operator's
              approval), list_runs, get_run, shot_images: for scripted
              sequences, when the operator asks for one
    stop      abort_run (stopping is always allowed)

There is deliberately no tool to turn on AI access (arm bursts), approve a run
or open a hand-over window: those are the operator's (the AI-access button on
the dashboard, or the Experiment tab).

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
# The gas page's API (xsphere_daq/gasnet/web.py): mounted by the panel at /gasnet, or run on its
# own (python -m xsphere_daq.gasnet serve --port 8020) with this pointed at it.
GAS = os.environ.get("XSPHERE_GASNET_URL", PANEL + "/gasnet").rstrip("/")
# The trap model's API (xsphere_daq/trapmodel/web.py): mounted by the panel at /trap, or run on its
# own (python -m xsphere_daq.trapmodel serve --port 8022) with this pointed at it.
TRAP = os.environ.get("XSPHERE_TRAP_URL", PANEL + "/trap").rstrip("/")
TIMEOUT = float(os.environ.get("XSPHERE_MCP_TIMEOUT", "30"))
VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")

INSTRUCTIONS = """\
You are an extra pair of eyes at the xsphere rig, sitting beside the operator.
The rig: five cameras on a xenon trap (roles: closeup = trap close-up, wide =
wide view, topdown = top-down, scatter = trapping beam scattered off a
droplet, qpdview = what the QPD sees, after the iris), a nebulizer that makes xenon mist (DG822 CH1), and read access to the
cryostat's slow control (cube pressure, wall temperatures, gradients).

The open problem: keeping droplets. Nebulized mist falls and evaporates almost
at once. The aim is conditions (pressure, temperature, vertical and longitudinal
gradients) where the vapour around the trap is saturated, so a droplet survives.

The operator runs the experiment. They set temperatures and pressure, and do
procedures only a person at the rig knows (for example, recovering xenon that
collects on the walls after nebulizing). You do not plan or change conditions;
you watch, interpret, and suggest in words.

KNOW THE RIG FIRST. At the start of a session read system_model, at least
sections 3 (thermal network: where every temperature sensor and heater is),
4 (gas handling, vacuum, LN2: every gauge and valve, which are manual and
unobservable), 6 (how to read the registers) and 7 (operating states and
their signatures). Then call registers: the slow-control register matrix is
your proprioception, every register with its value, freshness, 60 s mean,
what it physically is and any plausibility flag. Three things that model
says you must not forget:
- register names "top"/"bottom" match the physical sides since the Pi took
  the top/bottom swap (by 2026-10-24, from a branch, not yet main): top =
  LJ RTD3 / PLC RTD6 / Zone 2 / HTR2 / NGE ch2, bottom = LJ RTD2 / PLC RTD5
  (stuck) / Zone 1 / HTR1 / NGE ch1. The label tells you which naming is
  live: t_cube_top's says "LJ RTD3"; if it says RTD2, the old naming is back.
  Anything recorded before the deploy (journal, history, notes up to
  2026-10-22) used the old names, where "top" meant the physical bottom;
- "fresh" only means a message arrived: interlock placeholders, stuck and
  dead sensors show as fresh;
- many states cannot be read at all (every manual valve, where liquid sits,
  the laser): infer them from pressure, temperature and the cameras, and say
  so, or ask.

FIRST, ALWAYS: is there anything to nebulize? The nebulizer makes mist only
with liquid xenon on it. Liquid exists only above the 816 mbar triple point
and below the 289.7 K critical temperature, in a cold cube. rig_status starts
with a READINESS verdict (the panel's check of that, of whether the readings
are believable, and of the operator's thresholds) and then says whether YOU
MAY BURST now. You may when the operator's AI access is on (Instrument ON with
the nebulizer ticked, on the Instrument page; on an older panel, their AI-access
button on the dashboard) and every check passes, except thresholds they have
not set: by turning access on they vouch for those. If rig_status says you may not,
say why in one or two lines and stop. Readings listed under IMPLAUSIBLE
(interlock placeholders such as PID PV 500 K / setpoint 3 K, sensors stuck at
one value) are not measurements: never reason from them.

THE WALL RTDs READ HIGH (the operator, 2026-10-25). The cube's RTDs read 1-2 K
above the liquid they sit next to, so a coldest wall "+1-2 K above the dew
point" does NOT mean there is no liquid. With liquid in the cell the pressure
is pinned at P_sat of the liquid, so the pressure is the better thermometer of
it. Whether liquid is there is settled by a short pulse watched on the
cameras, not by arguing from RTDs.

WHERE TO LOOK. Liquid pools on the bottom window, under the trap. The topdown
camera looks straight down the bore onto it: a puddle, its surface rippling or
jetting when the nebulizer pulses, shows there first. closeup and wide look at
the trap at mid-height and cannot see the floor; they show mist that rises
into the trap. scatter shows the trapping beam's scattered light.

Your loop, once you may burst:
1. rig_status (readiness, whether you may burst, conditions, saturation) and look.
2. nebulize_and_watch: one short burst (start with 1-2 s) while every camera is
   sampled. It works only while the operator's AI access is on, within its
   per-burst maximum, total budget and gap. Nebulizing too long puts xenon on
   the walls, so spend the budget deliberately and say how much is left.
   It ENDS BY ITSELF about 3 s after every camera has gone quiet: post_s is
   only the most it will run. Ask for record=true only for a burst worth
   keeping as full-rate video; the 10 Hz film is always kept.
3. Read the result: per-camera timings and the contact sheets (frames, and
   |frame - pre-roll| where faint mist stands out), topdown first. Use filmstrip
   to look closer, e.g. topdown or wide from -1 to 2 s around off in 0.1 s
   steps.
4. Say what you see and what it suggests physically, and file your reading
   with note so it sits beside the burst and its conditions. Then ask: "give it
   another go", or "try the nozzle zone 1 K lower and burst again".
5. journal shows earlier bursts with their conditions; compare across them.
WATCH AS IT HAPPENS, the way the operator does: glance for a few seconds,
decide whether it needs more attention or less, and end it when it is over.
Never commit to a long capture and look only at the end (a droplet gone in
17 s once cost a 60 s capture; a 1 h one would have cost an hour).
- If you do not know how long something will last (a trapped droplet, a
  slow change), start the capture with wait=false, then call glance every
  few seconds (one picture of every camera, each labelled ACTIVE or quiet,
  plus how long all have been quiet) and finish as soon as it is over.
- For runs of minutes or more use monitor: a snapshot of every camera about
  every 20 s, no video. Glance at it as it goes and stop it when done.
  Bursts can be fired while a monitor runs.
- A camera whose picture changed for good (the beam halo, say) keeps a
  capture "active" to its maximum: decide from the glance and finish it, or
  pass quiet_on with the cameras that matter (e.g. ["closeup"]).
Use watch when the operator nebulizes by hand, or to watch something evolve.
Use run lists only when the operator asks for a scripted sequence; their
nebulizing shots obey the same readiness and AI-access rules.
Operator-only actions (turning the instrument on or off, ticking what you may
use, arming with other limits, approving, hand-over, the operator's own burst)
need a signed-in person or the operator's key. You have no tool for them and must not obtain the key
by any other means: ask the operator.

GAS HANDLING HAS A MODEL (gasnet, on the R3 P&ID netlist): which volumes join
when a valve opens, where xenon condenses as things cool, what LN2 does, what
bursts, what damages a turbo. Use it before anything on the gas side moves (a
pneumatic AV-*, an LN2 solenoid SV-*, a heater setpoint, a hand valve the
operator turns) and whenever someone asks "what happens if":
1. gas_netlist once per session (part= for one corner): its lines, the parts
   between them, the model's rules, and how each part's state is known.
2. gas_state: the rig now, through the model; what it ASSUMED (hand valves
   nobody has set count as shut), its checks, and DON'T OPEN: valves whose
   opening would put more than 1 mbar on a running turbo, which damages it.
3. Predict first, then run: put your prediction in expect, and run it with
   gas_forecast (from the live state) or gas_demo (from a preset, a blank rig
   or your own setup, to learn how the model behaves). Every FAIL is your
   misunderstanding or a limit of the model: find out which before you rely on
   either, and say which it was.
The model is not the rig: its tag-to-register map is inferred and the hand
valves are assumptions. Say so when your answer depends on them. Never open, or
suggest opening, a DON'T OPEN valve.

THE TRAP HAS A MODEL TOO (1,940 dipoles fitted to the field simulation of the
xenon runs): a drop sits where |B|^2 averaged over its volume, plus gravity, is
lowest. x is across the slot, y up, z along it; the slot leans 2.49 deg, so a
free drop slides along z until the weakening field stops it, and bigger drops
rest further along (65 um: z ~49 um; 130 um: z ~240 um). f_x and f_y (~120-130
Hz) fall with size; f_z (~11 Hz) is weak, a gutter closed only where the upper
tips end. The trap is ~36 um of height deep for small drops, ~25 um at 65 um,
~5 um at 130 um, and holds nothing above ~168 um.
- trap_predict: one drop size (optionally held at its measured z, as the laser
  does): rest place, frequencies, depth. Use it to say what a drop of the size
  you see should ring at, or how far a push can move it before it leaves.
- trap_size: the diameter that fits measured frequencies (give z if known). One
  frequency fixes it only to ~4-15 um (f_z best for small drops; f_x, f_y hardly
  change below ~80 um): the camera's size is better. Use it as a cross-check.
Predictions are f_trap; raw spectra in the ~1 bar vapour read ~1 % lower. Xenon
geometry only (krypton runs differ by a few %), and the trap shifts by ~1-2 Hz
between cool-downs: a mismatch of a few % is the model, not the drop.

Physics anchors (order of magnitude, xenon near 165 K and 1 bar):
- rig_status gives the dew point T_sat(P) and each wall's superheat
  (T_wall - T_sat). Positive means droplets evaporate there. A closed cell is
  pinned to P_sat of its coldest wall, so saturation everywhere needs
  near-isothermal walls at T_sat. The RTDs read 1-2 K high and Setra #1 reads
  about 4 % high, so absolute superheats are uncertain by about 2 K; wall-to-wall
  differences are better than that.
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


def _controls_state():
    """Who holds the experiment's controls (xsphere_daq/controls.py), or None
    when the panel has no controls lock or cannot be read."""
    try:
        with urllib.request.urlopen(PANEL + "/controls/api/state", timeout=3) as r:
            return json.loads(r.read().decode("utf-8") or "null")
    except Exception:
        return None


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
    ab = st.get("ai_burst")
    if ab is not None:
        lines.append(("YOU MAY BURST NOW: " if ab.get("allowed") else "You may not burst: ")
                     + str(ab.get("why")))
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
    # A generator the panel cannot ask has no known output, whatever was cached.
    out = ("unknown" if not neb.get("available") or neb.get("output") is None
           else "ON" if neb["output"] else "off")
    lines.append(f"Nebulizer: {'available' if neb.get('available') else 'UNAVAILABLE'}"
                 f"{' (SIMULATED)' if neb.get('sim') else ''}, output "
                 f"{out}, {neb.get('function')} "
                 f"{neb.get('frequency')} Hz {neb.get('amplitude')} Vpp "
                 f"offset {neb.get('offset')} V {neb.get('error') or ''}")
    ch = st.get("chopper")
    if ch is not None:                        # absent on a panel without a chopper link
        if not ch.get("available"):
            lines.append(f"Chopper: UNAVAILABLE {ch.get('error') or ''}")
        else:
            run = (("running, LOCKED" if ch.get("locked") else "running, NOT locked")
                   if ch.get("running") else "stopped")
            src = (f"follows EXT REF IN (DG822 CH{ch.get('ext_ref_channel')}) at "
                   f"{ch.get('ext_input_hz')} Hz x {ch.get('nharmonic')}/{ch.get('dharmonic')}"
                   if ch.get("external") else f"internal {ch.get('frequency_hz')} Hz")
            rings = " / ".join(f"{k} {v:g}" for k, v in (ch.get("chop_hz") or {}).items()
                               if isinstance(v, (int, float)))
            lines.append(f"Chopper: {'(SIMULATED) ' if ch.get('sim') else ''}{run}, "
                         f"{ch.get('reference')} ({src}), rings {rings or '?'} Hz, "
                         f"REF OUT {ch.get('refout_hz')} Hz to scope "
                         f"{ch.get('ref_out_scope_input')}")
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
    if b.get("mode") == "instrument" and b.get("armed"):
        lines.append(f"AI access: ON (Instrument ON, nebulizer ticked, by {b.get('by') or '?'}; "
                     f"no time limit): bursts up to {b.get('max_burst_s')} s each, "
                     f"{b.get('budget_left_s')} of the {b.get('budget_s')} s allowed in any "
                     f"24 h left, next "
                     + ("allowed now" if not b.get("next_burst_in_s") else
                        f"in {b.get('next_burst_in_s')} s"))
    elif b.get("mode") == "instrument":
        lines.append(f"AI access: off ({b.get('why_not') or 'the instrument does not allow it'})")
    elif b.get("armed"):
        lines.append(f"AI access: ON for {b.get('minutes_left')} min more"
                     + (" (the operator vouches for unset thresholds)" if b.get("vouch") else "")
                     + f": bursts up to {b.get('max_burst_s')} s each, "
                     f"{b.get('budget_left_s')} of {b.get('budget_s')} s budget left, next "
                     + ("allowed now" if not b.get("next_burst_in_s") else
                        f"in {b.get('next_burst_in_s')} s"))
    else:
        lines.append("AI access: off (the operator turns it on with the AI-access "
                     "button on the dashboard if they want you to nebulize)")
    ctl = _controls_state()
    if ctl and ctl.get("holder") == "operator":
        lines.append(f"CONTROLS: the operator holds them since {ctl.get('since_text')}"
                     + (f" ({ctl['note']})" if ctl.get("note") else "")
                     + ". Do not drive the instruments; document what they do and ask "
                       "them about it.")
    elif ctl and ctl.get("holder") == "returned":
        lines.append(f"CONTROLS: returned by the operator at {ctl.get('since_text')}; "
                     "look at what changed and ask them, then resume "
                     "(python -m xsphere_daq.controls resume) before driving anything.")
    elif ctl:
        lines.append("Controls: the AI's (the operator has not taken them)")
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
            + {"quiet": ", ended when every camera went quiet",
               "observer": ", ended by the observer"}.get(r.get("ended"), "")
            + (" -- ABORTED" if r.get("aborted") else ""))
    lines = [head, _conditions_text(r.get("conditions") or {}),
             "Per camera:"] + _metrics_lines(r.get("metrics"), bool(neb))
    a = r.get("arming") or {}
    if r.get("kind") == "burst" and r.get("by") == "ai":
        lines.append(f"Budget: {a.get('budget_left_s')} of {a.get('budget_s')} s left"
                     + (" (any 24 h; AI access lasts while the instrument is on)"
                        if a.get("mode") == "instrument" else
                        f"; AI access on {a.get('minutes_left')} min more")
                     + f"; next burst in {a.get('min_gap_s')} s at the earliest")
    for w in r.get("warnings") or []:
        lines.append(f"warning: {w}")
    lines.append(f"Look closer: filmstrip(obs_id='{r.get('id')}', role='topdown', "
                 f"t_from=-1, t_to=2, frames=16, rel='off', diff=true)")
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


# Contact sheets returned as images when the caller names none: topdown first,
# because liquid pools on the bottom window and topdown looks straight onto it.
DEFAULT_SHOW = ["topdown", "wide", "closeup"]


def t_burst(args):
    neb = float(args.get("nebulize_s") or 0)
    pre, post = float(args.get("pre_s") or 1.5), float(args.get("post_s") or 12)
    body = {"nebulize_s": neb, "pre_s": pre, "post_s": post, "by": "ai",
            "record": bool(args.get("record", False)), "note": args.get("note") or "",
            "wait": bool(args.get("wait", True))}
    if args.get("cameras"):
        body["cameras"] = args["cameras"]
    for k in ("until_quiet_s", "quiet_on"):
        if k in args:
            body[k] = args[k]
    # The capture itself, plus up to two minutes waiting for the previous
    # burst's recordings to finish encoding.
    code, r = _req("POST", "/burst", body, timeout=pre + neb + post + 180)
    if code != 200:
        return _capture_error(code, r), True
    if r.get("running"):
        return [_text(_started_text(r))]
    return _obs_reply(r, args.get("show") or DEFAULT_SHOW)


def t_watch(args):
    sec = float(args.get("seconds") or 10)
    body = {"seconds": sec, "by": "ai", "record": bool(args.get("record", False)),
            "note": args.get("note") or "", "wait": bool(args.get("wait", True))}
    if args.get("cameras"):
        body["cameras"] = args["cameras"]
    for k in ("until_quiet_s", "quiet_on"):
        if k in args:
            body[k] = args[k]
    code, r = _req("POST", "/watch", body, timeout=sec + 60)
    if code != 200:
        return _capture_error(code, r), True
    if r.get("running"):
        return [_text(_started_text(r))]
    return _obs_reply(r, args.get("show") or DEFAULT_SHOW)


def _started_text(r: dict) -> str:
    return (f"{r.get('kind')} {r.get('id')} started in the background (at most "
            f"{r.get('max_s')} s; until_quiet_s {r.get('until_quiet_s')}). Call glance "
            f"every few seconds; finish when it is over. Its result is filed in the "
            f"journal when it ends.")


def t_glance(args):
    width = int(args.get("width") or 400)
    code, lv = _req("GET", "/live")
    if code != 200:
        raise ToolError(f"live: HTTP {code}: {lv}")
    lines = []
    cap = lv.get("capture")
    if cap:
        lines.append(f"{cap.get('kind')} {cap.get('id')} running: {cap.get('phase')}, "
                     f"t = {cap.get('elapsed_s')} s of at most {cap.get('max_end_s')} s; "
                     f"all cameras quiet for {cap.get('quiet_for_s')} s "
                     f"(ends at {cap.get('until_quiet_s')})")
        for role, c in (cap.get("cameras") or {}).items():
            lines.append(f"  {role:8s} {'ACTIVE' if c.get('active') else 'quiet '}  "
                         f"spot {c.get('spot')} DN, haze {c.get('diffuse')} DN above the "
                         f"pre-roll; last active at {c.get('last_active')} s")
    else:
        lines.append("No capture running.")
    last = lv.get("last")
    if last:
        lines.append(f"Last capture: {last.get('kind')} {last.get('id')} ended "
                     f"{last.get('ended')} at {last.get('end_s')} s"
                     + (f" ({last.get('error')})" if last.get("error") else ""))
    mon = lv.get("monitor") or {}
    ml = mon.get("live")
    if mon.get("running") and ml:
        lines.append(f"Monitor {ml.get('id')}: snapshot {ml.get('snapshots')} every "
                     f"{ml.get('every_s')} s, t = {ml.get('elapsed_s')} s; changing now: "
                     f"{', '.join(ml.get('changing') or []) or 'nothing'}")
    elif mon.get("last"):
        m = mon["last"]
        lines.append(f"Last monitor {m.get('id')}: {m.get('summary') or m.get('error')}")
    out = [_text("\n".join(lines))]
    code, jpg = _req("GET", f"/glance.jpg?width={width}", raw=True)
    if code == 200 and isinstance(jpg, (bytes, bytearray)):
        out.append(_image(bytes(jpg)))
    return out


def t_finish(args):
    code, r = _req("POST", "/finish", {})
    if code != 200:
        raise ToolError(f"finish: HTTP {code}: {r}")
    return [_text(f"Finishing {r.get('id')}: it ends now and is filed normally."
                  if r.get("finishing") else "Nothing was running.")]


def t_monitor(args):
    action = (args.get("action") or "status").lower()
    if action == "start":
        body = {"minutes": args.get("minutes", 30), "every_s": args.get("every_s", 20),
                "note": args.get("note") or ""}
        if args.get("cameras"):
            body["cameras"] = args["cameras"]
        code, r = _req("POST", "/monitor", body)
        if code != 200:
            return _capture_error(code, r), True
        return [_text(f"Monitor {r.get('id')} started: a snapshot of {', '.join(r.get('cameras') or [])} "
                      f"every {r.get('every_s')} s for up to {r.get('minutes')} min, no video. "
                      f"Glance as it goes; monitor(action='stop') when done.")]
    if action == "stop":
        code, r = _req("POST", "/monitor/stop", {})
    else:
        code, r = _req("GET", "/monitor")
    if code != 200:
        raise ToolError(f"monitor: HTTP {code}: {r}")
    if r.get("running"):
        lv = r.get("live") or {}
        return [_text(f"Monitor {lv.get('id')} running: snapshot {lv.get('snapshots')}, "
                      f"t = {lv.get('elapsed_s')} s; changing now: "
                      f"{', '.join(lv.get('changing') or []) or 'nothing'}")]
    last = r.get("last") or {}
    return [_text(f"No monitor running. Last: {last.get('id')}: "
                  f"{last.get('summary') or last.get('error') or 'none'}"
                  + (f" (filmstrip works on it with rel='start')" if last.get("id") else ""))]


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


# -------------------------------------------------------- proprioception ----
def t_registers(args):
    q = f"?group={urllib.parse.quote(args['group'])}" if args.get("group") else ""
    code, r = _req("GET", "/registers" + q)
    if code != 200:
        raise ToolError(f"registers: HTTP {code}: {r}")
    slow = r.get("slow") or {}
    c = r.get("counts") or {}
    lines = [f"Slow control {slow.get('kind')} {slow.get('url', '')}: "
             + ("ok" if slow.get("ok") else f"NOT OK: {slow.get('error')}")
             + f"; snapshot {slow.get('age_s')} s old; {c.get('fresh')} fresh, "
               f"{c.get('stale')} stale, {c.get('invalid')} invalid. Notes after each register "
               f"are from the {r.get('notes_from')}; values, freshness and flags are live."]
    for f in r.get("flags") or []:
        lines.append(f"FLAG [{f.get('severity')}] {f.get('msg')}")
    brief = bool(args.get("brief"))
    for g, rows in (r.get("groups") or {}).items():
        lines.append(f"\n== {g} ({len(rows)})")
        for x in rows:
            v = x.get("value")
            avg = x.get("avg60")
            line = (f"{x['id']} = {v} {x.get('unit') or ''}".rstrip()
                    + (f" (avg60 {round(avg, 4) if isinstance(avg, float) else avg})"
                       if avg is not None and avg != v else "")
                    + ("" if x.get("freshness") == "fresh" else f" [{x.get('freshness')}]")
                    + (f" FLAGS {','.join(x['flags'])}" if x.get("flags") else ""))
            if not brief and (x.get("physical") or x.get("known")):
                line += f" | {x.get('physical') or x.get('label')}"
                if x.get("location"):
                    line += f" @ {x['location']}"
                if x.get("known"):
                    line += f" | known: {x['known']}"
            lines.append(line)
    for topic, payload in (r.get("extra") or {}).items():
        lines.append(f"\n(raw, not a register) {topic} = {payload}")
    return [_text("\n".join(lines))]


# ------------------------------------------------------------ gas handling --
def _gas(method: str, path: str, body=None, timeout: float = TIMEOUT):
    url = GAS + "/api/" + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Accept": "application/json",
                                          **({"Content-Type": "application/json"} if data else {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8") or "null")
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("detail")
        except Exception:
            detail = exc.reason
        if exc.code == 404 and path.split("?")[0] in ("live", "forecast", "netlist", "demo/run"):
            raise ToolError(f"the gas page at {GAS} has no api/{path.split('?')[0]}: the panel "
                            f"predates it and needs a restart (or run python -m "
                            f"xsphere_daq.gasnet serve --port 8020 and set XSPHERE_GASNET_URL)")
        raise ToolError(f"gas page: HTTP {exc.code}: {detail}")
    except urllib.error.URLError as exc:
        raise ToolError(f"cannot reach the gas page at {GAS} ({exc.reason})")


def _p(mbar) -> str:
    if mbar is None:
        return "?"
    if mbar >= 1000:
        return f"{mbar / 1000:.2f} bar"
    if mbar >= 1:
        return f"{mbar:.1f} mbar"
    return f"{mbar:.1e} mbar"


def t_gas_state(args):
    g = _gas("GET", "live")
    slow = g.get("slow") or {}
    v, tags, src, hand = g["view"], g["tags"], g["source"], g.get("hand") or {}
    L = [f"Gas handling on the P&ID ({v.get('gas')}), {g.get('utc')}: the registers, plus what a "
         f"person set for the parts nobody reads, run through the gas model. Slow control "
         + ("ok" if slow.get("ok") else f"NOT OK: {slow.get('error')}") + ".",
         "Each part: state [where it came from]. 'register' is read live; 'hand' a person set "
         "on the gas page (it can be stale: ask if it matters); 'assumed' nobody knows."]
    L.append("\nVALVES, PUMPS, DISKS")
    for row in sorted(src, key=lambda r: (r.split("-")[0], int(r.split("-")[1]) if r.split("-")[-1].isdigit() else 0)):
        k = row.split("-")[0]
        if k not in ("XV", "AV", "SV", "PV", "BD", "VP", "RG"):
            continue
        t = tags.get(row) or {}
        extra = ""
        if ("valve" in str(t.get("kind", "")) and t.get("commanded") and t.get("state")
                and t["commanded"] != t["state"]):
            extra = f" (commanded {t['commanded']}!)"
        if t.get("register"):
            extra += f" {t['register']}"
        if row in hand:
            extra += f" set {hand[row].get('utc', '')}"
        L.append(f"  {row}: {src[row]['text']} [{src[row]['source']}]{extra}")
    L.append("\nSENSORS (live)")
    for r, t in sorted(tags.items()):
        if t.get("kind") == "gauge":
            L.append(f"  {r}: {_p(t.get('value'))} ({t.get('register')}, {t.get('freshness')})"
                     + (f": {t['text']}" if t.get("text") else ""))
        elif t.get("kind") == "thermometer":
            L.append(f"  {r}: {t.get('value')} K, {t.get('where')} ({t.get('register')})")
        elif t.get("kind") == "level":
            L.append(f"  {r} on {t.get('vessel')}: {t.get('text')}")
        elif t.get("kind") == "heater":
            L.append(f"  {r}: setpoint {t.get('commanded')}, output {t.get('output')}%, "
                     f"{t.get('power_w')} W ({t.get('where')})")
        elif t.get("kind") == "scale":
            L.append(f"  {r} LN2 dewar scale: {t.get('text')}"
                     + (f"; gross {t['gross_kg']:.1f} kg, tare "
                        + ("none set" if t.get("tare_kg") is None else f"{t['tare_kg']:.1f} kg")
                        if t.get("gross_kg") is not None else "")
                     + " (the tare is a person's to set, on the gas page)")
        elif t.get("kind") == "turbo":
            L.append(f"  {r} ({t.get('label') or 'turbo'}): {t.get('text')}; commanded {t.get('commanded')}"
                     + (f"; last error {t['last_error']}" if t.get("last_error") else ""))
    for x in g.get("extras") or []:
        L.append(f"  {x.get('id')} (not on the netlist): "
                 + (x.get("text") or f"{x.get('value')} {x.get('unit', '')}"))
    L.append("\nWHERE THE XENON IS (the model's view)")
    for z in sorted(v["zones"], key=lambda z: -z["gas_mmol"]):
        if z["res"] or z["gas_mmol"] < 0.05:
            continue
        zs = (g.get("zones") or {}).get(z["label"], {})
        how = {"register": f"from {zs.get('by')}"
                           + (f" through {', '.join(zs['via'])}" if zs.get("via") else "")
                           + (f": {zs['why']}" if zs.get("why") else ""),
               "hand": "as set by hand",
               "assumed": "nobody knows: assumed"}.get(zs.get("source"), "")
        line = f"  {z['label']}: {_p(z['P'])}, {z['gas_mmol']:.1f} mmol ({how})"
        if z["cond_mmol"] > 0.05:
            line += f", {z['cond_mmol']:.1f} mmol {z['phase']} at {', '.join(z['cond_at'])}"
        L.append(line)
    for c in g.get("checks") or []:
        L.append(f"\nCHECK: {c['text']}")
    for gd in v.get("guards") or []:
        L.append(f"\nDON'T OPEN {gd['valve']}: {gd['text']}")
    bad = [w for w in v.get("warm_check") or [] if not w.get("ok")
           and w["warm_mbar"] > 1.05 * w["now_mbar"] + 5]
    for w in bad:
        L.append(f"\nIF IT ALL WARMED NOW: {w['zone']} -> {_p(w['warm_mbar'])}: {w['verdict']}")
    if g.get("assumed"):
        L.append(f"\nASSUMED ({len(g['assumed'])}): " + "; ".join(g["assumed"]))
    return [_text("\n".join(L))]


def t_gas_forecast(args):
    acts = args.get("actions") or []
    body = {"actions": acts, "horizon_min": float(args.get("horizon_min") or 60)}
    if args.get("expect"):
        body["expect"] = args["expect"]
    r = _gas("POST", "forecast", body, timeout=max(TIMEOUT, 120))
    lead = (f"Forecast over {r['horizon_s'] / 60:.0f} min from the live state (the gas model; "
            f"nothing was sent to the rig).")
    return [_text(_gas_run_text(r, lead, live=True))]


def _gas_run_text(r: dict, lead: str, live: bool) -> str:
    """A forecast or demo run as text: predictions first, then what happened."""
    L = [lead]
    pr = r.get("prediction")
    if pr:
        L.append(f"YOUR PREDICTIONS: {pr['right']} of {pr['of']} right")
        for x in pr["results"]:
            L.append(f"  {'PASS' if x['pass'] else 'FAIL'} {x['key']} = {x['got_text']} "
                     f"(you said {x['said']})")
    for a in r.get("actions") or []:
        L.append(f"  at {a['t_s'] / 60:.1f} min: {a['text']}")
    L.append("WHAT CHANGES: " + ("; ".join(r["changes"]) if r.get("changes") else "nothing"))
    for d in r.get("damaged") or []:
        L.append(f"TURBO DAMAGED: {d['pump']} at {d['t_s'] / 60:.1f} min, {_p(d['inlet_mbar'])} at "
                 f"its inlet while at speed (limit {_p(d['limit_mbar'])})"
                 + (f", after {d['after']}" if d.get("after") else "") + ". Don't do this.")
    ev = [e for e in r.get("events") or [] if e["kind"] in ("burst", "damage", "relief", "warning",
                                                           "ln2", "power")]
    if ev:
        L.append("EVENTS: " + "; ".join(f"{e['t_s'] / 60:.1f} min {e['text']}" for e in ev))
    bad = [w for w in r.get("warm_check") or [] if not w.get("ok")
           and w["warm_mbar"] > 1.05 * w["now_mbar"] + 5]
    for w in bad:
        L.append(f"IF IT THEN ALL WARMED: {w['zone']} -> {_p(w['warm_mbar'])}: {w['verdict']}")
    for c in (r.get("checks") or []) if live else []:
        L.append(f"CHECK (the live state itself): {c['text']}")
    for gd in r.get("guards_at_end") or []:
        L.append(f"DON'T OPEN at the end: {gd['text']}")
    rows = r.get("series") or []
    if rows:
        keys = [k for k in rows[0] if (k.startswith(("PI-", "P:", "cond:", "TI-", "LI-", "T:"))
                                       or k == "lost")
                and max(x.get(k) or 0 for x in rows) - min(x.get(k) or 0 for x in rows)
                > 1e-3 * max(1.0, max(abs(x.get(k) or 0) for x in rows))]
        step = max(1, len(rows) // 12)
        pts = [{"t_min": round(x["t_s"] / 60, 1),
                **{k: float(f"{x[k]:.4g}") for k in keys if isinstance(x.get(k), (int, float))}}
               for x in rows[::step] + ([rows[-1]] if (len(rows) - 1) % step else [])]
        if keys:
            L.append("SERIES of what changed (sampled; PI/P: in mbar, TI/T: in K, LI in L of "
                     "LN2, cond/lost in mmol): " + _json(pts))
    if r.get("assumed"):
        L.append(f"ASSUMED ({len(r['assumed'])}): " + "; ".join(r["assumed"]))
    L.append("LEAVES OUT: " + " ".join(r.get("notes") or []))
    return "\n".join(L)


def t_gas_demo(args):
    body = {k: args[k] for k in ("preset", "initial", "actions", "expect") if args.get(k)}
    body["horizon_min"] = float(args.get("horizon_min") or 30)
    r = _gas("POST", "demo/run", body, timeout=max(TIMEOUT, 120))
    st = r.get("start") or {}
    lead = (f"Demo case over {r['horizon_s'] / 60:.0f} min from {st.get('preset')}: "
            f"{st.get('title')} (the gas model on its own; nothing is kept, nothing reaches the "
            f"rig).")
    if body.get("initial"):
        lead += " Your initial block was applied on top."
    for gd in st.get("guards_at_start") or []:
        lead += f"\nDON'T OPEN at the start: {gd['text']}"
    return [_text(_gas_run_text(r, lead, live=st.get("preset") == "live"))]


def t_gas_netlist(args):
    q = []
    if args.get("part"):
        q.append("part=" + urllib.parse.quote(str(args["part"])))
        q.append(f"hops={int(args.get('hops', 2))}")
    d = _gas("GET", "netlist" + ("?" + "&".join(q) if q else ""))
    focus = d.get("focus")
    L = [f"GAS NETLIST (R3, as the gas model sees it; working gas {d['gas']}, room "
         f"{d['room_k']:.0f} K)" + (f", around {focus['part']} within {focus['hops']} parts"
                                    if focus else ", whole rig")]
    L.append("RULES OF THE MODEL")
    L += [f"  {i}. {r}" for i, r in enumerate(d["rules"], 1)]
    L.append("LINES (fittings and tubes that always share one pressure; volume; the parts on "
             "them by port)")
    for lid in sorted(d["lines"], key=lambda s: int(s[1:])):
        ln = d["lines"][lid]
        fit = f" [{', '.join(ln['fittings'])}]" if ln["fittings"] else ""
        L.append(f"  {lid} {ln['name']}{' (the room)' if ln['atmosphere'] else ''}, "
                 f"{ln['volume_l']:.3g} L: {', '.join(ln['ports'])}{fit}")
    L.append("PARTS (tag type \"label\": port line, ...; how its state is known; parameters)")
    skip = {"why", "register", "register_prefix"} if not focus else {"register", "register_prefix"}
    for ref in sorted(d["parts"], key=lambda s: (s.split("-")[0], int(s.split("-")[-1])
                                                 if s.split("-")[-1].isdigit() else 0)):
        p = d["parts"][ref]
        ports = ", ".join(f"{k} {v}" for k, v in p["ports"].items()) or ("LN2 circuit" if p["ln2"]
                                                                         else "no gas port")
        prm = "; ".join(f"{k} {v}" for k, v in p["params"].items() if k not in skip)
        L.append(f"  {ref} {p['type']}" + (f" \"{p['label']}\"" if p["label"] else "")
                 + ": " + "; ".join(x for x in (ports, p["known"], prm) if x))
    L.append("LN2: " + "; ".join(d["ln2"]))
    L.append("LINKS: " + "; ".join(d["links"]))
    if d.get("presets"):
        L.append("DEMO PRESETS (gas_demo preset=; also blank and live): " + "; ".join(
            f"{p['id']}: {p['title']}" for p in d["presets"]))
    L.append("PREDICTIONS (expect=): " + d.get("key_help", ""))
    return [_text("\n".join(L))]


# ------------------------------------------------------------------ trap model --
def _trap(method: str, path: str, body=None, timeout: float = TIMEOUT):
    url = TRAP + "/api/" + path
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Accept": "application/json",
                                          **({"Content-Type": "application/json"} if data else {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8") or "null")
    except urllib.error.HTTPError as exc:
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("detail")
        except Exception:
            detail = exc.reason
        if exc.code == 404:
            raise ToolError(f"the trap model at {TRAP} has no api/{path.split('?')[0]}: the panel "
                            f"predates it and needs a restart (or run python -m xsphere_daq.trapmodel "
                            f"serve --port 8022 and set XSPHERE_TRAP_URL)")
        raise ToolError(f"trap model: HTTP {exc.code}: {detail}")
    except urllib.error.URLError as exc:
        raise ToolError(f"cannot reach the trap model at {TRAP} ({exc.reason})")


def _trap_rest_text(r: dict) -> str:
    return (f"rests at x {r['x']:+.1f}, y {r['y']:+.1f}, z {r['z']:+.1f} um; f_x {r['fx']:.2f}, "
            f"f_y {r['fy']:.2f}, f_z {r['fz']:.2f} Hz; |B| over the drop {r['B']:.3f} T")


def t_trap_predict(args):
    q = {"d": float(args["diameter_um"])}
    if args.get("z_um") is not None:
        q["z"] = float(args["z_um"])
    if args.get("lean_deg") is not None:
        q["lean"] = float(args["lean_deg"])
    if args.get("model_size"):
        q["measured"] = "false"
    p = _trap("GET", "predict?" + urllib.parse.urlencode(q))
    held = f"held at z {q['z']:.0f} um (a push along the slot, as the laser gives)" if "z" in q else "free (no laser)"
    L = [f"Trap model, xenon drop of {q['d']:.1f} um ({'model size' if args.get('model_size') else 'camera size; model size ' + format(p['model_D_um'], '.1f') + ' um'}), "
         f"{held}, slot leaning {p['lean_deg']:.2f} deg:"]
    if p.get("held"):
        L.append("  " + _trap_rest_text(p["rest"]))
        if p.get("depth_um_of_height") is not None:
            d = p["depth_um_of_height"]
            L.append(f"  depth {d:.1f} um of height ({d * 9.80665:.0f} uJ/kg): the least lift that takes it out, "
                     f"over a pass ~700 um along +z; 0 = not held")
    else:
        L.append("  " + (p.get("why") or "not held"))
    L.append("  (f_trap: raw spectra in the vapour read ~1 % lower. Model fitted to the xenon runs of 28 Nov-15 Dec.)")
    return [_text("\n".join(L))]


def t_trap_size(args):
    body = {k: float(args[k]) for k in ("fx", "fy", "fz") if args.get(k)}
    if args.get("z_um") is not None:
        body["z"] = float(args["z_um"])
    if not any(k in body for k in ("fx", "fy", "fz")):
        raise ToolError("give at least one of fx, fy, fz (Hz)")
    s = _trap("POST", "size", body, timeout=max(TIMEOUT, 60))
    if not s.get("found"):
        return [_text("Trap model: " + (s.get("why") or "no size fits"))]
    lo, hi = s["d_range_um"]
    return [_text(f"Trap model: diameter {s['d_um']:.1f} um (camera size; {lo:.0f}-{hi:.0f} within the errors, "
                  f"chi2 {s['chi2']:.2f}) from {', '.join(s['used'])}"
                  + (f", held at z {body['z']:.0f} um" if "z" in body else ", as a free drop")
                  + ".\n  There it " + _trap_rest_text(s["rest"])
                  + "\n  (the model's mean offset against the data, +0.7 / +0.8 / +2.6 %, was taken out; errors "
                  "are its scatter, 0.5 / 0.5 / 2.5 %. One frequency gives the camera size to ~4-15 um rms. "
                  "Give f_trap, not raw f0.)")]


def t_system_model(args):
    q = f"?section={urllib.parse.quote(str(args['section']))}" if args.get("section") else ""
    code, r = _req("GET", "/system-model" + q, raw=True)
    if code != 200:
        detail = r.get("detail") if isinstance(r, dict) else code
        raise ToolError(f"system_model: {detail}")
    return [_text(bytes(r).decode("utf-8", "replace"))]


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
          "description": "closeup, wide, topdown, scatter, qpdview (default: all)"}
_SHOW = {"type": "array", "items": {"type": "string"},
         "description": "cameras whose contact sheets to return as images "
                        "(default topdown, wide, closeup); metrics come for all"}

_GAS_ACTIONS = {"type": "array", "description": "changes at their times: a tag and its new "
                "value (valves open/closed/toggle, pumps on/off, heater K or null, needle 0-1, "
                "regulator mbar, a flask's LN2 litres), or power_fail, add_gas:<tag> / "
                "add_air:<tag> (mmol), pressure:<tag> (mbar)",
                "items": {"type": "object", "properties": {
                    "ref": {"type": "string"}, "value": {},
                    "at_min": {"type": "number", "description": "when, minutes from the start "
                                                                "(default 0)"}},
                    "required": ["ref"]}}
_GAS_EXPECT = {"type": "object", "description": "your prediction, scored at the end of the run: "
               "{key: [low, high] (null = open-ended) | true/false | a number (within 10 %)}. "
               "Keys: PI-n, TI-n, LI-n, P:<tag> (its zone's pressure), T:<bottle|chamber>, "
               "cond:<tag> (mmol condensed there), lost, LN2:<dewar>, max:<key> / min:<key> over "
               "the run, damaged:<pump>, ruptured:<disk>, on:<pump>, open:<valve>, "
               "liquid:<flask>, event:<burst|damage|relief|ln2|power|warning>"}

TOOLS = {
    "system_model": (
        t_system_model, "The rig's system model (docs/system-model.md): physical layout, where "
        "every temperature sensor, heater, gauge and valve is, the gas-handling topology, how "
        "to read the registers, which readings are dead or placeholders, operating states and "
        "their register signatures, open questions. Read sections 3, 4, 6 and 7 at the start "
        "of a session.",
        {"type": "object", "properties": {
            "section": {"type": "string", "description": "a section number (1-8) or a word in "
                        "its title; omit for the whole document"}}}),
    "registers": (
        t_registers, "Proprioception: the slow-control register matrix, every register with "
        "its live value, freshness, 60 s mean, what it physically is and where, known problems, "
        "and any plausibility flag now. 'fresh' alone does not mean believable.",
        {"type": "object", "properties": {
            "group": {"type": "string", "description": "one register group, e.g. temperature, "
                      "pressure, pid, level, valve, pneumatic, heater_supply, turbo, vacuum"},
            "brief": {"type": "boolean", "description": "values and flags only, no annotations"}}}),
    "gas_state": (
        t_gas_state, "The gas handling on its P&ID now: every valve, solenoid, pneumatic, pump, "
        "burst disk and heater with its state and where that came from (a register, a person's "
        "hand-set value on the gas page, or assumed), the live gauges and LN2 levels, both "
        "turbos, where the gas model puts the xenon (pressures, condensate), checks of the "
        "gauges against the valve states, what would burst if everything warmed, and DON'T OPEN: "
        "the closed valves whose opening would put more than 1 mbar on a running turbo, which "
        "damages it.",
        {"type": "object", "properties": {}}),
    "gas_forecast": (
        t_gas_forecast, "What would happen if: run the gas model forward from the live state "
        "with actions applied at given times, and get what changes, the events (LN2 arriving, "
        "a dewar running dry, a burst disk rupturing, a turbo damaged by more than 1 mbar at its "
        "inlet while at speed), the warm-up check, sampled series and every assumption. Nothing is sent to the rig. Refs are netlist tags: SV-1/2/3 (LN2 to "
        "XB-1 / XB-2 / the cryostat), AV-1/2/3 (pneumatics), VP-2 (gas-handling turbo), VP-4 (OVC "
        "turbo; XV-12 its gate valve, OVC-1 the outer vacuum), HTR-1/2/3 "
        "(heater setpoints in K, null = off), XV-n (hand valves a person turns), PV-1/2 "
        "(needles, 0-1), or power_fail. Put your prediction in expect and it is scored PASS/FAIL "
        "(gas_netlist lists the keys).",
        {"type": "object", "properties": {
            "actions": _GAS_ACTIONS,
            "horizon_min": {"type": "number", "description": "how far ahead (default 60, max 2880)"},
            "expect": _GAS_EXPECT}}),
    "gas_netlist": (
        t_gas_netlist, "Read this before predicting anything on the gas side. The R3 netlist as "
        "the gas model sees it: the model's rules; LINES (fittings that always share one "
        "pressure, with their volumes); every part with the line on each port, how its state is "
        "known (a register, set by hand, or assumed) and its parameters (volumes, NO/NC, burst "
        "ratings, pump speeds, the turbo's 1 mbar limit); what LN2 cools and what heats what; "
        "the demo presets; and the keys expect= takes. part= with hops= gives one corner, with "
        "the reasons behind each parameter.",
        {"type": "object", "properties": {
            "part": {"type": "string", "description": "a tag, e.g. AV-2 or XB-1 (default: all)"},
            "hops": {"type": "integer", "description": "how many parts out from it (default 2)"}}}),
    "gas_demo": (
        t_gas_demo, "Test your understanding of the gas model on a case of your own, with "
        "nothing kept and nothing sent to the rig: start from a preset (film, bottle, empty, "
        "ovc), 'blank' (every valve shut, pumps off, nothing inside) or 'live' (the rig as it "
        "reads now); optionally set it up further with initial (scenario keys: valves + "
        "others ('open'/'closed' for every valve not named), set {tag: value}, ln2 {tag: "
        "litres}, add_gas / add_air {tag: mmol}, pressure / pressure_air {tag: mbar}, "
        "temperature {tag: K}, settle: true); then actions at their times; run horizon_min. "
        "Write your prediction in expect FIRST: each key comes back PASS or FAIL beside what "
        "happened, the events, the series and the warm-up check.",
        {"type": "object", "properties": {
            "preset": {"type": "string", "description": "film, bottle, empty, ovc, blank or live "
                                                        "(default blank)"},
            "initial": {"type": "object", "description": "scenario keys applied after the preset"},
            "actions": _GAS_ACTIONS,
            "horizon_min": {"type": "number", "description": "how long to run (default 30, max 2880)"},
            "expect": _GAS_EXPECT}}),
    "trap_predict": (
        t_trap_predict, "The magnetic trap's model (1,940 dipoles fitted to the field simulation of "
        "the xenon runs): for a xenon drop of a given diameter, where it rests (x across the slot, "
        "y up, z along it), its three frequencies f_x, f_y, f_z, |B| over it and, for a free drop, "
        "the depth of the trap (the least lift that takes it out). Give z_um to hold it at a "
        "measured place along the slot, as the laser does. Pure calculation: nothing is sent to "
        "the rig.",
        {"type": "object", "properties": {
            "diameter_um": {"type": "number", "description": "drop diameter, um (camera size unless model_size)"},
            "z_um": {"type": "number", "description": "measured place along the slot, um (omit: free drop)"},
            "lean_deg": {"type": "number", "description": "slot lean, deg (default 2.49, as measured)"},
            "model_size": {"type": "boolean", "description": "diameter is the model's, not a camera size"}},
         "required": ["diameter_um"]}),
    "trap_size": (
        t_trap_size, "The drop diameter that fits measured trap frequencies (any of fx, fy, fz in Hz, "
        "f_trap), from the trap model, as a free drop or held at a measured z, with the range the "
        "model's own scatter against the data allows (against 415 spectra one frequency gives the "
        "camera size to ~4-15 um rms). A cross-check of the camera, not a substitute. About 5 s. "
        "Pure calculation: nothing is sent to the rig.",
        {"type": "object", "properties": {
            "fx": {"type": "number"}, "fy": {"type": "number"}, "fz": {"type": "number"},
            "z_um": {"type": "number", "description": "measured place along the slot, um (omit: free drop)"}}}),
    "rig_status": (t_rig_status, "Call first. READINESS to nebulize (with reasons), "
                   "implausible readings, vapour saturation (whether liquid is possible; dew "
                   "point, per-wall superheat), gradients, LN2, nebulizer, cameras, whether AI "
                   "AI access is on (and so whether you may burst) and the budget left, any run.",
                   {"type": "object", "properties": {}}),
    "nebulize_and_watch": (
        t_burst, "One short nebulizer burst while every camera is sampled; returns when "
        "the capture is done (pre_s + nebulize_s + post_s, ~15 s): conditions at the "
        "burst, per-camera mist timings, and contact sheets (topdown first). Only when "
        "rig_status says you may burst: the operator's AI access is on, liquid xenon is "
        "possible, readings are believable, and every threshold they set is met (they "
        "vouch for the ones they have not), within the per-burst maximum, budget and "
        "gap. Refused, with the reasons, otherwise.",
        {"type": "object", "properties": {
            "nebulize_s": {"type": "number", "description": "seconds of nebulizing; start with 1-2"},
            "post_s": {"type": "number", "description": "seconds to keep watching after off (default 12)"},
            "pre_s": {"type": "number", "description": "baseline before (default 1.5)"},
            "cameras": _ROLES, "show": _SHOW,
            "record": {"type": "boolean", "description": "also save full-rate videos "
                       "(default false: only for a burst worth keeping)"},
            "note": {"type": "string", "description": "why this burst; filed in the journal"},
            "wait": {"type": "boolean", "description": "false: start it and return at once, "
                     "then glance and finish (default true)"},
            "until_quiet_s": {"type": ["number", "null"], "description": "end this long "
                              "after every camera went quiet (default 3; null: run to post_s)"},
            "quiet_on": {"type": "array", "items": {"type": "string"},
                         "description": "the cameras whose quiet ends it (default all)"}},
         "required": ["nebulize_s"]}),
    "watch": (
        t_watch, "Capture every camera for N seconds without nebulizing (the operator "
        "nebulizes by hand, or to watch something evolve). Same results as a burst.",
        {"type": "object", "properties": {
            "seconds": {"type": "number", "description": "2-120, default 10"},
            "cameras": _ROLES, "show": _SHOW,
            "record": {"type": "boolean", "description": "also save videos (default false)"},
            "note": {"type": "string"},
            "wait": {"type": "boolean", "description": "false: start it and return at once, "
                     "then glance and finish (default true)"},
            "until_quiet_s": {"type": ["number", "null"], "description": "end this long "
                              "after the last thing seen (only once something was seen)"},
            "quiet_on": {"type": "array", "items": {"type": "string"}}}}),
    "glance": (
        t_glance, "Look over now, as a person at the bench would every few seconds: one "
        "picture of every camera, each labelled ACTIVE or quiet, plus the running "
        "capture's phase and time, how long all cameras have been quiet, the last "
        "capture's outcome and any monitor. Use it to decide whether to keep watching "
        "or finish.",
        {"type": "object", "properties": {
            "width": {"type": "integer", "description": "px per camera tile (default 400)"}}}),
    "finish": (
        t_finish, "End the running capture now and file it normally: you have seen "
        "enough. (abort_run is for run lists; this is for a burst or watch.)",
        {"type": "object", "properties": {}}),
    "monitor": (
        t_monitor, "For runs of minutes or more: a snapshot of every camera every "
        "every_s (default 20 s), each compared with the start and with the last, no "
        "video. action=start|stop|status. Glance while it runs; bursts can still be "
        "fired.",
        {"type": "object", "properties": {
            "action": {"type": "string", "enum": ["start", "stop", "status"]},
            "minutes": {"type": "number", "description": "the most it runs (default 30)"},
            "every_s": {"type": "number", "description": "seconds between snapshots "
                        "(default 20)"},
            "cameras": _ROLES,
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
                           "description": "closeup, wide, topdown, scatter, qpdview (default: all)"},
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
