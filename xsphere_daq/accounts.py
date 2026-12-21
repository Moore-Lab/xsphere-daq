"""People who may turn the instrument on (operator request, 2026-12-20).

Lucas: "To turn the instrument on you must log in. To log in you must make an
account, giving your name, email, and phone number." His choices that day:
every new account takes the operator key (the AI sessions on this PC can reach
the sign-up URL, so sign-up needs something they do not have), and a sign-in
lasts until its owner signs out.

WHAT IS KEPT, and where: ``accounts.json`` and ``sessions.json`` in the
instrument's folder (``~/.xsphere`` on the rig, beside operator.key; a test or
simulated panel keeps its own). Small files, never on the data drive, never in
the repo.

- An account: id, name, email, phone, a password hash (scrypt, a fresh salt
  each), when and how it was made. Emails are unique, case ignored.
- A sign-in: a random token in the browser's cookie. Only its SHA-256 is kept,
  so the file cannot be replayed as a cookie. It lasts until signed out
  (by its owner, by another signed-in person, or by deleting the account).

WHAT IT PROTECTS, honestly: a browser counts as a person only with a session
cookie made by signing in with a password, and an account exists only if
someone gave the operator key. It does not stop a process on this PC that
deliberately reads these files or a browser's cookie store, and a person who
signs in inside the AI's own browser pane hands that pane their rights: sign in
in your own browser.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
from typing import Callable, Dict, List, Optional, Tuple

COOKIE = "xsphere_session"
COOKIE_MAX_AGE_S = 400 * 24 * 3600     # browsers cap cookies at 400 days; "until sign-out"
MIN_PASSWORD = 8
# Sign-in throttling: this many failures for one email (or one address) within
# FAIL_WINDOW_S locks that email (address) out for LOCKOUT_S.
MAX_FAILS = 5
FAIL_WINDOW_S = 10 * 60.0
LOCKOUT_S = 5 * 60.0
LAST_SEEN_EVERY_S = 60.0               # write last_seen at most this often per session

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}


class AccountError(ValueError):
    """A request that cannot be met; the message is for the person."""


def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16)
    h = hashlib.scrypt(password.encode("utf-8"), salt=salt, **_SCRYPT)
    return f"scrypt${_SCRYPT['n']}${_SCRYPT['r']}${_SCRYPT['p']}${salt.hex()}${h.hex()}"


def check_password(password: str, stored: str) -> bool:
    try:
        kind, n, r, p, salt, want = stored.split("$")
        if kind != "scrypt":
            return False
        got = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt),
                             n=int(n), r=int(r), p=int(p), dklen=len(want) // 2)
        return hmac.compare_digest(got.hex(), want)
    except (ValueError, TypeError):
        return False


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def clean_email(email: str) -> str:
    e = str(email or "").strip()
    if not _EMAIL.match(e) or len(e) > 200:
        raise AccountError("give a valid email address")
    return e


def clean_phone(phone: str) -> str:
    p = re.sub(r"[^\d+]", "", str(phone or ""))
    if len(re.sub(r"\D", "", p)) < 7 or len(p) > 20:
        raise AccountError("give a phone number (at least 7 digits)")
    return p


def clean_name(name: str) -> str:
    n = " ".join(str(name or "").split())
    if not n or len(n) > 100:
        raise AccountError("give your name")
    return n


def _write_json(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, path)


def _read_json(path: str, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as exc:
        # A damaged file is never silently replaced: it holds people's accounts.
        raise RuntimeError(f"{path} could not be read ({exc}); fix or move it") from exc


class Accounts:
    """The accounts and sign-ins, in one folder. Thread-safe."""

    def __init__(self, folder: str, clock: Callable[[], float] = time.time):
        self.folder = folder
        self._clock = clock
        self._lock = threading.RLock()
        self._accounts_path = os.path.join(folder, "accounts.json")
        self._sessions_path = os.path.join(folder, "sessions.json")
        self._accounts: Dict[str, dict] = {
            a["id"]: a for a in _read_json(self._accounts_path, {"accounts": []})["accounts"]}
        self._sessions: Dict[str, dict] = _read_json(self._sessions_path,
                                                     {"sessions": {}})["sessions"]
        self._fails: Dict[str, List[float]] = {}
        self._seen_saved: Dict[str, float] = {}
        # Called with (account, how) after a sign-out leaves no session at all
        # (instrument.py turns the instrument off then).
        self.on_last_sign_out: Optional[Callable[[dict, str], None]] = None

    # ------------------------------------------------------------- storage --
    def _save_accounts(self) -> None:
        _write_json(self._accounts_path,
                    {"accounts": sorted(self._accounts.values(), key=lambda a: a["created"])})

    def _save_sessions(self) -> None:
        _write_json(self._sessions_path, {"sessions": self._sessions})

    @staticmethod
    def public(a: Optional[dict], private: bool = True) -> Optional[dict]:
        """An account without its password hash; ``private=False`` also drops
        the email and phone (for people who are not signed in)."""
        if a is None:
            return None
        out = {"id": a["id"], "name": a["name"], "created": a["created"]}
        if private:
            out.update(email=a["email"], phone=a["phone"],
                       notify=list(a.get("notify") or ["email"]),
                       made_with=a.get("made_with", ""))
        return out

    # ------------------------------------------------------------ accounts --
    def count(self) -> int:
        with self._lock:
            return len(self._accounts)

    def list(self, private: bool = True) -> List[dict]:
        with self._lock:
            return [self.public(a, private)
                    for a in sorted(self._accounts.values(), key=lambda a: a["created"])]

    def get(self, account_id: str) -> Optional[dict]:
        with self._lock:
            a = self._accounts.get(account_id)
            return dict(a) if a else None

    def _by_email(self, email: str) -> Optional[dict]:
        e = email.strip().lower()
        for a in self._accounts.values():
            if a["email"].lower() == e:
                return a
        return None

    def sign_up(self, name: str, email: str, phone: str, password: str,
                made_with: str = "operator key") -> dict:
        """Make an account. The caller has already checked the operator key."""
        name, email, phone = clean_name(name), clean_email(email), clean_phone(phone)
        if len(password or "") < MIN_PASSWORD:
            raise AccountError(f"choose a password of at least {MIN_PASSWORD} characters")
        with self._lock:
            if self._by_email(email):
                raise AccountError("there is already an account with that email")
            a = {"id": secrets.token_hex(6), "name": name, "email": email, "phone": phone,
                 "password": hash_password(password), "created": round(self._clock(), 1),
                 "made_with": made_with, "notify": ["email"]}
            self._accounts[a["id"]] = a
            self._save_accounts()
            return self.public(a)

    def update(self, account_id: str, *, name=None, email=None, phone=None,
               password=None, notify=None) -> dict:
        with self._lock:
            a = self._accounts.get(account_id)
            if a is None:
                raise AccountError("no such account")
            new = dict(a)
            if name is not None:
                new["name"] = clean_name(name)
            if email is not None:
                e = clean_email(email)
                other = self._by_email(e)
                if other and other["id"] != account_id:
                    raise AccountError("there is already an account with that email")
                new["email"] = e
            if phone is not None:
                new["phone"] = clean_phone(phone)
            if password is not None:
                if len(password) < MIN_PASSWORD:
                    raise AccountError(f"choose a password of at least {MIN_PASSWORD} "
                                       f"characters")
                new["password"] = hash_password(password)
            if notify is not None:
                kinds = [k for k in notify if k in ("email", "text")]
                new["notify"] = kinds
            self._accounts[account_id] = new
            self._save_accounts()
            return self.public(new)

    def delete(self, account_id: str, how: str = "deleted") -> Optional[dict]:
        """Remove an account and every sign-in it has."""
        with self._lock:
            a = self._accounts.pop(account_id, None)
            if a is None:
                return None
            self._save_accounts()
            gone = [d for d, s in self._sessions.items() if s["account"] == account_id]
            for d in gone:
                self._sessions.pop(d, None)
            if gone:
                self._save_sessions()
            last = not self._sessions
        if gone and last and self.on_last_sign_out:
            self.on_last_sign_out(self.public(a), how)
        return self.public(a)

    # ------------------------------------------------------------ sign-ins --
    def _throttled(self, keys: List[str]) -> float:
        now = self._clock()
        wait = 0.0
        for k in keys:
            fails = [t for t in self._fails.get(k, []) if now - t < FAIL_WINDOW_S]
            self._fails[k] = fails
            if len(fails) >= MAX_FAILS:
                wait = max(wait, fails[-1] + LOCKOUT_S - now)
        return wait

    def sign_in(self, email: str, password: str, address: str = "",
                agent: str = "") -> Tuple[str, dict]:
        """Check the password; returns (cookie token, account)."""
        keys = ["email:" + str(email or "").strip().lower()]
        if address:
            keys.append("addr:" + address)
        with self._lock:
            wait = self._throttled(keys)
            if wait > 0:
                raise AccountError(f"too many failed sign-ins: try again in "
                                   f"{int(wait // 60) + 1} min")
            a = self._by_email(str(email or ""))
            if a is None or not check_password(password or "", a["password"]):
                for k in keys:
                    self._fails.setdefault(k, []).append(self._clock())
                raise AccountError("that email and password do not match an account")
            for k in keys:
                self._fails.pop(k, None)
            token = secrets.token_urlsafe(32)
            now = round(self._clock(), 1)
            self._sessions[_digest(token)] = {"account": a["id"], "since": now,
                                              "last_seen": now, "address": address,
                                              "agent": (agent or "")[:160]}
            self._save_sessions()
            return token, self.public(a)

    def person(self, token: str) -> Optional[dict]:
        """The account a cookie belongs to, or None."""
        if not token:
            return None
        d = _digest(token)
        with self._lock:
            s = self._sessions.get(d)
            if s is None:
                return None
            a = self._accounts.get(s["account"])
            if a is None:
                return None
            now = self._clock()
            s["last_seen"] = round(now, 1)
            if now - self._seen_saved.get(d, 0.0) > LAST_SEEN_EVERY_S:
                self._seen_saved[d] = now
                try:
                    self._save_sessions()
                except OSError:
                    pass
            return self.public(a)

    def sign_out(self, token: str, how: str = "signed out") -> Optional[dict]:
        return self._end(_digest(token or ""), how)

    def sign_out_session(self, session_id: str, how: str = "signed out by another person"
                         ) -> Optional[dict]:
        """End a sign-in by the short id the sessions list shows."""
        with self._lock:
            hits = [d for d in self._sessions if d.startswith(session_id or "\0")]
        if len(hits) != 1:
            return None
        return self._end(hits[0], how)

    def _end(self, digest: str, how: str) -> Optional[dict]:
        with self._lock:
            s = self._sessions.pop(digest, None)
            if s is None:
                return None
            self._save_sessions()
            a = self.public(self._accounts.get(s["account"]))
            last = not self._sessions
        if last and a is not None and self.on_last_sign_out:
            self.on_last_sign_out(a, how)
        return a

    def sessions(self) -> List[dict]:
        with self._lock:
            out = []
            for d, s in self._sessions.items():
                a = self._accounts.get(s["account"])
                out.append({"id": d[:12], "account": s["account"],
                            "name": a["name"] if a else "?", "since": s["since"],
                            "last_seen": s.get("last_seen"), "address": s.get("address", ""),
                            "agent": s.get("agent", "")})
            return sorted(out, key=lambda s: s["since"])

    def signed_in(self) -> List[dict]:
        """Every account with at least one sign-in, oldest sign-in first."""
        with self._lock:
            seen, out = set(), []
            for s in sorted(self._sessions.values(), key=lambda s: s["since"]):
                a = self._accounts.get(s["account"])
                if a and a["id"] not in seen:
                    seen.add(a["id"])
                    out.append(self.public(a))
            return out

    def anyone_signed_in(self) -> bool:
        with self._lock:
            return any(s["account"] in self._accounts for s in self._sessions.values())
