"""A read-mostly link to the slow-control system, over its own public web API.

Slow control (Moore-Lab/xsphere-slow-control, on xbox-pi) owns the cryostat:
temperatures, the PID heater zones and their gradient abstraction, pressures,
valves. It stays a separate system. Nothing here imports it, and nothing there
knows this exists. The experiment surface needs to *see* it (a mist lifetime
means nothing without the pressure and wall temperatures it was taken at), and
an approved run list needs to *set* a few of its setpoints, so this is a plain
HTTP client of the same two endpoints its own control page uses:

    GET  <url>/api/state   consolidated snapshot, one entry per state id:
                           {value, unit, label, group, freshness, age_s, ...}
    POST <url>/api/cmd     {"topic": "xsphere/commands/...", "payload": {...}}

Writes are never made from here on anyone's say-so. ``command`` is only called
by the run executor, for controls listed in experiment.json, after the run list
has been validated against that file's limits and approved by the operator.

``SimSlowLink`` stands in for the real thing in tests and on a simulated panel.
It models just enough to exercise a run list: the gradient controller's
setpoint arithmetic, PID zones that relax toward their setpoints, and a cube
pressure pinned by the coldest wall when that wall is below the dew point.
"""

from __future__ import annotations

import json
import math
import threading
import time
import urllib.error
import urllib.request
from typing import Dict, Optional

from . import saturation

DEFAULT_URL = "http://xbox-pi:8088"


class SlowLink:
    """Interface. ``snapshot`` never raises; ``command`` raises on failure."""

    kind = "base"
    url = ""

    def snapshot(self) -> dict:
        """{"ok", "error", "age_s", "states": {id: {...}}}."""
        raise NotImplementedError

    def command(self, topic: str, payload: dict) -> None:
        raise NotImplementedError

    def describe(self) -> dict:
        return {"kind": self.kind, "url": self.url}


class OffSlowLink(SlowLink):
    kind = "off"

    def __init__(self, reason: str = "disabled with --slow off") -> None:
        self.reason = reason

    def snapshot(self) -> dict:
        return {"ok": False, "error": self.reason, "age_s": None, "states": {}}

    def command(self, topic: str, payload: dict) -> None:
        raise RuntimeError(f"slow control unavailable: {self.reason}")


class HttpSlowLink(SlowLink):
    """The real slow control, through its web GUI's API."""

    kind = "http"

    def __init__(self, url: str = DEFAULT_URL, timeout: float = 3.0,
                 cache_s: float = 1.0) -> None:
        self.url = url.rstrip("/")
        self.timeout = timeout
        self.cache_s = cache_s
        self._lock = threading.Lock()
        self._cache: Optional[dict] = None
        self._cache_at = 0.0

    def _fetch(self) -> dict:
        req = urllib.request.Request(self.url + "/api/state",
                                     headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            body = json.loads(r.read().decode("utf-8"))
        snap = body.get("snapshot") or {}
        states = snap.get("states") or {}
        age = body.get("snapshot_age")
        err = ""
        if not body.get("mqtt_connected", True):
            err = "slow-control web app reports MQTT down"
        elif not states:
            err = "slow-control snapshot is empty (is the service running?)"
        return {"ok": not err, "error": err,
                "age_s": None if age is None else round(float(age), 2),
                "states": states}

    def snapshot(self) -> dict:
        with self._lock:
            now = time.monotonic()
            if self._cache is not None and now - self._cache_at < self.cache_s:
                return self._cache
            try:
                snap = self._fetch()
            except Exception as exc:              # unreachable, timeout, bad JSON
                snap = {"ok": False, "age_s": None, "states": {},
                        "error": f"{self.url}: {type(exc).__name__}: {exc}"}
            self._cache, self._cache_at = snap, now
            return snap

    def command(self, topic: str, payload: dict) -> None:
        if not topic.startswith("xsphere/commands/"):
            raise ValueError(f"refusing a non-command topic {topic!r}")
        data = json.dumps({"topic": topic, "payload": payload}).encode("utf-8")
        req = urllib.request.Request(self.url + "/api/cmd", data=data, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                body = json.loads(r.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"slow control refused {topic}: HTTP {exc.code}") from exc
        if not body.get("ok"):
            raise RuntimeError(f"slow control refused {topic}: {body}")
        with self._lock:
            self._cache = None                    # next read sees the effect


class SimSlowLink(SlowLink):
    """A small stand-in for the cryostat, fast enough for tests.

    ``tau_s`` is the zones' relaxation time; the real cube takes many minutes,
    the default here takes seconds so a settle step can be exercised.
    """

    kind = "sim"

    def __init__(self, base_k: float = 168.0, dv_k: float = -3.0, dl_k: float = 2.0,
                 fill_mbar: float = 980.0, tau_s: float = 3.0) -> None:
        self._lock = threading.Lock()
        self.tau_s = tau_s
        self.fill_mbar = fill_mbar
        self.mode = "gradient"
        self.base, self.dv, self.dl = base_k, dv_k, dl_k
        self.pv = dict(self._setpoints())
        self._t = time.monotonic()
        self.commands: list = []                  # every command, for tests

    def _setpoints(self) -> Dict[str, float]:
        return {"top": self.base, "bottom": self.base + self.dv,
                "nozzle": self.base + self.dl}

    def _advance(self) -> None:
        now = time.monotonic()
        dt, self._t = now - self._t, now
        k = 1.0 - math.exp(-dt / self.tau_s) if self.tau_s > 0 else 1.0
        for z, sp in self._setpoints().items():
            self.pv[z] += (sp - self.pv[z]) * k

    def _pressure(self) -> float:
        coldest = min(self.pv.values())
        try:
            return min(self.fill_mbar, saturation.psat_mbar(coldest))
        except Exception:
            return self.fill_mbar

    def snapshot(self) -> dict:
        with self._lock:
            self._advance()
            now = time.time()
            sp = self._setpoints()

            def st(value, unit="", label=""):
                return {"value": value, "unit": unit, "label": label,
                        "freshness": "fresh", "age_s": 0.0, "ts": now}

            s = {
                "gradient_mode": st(self.mode, "", "gradient mode"),
                "gradient_base": st(self.base, "K", "gradient base setpoint (top zone)"),
                "gradient_dv": st(self.dv, "K", "ΔT vertical setpoint (bottom − top)"),
                "gradient_dl": st(self.dl, "K", "ΔT longitudinal setpoint (nozzle − top)"),
                "p_xe_cube": st(round(self._pressure(), 2), "mbar", "Xe cube pressure (sim)"),
                "dt_vertical_meas": st(round(self.pv["bottom"] - self.pv["top"], 3), "K"),
                "dt_longitudinal_meas": st(round(self.pv["nozzle"] - self.pv["top"], 3), "K"),
                "interlocks_ok": st(True), "pv_interlock_tripped": st(False),
                "service_alive": st(True),
            }
            for z in ("top", "bottom", "nozzle"):
                s[f"pid_{z}_setpoint"] = st(sp[z], "K", f"{z} setpoint")
                s[f"pid_{z}_pv"] = st(round(self.pv[z], 3), "K", f"{z} process temp")
                s[f"pid_{z}_error"] = st(round(self.pv[z] - sp[z], 3), "K",
                                         f"{z} tracking error (PV − SP)")
                s[f"pid_{z}_output"] = st(50.0, "%", f"{z} heater output")
                s[f"t_cube_{z}_cal"] = st(round(self.pv[z], 3), "K",
                                          f"Xe cube {z} (sim, calibrated)")
            return {"ok": True, "error": "", "age_s": 0.0, "states": s}

    def command(self, topic: str, payload: dict) -> None:
        with self._lock:
            self._advance()
            self.commands.append((topic, dict(payload)))
            if topic == "xsphere/commands/gradient/base":
                self.base = float(payload["value_k"])
            elif topic == "xsphere/commands/gradient/vertical":
                self.dv = float(payload["delta_k"])
            elif topic == "xsphere/commands/gradient/longitudinal":
                self.dl = float(payload["delta_k"])
            elif topic == "xsphere/commands/gradient/mode":
                self.mode = str(payload["mode"])
            else:
                raise RuntimeError(f"the simulator does not model {topic}")


def make(spec: str) -> SlowLink:
    """--slow value -> link: 'auto' (the lab's xbox-pi), 'sim', 'off', or a URL."""
    spec = (spec or "auto").strip()
    if spec == "off":
        return OffSlowLink()
    if spec == "sim":
        return SimSlowLink()
    if spec == "auto":
        return HttpSlowLink(DEFAULT_URL)
    if not spec.startswith(("http://", "https://")):
        spec = "http://" + spec
    return HttpSlowLink(spec)
