"""Instrument On / Instrument Off (operator request, 2026-12-20).

Lucas: "I would like a 'Instrument On' mode, and in this mode there are a
variety of features turned on, including indefinite AI control, and I want
there to be an 'Instrument Off' mode, where none of these features are
available. To turn the instrument on you must log in." And: "The types of
controls allowable by the AI should be something that we click on with a tick
box ... for both the daq and slow control machine ... so we can whitelist
controls ahead of time."

His choices that day (AskUserQuestion): status by email only for now; every
account takes the operator key; signed-in people drive by hand whether the
instrument is on or off (signing in replaces the operator key for people; not
signed in = look only); the instrument stays on across panel restarts, until
someone turns it off or the last signed-in person signs out.

WHAT ON MEANS
- The AI may use exactly the DAQ controls ticked on the Instrument page, with
  no expiry. Each still has its own limits: the nebulizer's bench limits
  (longest burst, gap, and 10 % of any 24 h nebulizing), the laser's rails,
  the controls lock (the operator can always take the controls).
- Slow control (the Pi's aicontrol service) gives the AI the slow-control
  groups ticked here, inside the Pi's own limits ("rails"), once it has been
  updated to read the signed grant below (docs/instrument.md has the contract
  and the prompt for that session).
- Every signed-in person gets a status email when it is turned on, every 12 h
  while it stays on, and when it is turned off.

WHAT OFF MEANS: the AI may change nothing on the DAQ (stops always pass, so a
drive it started is never left running) and slow control gives it nothing.
Turning it off moves no hardware. Signed-in people still drive by hand.

WHO MAY DO WHAT
- Turn on: a signed-in person (a named person who gets the emails).
- Turn off, change the ticks, sign someone out: a signed-in person, or the
  operator key.
- Make an account: the operator key, every time.
- The AI: nothing here except read.

THE SIGNED GRANT (for the Pi): ``GET /instrument/api/grant`` returns the state
as JSON with ``sig`` = HMAC-SHA256 over the canonical JSON of everything else
(sorted keys, no spaces), keyed with the shared secret in ``instrument.secret``
beside the accounts. The Pi trusts a grant only with a good signature, an
``issued_ts`` within ``valid_s`` of its own clock, and a ``seq`` no older than
the last it accepted. ``/instrument/handoff?to=<Pi URL>`` signs a person in on
the Pi with a short-lived token signed the same way.

LOG: ``<data root>/instrument/<day>.jsonl``: turning on and off, tick changes,
sign-ups, sign-ins and sign-outs, emails sent or failed, and the AI's refused
writes (repeats counted). Never written to C: (no data root, no log).
"""
# No `from __future__ import annotations`: FastAPI must see the real Request
# class in create_app's route signatures, which import it locally.
import base64
import hashlib
import hmac
import json
import os
import secrets
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Tuple

from . import accounts as accountsmod
from . import notify as notifymod

STATE_FILE = "instrument.json"
SECRET_FILE = "instrument.secret"
GRANT_VALID_S = 60.0          # a grant older than this (by the Pi's clock) is not trusted
HANDOFF_VALID_S = 120.0       # a sign-in hand-off token lives this long
STATUS_RETRY_S = 10 * 60.0    # a failed status email is tried again after this
TICK_S = 30.0
COALESCE_S = 10.0             # repeated identical AI refusals closer than this are counted
NEB_WINDOW_S = 24 * 3600.0    # the nebulizing budget is a share of any 24 h
OPERATOR_ONLY = "__people__"  # a write only a signed-in person (or the key) may make

# The tick boxes for the DAQ. ``default``: what a fresh install offers ticked,
# matching how the AI worked before this page (the 11-27 working agreement:
# bursts and the laser yes; ask before moving the mirror, waveplate or lens).
DAQ_GROUPS: List[dict] = [
    {"key": "nebulizer", "label": "Nebulizer bursts", "default": True,
     "what": "DG822 CH1 through the bench, within its limits: longest burst, gap "
             "between bursts, and 10 % of any 24 h nebulizing"},
    {"key": "laser", "label": "Laser current", "default": True,
     "what": "the laser's current on MOD IN (DG1022Z CH1, /wfg laser; the older "
             "/laser page), inside the laser's rails"},
    {"key": "waveplate", "label": "IR waveplate", "default": False,
     "what": "turning the KDC101 waveplate (/laserpower); homing sweeps full IR power"},
    {"key": "tiptilt", "label": "Tip-tilt mirror", "default": False,
     "what": "MDT693A levels and the X/Y/Z drives (/tiptilt, /piezo, /rigol2, DG1022Z CH2)"},
    {"key": "awgnoise", "label": "AWG noise uploads", "default": True,
     "what": "band-limited noise to the generators (/awgnoise); the target's own box "
             "(tip-tilt or laser) must be ticked too"},
    {"key": "lens", "label": "Focus stage", "default": False,
     "what": "the lens Z steppers (/lens)"},
    {"key": "chopper", "label": "Chopper", "default": True,
     "what": "the MC2000B blade and its reference (/chopper)"},
    {"key": "scope", "label": "PicoScope", "default": True,
     "what": "captures and settings (/scope)"},
    {"key": "cameras", "label": "Cameras and recordings", "default": True,
     "what": "crop, fps, gain, exposure, recordings and record-all (/cameras, /acquire)"},
    # Lucas 2026-12-20: the AI may only scan with the RGA; unticked on a fresh install.
    {"key": "rga", "label": "RGA scans", "default": False,
     "what": "the SRS RGA200 (/rga): analog and histogram scans, trends, single masses, "
             "leak checks (with the filament already on), mass lock, zero (CA), scan "
             "range and speed (MI MF SA NF), TP? and IN0. Never the filament, "
             "multiplier, degas, ionizer, storage, tuning or the terminal"},
]

# The slow-control boxes until the Pi publishes its own list
# (GET <aicontrol>/api/v1/instrument/groups). Keys are aicontrol's groups.
SLOW_GROUPS: List[dict] = [
    {"key": "heaters", "label": "Heaters", "default": True,
     "what": "PID setpoints and the heater supply, inside the Pi's limits"},
    {"key": "ln2", "label": "LN2 valves", "default": True,
     "what": "the LN2 fill valves (XV3 and the others), inside the Pi's limits"},
    {"key": "pneumatic", "label": "Pneumatic gas valves", "default": False,
     "what": "the ballast, pump and bottle valves"},
    {"key": "turbo", "label": "Turbo pumps", "default": False,
     "what": "turbo start, stop and mode (needs the slow-control update)"},
]

# POSTs under covered prefixes that only compute and change nothing.
NOT_GATED = ("/wfg/api/preview", "/awgnoise/api/build")
# The RGA's controls only a signed-in person may use (Lucas 2026-12-20): the AI
# scans; the filament, multiplier, degas, ionizer settings, CL, IN1/IN2, TP0/TP1,
# stored parameters, tuning, the terminal and Release are people's. Their stops
# end in -stop or /stop and pass (SAFE_SUFFIXES).
RGA_PEOPLE_ONLY = tuple("/rga/api/" + p for p in (
    "release", "filament", "ionizer", "cdem", "degas", "electrometer", "init", "total-flag",
    "storage", "tuning", "terminal"))
# Stops and offs always pass: a guard that stops you turning a thing off is not a guard.
SAFE_SUFFIXES = ("/stop", "-stop", "/unmodulate", "/siggen-off", "/api/laser/off", "/api/off")
READ_METHODS = ("GET", "HEAD", "OPTIONS")
AISLOW_URL = os.environ.get("XSPHERE_AICONTROL", "http://xbox-pi:8089")
HANDOFF_TO = ("http://xbox-pi:8088/", "http://192.168.8.116:8088/",
              "http://xbox-pi:8089/", "http://192.168.8.116:8089/")


def default_folder() -> str:
    return os.environ.get("XSPHERE_ACCOUNTS_DIR") or os.path.join(
        os.path.expanduser("~"), ".xsphere")


def data_dir() -> Optional[str]:
    """``<data root>/instrument``, or None when the data drive is not there."""
    root = os.environ.get("XSPHERE_DATA_ROOT") or r"D:\xsphere-data"
    if not os.path.isdir(root):
        return None
    return os.path.join(root, "instrument")


def utc_iso(t: Optional[float]) -> Optional[str]:
    if not t:
        return None
    return datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode("ascii")


def sign(obj: dict, secret: bytes) -> str:
    return hmac.new(secret, canonical(obj), hashlib.sha256).hexdigest()


def verify(grant: dict, secret: bytes) -> bool:
    """For tests and for the Pi's reference implementation."""
    body = {k: v for k, v in grant.items() if k != "sig"}
    return hmac.compare_digest(sign(body, secret), str(grant.get("sig", "")))


def load_secret(path: str) -> bytes:
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as fh:
            s = fh.read().strip()
        if len(s) >= 32:
            return s.encode("ascii")
        raise RuntimeError(f"{path} holds too short a secret; delete it to make a new one "
                           f"(and copy the new one to the Pi)")
    s = secrets.token_hex(32)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(s + "\n")
    return s.encode("ascii")


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")


def _json_body(body: bytes) -> dict:
    try:
        d = json.loads(body or b"{}")
        return d if isinstance(d, dict) else {}
    except ValueError:
        return {}


def groups_for(method: str, path: str, body: bytes = b"") -> List[str]:
    """The tick boxes a write needs, all of them; [] = not gated."""
    if (method or "GET").upper() in READ_METHODS or path.startswith(NOT_GATED):
        return []
    if path.startswith("/slow/api/set"):
        return [OPERATOR_ONLY]
    if path.endswith(SAFE_SUFFIXES):
        return []
    if path.startswith(("/experiment/api/burst", "/rigol/")):
        return ["nebulizer"]
    if path.startswith("/wfg/api/laser/") or path.startswith("/laser/"):
        return ["laser"]
    if path.startswith("/wfg/"):
        try:
            ch = int(_json_body(body).get("channel"))
        except (TypeError, ValueError):
            ch = 0
        return ["laser"] if ch == 1 else ["tiptilt"] if ch == 2 else ["laser", "tiptilt"]
    if path.startswith("/laserpower/"):
        return ["waveplate"]
    if path.startswith(("/tiptilt/", "/piezo/", "/rigol2/")):
        return ["tiptilt"]
    if path.startswith("/awgnoise/"):
        if path.startswith("/awgnoise/api/laser"):
            return ["awgnoise", "laser"]
        tgt = str(_json_body(body).get("target") or "")
        if tgt == "dg1022z:1":
            return ["awgnoise", "laser"]
        return ["awgnoise", "tiptilt"]
    if path.startswith("/lens/"):
        return ["lens"]
    if path.startswith("/chopper/"):
        return ["chopper"]
    if path.startswith("/rga/"):
        return [OPERATOR_ONLY] if path.startswith(RGA_PEOPLE_ONLY) else ["rga"]
    if path.startswith("/scope/"):
        return ["scope"]
    if path.startswith(("/cameras/", "/acquire/")):
        return ["cameras"]
    return []


class Instrument:
    """On or off, the tick boxes, the status emails, the signed grant."""

    def __init__(self, folder: str, accounts: "accountsmod.Accounts", *,
                 log_dir=data_dir, mailer: Optional["notifymod.Mailer"] = None,
                 clock: Callable[[], float] = time.time,
                 slow_groups_source: Optional[Callable[[], Optional[List[dict]]]] = None,
                 slow_view_source: Optional[Callable[[], dict]] = None):
        self.folder = folder
        self.accounts = accounts
        self.mailer = mailer or notifymod.Mailer(folder)
        self._clock = clock
        self._log_dir = log_dir() if callable(log_dir) else log_dir
        self._lock = threading.RLock()
        self._cond = threading.Condition(self._lock)
        self._events: deque = deque(maxlen=2000)
        self._seq_ev = 0
        self._coalesce: Dict[tuple, list] = {}
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._sending = threading.Lock()
        self.secret = load_secret(os.path.join(folder, SECRET_FILE))
        self.slow_groups_source = slow_groups_source
        self.slow_view_source = slow_view_source
        self._slow_groups_cache: Tuple[float, Optional[List[dict]]] = (0.0, None)
        # What the status email adds beyond the instrument: set by the panel.
        self.conditions: Optional[Callable[[], dict]] = None
        self.report_extra: Optional[Callable[[], dict]] = None
        self.last_mail: dict = {}
        self.last_ai: Optional[dict] = None           # the last AI write let through
        self._path = os.path.join(folder, STATE_FILE)
        self._s = self._load()
        accounts.on_last_sign_out = self._last_sign_out

    # ------------------------------------------------------------- storage --
    def _defaults(self) -> dict:
        return {"on": False, "since": None, "by": None, "seq": 0, "last_status": None,
                "changed": None, "changed_by": "", "off_reason": "",
                "permissions": {"daq": {g["key"]: g["default"] for g in DAQ_GROUPS},
                                "slow": {g["key"]: g["default"] for g in SLOW_GROUPS}}}

    def _load(self) -> dict:
        s = self._defaults()
        try:
            with open(self._path, encoding="utf-8") as fh:
                saved = json.load(fh)
            for k in s:
                if k in saved:
                    s[k] = saved[k]
            for side, groups in (("daq", DAQ_GROUPS), ("slow", SLOW_GROUPS)):
                p = dict(saved.get("permissions", {}).get(side) or {})
                for g in groups:
                    p.setdefault(g["key"], False)      # a new box starts unticked
                s["permissions"][side] = p
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            # Unreadable: come up OFF (the safe side) and keep the file for a person.
            print(f"[instrument] {self._path} unreadable ({exc}); starting OFF", flush=True)
            s["off_reason"] = f"state file unreadable: {exc}"
        # On across restarts only while someone is still signed in.
        if s["on"] and not self.accounts.anyone_signed_in():
            s["on"], s["off_reason"] = False, "nobody was signed in when the panel started"
        return s

    def _save(self) -> None:
        os.makedirs(self.folder, exist_ok=True)
        tmp = self._path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self._s, fh, indent=1)
        os.replace(tmp, self._path)

    # --------------------------------------------------------------- state --
    @property
    def on(self) -> bool:
        with self._lock:
            return bool(self._s["on"])

    def slow_groups(self) -> List[dict]:
        """The Pi's own list of AI groups when it publishes one, else ours."""
        now = self._clock()
        t, cached = self._slow_groups_cache
        if self.slow_groups_source is not None and now - t > 60.0:
            try:
                cached = self.slow_groups_source()
            except Exception:
                cached = None
            self._slow_groups_cache = (now, cached)
        if cached:
            known = {g["key"]: g for g in SLOW_GROUPS}
            out = []
            for g in cached:
                k = str(g.get("key") or "")
                if k:
                    out.append({"key": k, "label": g.get("label") or known.get(k, {}).get("label", k),
                                "what": g.get("what") or known.get(k, {}).get("what", ""),
                                "default": False, "from_pi": True})
            return out
        return [dict(g, from_pi=False) for g in SLOW_GROUPS]

    def state(self, private: bool = False) -> dict:
        with self._lock:
            s = json.loads(json.dumps(self._s))
        out = {"on": s["on"], "since": s["since"], "since_utc": utc_iso(s["since"]),
               "by": ({"name": s["by"]["name"]} if s.get("by") else None),
               "seq": s["seq"], "permissions": s["permissions"],
               "changed": s["changed"], "changed_by": s["changed_by"],
               "off_reason": s["off_reason"],
               "daq_groups": DAQ_GROUPS, "slow_groups": self.slow_groups(),
               "signed_in": [{"id": a["id"], "name": a["name"]}
                             for a in self.accounts.signed_in()],
               "accounts": self.accounts.count(),
               "email": self.mailer.status(),
               "last_status": s["last_status"],
               "next_status": self._next_due(s) if s["on"] else None,
               "last_mail": dict(self.last_mail)}
        if not private:
            out["email"] = {"configured": out["email"]["configured"],
                            "why": out["email"].get("why", "")}
        return out

    def _next_due(self, s: dict) -> Optional[float]:
        base = s.get("last_status") or s.get("since")
        if not base:
            return None
        return base + self.mailer.every_hours() * 3600.0

    def ai_may(self, group: str) -> Tuple[bool, str]:
        """May the AI use this DAQ tick box now?"""
        with self._lock:
            if not self._s["on"]:
                return False, ("the instrument is OFF: the AI may change nothing. A signed-in "
                               "person turns it on on the Instrument page (/instrument/)")
            if not self._s["permissions"]["daq"].get(group):
                label = next((g["label"] for g in DAQ_GROUPS if g["key"] == group), group)
                return False, (f"{label} is not ticked for the AI on the Instrument page "
                               f"(/instrument/): ask a signed-in person to tick it")
            return True, ""

    def gate(self, method: str, path: str, body: bytes = b"") -> Tuple[bool, str, List[str]]:
        """For a write from anyone who is not a signed-in person or the key."""
        need = groups_for(method, path, body)
        if not need:
            return True, "", []
        if OPERATOR_ONLY in need and path.startswith("/rga/"):
            return False, ("this RGA control is for signed-in people (the filament, "
                           "multiplier, degas, ionizer, stored parameters, tuning, the "
                           "terminal, release); the AI may run scans and leak checks with "
                           "the RGA box ticked on the Instrument page"), need
        if OPERATOR_ONLY in need:
            return False, ("slow-control writes from the dashboard are for signed-in people; "
                           "the AI drives slow control through the Pi's aicontrol service, "
                           "inside its limits"), need
        for g in need:
            ok, why = self.ai_may(g)
            if not ok:
                return False, why, need
        return True, "", need

    # ------------------------------------------------------------- actions --
    def turn_on(self, person: dict, permissions: Optional[dict] = None) -> dict:
        if not person:
            raise PermissionError("turning the instrument on takes a signed-in person")
        with self._lock:
            if permissions:
                self._set_permissions_locked(permissions)
            was = self._s["on"]
            now = round(self._clock(), 1)
            if not was:
                self._s.update(on=True, since=now, by={"id": person["id"], "name": person["name"]},
                               last_status=now, off_reason="")
            self._s["seq"] += 1
            self._s.update(changed=now, changed_by=person["name"])
            self._save()
            self._event("on" if not was else "on-again", person["name"],
                        permissions=self._s["permissions"])
        if not was:
            self._mail_async("ON", f"turned on by {person['name']}")
        return self.state()

    def turn_off(self, by: str, reason: str = "", extra_to: Optional[List[dict]] = None) -> dict:
        with self._lock:
            was = self._s["on"]
            now = round(self._clock(), 1)
            first_by = self._s.get("by")
            self._s.update(on=False, off_reason=reason or f"turned off by {by}",
                           changed=now, changed_by=by)
            self._s["seq"] += 1
            self._save()
            if was:
                self._event("off", by, reason=reason)
        if was:
            to = list(extra_to or [])
            if first_by and self.accounts.get(first_by.get("id", "")):
                to.append(self.accounts.public(self.accounts.get(first_by["id"])))
            self._mail_async("OFF", reason or f"turned off by {by}", extra_to=to)
        return self.state()

    def set_permissions(self, permissions: dict, by: str) -> dict:
        with self._lock:
            before = json.loads(json.dumps(self._s["permissions"]))
            self._set_permissions_locked(permissions)
            changes = {side: {k: v for k, v in self._s["permissions"][side].items()
                              if before[side].get(k) != v}
                       for side in ("daq", "slow")}
            if any(changes.values()):
                now = round(self._clock(), 1)
                self._s["seq"] += 1
                self._s.update(changed=now, changed_by=by)
                self._save()
                self._event("ticks", by, changes=changes)
        return self.state()

    def _set_permissions_locked(self, permissions: dict) -> None:
        for side in ("daq", "slow"):
            given = permissions.get(side)
            if given is None:
                continue
            if not isinstance(given, dict):
                raise ValueError(f"permissions.{side} must be an object of key: true/false")
            known = ({g["key"] for g in DAQ_GROUPS} if side == "daq"
                     else {g["key"] for g in self.slow_groups()} | {g["key"] for g in SLOW_GROUPS}
                     | set(self._s["permissions"]["slow"]))
            for k, v in given.items():
                if k not in known:
                    raise ValueError(f"no {side} box called {k!r}")
                self._s["permissions"][side][k] = bool(v)

    def _last_sign_out(self, person: dict, how: str) -> None:
        if self.on:
            self.turn_off(person.get("name", "?"),
                          reason=f"the last signed-in person ({person.get('name', '?')}) "
                                 f"{how}", extra_to=[person])

    # --------------------------------------------------------------- grant --
    def grant(self) -> dict:
        """The signed state for slow control."""
        now = self._clock()
        with self._lock:
            s = self._s
            body = {"v": 1, "issuer": "xsphere-daq", "seq": s["seq"],
                    "issued_ts": round(now, 3), "issued_utc": utc_iso(now),
                    "valid_s": GRANT_VALID_S, "on": bool(s["on"]),
                    "since_utc": utc_iso(s["since"]) if s["on"] else None,
                    "by": s["by"]["name"] if s["on"] and s.get("by") else None,
                    "slow": {k: bool(v) for k, v in s["permissions"]["slow"].items()},
                    "daq": {k: bool(v) for k, v in s["permissions"]["daq"].items()}}
        return {**body, "sig": sign(body, self.secret)}

    def handoff_token(self, person: dict, aud: str = "xsphere-slow-control") -> str:
        now = self._clock()
        body = {"v": 1, "typ": "person", "sub": person["id"], "name": person["name"],
                "aud": aud, "iat": round(now, 3), "exp": round(now + HANDOFF_VALID_S, 3),
                "nonce": secrets.token_hex(8)}
        raw = canonical(body)
        mac = hmac.new(self.secret, raw, hashlib.sha256).digest()
        return _b64(raw) + "." + _b64(mac)

    # ------------------------------------------------------------- the log --
    def _event(self, kind: str, by: str, **fields) -> dict:
        with self._cond:
            self._seq_ev += 1
            ev = {"seq": self._seq_ev, "t": round(self._clock(), 3), "kind": kind, "by": by,
                  **fields}
            self._events.append(ev)
            self._cond.notify_all()
        self._write(ev)
        return ev

    def note(self, kind: str, by: str, **fields) -> None:
        """Sign-ups, sign-ins and sign-outs, from the routes."""
        self._event(kind, by, **fields)

    def refused(self, path: str, why: str, groups: List[str]) -> None:
        key = (path, why)
        now = self._clock()
        with self._lock:
            c = self._coalesce.get(key)
            if c and now - c[0] < COALESCE_S:
                c[0], c[1] = now, c[1] + 1
                return
            n = c[1] if c else 0
            self._coalesce[key] = [now, 0]
        self._event("refused", "ai", path=path, why=why, groups=groups,
                    **({"repeats_before": n} if n else {}))

    def _write(self, entry: dict) -> None:
        if not self._log_dir:
            return
        try:
            os.makedirs(self._log_dir, exist_ok=True)
            day = time.strftime("%Y-%m-%d", time.localtime(entry["t"]))
            with open(os.path.join(self._log_dir, day + ".jsonl"), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
        except OSError:
            pass

    def events(self, after: int = 0, wait: float = 0.0) -> dict:
        deadline = time.time() + max(0.0, min(float(wait), 60.0))
        with self._cond:
            while True:
                new = [e for e in self._events if e["seq"] > after]
                left = deadline - time.time()
                if new or left <= 0:
                    return {"seq": self._seq_ev, "events": new, "on": self._s["on"]}
                self._cond.wait(left)

    def log(self, day: str) -> List[dict]:
        if not self._log_dir:
            return []
        path = os.path.join(self._log_dir, os.path.basename(day) + ".jsonl")
        out = []
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    try:
                        out.append(json.loads(line))
                    except ValueError:
                        pass
        except OSError:
            pass
        return out

    # ------------------------------------------------------------ messages --
    def status_text(self) -> str:
        cond = None
        if self.conditions is not None:
            try:
                cond = self.conditions()
            except Exception as exc:
                cond = {"slow": {"ok": False, "error": f"{type(exc).__name__}: {exc}"}}
        extra = {}
        if self.report_extra is not None:
            try:
                extra = self.report_extra() or {}
            except Exception:
                extra = {}
        extra.setdefault("panel_url", self.mailer.panel_url())
        return notifymod.status_text(self.state(), cond, extra)

    def _recipients(self, extra_to: Optional[List[dict]] = None) -> List[dict]:
        seen, out = set(), []
        for a in list(self.accounts.signed_in()) + list(extra_to or []):
            if a and a.get("email") and "email" in (a.get("notify") or ["email"]):
                if a["email"].lower() not in seen:
                    seen.add(a["email"].lower())
                    out.append(a)
        return out

    def send_status(self, what: str = "status", why: str = "",
                    extra_to: Optional[List[dict]] = None, only: Optional[dict] = None) -> dict:
        """Compose and send now (blocking). ``only``: just this person."""
        people = [only] if only else self._recipients(extra_to)
        to = [p["email"] for p in people if p and p.get("email")]
        head = {"ON": "Instrument ON", "OFF": "Instrument OFF", "status": "Instrument ON: status",
                "test": "Test message"}.get(what, what)
        subject = f"[xsphere] {head}" + (f": {why}" if why and what != "status" else "")
        body = (f"{why[:1].upper() + why[1:]}.\n\n" if why else "") + self.status_text()
        if what == "test":
            body = ("This is a test of the xsphere instrument emails. While the instrument is "
                    "on, every signed-in person gets a status like the one below every "
                    f"{self.mailer.every_hours():g} h.\n\n") + self.status_text()
        res = self.mailer.send(to, subject, body)
        res.update(what=what, t=round(self._clock(), 1))
        self.last_mail = {k: res.get(k) for k in ("sent", "why", "to", "what", "t")}
        self._event("mail", "panel", what=what, sent=res.get("sent"), to=to,
                    why=res.get("why", ""))
        return res

    def _mail_async(self, what: str, why: str = "", extra_to=None) -> None:
        def run():
            with self._sending:
                self.send_status(what, why, extra_to=extra_to)
        threading.Thread(target=run, name=f"instrument-mail-{what}", daemon=True).start()

    def tick(self) -> None:
        """Send the 12-hourly status when it is due."""
        with self._lock:
            s = self._s
            if not s["on"]:
                return
            due = self._next_due(s)
            now = self._clock()
            if due is None or now < due:
                return
            retry = self.last_mail.get("what") == "status" and not self.last_mail.get("sent") \
                and now - (self.last_mail.get("t") or 0) < STATUS_RETRY_S
            if retry:
                return
        with self._sending:
            res = self.send_status("status")
        if res.get("sent") or not self.mailer.status()["configured"]:
            # Not set up: the page says so; do not try every 30 s.
            with self._lock:
                self._s["last_status"] = round(self._clock(), 1)
                self._save()

    def start(self, every_s: float = TICK_S) -> None:
        if self._thread is not None:
            return
        self._stop.clear()

        def run():
            while not self._stop.wait(every_s):
                try:
                    self.tick()
                except Exception as exc:
                    print(f"[instrument] status tick failed: {exc}", flush=True)
        self._thread = threading.Thread(target=run, name="instrument", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
            self._thread = None


# ------------------------------------------------------- the Pi's side ----
def pi_groups() -> Optional[List[dict]]:
    """aicontrol's list of AI groups, once it publishes one."""
    try:
        with urllib.request.urlopen(AISLOW_URL + "/api/v1/instrument/groups", timeout=3) as r:
            d = json.loads(r.read().decode("utf-8"))
        groups = d.get("groups") if isinstance(d, dict) else d
        return groups if isinstance(groups, list) else None
    except (OSError, ValueError, urllib.error.URLError):
        return None


def pi_view() -> dict:
    """What aicontrol says it sees of the instrument (after its update)."""
    try:
        with urllib.request.urlopen(AISLOW_URL + "/api/v1/instrument", timeout=3) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return {"available": False, "why": f"aicontrol answered {exc.code}: it has not "
                                           f"been updated for Instrument On yet"}
    except (OSError, ValueError) as exc:
        return {"available": False, "why": f"aicontrol not reachable: {exc}"}


# ------------------------------------------------------------ middleware ----
def _cookie(header: str, name: str) -> str:
    for part in (header or "").split(";"):
        k, _, v = part.strip().partition("=")
        if k == name:
            return v.strip().strip('"')
    return ""


class AccountMiddleware:
    """Signed-in browsers are people: everything that asks "operator?" agrees.

    A request carrying a valid sign-in cookie gets ``X-Operator-Key`` set to a
    per-process secret (only when it carries no key of its own), which the
    panel's operator check accepts, so every existing operator-only route
    (Experiment tab, laser, K-Cubes, controls lock) treats a signed-in person
    as the operator without each learning about accounts. The secret is random
    per process and never leaves it. ``X-Xsphere-Person`` carries the account
    id; one sent from outside is dropped.
    """

    def __init__(self, app, accounts, secret: str):
        self.app = app
        self.accounts = accounts
        self.secret = secret.encode("latin-1")

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            return await self.app(scope, receive, send)
        headers = [(k, v) for k, v in (scope.get("headers") or [])
                   if k.lower() != b"x-xsphere-person"]
        cookie = ""
        has_key = False
        for k, v in headers:
            lk = k.lower()
            if lk == b"cookie":
                cookie = v.decode("latin-1")
            elif lk == b"x-operator-key" and v.strip():
                has_key = True
        person = None
        tok = _cookie(cookie, accountsmod.COOKIE)
        if tok:
            try:
                person = self.accounts.person(tok)
            except Exception:
                person = None
        if person is not None:
            headers.append((b"x-xsphere-person", person["id"].encode("latin-1")))
            if not has_key:
                headers.append((b"x-operator-key", self.secret))
        scope = dict(scope, headers=headers)
        return await self.app(scope, receive, send)


class InstrumentMiddleware:
    """AI writes to the DAQ's instruments need Instrument On and their tick box.

    ``who(key, cookie)`` is the controls lock's operator check (key, the
    session secret, or the controls cookie). Anyone else is treated as the AI:
    an unrecognized browser on the LAN gets exactly what the AI gets.
    """

    def __init__(self, app, instrument: Instrument, who: Callable[[str, str], str],
                 controls_cookie: str = "xsphere_controls"):
        self.app = app
        self.instrument = instrument
        self.who = who
        self.controls_cookie = controls_cookie

    async def __call__(self, scope, receive, send):
        if scope.get("type") != "http":
            return await self.app(scope, receive, send)
        method = scope.get("method", "GET")
        path = scope.get("path", "")
        if method.upper() in READ_METHODS or not _maybe_gated(path):
            return await self.app(scope, receive, send)
        hdrs = {}
        for k, v in scope.get("headers") or []:
            hdrs[k.decode("latin-1").lower()] = v.decode("latin-1")
        try:
            who = self.who(hdrs.get("x-operator-key", ""),
                           _cookie(hdrs.get("cookie", ""), self.controls_cookie))
        except Exception:
            who = "ai"
        if who == "operator":
            return await self.app(scope, receive, send)
        msgs, body = [], b""
        while True:
            m = await receive()
            msgs.append(m)
            if m.get("type") != "http.request":
                break
            body += m.get("body", b"")
            if not m.get("more_body"):
                break
        ok, why, groups = self.instrument.gate(method, path, body)
        if not ok:
            self.instrument.refused(path, why, groups)
            payload = json.dumps({"detail": why, "instrument": {
                "on": self.instrument.on, "needs": groups}}).encode()
            await send({"type": "http.response.start", "status": 403,
                        "headers": [(b"content-type", b"application/json"),
                                    (b"content-length", str(len(payload)).encode())]})
            await send({"type": "http.response.body", "body": payload})
            return
        if groups:
            self.instrument.last_ai = {"t": time.time(), "path": path}
        pending = list(msgs)

        async def replay():
            if pending:
                return pending.pop(0)
            return await receive()

        return await self.app(scope, replay, send)


_GATED_PREFIXES = ("/experiment/api/burst", "/rigol/", "/wfg/", "/laser/", "/laserpower/",
                   "/tiptilt/", "/piezo/", "/rigol2/", "/awgnoise/", "/lens/", "/chopper/",
                   "/scope/", "/cameras/", "/acquire/", "/slow/api/set", "/rga/")


def _maybe_gated(path: str) -> bool:
    return path.startswith(_GATED_PREFIXES)


# ------------------------------------------------------------------- app ----
_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


def create_app(instrument: Instrument, accounts: "accountsmod.Accounts",
               is_key: Callable[[str], bool], handoff_to: Tuple[str, ...] = HANDOFF_TO):
    """``is_key(k)``: True only for the real operator key (never the session
    secret): sign-up takes the key itself."""
    from fastapi import Body, FastAPI, HTTPException, Request
    from fastapi.responses import FileResponse, JSONResponse, RedirectResponse

    app = FastAPI(title="Instrument")
    app.state.instrument = instrument
    app.state.accounts = accounts

    def _page(path: str):
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    def me(request: Request) -> Optional[dict]:
        return accounts.person(request.cookies.get(accountsmod.COOKIE, ""))

    def key_given(request: Request, body: Optional[dict] = None) -> bool:
        k = (body or {}).get("operator_key") or request.headers.get("x-operator-key", "")
        try:
            return bool(k) and bool(is_key(str(k)))
        except Exception:
            return False

    def need_person(request: Request) -> dict:
        p = me(request)
        if p is None:
            raise HTTPException(401, "sign in first (Instrument page)")
        return p

    def need_person_or_key(request: Request, body: Optional[dict] = None) -> str:
        p = me(request)
        if p is not None:
            return p["name"]
        if key_given(request, body):
            return "operator key"
        raise HTTPException(401, "sign in first, or give the operator key")

    def _address(request: Request) -> str:
        return request.client.host if request.client else ""

    def _set_cookie(resp, token: str):
        resp.set_cookie(accountsmod.COOKIE, token, max_age=accountsmod.COOKIE_MAX_AGE_S,
                        httponly=True, samesite="lax", path="/")
        return resp

    def _err(exc: Exception, code: int = 400):
        raise HTTPException(code, str(exc))

    @app.get("/", include_in_schema=False)
    def index():
        return _page(os.path.join(_STATIC, "instrument.html"))

    @app.get("/static/{fname}", include_in_schema=False)
    def static_file(fname: str):
        path = os.path.join(_STATIC, os.path.basename(fname))
        if not os.path.isfile(path):
            raise HTTPException(404)
        return _page(path)

    @app.get("/api/state")
    def get_state(request: Request):
        p = me(request)
        s = instrument.state(private=p is not None)
        s["me"] = p
        if p is not None:
            s["people"] = accounts.list(private=True)
            s["sessions"] = accounts.sessions()
        return s

    @app.post("/api/signup")
    def signup(request: Request, body: dict = Body(default_factory=dict)):
        if not key_given(request, body):
            raise HTTPException(401, "making an account takes the operator key (the file "
                                     "%USERPROFILE%\\.xsphere\\operator.key on the DAQ PC)")
        try:
            a = accounts.sign_up(body.get("name"), body.get("email"), body.get("phone"),
                                 body.get("password") or "")
            token, a = accounts.sign_in(body.get("email"), body.get("password") or "",
                                        _address(request), request.headers.get("user-agent", ""))
        except accountsmod.AccountError as exc:
            _err(exc)
        instrument.note("signup", a["name"], account=a["id"])
        instrument.note("signin", a["name"], account=a["id"], address=_address(request))
        return _set_cookie(JSONResponse({"ok": True, "me": a}), token)

    @app.post("/api/signin")
    def signin(request: Request, body: dict = Body(default_factory=dict)):
        try:
            token, a = accounts.sign_in(body.get("email"), body.get("password") or "",
                                        _address(request), request.headers.get("user-agent", ""))
        except accountsmod.AccountError as exc:
            instrument.note("signin-failed", "?", email=str(body.get("email") or "")[:200],
                            address=_address(request))
            _err(exc, 401)
        instrument.note("signin", a["name"], account=a["id"], address=_address(request))
        return _set_cookie(JSONResponse({"ok": True, "me": a}), token)

    @app.post("/api/signout")
    def signout(request: Request):
        tok = request.cookies.get(accountsmod.COOKIE, "")
        a = accounts.sign_out(tok) if tok else None
        if a:
            instrument.note("signout", a["name"], account=a["id"])
        resp = JSONResponse({"ok": True, "state": instrument.state()})
        resp.delete_cookie(accountsmod.COOKIE, path="/")
        return resp

    @app.post("/api/sessions/{sid}/signout")
    def signout_other(sid: str, request: Request, body: dict = Body(default_factory=dict)):
        by = need_person_or_key(request, body)
        a = accounts.sign_out_session(sid, how=f"was signed out by {by}")
        if a is None:
            raise HTTPException(404, "no such sign-in")
        instrument.note("signout", by, account=a["id"], of=a["name"])
        return {"ok": True}

    @app.post("/api/on")
    def turn_on(request: Request, body: dict = Body(default_factory=dict)):
        p = need_person(request)
        try:
            return instrument.turn_on(p, body.get("permissions"))
        except (ValueError, PermissionError) as exc:
            _err(exc)

    @app.post("/api/off")
    def turn_off(request: Request, body: dict = Body(default_factory=dict)):
        by = need_person_or_key(request, body)
        reason = str(body.get("reason") or "")[:300]
        return instrument.turn_off(by, reason=(f"turned off by {by}" + (f": {reason}" if reason
                                                                         else "")))

    @app.post("/api/permissions")
    def permissions(request: Request, body: dict = Body(default_factory=dict)):
        by = need_person_or_key(request, body)
        try:
            return instrument.set_permissions(body.get("permissions") or body, by)
        except ValueError as exc:
            _err(exc)

    @app.post("/api/account")
    def update_account(request: Request, body: dict = Body(default_factory=dict)):
        p = need_person(request)
        try:
            a = accounts.update(p["id"], name=body.get("name"), email=body.get("email"),
                                phone=body.get("phone"), password=body.get("password") or None,
                                notify=body.get("notify"))
        except accountsmod.AccountError as exc:
            _err(exc)
        instrument.note("account", p["name"], account=p["id"],
                        fields=sorted(k for k in body if k != "password" and body[k] is not None)
                        + (["password"] if body.get("password") else []))
        return {"ok": True, "me": a}

    @app.delete("/api/accounts/{account_id}")
    def delete_account(account_id: str, request: Request):
        p = me(request)
        if not (key_given(request) or (p is not None and p["id"] == account_id)):
            raise HTTPException(401, "deleting someone else's account takes the operator key")
        a = accounts.delete(account_id, how="had their account deleted")
        if a is None:
            raise HTTPException(404, "no such account")
        instrument.note("account-deleted", p["name"] if p else "operator key",
                        account=account_id, name=a["name"])
        return {"ok": True}

    @app.post("/api/notify/test")
    def notify_test(request: Request):
        p = need_person(request)
        full = accounts.public(accounts.get(p["id"]))
        res = instrument.send_status("test", only=full)
        if not res.get("sent"):
            raise HTTPException(503, res.get("why") or "not sent")
        return res

    @app.post("/api/notify/now")
    def notify_now(request: Request):
        need_person(request)
        res = instrument.send_status("status" if instrument.on else "Instrument OFF: status")
        if not res.get("sent"):
            raise HTTPException(503, res.get("why") or "not sent")
        return res

    @app.get("/api/status-text")
    def status_text():
        return {"text": instrument.status_text()}

    @app.get("/api/grant")
    def grant():
        return instrument.grant()

    @app.get("/api/pi")
    def pi():
        return instrument.slow_view_source() if instrument.slow_view_source else \
            {"available": False, "why": "no slow-control view in this panel"}

    @app.get("/api/events")
    def events(after: int = 0, wait: float = 0.0):
        return instrument.events(after, wait)

    @app.get("/api/log")
    def log(day: str = ""):
        day = day or time.strftime("%Y-%m-%d")
        return {"day": day, "entries": instrument.log(day)}

    @app.get("/handoff")
    def handoff(request: Request, to: str = ""):
        """Sign a person in on slow control: back to ``to`` with a token."""
        if not to.startswith(tuple(handoff_to)):
            raise HTTPException(400, "that return address is not one of slow control's")
        p = me(request)
        if p is None:
            from urllib.parse import quote
            return RedirectResponse(url="./?handoff=" + quote(to, safe=""), status_code=303)
        tok = instrument.handoff_token(p)
        instrument.note("handoff", p["name"], to=to.split("?")[0])
        sep = "&" if "?" in to else "?"
        return RedirectResponse(url=f"{to}{sep}xsphere_token={tok}", status_code=303)

    return app


# --------------------------------------------------------------- watcher ----
BASE = os.environ.get("XSPHERE_PANEL", "http://127.0.0.1:8000")


def _line(ev: dict) -> str:
    t = time.strftime("%H:%M:%S", time.localtime(ev.get("t", time.time())))
    k = ev.get("kind")
    if k == "on":
        on = [x for x, v in (ev.get("permissions", {}).get("daq") or {}).items() if v]
        return f"{t} INSTRUMENT ON by {ev.get('by')}: the AI may use {', '.join(on) or 'nothing'}"
    if k == "off":
        return f"{t} INSTRUMENT OFF ({ev.get('reason') or ev.get('by')}): stop driving; stops still pass"
    if k == "ticks":
        ch = ev.get("changes") or {}
        parts = [f"{side}:{key}={'on' if v else 'off'}" for side in ("daq", "slow")
                 for key, v in (ch.get(side) or {}).items()]
        return f"{t} AI ticks changed by {ev.get('by')}: {', '.join(parts)}"
    return ""


def watch(base: str = BASE) -> int:
    """One line per change of On/Off and of the ticks, for the AI sessions."""
    after = 0
    try:
        with urllib.request.urlopen(base + "/instrument/api/events?after=0", timeout=5) as r:
            d = json.loads(r.read())
            after = d.get("seq", 0)
            print(f"instrument: {'ON' if d.get('on') else 'OFF'}", flush=True)
    except Exception as exc:
        print(f"instrument: panel not answering ({exc})", flush=True)
    while True:
        try:
            with urllib.request.urlopen(base + f"/instrument/api/events?after={after}&wait=30",
                                        timeout=40) as r:
                d = json.loads(r.read())
            for ev in d.get("events", []):
                s = _line(ev)
                if s:
                    print(s, flush=True)
            after = d.get("seq", after)
        except KeyboardInterrupt:
            return 0
        except Exception:
            time.sleep(5)


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Instrument On/Off watcher")
    ap.add_argument("cmd", choices=["watch", "grant"])
    ap.add_argument("--base", default=BASE)
    a = ap.parse_args(argv)
    if a.cmd == "watch":
        return watch(a.base)
    with urllib.request.urlopen(a.base + "/instrument/api/grant", timeout=5) as r:
        print(json.dumps(json.loads(r.read()), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
