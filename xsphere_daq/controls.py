"""The experiment's controls: one holder at a time (operator request, 2026-11-26).

The operator's words: "we need something equivalent to a controls button,
where only one person can have them at a time. For instance, once the sphere
was big I would have liked to take the controls and size the video, start the
recording, turn off the laser, then return the controls."

WHO HOLDS THEM
- ``ai`` (the default): the AI's scripts may drive the covered instruments,
  each still behind its own gates (AI access for bursts and the laser, ...).
- ``operator``: the operator pressed Controls. A write to a covered instrument
  from anything but the operator's browser is refused with 409. Reads stay
  open, and the AI may still send the stops in SAFE_SUFFIXES, so a drive it
  started is never left running.
Returning them (the operator's Return, or IDLE_S with no control action from
them while not locked) hands them straight back to the AI. The operator,
after the first real hold (2026-11-26 02:56): "if I gave back controls that
means resume." The AI documents what they did from the log and does not ask.
Scripts waiting in wait_for_ai() go on at once.

- ``returned`` (only with ``resume_on_return=False``, the first design): the
  AI's writes stay refused until the AI session has re-checked and called
  ``POST /controls/api/resume``.

The operator's own clicks always work, whoever holds the controls; the lock
only holds back the AI. Taking them is what tells the AI sessions.

WHO IS THE OPERATOR: a request with the operator key (``X-Operator-Key``,
experiment.py) or with the controls cookie, which the panel sets in the
operator's browser when they take the controls with the key. The cookie's
value is derived from the key, not the key, and stays valid across panel
restarts. Anything else is the AI's, whatever it says about itself.

WHAT IS COVERED: every POST/PUT/PATCH/DELETE under COVERED_PREFIXES: the
nebulizer, the laser current, the IR waveplate, the tip-tilt mirror (its
MDT693A and both generators), noise uploads to those generators, the focus stage, the chopper, the PicoScope,
the cameras (crop, fps, exposure, recordings), record-all acquisitions and the RGA200.
Not covered: slow control (on the Pi), the K-Cubes, analysis, notes and the
journal, snapshots saved for the record.

THE PROMPT TO THE AI SESSIONS: ``python -m xsphere_daq.controls watch``
prints one line per change of holder and per batch of the operator's control
actions while they hold them. The AI control session and the Scribe attach it
as a Monitor, so taking the controls wakes them.

LOG: ``<data root>/controls/<day>.jsonl``: changes of holder, the operator's
control actions (always, while recognized), the AI's refused writes and its
stops during a hold. Never written to C: (no data root, no log).

    GET  /controls/api/state            holder, since, note, lock, idle left
    POST /controls/api/take   {note}    operator: take them (sets the cookie)
    POST /controls/api/return {note}    operator: give them back
    POST /controls/api/lock   {on}      operator: no idle return while locked
    POST /controls/api/resume {note}    AI: drive again (only needed when
                                        returning does not resume by itself)
    GET  /controls/api/events?after=N&wait=S   long-poll for the watcher
    GET  /controls/api/wait?timeout=S          returns when the AI may drive
    GET  /controls/api/log?day=YYYY-MM-DD      that day's log entries
"""
# No `from __future__ import annotations`: FastAPI must see the real Request
# class in create_app's route signatures, which import it locally.
import argparse
import hashlib
import hmac
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from datetime import datetime
from typing import Callable, Optional, Tuple

IDLE_S = 30 * 60.0          # the operator's choice: back to the AI after 30 min idle
WARN_S = 5 * 60.0           # ... with a warning this long before
COOKIE = "xsphere_controls"
COALESCE_S = 3.0            # identical requests closer than this are counted, not logged

COVERED_PREFIXES = (
    "/experiment/api/burst",   # the nebulizer, through the bench
    "/rigol/",                 # the nebulizer's DG822 itself
    "/wfg/",                   # DG1022Z: CH1 = laser current on MOD IN, CH2 = tip-tilt Z
    "/laser/",                 # the older laser page (second DG822)
    "/laserpower/",            # the IR waveplate (KDC101 + PRM1-Z8)
    "/tiptilt/",               # the tip-tilt mirror ...
    "/piezo/",                 # ... its MDT693A
    "/rigol2/",                # ... and its X/Y DG822
    "/awgnoise/",              # noise uploads to the DG1022Z and the X/Y DG822
    "/lens/",                  # the focus stage
    "/chopper/",
    "/scope/",
    "/cameras/",               # crop, fps, exposure, recordings
    "/acquire/",               # record-all acquisitions
    "/rga/",                   # the SRS RGA200 (its stops end in /stop or -stop)
)
NOT_CONTROLS = ("/snapshot/save",)        # a still saved for the record changes nothing
SAFE_SUFFIXES = ("/stop", "-stop", "/unmodulate", "/siggen-off")

READ_METHODS = ("GET", "HEAD", "OPTIONS")


def classify(method: str, path: str) -> str:
    """"" (not a control), "control", or "safe" (a stop the AI may always send)."""
    if (method or "GET").upper() in READ_METHODS:
        return ""
    if not path.startswith(COVERED_PREFIXES):
        return ""
    if path.endswith(NOT_CONTROLS):
        return ""
    if path.endswith(SAFE_SUFFIXES):
        return "safe"
    return "control"


def data_dir() -> Optional[str]:
    """``<data root>/controls``, or None if the data root is not there (never C:)."""
    root = os.environ.get("XSPHERE_DATA_ROOT") or r"D:\xsphere-data"
    if not os.path.isdir(root):
        return None
    return os.path.join(root, "controls")


def token_for(key: str) -> str:
    """The controls cookie's value for an operator key: derived, never the key."""
    return hashlib.sha256(("xsphere-controls|" + (key or "")).encode("utf-8")).hexdigest()


def _hms(t: Optional[float]) -> str:
    return datetime.fromtimestamp(t).strftime("%H:%M:%S") if t else ""


class Refused(Exception):
    pass


class Controls:
    """Who holds the experiment's controls, and the record of what was done."""

    def __init__(self, is_operator: Optional[Callable[[str], bool]] = None,
                 token: Optional[str] = None, *, log_dir=data_dir,
                 idle_s: float = IDLE_S, warn_s: float = WARN_S,
                 clock: Callable[[], float] = time.time,
                 resume_on_return: bool = True):
        self._is_operator = is_operator
        self._token = token or ""
        self.resume_on_return = bool(resume_on_return)
        self._log_dir = log_dir() if callable(log_dir) else log_dir
        self.idle_s = float(idle_s)
        self.warn_s = float(warn_s)
        self._clock = clock
        self._cond = threading.Condition()
        self._events: deque = deque(maxlen=5000)
        self._seq = 0
        self._coalesce: dict = {}             # (by, method, path) -> [t_last, n, event]
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        now = clock()
        self.holder = "ai"
        self.since = now
        self.note = ""
        self.locked = False
        self.last_op = now
        self.warned = False
        self.returned_at = 0.0
        self.returned_how = ""
        with self._cond:
            self._load()

    # ------------------------------------------------------------ identity --
    def who(self, key: str = "", cookie: str = "") -> str:
        if key and self._is_operator is not None:
            try:
                if self._is_operator(key):
                    return "operator"
            except Exception:
                pass
        if cookie and self._token and hmac.compare_digest(cookie, self._token):
            return "operator"
        return "ai"

    @property
    def token(self) -> str:
        return self._token

    # ------------------------------------------------------------ decisions --
    def decide(self, who: str, kind: str) -> Tuple[bool, str]:
        """May this caller send this kind of covered write now?"""
        if who == "operator" or not kind:
            return True, ""
        with self._cond:
            self._tick_locked()
            holder = self.holder
            if holder == "ai" or kind == "safe":
                return True, ""
            return False, self._why_locked()

    def ai_gate(self) -> Tuple[bool, str]:
        """For in-process AI actions (the bench's bursts and run lists)."""
        return self.decide("ai", "control")

    def ai_may_write(self) -> bool:
        with self._cond:
            self._tick_locked()
            return self.holder == "ai"

    def _why_locked(self) -> str:
        if self.holder == "operator":
            note = f" ({self.note})" if self.note else ""
            return (f"the operator has the controls (since {_hms(self.since)}){note}: "
                    f"AI writes to the instruments are refused until they are returned. "
                    f"Reads, stops and notes stay open; wait with GET /controls/api/wait "
                    f"(xsphere_daq.controls.wait_for_ai).")
        how = " after 30 min idle" if self.returned_how == "idle" else ""
        return (f"the operator returned the controls at {_hms(self.returned_at)}{how}. "
                f"Look at what changed and ask them about it, then POST "
                f"/controls/api/resume before driving the instruments again.")

    # -------------------------------------------------------------- changes --
    def take(self, note: str = "") -> dict:
        with self._cond:
            now = self._clock()
            note = (note or "").strip()[:300]
            if self.holder == "operator":
                self.last_op, self.warned = now, False
                if note and note != self.note:
                    self.note = note
                    self._event("note", "operator", note=note)
                self._save()
                return self._state_locked()
            self.holder, self.since, self.note = "operator", now, note
            self.last_op, self.warned = now, False
            self.returned_at, self.returned_how = 0.0, ""
            self._event("take", "operator", note=note,
                        text=f"the operator took the controls at {_hms(now)}"
                             + (f": {note}" if note else ""))
            self._save()
            return self._state_locked()

    def give_back(self, how: str = "button", note: str = "") -> dict:
        with self._cond:
            return self._give_back_locked(how, note)

    def _give_back_locked(self, how: str, note: str = "") -> dict:
        if self.holder != "operator":
            return self._state_locked()
        now = self._clock()
        held = now - self.since
        back = self.resume_on_return
        self.holder, self.since = ("ai" if back else "returned"), now
        self.returned_at, self.returned_how = now, how
        self.locked, self.warned = False, False
        if back:
            self.note = ""
        why = ("after 30 min with no control action" if how == "idle"
               else "by the operator")
        then = ("they are the AI's again" if back
                else "the AI re-checks, then resumes")
        self._event("return", "operator" if how != "idle" else "panel",
                    how=how, note=(note or "").strip()[:300], held_s=round(held, 1),
                    to=self.holder,
                    text=f"the controls were returned {why} at {_hms(now)} "
                         f"(held {held / 60:.1f} min); {then}")
        self._save()
        return self._state_locked()

    def set_lock(self, on: bool) -> dict:
        with self._cond:
            if self.holder != "operator":
                raise Refused("only the controls' holder can lock them: take them first")
            on = bool(on)
            if on != self.locked:
                self.locked = on
                self.last_op, self.warned = self._clock(), False
                self._event("lock" if on else "unlock", "operator",
                            text=("the operator locked the controls: no return after "
                                  "30 min idle" if on else
                                  "the operator unlocked the controls: they return "
                                  "after 30 min idle"))
                self._save()
            return self._state_locked()

    def resume(self, note: str = "", by: str = "ai") -> dict:
        with self._cond:
            self._tick_locked()
            if self.holder == "operator":
                raise Refused(self._why_locked())
            if self.holder == "returned":
                now = self._clock()
                self.holder, self.since, self.note = "ai", now, ""
                self._event("resume", by, note=(note or "").strip()[:300],
                            text=f"the AI resumed the controls at {_hms(now)}")
                self._save()
            return self._state_locked()

    # --------------------------------------------------------------- record --
    def record(self, who: str, method: str, path: str, query: str = "",
               body: bytes = b"", status: int = 0, kind: str = "control",
               refused: bool = False) -> None:
        """A covered write went through (or was refused). Kept when it matters:
        the operator's actions, and the AI's refusals and stops during a hold."""
        with self._cond:
            if who == "operator":
                if self.holder == "operator":
                    self.last_op, self.warned = self._clock(), False
                what = "action"
            elif refused:
                what = "refused"
            elif self.holder != "ai":
                what = "ai-stop"
            else:
                return
            key = (who, method, path, what)
            now = self._clock()
            c = self._coalesce.get(key)
            if c is not None and now - c[0] < COALESCE_S:
                c[0] = now
                c[1] += 1
                c[2]["repeats"] = c[1]
                return
            text = body.decode("utf-8", "replace") if body else ""
            if len(text) > 300:
                text = text[:300] + "..."
            ev = self._event(what, who, method=method, path=path,
                             query=query[:300] if query else "", body=text,
                             status=status, holder=self.holder)
            self._coalesce[key] = [now, 0, ev]

    # ----------------------------------------------------------------- tick --
    def _tick_locked(self) -> None:
        now = self._clock()
        if self.holder == "operator" and not self.locked:
            idle = now - self.last_op
            if idle >= self.idle_s:
                self._give_back_locked("idle")
            elif idle >= self.idle_s - self.warn_s and not self.warned:
                self.warned = True
                left = (self.idle_s - idle) / 60.0
                self._event("warning", "panel",
                            text=f"no control action from the operator for "
                                 f"{idle / 60:.0f} min: the controls return to the AI in "
                                 f"{left:.0f} min unless they act or lock them")
        for key, c in list(self._coalesce.items()):
            if now - c[0] >= COALESCE_S:
                if c[1]:
                    self._write({"t": c[0], "kind": "repeat", "by": key[0],
                                 "method": key[1], "path": key[2], "of": key[3],
                                 "n": c[1]})
                del self._coalesce[key]

    def tick(self) -> None:
        with self._cond:
            self._tick_locked()

    def start(self, every_s: float = 1.0) -> None:
        if self._thread is not None:
            return
        self._stop.clear()

        def run():
            while not self._stop.wait(every_s):
                try:
                    self.tick()
                except Exception:
                    pass
        self._thread = threading.Thread(target=run, name="controls", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=2.0)
        with self._cond:
            for key, c in list(self._coalesce.items()):
                if c[1]:
                    self._write({"t": c[0], "kind": "repeat", "by": key[0],
                                 "method": key[1], "path": key[2], "of": key[3],
                                 "n": c[1]})
            self._coalesce.clear()

    # ---------------------------------------------------------------- state --
    def state(self, who: Optional[str] = None) -> dict:
        with self._cond:
            self._tick_locked()
            s = self._state_locked()
        if who is not None:
            s["you"] = who
        return s

    def _state_locked(self) -> dict:
        now = self._clock()
        s = {"holder": self.holder, "since": self.since, "since_text": _hms(self.since),
             "note": self.note, "locked": self.locked, "idle_s": self.idle_s,
             "ai_may_write": self.holder == "ai", "seq": self._seq,
             "returned_at": self.returned_at or None,
             "returned_how": self.returned_how or None,
             "idle_left_s": None, "last_operator_action": None}
        if self.holder == "operator":
            s["last_operator_action"] = self.last_op
            if not self.locked:
                s["idle_left_s"] = round(max(0.0, self.idle_s - (now - self.last_op)), 1)
        if self.holder != "ai":
            s["why"] = self._why_locked()
        return s

    def events(self, after: int = 0, wait: float = 0.0) -> dict:
        deadline = time.monotonic() + max(0.0, min(float(wait), 60.0))
        with self._cond:
            while True:
                self._tick_locked()
                out = [dict(e) for e in self._events if e["seq"] > after]
                left = deadline - time.monotonic()
                if out or left <= 0:
                    return {"events": out, "last": self._seq,
                            "state": self._state_locked()}
                self._cond.wait(min(left, 1.0))

    def wait_ai(self, timeout: float) -> bool:
        deadline = time.monotonic() + max(0.0, min(float(timeout), 60.0))
        with self._cond:
            while True:
                self._tick_locked()
                if self.holder == "ai":
                    return True
                left = deadline - time.monotonic()
                if left <= 0:
                    return False
                self._cond.wait(min(left, 1.0))

    # ------------------------------------------------------------- plumbing --
    def _event(self, kind: str, by: str, **fields) -> dict:
        self._seq += 1
        ev = {"seq": self._seq, "t": self._clock(), "kind": kind, "by": by}
        ev.update({k: v for k, v in fields.items() if v not in (None, "")})
        self._events.append(ev)
        self._write(ev)
        self._cond.notify_all()
        return ev

    def _write(self, entry: dict) -> None:
        if not self._log_dir:
            return
        try:
            os.makedirs(self._log_dir, exist_ok=True)
            day = datetime.fromtimestamp(entry.get("t") or self._clock()).strftime("%Y-%m-%d")
            line = dict(entry)
            line["time"] = datetime.fromtimestamp(line["t"]).isoformat(timespec="milliseconds")
            with open(os.path.join(self._log_dir, day + ".jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
        except OSError:
            pass

    def _state_file(self) -> Optional[str]:
        return os.path.join(self._log_dir, "state.json") if self._log_dir else None

    def _save(self) -> None:
        p = self._state_file()
        if not p:
            return
        try:
            os.makedirs(self._log_dir, exist_ok=True)
            tmp = p + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"holder": self.holder, "since": self.since, "note": self.note,
                           "locked": self.locked, "last_op": self.last_op,
                           "returned_at": self.returned_at,
                           "returned_how": self.returned_how}, f)
            os.replace(tmp, p)
        except OSError:
            pass

    def _load(self) -> None:
        """A panel restart keeps who holds the controls (the operator may be
        mid-procedure). The idle clock restarts from the load."""
        p = self._state_file()
        if not p or not os.path.isfile(p):
            return
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            return
        if d.get("holder") not in ("ai", "operator", "returned"):
            return
        now = self._clock()
        self.holder = d["holder"]
        if self.holder == "returned" and self.resume_on_return:
            self.holder = "ai"                # saved under the first design
        self.since = float(d.get("since") or now)
        self.note = str(d.get("note") or "")
        self.locked = bool(d.get("locked")) and self.holder == "operator"
        self.last_op = now
        self.returned_at = float(d.get("returned_at") or 0.0)
        self.returned_how = str(d.get("returned_how") or "")
        if self.holder == "operator":
            self._event("restart", "panel",
                        text="the panel restarted; the operator still holds the controls")
        elif self.holder == "returned":
            self._event("restart", "panel",
                        text="the panel restarted; the controls are still returned, "
                             "waiting for the AI to re-check")


# ------------------------------------------------------------------ ASGI ----
def _cookie(header: str, name: str) -> str:
    for part in (header or "").split(";"):
        k, _, v = part.strip().partition("=")
        if k == name:
            return v.strip().strip('"')
    return ""


class ControlsMiddleware:
    """Pure ASGI, so camera streams and every read pass straight through."""

    def __init__(self, app, controls: Controls):
        self.app = app
        self.controls = controls

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            return await self.app(scope, receive, send)
        method = scope.get("method", "GET")
        path = scope.get("path", "")
        kind = classify(method, path)
        if not kind:
            return await self.app(scope, receive, send)
        hdrs = {}
        for k, v in scope.get("headers") or []:
            hdrs[k.decode("latin-1").lower()] = v.decode("latin-1")
        who = self.controls.who(hdrs.get("x-operator-key", ""),
                                _cookie(hdrs.get("cookie", ""), COOKIE))
        msgs, body = [], b""
        while True:
            m = await receive()
            msgs.append(m)
            if m.get("type") != "http.request":
                break
            body += m.get("body", b"")
            if not m.get("more_body"):
                break
        query = (scope.get("query_string") or b"").decode("latin-1")
        ok, why = self.controls.decide(who, kind)
        if not ok:
            self.controls.record(who, method, path, query, body, 409, kind, refused=True)
            payload = json.dumps({"detail": why, "controls": self.controls.state()}).encode()
            await send({"type": "http.response.start", "status": 409,
                        "headers": [(b"content-type", b"application/json"),
                                    (b"content-length", str(len(payload)).encode())]})
            await send({"type": "http.response.body", "body": payload})
            return
        pending = list(msgs)

        async def replay():
            if pending:
                return pending.pop(0)
            return await receive()

        status = {"code": 0}

        async def send_and_note(m):
            if m.get("type") == "http.response.start":
                status["code"] = m.get("status", 0)
            await send(m)

        try:
            await self.app(scope, replay, send_and_note)
        finally:
            try:
                self.controls.record(who, method, path, query, body, status["code"], kind)
            except Exception:
                pass


# ------------------------------------------------------------------- app ----
def create_app(controls: Controls):
    from fastapi import Body, FastAPI, Header, HTTPException, Request
    from fastapi.responses import JSONResponse

    app = FastAPI(title="Controls")
    app.state.controls = controls

    def _who(request: Request) -> str:
        return controls.who(request.headers.get("x-operator-key", ""),
                            request.cookies.get(COOKIE, ""))

    def _need_operator(request: Request) -> None:
        if _who(request) != "operator":
            raise HTTPException(401, "the controls are the operator's to take, return "
                                     "or lock: this takes the operator key")

    @app.get("/api/state")
    def state(request: Request):
        return controls.state(who=_who(request))

    @app.post("/api/take")
    def take(request: Request, body: dict = Body(default_factory=dict)):
        _need_operator(request)
        s = controls.take(str(body.get("note") or ""))
        s["you"] = "operator"
        r = JSONResponse(s)
        if controls.token:
            r.set_cookie(COOKIE, controls.token, max_age=400 * 86400, path="/",
                         httponly=True, samesite="strict")
        return r

    @app.post("/api/return")
    def give_back(request: Request, body: dict = Body(default_factory=dict)):
        _need_operator(request)
        s = controls.give_back("button", str(body.get("note") or ""))
        s["you"] = "operator"
        return s

    @app.post("/api/lock")
    def lock(request: Request, body: dict = Body(default_factory=dict)):
        _need_operator(request)
        try:
            s = controls.set_lock(bool(body.get("on", True)))
        except Refused as exc:
            raise HTTPException(409, str(exc))
        s["you"] = "operator"
        return s

    @app.post("/api/resume")
    def resume(request: Request, body: dict = Body(default_factory=dict)):
        who = _who(request)
        try:
            s = controls.resume(str(body.get("note") or ""),
                                by="operator" if who == "operator" else "ai")
        except Refused as exc:
            raise HTTPException(409, str(exc))
        s["you"] = who
        return s

    @app.get("/api/events")
    def events(after: int = 0, wait: float = 0.0):
        return controls.events(after, wait)

    @app.get("/api/wait")
    def wait(timeout: float = 30.0):
        ok = controls.wait_ai(timeout)
        return {"ai_may_write": ok, "state": controls.state()}

    @app.get("/api/log")
    def log(day: str = ""):
        d = controls._log_dir
        day = day or datetime.now().strftime("%Y-%m-%d")
        if not d or len(day) != 10:
            return {"day": day, "entries": []}
        p = os.path.join(d, os.path.basename(day) + ".jsonl")
        out = []
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                for line in f:
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        pass
        return {"day": day, "entries": out}

    return app


# --------------------------------------------------------------- clients ----
BASE = os.environ.get("XSPHERE_PANEL", "http://127.0.0.1:8000")


def _get(url: str, timeout: float) -> Tuple[int, dict]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read().decode("utf-8") or "{}")
        except ValueError:
            return exc.code, {}


def wait_for_ai(base: str = BASE, timeout: float = 3600.0,
                on_wait: Optional[Callable[[dict], None]] = None) -> bool:
    """Block until the AI may drive the instruments again; False on timeout.

    A panel without the controls lock (404) counts as free. Call on_wait(state)
    once when it has to wait, e.g. to stop a loop's own timers."""
    deadline = time.monotonic() + timeout
    told = False
    while True:
        left = deadline - time.monotonic()
        if left <= 0:
            return False
        try:
            code, j = _get(f"{base}/controls/api/wait?timeout={min(left, 30):.0f}",
                           timeout=min(left, 30) + 10)
        except (OSError, ValueError):
            time.sleep(min(5.0, max(0.0, left)))
            continue
        if code == 404:
            return True
        if j.get("ai_may_write"):
            return True
        if not told and on_wait is not None:
            told = True
            try:
                on_wait(j.get("state") or {})
            except Exception:
                pass


def is_controls_refusal(status: int, payload) -> bool:
    """True for the lock's 409 (not an instrument's own 409)."""
    return status == 409 and isinstance(payload, dict) and "controls" in payload


def _line(ev: dict) -> str:
    t = _hms(ev.get("t"))
    k = ev.get("kind")
    if k in ("take", "return", "resume", "lock", "unlock", "warning", "restart", "note"):
        head = {"take": "CONTROLS TAKEN", "return": "CONTROLS RETURNED",
                "resume": "AI RESUMED", "lock": "CONTROLS LOCKED",
                "unlock": "CONTROLS UNLOCKED", "warning": "CONTROLS IDLE",
                "restart": "PANEL RESTARTED", "note": "OPERATOR NOTE"}[k]
        text = ev.get("text") or ev.get("note") or ""
        tail = ""
        if k == "take":
            tail = (" -> they are acting with intention: document what they do and "
                    "ask them about it. AI writes are refused until they return them.")
        elif k == "return" and ev.get("to") == "returned":
            tail = (" -> look at what changed, ask the operator, then POST "
                    "/controls/api/resume.")
        elif k == "return":
            tail = (" -> the AI may drive again (no need to ask); document what they "
                    "did from the log (GET /controls/api/log).")
        return f"{t} {head}: {text}{tail}"
    req = f"{ev.get('method', '')} {ev.get('path', '')}"
    if ev.get("query"):
        req += "?" + ev["query"]
    if ev.get("body"):
        req += " " + ev["body"]
    rep = f" (x{ev['repeats'] + 1})" if ev.get("repeats") else ""
    who = {"action": "operator", "refused": "AI refused", "ai-stop": "AI stop"}.get(k, k)
    return f"{t} {who}: {req} -> {ev.get('status', '')}{rep}"


def watch(base: str = BASE, everything: bool = False, batch_s: float = 5.0,
          out=sys.stdout) -> None:
    """Print one line per change of holder, and the operator's control actions
    (batched every batch_s) while they hold the controls. For a Monitor."""
    def emit(s: str) -> None:
        out.write(s + "\n")
        out.flush()

    after, down = None, False
    pending: list = []
    first_at = 0.0

    def flush() -> None:
        nonlocal pending
        if not pending:
            return
        line = _line(pending[0])
        if len(pending) > 1:
            rest = "; ".join(f"{e.get('method', '')} {e.get('path', '')}"
                             for e in pending[1:6])
            line += f" (+{len(pending) - 1} more: {rest}"
            line += " ...)" if len(pending) > 6 else ")"
        emit(line)
        pending = []

    while True:
        try:
            if after is None:
                # First pass, or after an outage: a restarted panel numbers its
                # events from 1 again, so start from its current state.
                code, j = _get(f"{base}/controls/api/state", timeout=10)
                if code == 404:
                    raise OSError("this panel has no controls lock yet (it needs a restart)")
                after, holder = j.get("seq", 0), j.get("holder")
                note = f" ({j['note']})" if j.get("note") else ""
                emit(f"{datetime.now():%H:%M:%S} {'panel back; ' if down else ''}"
                     f"controls: {holder}{note}"
                     + (f" since {j.get('since_text')}" if holder != "ai" else ""))
                down = False
            wait = max(1.0, batch_s - (time.monotonic() - first_at)) if pending else 25.0
            code, j = _get(f"{base}/controls/api/events?after={after}&wait={wait:.0f}",
                           timeout=wait + 15)
            for ev in j.get("events") or []:
                after = max(after, ev["seq"])
                k = ev.get("kind")
                if k in ("action", "refused", "ai-stop"):
                    if everything or (k != "refused" and ev.get("holder") != "ai"):
                        if not pending:
                            first_at = time.monotonic()
                        pending.append(ev)
                    continue
                flush()                       # actions before a change go first
                emit(_line(ev))
            if pending and (time.monotonic() - first_at >= batch_s or len(pending) > 20):
                flush()
        except (OSError, ValueError) as exc:
            flush()
            if not down:
                emit(f"{datetime.now():%H:%M:%S} panel unreachable ({exc}); retrying")
                down = True
            after = None
            time.sleep(5)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.controls",
                                 description="Who holds the experiment's controls.")
    ap.add_argument("--url", default=BASE, help="the panel (default %(default)s)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("watch", help="print changes of holder and the operator's actions")
    w.add_argument("--all", action="store_true",
                   help="also every refusal and actions while the AI holds them")
    sub.add_parser("state", help="print the state once")
    wt = sub.add_parser("wait", help="block until the AI may drive the instruments")
    wt.add_argument("--timeout", type=float, default=3600.0)
    r = sub.add_parser("resume", help="the AI: drive again after re-checking")
    r.add_argument("--note", default="")
    a = ap.parse_args(argv)
    base = a.url.rstrip("/")
    if a.cmd == "watch":
        try:
            watch(base, everything=a.all)
        except KeyboardInterrupt:
            pass
        return 0
    if a.cmd == "state":
        code, j = _get(f"{base}/controls/api/state", timeout=10)
        print(json.dumps(j, indent=1))
        return 0 if code == 200 else 1
    if a.cmd == "wait":
        ok = wait_for_ai(base, a.timeout,
                         on_wait=lambda s: print(f"waiting: {s.get('why', '')}", flush=True))
        print("the AI may drive" if ok else "timed out")
        return 0 if ok else 1
    if a.cmd == "resume":
        req = urllib.request.Request(f"{base}/controls/api/resume", method="POST",
                                     data=json.dumps({"note": a.note}).encode(),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                print(json.dumps(json.loads(resp.read().decode()), indent=1))
                return 0
        except urllib.error.HTTPError as exc:
            print(exc.code, exc.read().decode("utf-8", "replace"))
            return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
