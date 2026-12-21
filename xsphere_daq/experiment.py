"""The experiment surface: one API for the operator's Experiment tab and the AI.

Mounted by the panel at /experiment. Everything an experiment needs to *see*
is a GET. Two things move hardware, both bounded:

* a BURST (bench.py): one short nebulizer burst while the cameras are sampled.
  The everyday mode: the operator runs the experiment, the AI watches bursts
  and comments. The AI may burst only while the operator has armed it, within
  a per-burst maximum and a total budget the operator picked;
* a RUN LIST (runs.py): a script of setpoint changes, settles and shots, which
  waits for the operator's approval (or a hand-over window).

See shot.py for what a capture measures, rig.py for how roles and limits map
onto the hardware, and experiment.json for the curated signals, controls and
limits themselves.

Bench (bursts, watches, the journal):

    GET  /api/access                is AI access on? limits, budget left, and
                                    whether the AI may burst right now (why not)
    POST /api/access                {"on": true, "minutes"?}: operator key; arms
                                    with the default limits and vouches for unset
                                    thresholds. {"on": false}: anyone, turns it off
    GET  /static/access.js          the AI-access button, for any page to mount
    GET  /api/arm                   are AI bursts armed? limits, budget left
    POST /api/arm                   {"minutes", "max_burst_s", "budget_s",
                                    "min_gap_s"}; {"minutes": 0} disarms
    POST /api/burst                 {"nebulize_s", "pre_s", "post_s", "cameras",
                                    "record", "note", "by", "wait", "until_quiet_s",
                                    "quiet_on"} -> the observation. post_s is the
                                    most it runs: it ends until_quiet_s (default
                                    3; null = never) after every camera in
                                    quiet_on (default all) went quiet. "wait":
                                    false starts it and returns its id at once
    POST /api/watch                 {"seconds", "cameras", "record", "note", "by",
                                    "wait", "until_quiet_s" (ends only after
                                    something was seen), "quiet_on"}
    GET  /api/live                  the running capture now (phase, elapsed, each
                                    camera's activity, how long all are quiet),
                                    the last one's outcome, any monitor
    GET  /api/glance.jpg?width=     every camera now, in one labelled picture
    POST /api/finish                end the running capture now; filed normally
    GET  /api/monitor               the snapshot monitor: running? latest snapshot
    POST /api/monitor               {"minutes", "every_s" (20), "cameras", "note"}:
                                    snapshots of every camera, no video
    POST /api/monitor/stop          end it (filed in the journal)
    POST /api/stop                  stop whatever is capturing or running now
    GET  /api/journal?limit=        bursts, watches and notes, oldest first
    POST /api/journal               {"text", "by", "obs"}: a note
    GET  /api/obs/{id}              one observation's full record
    GET  /api/obs/{id}/files/{p}    its files (sheets, csv, film frames)
    GET  /api/obs/{id}/filmstrip?role=&t_from=&t_to=&n=&diff=&rel=off|on|start
                                    frames at any moments of it, as one JPEG

Proprioception and the system model:

    GET  /api/registers?group=      every slow-control register, grouped, with
                                    what it physically is (sensor_map.json) and
                                    any plausibility flag on it now
    GET  /api/system-model?section= docs/system-model.md, whole or one section

Run lists:

    GET  /                          the Runs page
    GET  /api/manifest              roles, signals, controls + limits, step types
    GET  /api/state                 conditions now: slow-control signals, the
                                    saturation picture, nebulizer, cameras, the
                                    current run, the hand-over window
    GET  /api/history?minutes=60    the same, compacted, every 5 s (24 h kept)
    GET  /api/look/{role}?width=    one labelled frame (JPEG)
    POST /api/validate              check a run list; changes nothing
    GET  /api/runs                  every run, newest first (summaries)
    POST /api/runs?source=ai        submit a run list -> pending (422 if invalid)
    GET  /api/runs/{id}             the full record: plan, steps, results, events
    GET  /api/runs/{id}/files/{p}   a file a step wrote (contact sheets, csv, json)
    POST /api/runs/{id}/approve     operator: queue it for execution
    POST /api/runs/{id}/reject      operator: refuse it
    POST /api/runs/{id}/abort       stop it now (anyone: aborting is the safe way)
    GET  /api/handover              is the AI's run list auto-approved right now?
    POST /api/handover              {"minutes": 120} opens it; {"minutes": 0} closes

WHO IS CALLING. Operator-only actions need the operator key in an
``X-Operator-Key`` header: arming AI bursts, approving or rejecting a run list,
opening a hand-over, submitting a run list as the operator, and the operator's
own burst (which skips arming and may override readiness). The key is a random
string kept in ~/.xsphere/operator.key (XSPHERE_OPERATOR_KEY_FILE moves it),
made on first start. It is never printed or served: the panel's console shows
only where it is and a short fingerprint, because an AI that starts a panel
reads that console. Simulated panels (--slow sim) keep their own key beside
runs-sim/, so testing never touches the rig's. The Experiment tab asks for the
key once and keeps it in the browser. Without it a request is the AI's,
whatever it says about itself: ``by`` fields are labels, never credentials.

What this protects, honestly: it stops anyone on the LAN (the panel listens on
0.0.0.0) and any tool that merely claims to be the operator. It does not stop a
process on this PC that deliberately reads the key file; the AI's tools never
do, and its instructions say why it must not. Reads, watch, stop and notes stay
open. The other subsystems' routes (/rigol, /cameras, /scope, /slow) are still
unauthenticated.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets

from . import bench as benchmod
from . import readiness as readinessmod
from . import runs as runsmod
from . import shot as shotmod

_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
MODEL_DOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "docs", "system-model.md")

STEP_DOC = {
    "set": "control, value: one setpoint (see controls for limits and max_step)",
    "settle": "tol_k [0.3], hold_s [60], timeout_s [1800], on_timeout [stop|continue]: "
              "wait until every PID zone tracks its setpoint within tol_k for hold_s",
    "wait": "seconds: plain delay",
    "shot": "pre_s, nebulize_s, post_s, cameras (roles), record, sample_hz, label: "
            "record + sample while nebulizing, then measure the mist's decay",
    "snapshot": "cameras (roles), label: one still per camera + the conditions",
    "note": "text: a line in the record",
}


KEY_FILE = os.environ.get("XSPHERE_OPERATOR_KEY_FILE") or os.path.join(
    os.path.expanduser("~"), ".xsphere", "operator.key")


def load_operator_key(path: str = None) -> str:
    """The operator key: read it, or make one on first start.

    Tolerates what an editor may do to the file (a UTF-8 BOM, surrounding
    whitespace). A file that is not plain ASCII text is an error, not
    something to overwrite: it may be the operator's own key."""
    path = path or KEY_FILE
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8-sig") as fh:
                key = fh.read().strip()
        except (OSError, UnicodeDecodeError) as exc:
            raise RuntimeError(f"{path} is not readable UTF-8 text ({exc}); re-save it as "
                               f"plain text, or delete it to get a new key") from exc
        if key and key.isascii() and key.isprintable():
            return key
        if key:
            raise RuntimeError(f"{path} holds a key with non-printable or non-ASCII "
                               f"characters; a browser cannot send it. Fix or delete it.")
    key = secrets.token_urlsafe(9)                    # 12 characters, typeable
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(key + "\n")
    return key


def fingerprint(key: str) -> str:
    """Six hex digits that tell keys apart without revealing them."""
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:6]


def create_app(rig, runs_dir: str, operator_key: str = None, key_file: str = None,
               session_secret: str = None):
    """``session_secret``: the per-process value the panel's AccountMiddleware
    (instrument.py) puts in X-Operator-Key for a signed-in person's browser, so
    signing in counts as the operator everywhere the key does (Lucas
    2026-12-20: signing in replaces the operator key for people)."""
    from fastapi import Body, FastAPI, Header, HTTPException
    from fastapi.responses import FileResponse, JSONResponse, Response

    key_path = key_file or KEY_FILE
    key = operator_key if operator_key is not None else load_operator_key(key_path)

    def is_key(given: str) -> bool:
        """The real operator key only (sign-up takes the key itself)."""
        return bool(key) and bool(given) and hmac.compare_digest(
            given.strip().encode("utf-8"), key.encode("utf-8"))

    def is_operator(given: str) -> bool:
        if is_key(given):
            return True
        return bool(session_secret) and bool(given) and hmac.compare_digest(
            given.strip().encode("utf-8"), session_secret.encode("utf-8"))

    def need_operator(given: str) -> None:
        if not is_operator(given):
            raise HTTPException(401, "operator key required (X-Operator-Key): this is "
                                     "the operator's to do, on the Experiment tab")

    def who(given: str, claimed: str = "") -> str:
        """The author to record: 'operator' only with the key."""
        if is_operator(given):
            return "operator"
        return "ai" if (claimed or "ai") == "ai" else "unverified"

    store = runsmod.RunStore(runs_dir)
    runner = runsmod.Runner(rig, store)
    rig.runner = runner
    bench = benchmod.Bench(rig, runs_dir)
    runner.bench = bench                              # run lists spend the AI budget

    app = FastAPI(title="xsphere-daq experiment surface")
    app.state.rig = rig
    app.state.runner = runner
    app.state.store = store
    app.state.bench = bench
    # Published so other mounted subsystems can judge "operator or AI?" the same
    # way these routes do, instead of each inventing its own answer. The laser
    # (/laser) uses it together with `bench.arming()`, so the operator's ONE AI
    # access button arms the nebulizer and the laser together.
    app.state.is_operator = is_operator
    app.state.is_key = is_key
    # The controls lock (controls.py) recognizes the operator's browser by a
    # cookie derived from the key, so the key itself never sits in a cookie.
    from .controls import token_for
    app.state.controls_token = token_for(key) if key else ""
    app.state.operator_key_file = key_path if operator_key is None else None
    app.state.operator_key_fingerprint = fingerprint(key)

    def _page(path: str):
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    @app.get("/")
    def index():
        return _page(os.path.join(_STATIC, "runs.html"))

    @app.get("/static/{fname}")
    def static_file(fname: str):
        path = os.path.join(_STATIC, os.path.basename(fname))
        if not os.path.isfile(path) or not fname.startswith(("runs.", "bench.", "access.")):
            raise HTTPException(404)
        return _page(path)

    @app.get("/api/manifest")
    def manifest():
        cfg = rig.config
        return {
            "cameras": rig.roles,
            "nebulizer": cfg.get("nebulizer"),
            "signals": cfg.get("signals"),
            "saturation": cfg.get("saturation"),
            "controls": rig.controls,
            "zone_limits_k": cfg.get("zone_limits_k"),
            "requires": cfg.get("requires"),
            "shot_defaults": cfg.get("shot_defaults"),
            "steps": STEP_DOC,
            "bench": bench.defaults,
            "readiness": cfg.get("readiness"),
            "plausibility": cfg.get("plausibility"),
            "slow_control": rig.slow.describe(),
        }

    @app.get("/api/state")
    def state():
        cond = rig.conditions()
        cond["run"] = runner.current_summary()
        cond["queue"] = runner.queue()
        cond["pending"] = [runsmod.summary(r) for r in store.all()
                           if r.get("status") == "pending"]
        cond["handover"] = runner.handover()
        cond["bench"] = {**bench.arming(), "capturing": bench.current}
        cond["ai_burst"] = bench.ai_verdict(cond.get("readiness") or rig.readiness())
        return cond

    @app.get("/api/readiness")
    def get_readiness():
        return rig.readiness()

    @app.get("/api/operator")
    def operator_status(x_operator_key: str = Header(default="")):
        return {"unlocked": is_operator(x_operator_key),
                "key_file": app.state.operator_key_file}

    @app.get("/api/history")
    def history(minutes: float = 60.0, every: int = 1):
        return {"every_s": 5.0 * max(1, every), "rows": rig.history(minutes, every)}

    @app.get("/api/registers")
    def registers(group: str = ""):
        """Proprioception: every slow-control register, grouped, with what it
        physically is and any plausibility flag on it now."""
        return rig.registers(group or None)

    @app.get("/api/system-model")
    def system_model(section: str = ""):
        """docs/system-model.md, whole or one '## N.' section (by number or by
        a word in its title): where every sensor and actuator is, how the gas
        handling is plumbed, which readings to distrust."""
        try:
            with open(MODEL_DOC, encoding="utf-8") as fh:
                text = fh.read()
        except OSError:
            raise HTTPException(404, "docs/system-model.md is missing")
        if section:
            parts = re.split(r"(?m)^(?=## )", text)
            want = section.strip().lower()
            hit = [s for s in parts if s.startswith("## ") and (
                s[3:].lstrip().startswith(want.rstrip(".") + ".")
                or want in s.splitlines()[0].lower())]
            if not hit:
                titles = [s.splitlines()[0][3:] for s in parts if s.startswith("## ")]
                raise HTTPException(404, f"no section {section!r}; sections: {titles}")
            text = "\n".join(hit)
        return Response(text, media_type="text/markdown; charset=utf-8",
                        headers={"Cache-Control": "no-cache"})

    @app.get("/api/look/{role}")
    def look(role: str, width: int = 800):
        width = max(64, min(int(width), 4096))
        jpg = rig.look_jpeg(role, width=width)
        if jpg is None:
            raise HTTPException(503, f"no frame from {role!r} (unknown role, "
                                     f"camera not connected, or no frame yet)")
        return Response(jpg, media_type="image/jpeg",
                        headers={"Cache-Control": "no-store"})

    @app.post("/api/validate")
    def validate(plan: dict = Body(...)):
        return runsmod.validate(plan, rig)

    @app.get("/api/runs")
    def list_runs(limit: int = 50):
        return [runsmod.summary(r) for r in store.all()[:max(1, limit)]]

    @app.post("/api/runs")
    def submit(plan: dict = Body(...), source: str = "ai",
               x_operator_key: str = Header(default="")):
        if source not in ("ai", "operator"):
            raise HTTPException(422, "source is 'ai' or 'operator'")
        if source == "operator":
            need_operator(x_operator_key)
        try:
            run = runner.submit(plan, source=source)
        except runsmod.PlanError as exc:
            return JSONResponse({"detail": str(exc), "validation": exc.validation},
                                status_code=422)
        return {**runsmod.summary(run), "validation": run["validation"]}

    def _run(run_id: str) -> dict:
        run = store.get(run_id)
        if run is None:
            raise HTTPException(404, f"no run {run_id!r}")
        return run

    @app.get("/api/runs/{run_id}")
    def get_run(run_id: str):
        return _run(run_id)

    @app.get("/api/runs/{run_id}/files/{path:path}")
    def run_file(run_id: str, path: str):
        _run(run_id)
        root = os.path.realpath(store.dir(run_id))
        full = os.path.realpath(os.path.join(root, path))
        if not full.startswith(root + os.sep) or not os.path.isfile(full):
            raise HTTPException(404)
        return FileResponse(full, headers={"Cache-Control": "no-cache"})

    def _act(fn, run_id: str, **kw):
        _run(run_id)
        try:
            return runsmod.summary(fn(run_id, **kw))
        except runsmod.PlanError as exc:
            return JSONResponse({"detail": str(exc), "validation": exc.validation},
                                status_code=422)
        except RuntimeError as exc:
            raise HTTPException(409, str(exc))

    @app.post("/api/runs/{run_id}/approve")
    def approve(run_id: str, x_operator_key: str = Header(default="")):
        need_operator(x_operator_key)
        return _act(runner.approve, run_id, by="operator")

    @app.post("/api/runs/{run_id}/reject")
    def reject(run_id: str, reason: str = "", x_operator_key: str = Header(default="")):
        need_operator(x_operator_key)
        return _act(runner.reject, run_id, by="operator", reason=reason)

    @app.post("/api/runs/{run_id}/abort")
    def abort(run_id: str, by: str = "ai", x_operator_key: str = Header(default="")):
        # Open to anyone: stopping is the safe direction.
        return _act(runner.abort, run_id, by=who(x_operator_key, by))

    @app.get("/api/handover")
    def get_handover():
        return runner.handover()

    @app.post("/api/handover")
    def set_handover(body: dict = Body(...), x_operator_key: str = Header(default="")):
        need_operator(x_operator_key)
        try:
            minutes = float(body.get("minutes", 0))
        except (TypeError, ValueError):
            raise HTTPException(422, "minutes must be a number")
        return runner.set_handover(minutes, by="operator")

    # ------------------------------------------------------------- bench --
    @app.get("/api/arm")
    def get_arm():
        return bench.arming()

    def _instrument_mode() -> None:
        """With Instrument On/Off in the panel, the arm IS the instrument's
        nebulizer tick: there is no separate arm to set."""
        if getattr(bench, "instrument_gate", None) is not None:
            raise HTTPException(409, "AI access is part of Instrument On now: a signed-in "
                                     "person turns the instrument on and ticks the "
                                     "nebulizer on the Instrument page (/instrument/)")

    @app.post("/api/arm")
    def set_arm(body: dict = Body(...), x_operator_key: str = Header(default="")):
        need_operator(x_operator_key)
        _instrument_mode()
        d = bench.defaults
        try:
            minutes = body.get("minutes", d["minutes"])
            return bench.arm(minutes,
                             body.get("max_burst_s", d["max_burst_s"]),
                             body.get("budget_s", bench.budget_for(float(minutes))),
                             body.get("min_gap_s", d["min_gap_s"]),
                             by="operator", vouch=bool(body.get("vouch", True)))
        except (TypeError, ValueError) as exc:
            raise HTTPException(422, str(exc))

    # The dashboard's one "AI access" button: arming with the default limits,
    # vouching for the thresholds the operator has not set (bench.py). Turning
    # it on takes the operator key; anyone may turn it off.
    @app.get("/api/access")
    def get_access():
        return {**bench.arming(), "ai_burst": bench.ai_verdict(rig.readiness())}

    @app.post("/api/access")
    def set_access(body: dict = Body(...), x_operator_key: str = Header(default="")):
        _instrument_mode()
        if not body.get("on"):
            bench.disarm(by=who(x_operator_key, "ai"))
            return get_access()
        need_operator(x_operator_key)
        d = bench.defaults
        try:
            minutes = float(body.get("minutes", d["minutes"]))
            bench.arm(minutes, d["max_burst_s"], bench.budget_for(minutes),
                      d["min_gap_s"], by="operator", vouch=True)
        except (TypeError, ValueError) as exc:
            raise HTTPException(422, str(exc))
        return get_access()

    def _capture(fn, *args, **kw):
        try:
            rec = fn(*args, **kw)
        except benchmod.NotArmed as exc:
            raise HTTPException(403, str(exc))
        except benchmod.NotReady as exc:
            return JSONResponse({"detail": str(exc), "readiness": exc.readiness},
                                status_code=409)
        except benchmod.Busy as exc:
            raise HTTPException(409, str(exc))
        except ValueError as exc:
            raise HTTPException(422, str(exc))
        except RuntimeError as exc:
            raise HTTPException(503, str(exc))
        if rec.get("running"):                        # started in the background
            return {**rec, "arming": bench.arming()}
        return _obs_summary(rec)

    def _quiet(body: dict, default):
        """until_quiet_s from a request: absent -> the default, null/0 -> none."""
        if "until_quiet_s" not in body:
            return default
        v = body.get("until_quiet_s")
        try:
            return float(v) if v else None
        except (TypeError, ValueError):
            raise HTTPException(422, "until_quiet_s must be a number of seconds or null")

    def _obs_summary(rec: dict) -> dict:
        return {
            "id": rec.get("id"), "kind": rec.get("kind"), "by": rec.get("by"),
            "started": rec.get("started"), "note": rec.get("note", ""),
            "aborted": rec.get("aborted"), "warnings": rec.get("warnings"),
            "timeline_s": rec.get("timeline_s"), "spec": rec.get("spec"),
            "nebulizer": {k: (rec.get("nebulizer") or {}).get(k)
                          for k in ("frequency", "amplitude", "offset")},
            "conditions": benchmod._conditions_line(rec.get("conditions_before") or {}),
            "ended": rec.get("ended"),
            "metrics": shotmod.digest(rec),
            "files": {r: c.get("files") for r, c in (rec.get("cameras") or {}).items()},
            "readiness": rec.get("readiness"),
            "arming": bench.arming(),
        }

    @app.post("/api/burst")
    def burst(body: dict = Body(...), x_operator_key: str = Header(default="")):
        if "nebulize_s" not in body:
            raise HTTPException(422, "nebulize_s is required")
        # Operator or AI is decided by the key alone; a 'by' in the body is ignored.
        op = is_operator(x_operator_key)
        return _capture(bench.burst, body["nebulize_s"], operator=op,
                        override=op and bool(body.get("override")),
                        pre_s=body.get("pre_s", 1.5), post_s=body.get("post_s", 12.0),
                        cameras=body.get("cameras"), record=bool(body.get("record", True)),
                        note=str(body.get("note") or ""), wait=bool(body.get("wait", True)),
                        until_quiet_s=_quiet(body, benchmod.QUIET_S),
                        quiet_on=body.get("quiet_on"))

    @app.post("/api/watch")
    def watch(body: dict = Body(...), x_operator_key: str = Header(default="")):
        return _capture(bench.watch, body.get("seconds", 10.0),
                        operator=is_operator(x_operator_key), cameras=body.get("cameras"),
                        record=bool(body.get("record", False)),
                        note=str(body.get("note") or ""), wait=bool(body.get("wait", True)),
                        until_quiet_s=_quiet(body, None), quiet_on=body.get("quiet_on"))

    # Watching as it happens: glance every few seconds, end it when it is over.
    @app.get("/api/live")
    def live():
        return bench.live()

    @app.get("/api/glance.jpg")
    def glance(width: int = 400):
        jpg = bench.glance_jpeg(width=max(160, min(int(width), 1200)))
        if not jpg:
            raise HTTPException(503, "no camera to glance at")
        return Response(content=jpg, media_type="image/jpeg",
                        headers={"Cache-Control": "no-store"})

    @app.post("/api/finish")
    def finish():
        cur = bench.current
        return {"finishing": bench.finish(), "id": cur}

    @app.get("/api/monitor")
    def monitor_status():
        return bench.monitor_status()

    @app.post("/api/monitor")
    def monitor_start(body: dict = Body(...), x_operator_key: str = Header(default="")):
        try:
            return bench.monitor_start(body.get("minutes", 30.0),
                                       body.get("every_s", benchmod.MONITOR_EVERY_S),
                                       cameras=body.get("cameras"),
                                       by=who(x_operator_key, "ai"),
                                       note=str(body.get("note") or ""))
        except benchmod.Busy as exc:
            raise HTTPException(409, str(exc))
        except (TypeError, ValueError) as exc:
            raise HTTPException(422, str(exc))

    @app.post("/api/monitor/stop")
    def monitor_stop():
        return bench.monitor_stop()

    @app.post("/api/stop")
    def stop_all(by: str = "ai", x_operator_key: str = Header(default="")):
        by = who(x_operator_key, by)
        stopped = []
        if runner.current:
            try:
                runner.abort(runner.current, by=by)
                stopped.append(runner.current)
            except Exception:
                pass
        if bench.current:
            stopped.append(bench.current)
        bench.stop()
        return {"stopped": stopped}

    @app.get("/api/journal")
    def journal(limit: int = 50):
        return bench.entries(limit)

    @app.post("/api/journal")
    def add_note(body: dict = Body(...), x_operator_key: str = Header(default="")):
        text = str(body.get("text") or "").strip()
        if not text:
            raise HTTPException(422, "a note needs text")
        obs = body.get("obs") or None
        if obs and bench.obs_dir(str(obs)) is None:
            raise HTTPException(404, f"no observation {obs!r}")
        return bench.journal("note", who(x_operator_key, str(body.get("by") or "ai")),
                             text=text, obs=obs)

    def _obs_dir(oid: str) -> str:
        d = bench.obs_dir(oid)
        if d is None:
            raise HTTPException(404, f"no observation {oid!r}")
        return d

    @app.get("/api/obs/{oid}")
    def get_obs(oid: str):
        _obs_dir(oid)
        return bench.obs(oid)

    @app.get("/api/obs/{oid}/files/{path:path}")
    def obs_file(oid: str, path: str):
        root = _obs_dir(oid)
        full = os.path.realpath(os.path.join(root, path))
        if not full.startswith(root + os.sep) or not os.path.isfile(full):
            raise HTTPException(404)
        return FileResponse(full, headers={"Cache-Control": "no-cache"})

    @app.get("/api/obs/{oid}/filmstrip")
    def filmstrip(oid: str, role: str, t_from: float = -0.5, t_to: float = 3.0,
                  n: int = 12, diff: bool = False, rel: str = "off", tile: int = 320,
                  cols: int = 4):
        root = _obs_dir(oid)
        try:
            film = shotmod.load_film(root, role)
        except OSError:
            raise HTTPException(404, f"no film for {role!r} in {oid}")
        base = {"off": film["t_off"], "on": film["t_on"], "start": 0.0}.get(rel)
        if base is None:
            raise HTTPException(422, "rel is off, on or start")
        n = max(1, min(int(n), 30))
        if t_to < t_from:
            raise HTTPException(422, "t_to must not be before t_from")
        times = [base + t_from + (t_to - t_from) * k / max(1, n - 1) for k in range(n)]
        img = shotmod.compose(root, role, times, diff=bool(diff),
                              tile=max(120, min(int(tile), 960)),
                              cols=max(1, min(int(cols), 8)), title=oid)
        if img is None:
            raise HTTPException(404, "no frames")
        return Response(shotmod.jpeg(img), media_type="image/jpeg",
                        headers={"Cache-Control": "no-store"})

    def start():
        rig.start()
        runner.start()

    def stop():
        bench.stop()                                  # a burst in progress: off now
        runner.stop()                                 # aborts a run, nebulizer off
        rig.stop()

    app.state.start = start
    app.state.stop = stop
    return app
