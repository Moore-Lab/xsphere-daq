"""Run lists: the AI plans, the operator approves, the DAQ executes.

A run list is a small declarative JSON document. Steps run in order:

    {"title": "Vertical gradient scan at base 166 K",
     "author": "claude",
     "rationale": "why this run, what result would mean what",
     "steps": [
       {"do": "set",      "control": "gradient.dv", "value": -2.0},
       {"do": "settle",   "tol_k": 0.3, "hold_s": 120, "timeout_s": 1800},
       {"do": "shot",     "label": "dv -2", "nebulize_s": 3, "post_s": 15},
       {"do": "wait",     "seconds": 60},
       {"do": "snapshot", "label": "after", "cameras": ["wide"]},
       {"do": "note",     "text": "anything worth saying in the record"}
     ]}

Step types (defaults in brackets; shot defaults come from experiment.json):

    set       control, value      one setpoint, inside the control's limits and
                                  at most max_step from the value before it
    settle    tol_k [0.3], hold_s [60], timeout_s [1800], on_timeout [stop|continue]
                                  wait until every PID zone tracks its setpoint
                                  within tol_k, continuously for hold_s
    wait      seconds             plain delay (<= 6 h)
    shot      pre_s, nebulize_s, post_s, cameras, record, sample_hz, label
                                  record + sample while nebulizing; see shot.py
    snapshot  cameras, label      one still per camera + the conditions
    note      text                a line in the record

Lifecycle:

    submit -> pending --approve--> approved (queued) -> running -> done
                     +--reject---> rejected                +-> failed / aborted

* Nothing the AI does moves hardware until a person approves the run list, or
  has HANDED OVER: a time-limited window in which run lists submitted by the AI
  are approved on arrival. The operator opens and closes that window on the
  Runs page; it closes by itself when its time is up.
* A run list is validated when it is submitted, again when it is approved
  (values may have moved since), and every step re-checks its own limits as it
  executes. Validation simulates the setpoint trajectory from the live
  readbacks, so a step that jumps further than max_step is refused at submit,
  not discovered halfway through the night.
* Nebulizing is held to the same rules as a burst (bench.py). A run list may
  nebulize at most bench.budget_s in total (refused at submit). When a shot
  step comes to nebulize, the rig must be READY (readiness.py) or the step
  fails; and if the run came from the AI, AI bursts must be armed with budget
  left, and the step spends it. Hand-over approves an AI run list; it does not
  arm its nebulizing.
* Any failed step stops the run; the rest are skipped. Aborting stops at once.
  Either way the nebulizer is switched off. Slow-control setpoints are LEFT
  where the run put them: they are inside the limits by construction, and
  silently reverting a cryostat is a bigger surprise than leaving it.
* A panel restart marks a running run "interrupted" and puts approved-but-not-
  started runs back to "pending", so nothing resumes unattended after a crash.

Approving, rejecting, opening a hand-over and submitting as the operator need
the operator key (experiment.py); the AI's tools (agent_mcp.py) have no way to
call them. A run list's recorded author is its verified source, never what the
list says about itself.
"""

from __future__ import annotations

import json
import os
import secrets
import threading
import time
from collections import deque
from datetime import datetime
from typing import Dict, List, Optional

from . import readiness as readinessmod
from . import shot as shotmod

MAX_STEPS = 300
MAX_WAIT_S = 6 * 3600
MAX_SETTLE_S = 6 * 3600
MAX_HANDOVER_MIN = 24 * 60
READBACK_TIMEOUT_S = 30.0

ACTIVE = ("pending", "approved", "running")


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


class PlanError(ValueError):
    """A run list that does not validate; ``.validation`` says why."""

    def __init__(self, validation: dict) -> None:
        self.validation = validation
        errs = validation.get("errors") or []
        super().__init__("; ".join(f"step {e.get('step')}: {e.get('msg')}"
                                   if e.get("step") is not None else e.get("msg", "")
                                   for e in errs) or "invalid run list")


# --------------------------------------------------------------- validation --
def _num(d: dict, key: str, default=None):
    v = d.get(key)
    if v is None:                                 # absent or null: the default
        v = default
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"{key} must be a number")
    if v != v:
        raise ValueError(f"{key} must be a number")
    return float(v)


def _gradient_zones(cur: dict) -> Optional[Dict[str, float]]:
    b, dv, dl = cur.get("gradient.base"), cur.get("gradient.dv"), cur.get("gradient.dl")
    if None in (b, dv, dl):
        return None
    return {"top": b, "bottom": b + dv, "nozzle": b + dl}


def validate(plan, rig) -> dict:
    """Check a run list against experiment.json and the live rig. Never raises."""
    errors: List[dict] = []
    warnings: List[dict] = []

    def err(i, msg):
        errors.append({"step": i, "msg": msg})

    def warn(i, msg):
        warnings.append({"step": i, "msg": msg})

    out = {"ok": False, "errors": errors, "warnings": warnings, "steps": [],
           "estimate_s": 0.0, "trajectory": [], "start_values": {}}
    if not isinstance(plan, dict):
        err(None, "a run list is a JSON object with 'title' and 'steps'")
        return out
    title = str(plan.get("title") or "").strip()
    if not title:
        err(None, "give the run list a title")
    steps = plan.get("steps")
    if not isinstance(steps, list) or not steps:
        err(None, "'steps' must be a non-empty list")
        return out
    if len(steps) > MAX_STEPS:
        err(None, f"at most {MAX_STEPS} steps per run list")
        return out

    cfg = rig.config
    roles = [r.get("role") for r in rig.roles]
    shot_def = dict(cfg.get("shot_defaults") or {})
    zl = cfg.get("zone_limits_k") or {}
    snap = rig.slow_snapshot()
    cur: Dict[str, Optional[float]] = {}
    why_unknown: Dict[str, str] = {}
    for name in rig.controls:
        v, why = rig.control_value(name, snap)
        cur[name] = v
        if v is None:
            why_unknown[name] = why
    out["start_values"] = dict(cur)
    uses_slow = False          # reads slow control (settle)
    writes_slow = False        # moves a slow-control setpoint
    estimate = 0.0
    nebulize_total = 0.0
    norm: List[dict] = []

    for i, raw in enumerate(steps):
        if not isinstance(raw, dict):
            err(i, "each step is an object with a 'do' key")
            norm.append({"do": "invalid"})
            continue
        do = raw.get("do")
        st = {"do": do}
        try:
            if do == "set":
                name = raw.get("control")
                if name not in rig.controls:
                    raise ValueError(f"unknown control {name!r}; allowed: "
                                     f"{', '.join(rig.controls)}")
                c = rig.controls[name]
                value = _num(raw, "value")
                if value is None:
                    raise ValueError("'set' needs a value")
                why = rig.check_value(name, value)
                if why:
                    raise ValueError(why)
                prev = cur.get(name)
                if prev is None:
                    raise ValueError(f"cannot read {name} now ({why_unknown.get(name) or 'unknown'}); "
                                     f"a run list may only move a setpoint it can read")
                if abs(value - prev) > c["max_step"] + 1e-9:
                    raise ValueError(
                        f"{name} {prev:g} -> {value:g} is a {abs(value - prev):g} "
                        f"{c.get('unit', '')} jump; max_step is {c['max_step']:g}, so "
                        f"split it into steps (with a settle between them)")
                cur[name] = value
                if c["kind"] == "slow":
                    uses_slow = writes_slow = True
                    if name.startswith("gradient."):
                        zones = _gradient_zones(cur)
                        if zones and zl:
                            bad = {z: t for z, t in zones.items()
                                   if not zl["min"] <= t <= zl["max"]}
                            if bad:
                                raise ValueError(
                                    "zone setpoints would leave "
                                    f"[{zl['min']:g}, {zl['max']:g}] K: " +
                                    ", ".join(f"{z} {t:g} K" for z, t in bad.items()))
                st.update({"control": name, "value": value, "from": prev,
                           "unit": c.get("unit", "")})
                estimate += 2.0
            elif do == "settle":
                tol = _num(raw, "tol_k", 0.3)
                hold = _num(raw, "hold_s", 60.0)
                tmo = _num(raw, "timeout_s", 1800.0)
                if not 0.05 <= tol <= 5.0:
                    raise ValueError("tol_k must be within 0.05-5 K")
                if not 0 <= hold <= 3600:
                    raise ValueError("hold_s must be within 0-3600 s")
                if not hold < tmo <= MAX_SETTLE_S:
                    raise ValueError(f"timeout_s must exceed hold_s and be <= {MAX_SETTLE_S} s")
                ont = raw.get("on_timeout", "stop")
                if ont not in ("stop", "continue"):
                    raise ValueError("on_timeout is 'stop' or 'continue'")
                st.update({"tol_k": tol, "hold_s": hold, "timeout_s": tmo, "on_timeout": ont})
                uses_slow = True
                estimate += hold
            elif do == "wait":
                sec = _num(raw, "seconds")
                if sec is None or not 0 < sec <= MAX_WAIT_S:
                    raise ValueError(f"'wait' needs 0 < seconds <= {MAX_WAIT_S}")
                st["seconds"] = sec
                estimate += sec
            elif do == "shot":
                spec = dict(shot_def)
                for k in ("pre_s", "nebulize_s", "post_s", "sample_hz"):
                    if k in raw:
                        spec[k] = _num(raw, k, shot_def.get(k))
                    if spec.get(k) is None:
                        raise ValueError(f"{k} must be a number")
                if "record" in raw:
                    if not isinstance(raw["record"], bool):
                        raise ValueError("record is true or false")
                    spec["record"] = raw["record"]
                if "cameras" in raw:
                    spec["cameras"] = raw["cameras"]
                spec["label"] = str(raw.get("label") or f"shot {i}")
                if not 0.5 <= spec["pre_s"] <= 60:
                    raise ValueError("pre_s must be within 0.5-60 s (the baseline needs frames)")
                if not 0 <= spec["nebulize_s"] <= rig.neb_max_s:
                    raise ValueError(f"nebulize_s must be within 0-{rig.neb_max_s:g} s")
                if not 0 <= spec["post_s"] <= 600:
                    raise ValueError("post_s must be within 0-600 s")
                if not 1 <= spec.get("sample_hz", 20) <= 60:
                    raise ValueError("sample_hz must be within 1-60")
                cams = spec.get("cameras")
                if not isinstance(cams, list) or not cams:
                    raise ValueError("cameras must be a non-empty list of roles")
                unknown = [c for c in cams if c not in roles]
                if unknown:
                    raise ValueError(f"unknown camera role(s) {unknown}; roles: {roles}")
                for c in cams:
                    s = rig.session(c)
                    if s is None or not s.ok:
                        warn(i, f"camera {c} is not connected right now")
                if spec["nebulize_s"] > 0:
                    if rig.rigol is None:
                        raise ValueError("this panel has no signal generator to nebulize with")
                    if not rig.nebulizer().get("available"):
                        warn(i, "the nebulizer's generator is not connected right now")
                st.update(spec)
                nebulize_total += spec["nebulize_s"]
                estimate += spec["pre_s"] + spec["nebulize_s"] + spec["post_s"] + 3.0
            elif do == "snapshot":
                cams = raw.get("cameras", roles)
                if not isinstance(cams, list) or not cams:
                    raise ValueError("cameras must be a non-empty list of roles")
                unknown = [c for c in cams if c not in roles]
                if unknown:
                    raise ValueError(f"unknown camera role(s) {unknown}; roles: {roles}")
                st.update({"cameras": cams, "label": str(raw.get("label") or f"snapshot {i}")})
                estimate += 1.0
            elif do == "note":
                st["text"] = str(raw.get("text") or "")
            else:
                raise ValueError(f"unknown step {do!r}; steps are set, settle, wait, "
                                 f"shot, snapshot, note")
        except (ValueError, TypeError) as exc:      # never raises: a report, not a 500
            err(i, str(exc))
        norm.append(st)
        out["trajectory"].append({k: v for k, v in cur.items() if v is not None})

    if uses_slow:
        states = snap.get("states") or {}
        if not snap.get("ok") and not states:
            err(None, f"slow control is unreachable: {snap.get('error')}")
    if writes_slow:
        states = snap.get("states") or {}
        for sid, want in (cfg.get("requires") or {}).items():
            have = (states.get(sid) or {}).get("value")
            if have != want:
                err(None, f"slow control {sid} is {have!r}; run lists need {want!r}")
    from .bench import default_budget_s
    cap = default_budget_s(cfg.get("bench") or {})
    if nebulize_total > cap + 1e-9:
        err(None, f"this run list nebulizes {nebulize_total:g} s in total; the most one may "
                  f"is {cap:g} s (experiment.json -> bench: the default AI-access "
                  f"budget), because nebulizing "
                  f"long enough puts xenon on the walls")
    elif nebulize_total > 0:
        warn(None, f"nebulizes {nebulize_total:g} s in total. Each nebulizing shot runs only "
                   f"if the rig is READY at that moment, and, for an AI run list, only while "
                   f"AI bursts are armed with budget left (it spends that budget)")
    out["nebulize_total_s"] = round(nebulize_total, 2)
    out["steps"] = norm
    out["estimate_s"] = round(estimate, 1)
    out["ok"] = not errors
    return out


# -------------------------------------------------------------------- store --
class RunStore:
    """One folder per run: run.json plus whatever its steps write."""

    def __init__(self, root: str) -> None:
        self.root = root                    # created by the first run, not here
        self._lock = threading.Lock()
        self.runs: Dict[str, dict] = {}
        for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
            p = os.path.join(root, name, "run.json")
            if not os.path.isfile(p):
                continue
            try:
                with open(p, encoding="utf-8") as fh:
                    run = json.load(fh)
            except Exception:
                continue
            if run.get("status") == "running":
                run["status"] = "interrupted"
                run.setdefault("events", []).append(
                    {"t": _now_iso(), "msg": "the panel restarted while this ran"})
                self._write(run)
            elif run.get("status") == "approved":
                run["status"] = "pending"
                run.setdefault("events", []).append(
                    {"t": _now_iso(), "msg": "panel restarted before it started: "
                                             "needs approving again"})
                self._write(run)
            self.runs[run["id"]] = run

    def dir(self, run_id: str) -> str:
        return os.path.join(self.root, run_id)

    def _write(self, run: dict) -> None:
        d = self.dir(run["id"])
        os.makedirs(d, exist_ok=True)
        tmp = os.path.join(d, "run.json.tmp")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(run, fh, indent=1, default=str)
        os.replace(tmp, os.path.join(d, "run.json"))

    def save(self, run: dict) -> None:
        with self._lock:
            self.runs[run["id"]] = run
            self._write(run)

    def new_id(self) -> str:
        return datetime.now().strftime("run_%Y%m%d_%H%M%S_") + secrets.token_hex(2)

    def get(self, run_id: str) -> Optional[dict]:
        return self.runs.get(run_id)

    def all(self) -> List[dict]:
        return sorted(self.runs.values(), key=lambda r: r.get("created", ""), reverse=True)


def summary(run: dict) -> dict:
    steps = run.get("steps") or []
    return {
        "id": run["id"], "title": run.get("title"), "author": run.get("author"),
        "source": run.get("source"), "status": run.get("status"),
        "created": run.get("created"), "approved_by": run.get("approved_by"),
        "started": run.get("started"), "ended": run.get("ended"),
        "n_steps": len(steps),
        "step": run.get("current_step"),
        "estimate_s": (run.get("validation") or {}).get("estimate_s"),
        "error": run.get("error", ""),
    }


# ------------------------------------------------------------------- runner --
class Runner:
    """Holds the queue, the hand-over window, and the one thread that executes."""

    def __init__(self, rig, store: RunStore) -> None:
        self.rig = rig
        self.store = store
        self._cv = threading.Condition()
        self._queue: deque = deque()
        self._abort = threading.Event()
        self._stop = False
        self._thread: Optional[threading.Thread] = None
        self.current: Optional[str] = None
        self.handover_until = 0.0
        self.handover_by = ""
        self.bench = None                             # set by experiment.create_app
        # Instrument On/Off (instrument.py): when set, a callable returning
        # (allowed, why); with the instrument off a hand-over approves nothing.
        self.handover_gate = None

    # -- hand-over --------------------------------------------------------
    def handover(self) -> dict:
        left = self.handover_until - time.time()
        return {"active": left > 0, "until": self.handover_until if left > 0 else None,
                "minutes_left": round(left / 60.0, 1) if left > 0 else 0,
                "by": self.handover_by if left > 0 else ""}

    def set_handover(self, minutes: float, by: str = "operator") -> dict:
        minutes = float(minutes)
        if minutes <= 0:
            self.handover_until, self.handover_by = 0.0, ""
        else:
            minutes = min(minutes, MAX_HANDOVER_MIN)
            self.handover_until = time.time() + minutes * 60.0
            self.handover_by = by
        return self.handover()

    # -- lifecycle of a run ----------------------------------------------
    def _event(self, run: dict, msg: str) -> None:
        run.setdefault("events", []).append({"t": _now_iso(), "msg": msg})
        self.store.save(run)

    def submit(self, plan: dict, source: str = "ai") -> dict:
        v = validate(plan, self.rig)
        if not v["ok"]:
            raise PlanError(v)
        run = {
            "id": self.store.new_id(),
            "title": str(plan.get("title")).strip(),
            # The verified source decides who the author is; what the list says
            # about itself is kept, but never shown as the operator's.
            "author": "operator" if source == "operator" else "ai",
            "author_claimed": str(plan.get("author") or ""),
            "rationale": str(plan.get("rationale") or ""),
            "source": source,
            "created": _now_iso(),
            "status": "pending",
            "plan": plan,
            "validation": v,
            "steps": [dict(s, state="pending") for s in v["steps"]],
            "events": [],
        }
        self._event(run, f"submitted by {source} ({len(run['steps'])} steps, "
                         f"at least {v['estimate_s'] / 60:.1f} min)")
        if source == "ai" and self.handover()["active"]:
            ok, why = self.handover_gate() if self.handover_gate else (True, "")
            if ok:
                self.approve(run["id"], by=f"hand-over ({self.handover_by})")
            else:
                self._event(run, f"not approved by the hand-over: {why}")
        return run

    def approve(self, run_id: str, by: str = "operator") -> dict:
        run = self._get(run_id)
        if run["status"] != "pending":
            raise RuntimeError(f"run is {run['status']}, not pending")
        v = validate(run["plan"], self.rig)          # values may have moved since submit
        run["validation"] = v
        if not v["ok"]:
            self._event(run, "approval refused: no longer valid against the live rig")
            raise PlanError(v)
        run["steps"] = [dict(s, state="pending") for s in v["steps"]]
        run["status"] = "approved"
        run["approved_by"] = by
        run["approved_at"] = _now_iso()
        self._event(run, f"approved by {by}")
        with self._cv:
            self._queue.append(run_id)
            self._cv.notify_all()
        return run

    def reject(self, run_id: str, by: str = "operator", reason: str = "") -> dict:
        run = self._get(run_id)
        if run["status"] not in ("pending", "approved"):
            raise RuntimeError(f"run is {run['status']}; only pending or queued runs can be rejected")
        with self._cv:
            if run_id in self._queue:
                self._queue.remove(run_id)
        run["status"] = "rejected"
        self._event(run, f"rejected by {by}" + (f": {reason}" if reason else ""))
        return run

    def abort(self, run_id: Optional[str] = None, by: str = "operator") -> dict:
        run_id = run_id or self.current
        if run_id is None:
            raise RuntimeError("nothing is running")
        run = self._get(run_id)
        if run["status"] in ("pending", "approved"):
            return self.reject(run_id, by=by, reason="aborted before it started")
        if run["status"] != "running":
            raise RuntimeError(f"run is {run['status']}")
        self._event(run, f"abort requested by {by}")
        self._abort.set()
        self.rig.nebulizer_off()
        return run

    def _get(self, run_id: str) -> dict:
        run = self.store.get(run_id)
        if run is None:
            raise KeyError(run_id)
        return run

    def current_summary(self) -> Optional[dict]:
        run = self.store.get(self.current) if self.current else None
        return summary(run) if run else None

    def queue(self) -> List[str]:
        with self._cv:
            return list(self._queue)

    # -- the worker -------------------------------------------------------
    def start(self) -> None:
        if self._thread is not None:
            return
        self._stop = False
        self._thread = threading.Thread(target=self._work, name="run-executor", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        with self._cv:
            self._stop = True
            self._cv.notify_all()
        self._abort.set()
        self.rig.nebulizer_off()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=15)

    def _work(self) -> None:
        while True:
            with self._cv:
                while not self._queue and not self._stop:
                    self._cv.wait()
                if self._stop:
                    return
                run_id = self._queue.popleft()
            run = self.store.get(run_id)
            if run is None or run.get("status") != "approved":
                continue
            self._abort.clear()
            self.current = run_id
            try:
                with self.rig.action_lock:            # never alongside a burst (bench.py)
                    self._execute(run)
            except Exception as exc:                  # never let the worker die
                run["status"] = "failed"
                run["error"] = f"{type(exc).__name__}: {exc}"
                self._event(run, f"executor error: {run['error']}")
            finally:
                self.current = None
                self.rig.nebulizer_off()

    def _execute(self, run: dict) -> None:
        v = validate(run["plan"], self.rig)
        if not v["ok"]:
            run["status"] = "failed"
            run["error"] = "not valid against the live rig at start: " + str(PlanError(v))
            run["validation"] = v
            self._event(run, run["error"])
            return
        run["status"] = "running"
        run["started"] = _now_iso()
        self._event(run, "started")
        for i, st in enumerate(run["steps"]):
            if self._abort.is_set():
                break
            run["current_step"] = i
            st["state"] = "running"
            st["started"] = _now_iso()
            self.store.save(run)
            try:
                result = self._step(run, i, st)
                st["state"] = "done"
                if result is not None:
                    st["result"] = result
            except _Aborted:
                st["state"] = "aborted"
            except Exception as exc:
                st["state"] = "failed"
                st["error"] = f"{exc}"
                run["error"] = f"step {i} ({st.get('do')}): {exc}"
                self._event(run, f"step {i} failed: {exc}")
            st["ended"] = _now_iso()
            self.store.save(run)
            if st["state"] in ("failed", "aborted"):
                break
        for st in run["steps"]:
            if st["state"] == "pending":
                st["state"] = "skipped"
        if self._abort.is_set():
            run["status"] = "aborted"
        elif any(s["state"] == "failed" for s in run["steps"]):
            run["status"] = "failed"
        else:
            run["status"] = "done"
        run["ended"] = _now_iso()
        run["current_step"] = None
        run["final_conditions"] = shotmod._lean(self.rig.conditions())
        self._event(run, run["status"])

    def _may_fire(self, ready: dict, ai: bool) -> bool:
        """A nebulizing shot needs a READY rig. An AI run list also fires when
        the operator's AI access vouches for their unset thresholds (bench.py)."""
        if ready.get("ready"):
            return True
        return bool(ai and self.bench is not None and self.bench.vouched(ready))

    def _sleep(self, seconds: float) -> None:
        end = time.monotonic() + seconds
        while True:
            left = end - time.monotonic()
            if left <= 0:
                return
            if self._abort.wait(min(0.5, left)):
                raise _Aborted()

    def _step(self, run: dict, i: int, st: dict):
        do = st["do"]
        rig = self.rig
        if do == "note":
            self._event(run, f"note: {st.get('text', '')}")
            return None
        if do == "wait":
            self._sleep(st["seconds"])
            return None
        if do == "set":
            return self._do_set(run, st)
        if do == "settle":
            return self._do_settle(run, st)
        if do == "shot":
            neb = float(st.get("nebulize_s") or 0)
            ai = run.get("source") != "operator"
            fired: dict = {}
            pre_fire = None
            if neb > 0:
                # Same rules as a burst (bench.py): a READY rig, and for the AI's
                # run lists an armed budget. Checked now to fail fast, and again
                # at the instant of firing, which is when the budget is spent.
                ready = rig.readiness()
                if not self._may_fire(ready, ai):
                    raise RuntimeError(readinessmod.summary(ready))
                if ai:
                    if self.bench is None:
                        raise RuntimeError("no bench to check AI nebulizing against")
                    left = self.bench.arming().get("next_burst_in_s") or 0
                    if left > 0:
                        self._event(run, f"step {i}: waiting {left:g} s, the armed gap "
                                         f"between bursts")
                        self._sleep(left + 0.1)
                    self.bench._check_ai_burst(neb)

                def pre_fire():
                    r = rig.readiness()
                    if not self._may_fire(r, ai):
                        raise RuntimeError(readinessmod.summary(r))
                    if ai:
                        self.bench.charge_ai(neb)
                    fired["at"] = time.time()
                    return {k: r.get(k) for k in ("ready", "failing", "unset", "summary")}
            out = os.path.join(self.store.dir(run["id"]), f"step{i:02d}_shot")
            try:
                rec = shotmod.run_shot(rig, st, out, self._abort,
                                       log=lambda m: self._event(run, f"step {i}: {m}"),
                                       pre_fire=pre_fire)
            finally:
                if fired and self.bench is not None:
                    self.bench.last_burst_end = time.time()
            if rec.get("aborted"):
                raise _Aborted()
            return {"dir": os.path.basename(out), **_shot_digest(rec)}
        if do == "snapshot":
            out = os.path.join(self.store.dir(run["id"]), f"step{i:02d}_snapshot")
            os.makedirs(out, exist_ok=True)
            files, missing = {}, []
            for role in st["cameras"]:
                jpg = rig.look_jpeg(role, width=100000)
                if jpg is None:
                    missing.append(role)
                    continue
                files[role] = f"{role}.jpg"
                with open(os.path.join(out, files[role]), "wb") as fh:
                    fh.write(jpg)
            cond = shotmod._lean(rig.conditions())
            with open(os.path.join(out, "conditions.json"), "w", encoding="utf-8") as fh:
                json.dump(cond, fh, indent=1, default=str)
            return {"dir": os.path.basename(out), "files": files, "missing": missing,
                    "saturation": cond.get("saturation")}
        raise RuntimeError(f"unknown step {do!r}")

    def _do_set(self, run: dict, st: dict) -> dict:
        rig, name, value = self.rig, st["control"], st["value"]
        c = rig.controls[name]
        prev, why = rig.control_value(name)
        if prev is None:
            raise RuntimeError(f"cannot read {name}: {why}")
        if c["kind"] == "slow" and name.startswith("gradient."):
            cur = {n: rig.control_value(n)[0] for n in ("gradient.base", "gradient.dv",
                                                        "gradient.dl")}
            cur[name] = value
            zones = _gradient_zones(cur)
            zl = rig.config.get("zone_limits_k") or {}
            if zones is None:
                raise RuntimeError("cannot read all three gradient setpoints")
            if zl:
                bad = {z: t for z, t in zones.items() if not zl["min"] <= t <= zl["max"]}
                if bad:
                    raise RuntimeError(f"zone setpoints would leave the limits: {bad}")
        rig.set_control(name, value, prev=prev)       # re-checks limits and max_step
        self._event(run, f"set {name} {prev:g} -> {value:g} {c.get('unit', '')}")
        deadline = time.monotonic() + READBACK_TIMEOUT_S
        while True:
            got, _ = rig.control_value(name)
            if got is not None and abs(got - value) <= 1e-6 * max(1.0, abs(value)) + 1e-3:
                return {"from": prev, "to": value, "readback": got}
            if time.monotonic() > deadline:
                raise RuntimeError(f"{name} reads {got!r}, not {value:g}, "
                                   f"{READBACK_TIMEOUT_S:g} s after setting it")
            self._sleep(1.0)

    def _do_settle(self, run: dict, st: dict) -> dict:
        rig = self.rig
        ids = (rig.config.get("settle") or {}).get("errors") or []
        if not ids:
            raise RuntimeError("experiment.json lists no settle signals")
        tol, hold, tmo = st["tol_k"], st["hold_s"], st["timeout_s"]
        t0 = time.monotonic()
        held_since = None
        worst = None
        while True:
            snap = rig.slow_snapshot()
            states = snap.get("states") or {}
            errs = []
            for sid in ids:
                s = states.get(sid) or {}
                v = s.get("value")
                if s.get("freshness") not in ("fresh", None) or not isinstance(v, (int, float)):
                    errs = None
                    break
                errs.append(abs(float(v)))
            now = time.monotonic()
            if errs is not None:
                worst = max(errs)
            if errs is not None and worst <= tol:
                held_since = held_since if held_since is not None else now
                if now - held_since >= hold:
                    return {"settled_after_s": round(now - t0, 1), "worst_error_k": worst}
            else:
                held_since = None
            if now - t0 >= tmo:
                msg = (f"not settled within {tmo:g} s (worst |error| "
                       f"{'unknown' if worst is None else f'{worst:.3f}'} K, need <= {tol:g})")
                if st.get("on_timeout") == "continue":
                    self._event(run, msg + "; continuing as the run list asks")
                    return {"settled": False, "worst_error_k": worst}
                raise RuntimeError(msg)
            self._sleep(2.0)


class _Aborted(Exception):
    pass


def _shot_digest(rec: dict) -> dict:
    """The few numbers per camera a run summary (and the AI) needs first."""
    cams = {}
    for role, c in (rec.get("cameras") or {}).items():
        d, s = c.get("diffuse") or {}, c.get("spot") or {}
        cams[role] = {
            "detected": d.get("detected") or s.get("detected"),
            "persisting": d.get("persisting") or s.get("persisting"),
            "diffuse": {k: d.get(k) for k in ("contrast", "t_rise", "t_peak",
                                              "t_decay_1e", "t_clear", "end_fraction")},
            "spot": {k: s.get(k) for k in ("contrast", "t_rise", "t_peak",
                                           "t_decay_1e", "t_clear", "end_fraction")},
            "files": c.get("files"),
            "recording": c.get("recording"),
        }
    sat = (rec.get("conditions_before") or {}).get("saturation") or {}
    return {"cameras": cams, "warnings": rec.get("warnings"),
            "timeline_s": rec.get("timeline_s"),
            "saturation_before": {k: sat.get(k) for k in (
                "p_mbar", "tsat_k", "min_superheat_k", "max_superheat_k", "spread_k",
                "min_ratio", "summary")}}
