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

import collections
import json
import math
import os
import threading
import time
import urllib.error
import urllib.request
from typing import Dict, Optional

from . import saturation

DEFAULT_URL = "http://xbox-pi:8088"
# The Pi's StateStore republishes its snapshot about every second; one older than
# this means the service has stopped, and none of its readings is current.
STALE_SNAPSHOT_S = 10.0
# An unreachable Pi costs a 3 s timeout per fetch: try again at most this often.
FAILED_CACHE_S = 3.0

# The chamber's own gauge, Setra 225 #4 ("chamber new" in Grafana). The Pi publishes it only as a raw MQTT
# topic, not as a register, so the link builds one: CHAMBER_ID, true mbar = raw x the gauge's calibration
# (cell_conditions.json gauges.setra4_true_per_raw), with freshness and a 60 s mean like the Pi's registers.
# Setra #1 (p_xe_cube) sits on Cross A and reads the gas-handling lines whenever the chamber valve is shut;
# Lucas 2026-11-25 16:5x: the burst check should read the chamber gauge instead (experiment.json saturation).
CHAMBER_TOPIC = "xsphere/sensors/pressure/ghs/setra/4"
CHAMBER_ID = "p_chamber_setra4"
CHAMBER_STALE_S = 30.0
_SETRA4_DEFAULT = 1.03455


def _setra4_true_per_raw() -> float:
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cell_conditions.json"),
                  encoding="utf-8") as fh:
            return float(json.load(fh)["gauges"]["setra4_true_per_raw"])
    except Exception:  # noqa: BLE001
        return _SETRA4_DEFAULT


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
        self._k4 = _setra4_true_per_raw()
        self._p4_hist: "collections.deque" = collections.deque()

    def _chamber_state(self, raw: dict, now_pi, stale: bool) -> Optional[dict]:
        """The chamber gauge as a register (see CHAMBER_ID), or None when the Pi has no reading of it."""
        e = raw.get(CHAMBER_TOPIC) or {}
        v = (e.get("payload") or {}).get("value") if isinstance(e, dict) else None
        ts = e.get("ts") if isinstance(e, dict) else None
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not isinstance(ts, (int, float))                 or not math.isfinite(v):
            return None
        true = float(v) * self._k4
        h = self._p4_hist
        if not h or ts > h[-1][0]:
            h.append((float(ts), true))
        while h and h[0][0] < ts - 60.0:
            h.popleft()
        age = (float(now_pi) - float(ts)) if isinstance(now_pi, (int, float)) else None
        fresh = (not stale) and age is not None and age < CHAMBER_STALE_S
        return {"id": CHAMBER_ID, "value": round(true, 3), "unit": "mbar", "group": "pressure",
                "kind": "analog", "source": CHAMBER_TOPIC, "derived": True,
                "label": f"Chamber pressure (Setra 225 #4, true = raw x {self._k4:g})",
                "freshness": "fresh" if fresh else "stale",
                "age_s": None if age is None else round(age, 3), "ts": ts,
                "avg": {"avg_60s": sum(x for _, x in h) / len(h)}}

    def _fetch(self) -> dict:
        req = urllib.request.Request(self.url + "/api/state",
                                     headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            body = json.loads(r.read().decode("utf-8"))
        snap = body.get("snapshot") or {}
        states = snap.get("states") or {}
        # The snapshot's real age, on the Pi's own clock. Not "snapshot_age"
        # alone, which restarts when the web app reconnects to MQTT and is handed
        # the retained, possibly hours-old snapshot; and not the states' own
        # age_s, which are relative to the snapshot and stay ~1 s in a frozen one.
        gen, now_pi = snap.get("generated_at"), body.get("now")
        if isinstance(gen, (int, float)) and isinstance(now_pi, (int, float)):
            age = float(now_pi) - float(gen)
        else:
            age = body.get("snapshot_age")
        err = ""
        if not body.get("mqtt_connected", True):
            err = "slow-control web app reports MQTT down"
        elif not states:
            err = "slow-control snapshot is empty (is the service running?)"
        elif age is not None and age > STALE_SNAPSHOT_S:
            err = (f"slow-control snapshot is {age:.0f} s old: is the slow-control "
                   f"service running?")
        if err and states:
            # Whatever the states say about themselves, none of them is current.
            states = {k: {**v, "freshness": "stale"} if isinstance(v, dict) else v
                      for k, v in states.items()}
        # "raw" is the web app's last payload per status topic. Some facts live
        # only there — whether turbo control is allowed at all, when a lock
        # was set — and the dashboard's slow-control cards (slowpanel.py) need
        # them; everything else reads "states".
        raw = body.get("state") or {}
        ch = self._chamber_state(raw, now_pi, bool(err))
        if ch is not None:
            states = {**states, CHAMBER_ID: ch}
        return {"ok": not err, "error": err,
                "age_s": None if age is None else round(float(age), 2),
                "states": states, "raw": raw}

    def snapshot(self) -> dict:
        with self._lock:
            now = time.monotonic()
            ttl = self.cache_s if (self._cache or {}).get("states") \
                else max(self.cache_s, FAILED_CACHE_S)
            if self._cache is not None and now - self._cache_at < ttl:
                return self._cache
            try:
                snap = self._fetch()
            except Exception as exc:              # unreachable, timeout, bad JSON
                snap = {"ok": False, "age_s": None, "states": {},
                        "error": f"{self.url}: {type(exc).__name__}: {exc}"}
            # Stamped when the fetch ENDS: callers that queued on the lock behind
            # a slow fetch then share its result instead of each fetching again.
            self._cache, self._cache_at = snap, time.monotonic()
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

    It also models what the dashboard's slow-control cards drive (see
    slowpanel.py): the LN2 solenoid valves and their autofill arming, the
    pneumatic valves behind their lock, the chamber turbo behind its lock, and
    per-zone setpoint / PV expressions — with the same state ids, ``control``
    blocks and lock behaviour as the real one. As on the real Pi, a command the
    lock refuses is accepted by the web API and simply has no effect (the
    refusal is counted in the lock's raw status).
    """

    kind = "sim"

    _VESSELS = ("cryostat", "primary_xe", "ballast")
    # The RTD wiring as the Pi names it since the top / bottom swap of
    # 2026-10-15: rtd3 is the top cube, rtd2 the bottom, rtd1 the nozzle.
    _PV_DEFAULT = {"top": "rtd3", "bottom": "rtd2", "nozzle": "rtd1"}
    # Valve sense, as the PLC driver applies it: ballast and bottle are
    # normally open (relay energised = closed), the pump valve normally closed.
    _NORMALLY_OPEN = {"ballast": True, "pump": False, "bottle": True}

    def __init__(self, base_k: float = 168.0, dv_k: float = -3.0, dl_k: float = 2.0,
                 fill_mbar: float = 980.0, tau_s: float = 3.0) -> None:
        self._lock = threading.Lock()
        self.tau_s = tau_s
        self.fill_mbar = fill_mbar
        self.mode = "gradient"
        self.base, self.dv, self.dl = base_k, dv_k, dl_k
        self.sp_expr = {z: "" for z in self._PV_DEFAULT}
        self.pv_expr = dict(self._PV_DEFAULT)
        self.pv = {"top": base_k, "bottom": base_k + dv_k, "nozzle": base_k + dl_k}
        self.pv = dict(self._setpoints())
        self.valves = {v: {"open": False, "auto_open": False, "auto_close": True}
                       for v in self._VESSELS}
        self.pneumatic = dict(self._NORMALLY_OPEN)
        self.pn_enabled, self.pn_refused, self.pn_since = False, 0, None
        self.tc_enabled, self.tc_refused, self.tc_since = False, 0, None
        self.turbo_mode, self.turbo_mode_utc, self.turbo_hz = "on", None, 1200.0
        self._t = time.monotonic()
        self.commands: list = []                  # every command, for tests

    def _eval(self, expr: str) -> Optional[float]:
        """A setpoint/PV expression over rtd1 (nozzle), rtd2 (bottom) and rtd3
        (top), as the PLC driver evaluates them. None if it cannot."""
        import ast
        names = {"rtd1": self.pv["nozzle"], "rtd2": self.pv["bottom"],
                 "rtd3": self.pv["top"]}

        def ev(n):
            if isinstance(n, ast.Expression):
                return ev(n.body)
            if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
                return float(n.value)
            if isinstance(n, ast.Name) and n.id in names:
                return names[n.id]
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
                v = ev(n.operand)
                return v if isinstance(n.op, ast.UAdd) else -v
            if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub,
                                                              ast.Mult, ast.Div)):
                a, b = ev(n.left), ev(n.right)
                return {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b,
                        ast.Div: a / b if b else math.nan}[type(n.op)]
            raise ValueError(expr)
        try:
            v = ev(ast.parse(expr, mode="eval"))
            return v if math.isfinite(v) else None
        except Exception:
            return None

    def _setpoints(self) -> Dict[str, float]:
        sp = {"top": self.base, "bottom": self.base + self.dv,
              "nozzle": self.base + self.dl}
        for z, expr in self.sp_expr.items():
            v = self._eval(expr) if expr else None
            if v is not None:
                sp[z] = v
        return sp

    def _advance(self) -> None:
        now = time.monotonic()
        dt, self._t = now - self._t, now
        k = 1.0 - math.exp(-dt / self.tau_s) if self.tau_s > 0 else 1.0
        for z, sp in self._setpoints().items():
            self.pv[z] += (sp - self.pv[z]) * k
        # The pump spins up or coasts down over a few seconds.
        target = 0.0 if self.turbo_mode == "off" else 1200.0
        self.turbo_hz += (target - self.turbo_hz) * (1.0 - math.exp(-dt / 4.0))
        if abs(self.turbo_hz - target) < 1.0:
            self.turbo_hz = target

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
                CHAMBER_ID: st(round(self._pressure(), 2), "mbar", "Chamber pressure (sim Setra #4)"),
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
            self._dashboard_states(s, st)
            return {"ok": True, "error": "", "age_s": 0.0, "states": s,
                    "raw": self._raw(now)}

    @staticmethod
    def _ctl(rec: dict, topic: str, payload: dict, **extra) -> dict:
        rec = dict(rec, control={"topic": "xsphere/commands/" + topic,
                                 "payload": payload})
        rec.update(extra)
        return rec

    def _dashboard_states(self, s: dict, st) -> None:
        """The states slowpanel.py reads, shaped like the real registry's."""
        c = self._ctl
        for v, vs in self.valves.items():
            s[f"valve_{v}"] = c(st(vs["open"], None, f"{v} LN2 valve (sim, open)"),
                                f"valve/{v}/state", {"state": "$value01"}, kind="binary")
            s[f"valve_{v}_desired"] = st(vs["open"], None, f"{v} commanded")
            for a in ("auto_open", "auto_close"):
                s[f"valve_{v}_{a}"] = c(st(vs[a], None, f"{v} {a} armed"),
                                        f"valve/{v}/{a}", {"enabled": "$value"},
                                        kind="binary")
        for v, is_open in self.pneumatic.items():
            s[f"pneumatic_{v}"] = c(st(is_open, None, f"pneumatic {v} (sim, open)"),
                                    f"pneumatic/{v}/state", {"state": "$value01"},
                                    kind="binary")
            s[f"pneumatic_{v}_desired"] = st(is_open, None, f"pneumatic {v} commanded")
            s[f"pneumatic_{v}_relay"] = st(is_open != self._NORMALLY_OPEN[v], None,
                                           f"pneumatic {v} relay energised")
        s["pneumatic_control_enabled"] = st(self.pn_enabled, None,
                                            "pneumatic valve control enabled")
        s["turbo_control_enabled"] = st(self.tc_enabled, None,
                                        "turbo start / stop enabled")
        hz = round(self.turbo_hz)
        state = ("normal" if hz >= 1199 else "stopped" if hz == 0
                 else "accelerating" if self.turbo_mode != "off" else "decelerating")
        t = "turbo_ghs_"
        s[t + "connected"] = st(True, None, "GHS turbo USB link up (sim)")
        s[t + "state"] = st(state, None, "GHS turbo state")
        s[t + "frequency"] = st(float(hz), "Hz", "GHS turbo rotor frequency")
        s[t + "setpoint"] = st(1200.0, "Hz", "GHS turbo setpoint")
        s[t + "mode"] = c(st(self.turbo_mode, None, "GHS turbo — who has it"),
                          "turbo/ghs/mode", {"mode": "$value"}, kind="enum",
                          values=["local", "on", "off"])
        s[t + "power"] = st(round(12.0 + 0.04 * abs(1200 - hz), 1), "W", "GHS turbo power")
        s[t + "fault"] = st(False, None, "GHS turbo error active")
        s[t + "warning"] = st(False, None, "GHS turbo warning active")
        s[t + "last_error"] = st("none (simulated pump)", None, "GHS turbo last error")
        # The other four gauges (p_xe_cube is the snapshot's own): steady
        # values of the right size, so the dashboard's pressures card has
        # something real-looking to format.
        s["p_primary_bottle"] = st(928.8, "mbar", "primary Xe bottle (sim)")
        s["p_backup_bottle"] = st(77.6, "mbar", "backup Xe bottle (sim)")
        s["vac_ghs"] = st(1.14, "mbar", "gas-handling vacuum (sim)")
        s["vac_outer"] = st(1.7e-7, "mbar", "outer chamber vacuum (sim)")
        for z in self._PV_DEFAULT:
            spe, pve = self.sp_expr[z], self.pv_expr[z]
            s[f"pid_{z}_mode"] = st("auto", None, f"{z} PID mode")
            s[f"pid_{z}_setpoint_expr"] = c(st(spe, None, f"{z} setpoint (K)"),
                                            f"pid/{z}/setpoint_expr", {"expr": "$value"},
                                            kind="text")
            s[f"pid_{z}_setpoint_expr_value"] = st(self._eval(spe) if spe else None, "K")
            s[f"pid_{z}_pv_expr"] = c(st(pve, None, f"{z} PV expression (K)"),
                                      f"pid/{z}/pv_expr", {"expr": "$value"}, kind="text")
            s[f"pid_{z}_pv_expr_value"] = st(self._eval(pve) if pve else None, "K")

    def _raw(self, now: float) -> dict:
        def r(payload):
            return {"payload": payload, "ts": now}
        return {
            "xsphere/status/pneumatic_control": r({"enabled": int(self.pn_enabled),
                                                   "refused": self.pn_refused,
                                                   "since_utc": self.pn_since}),
            "xsphere/status/turbo_control": r({"control_allowed": True,
                                               "enabled": int(self.tc_enabled),
                                               "refused": self.tc_refused,
                                               "since_utc": self.tc_since}),
            "xsphere/status/turbo/ghs": r({"mode": self.turbo_mode,
                                           "mode_utc": self.turbo_mode_utc,
                                           "keeps_command": True,
                                           "label": "GHS turbo (simulated)"}),
        }

    def command(self, topic: str, payload: dict) -> None:
        from datetime import datetime, timezone
        utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        with self._lock:
            self._advance()
            self.commands.append((topic, dict(payload)))
            parts = topic.split("/")[2:]          # after xsphere/commands/
            if topic == "xsphere/commands/gradient/base":
                self.base = float(payload["value_k"])
            elif topic == "xsphere/commands/gradient/vertical":
                self.dv = float(payload["delta_k"])
            elif topic == "xsphere/commands/gradient/longitudinal":
                self.dl = float(payload["delta_k"])
            elif topic == "xsphere/commands/gradient/mode":
                self.mode = str(payload["mode"])
            elif parts[:1] == ["valve"] and len(parts) == 3 and parts[1] in self.valves:
                if parts[2] == "state":
                    self.valves[parts[1]]["open"] = bool(payload["state"])
                elif parts[2] in ("auto_open", "auto_close"):
                    self.valves[parts[1]][parts[2]] = bool(payload["enabled"])
                else:
                    raise RuntimeError(f"the simulator does not model {topic}")
            elif parts == ["pneumatic_control", "enable"]:
                self.pn_enabled, self.pn_since = bool(payload["enabled"]), utc
            elif (parts[:1] == ["pneumatic"] and len(parts) == 3
                  and parts[1] in self.pneumatic and parts[2] == "state"):
                if self.pn_enabled:               # the PLC driver's gate
                    self.pneumatic[parts[1]] = bool(payload["state"])
                else:
                    self.pn_refused += 1
            elif parts == ["turbo_control", "enable"]:
                self.tc_enabled, self.tc_since = bool(payload["enabled"]), utc
            elif parts == ["turbo", "ghs", "mode"]:
                mode = str(payload["mode"])
                if mode not in ("local", "on", "off"):
                    raise RuntimeError(f"bad turbo mode {mode!r}")
                if self.tc_enabled:               # the turbo driver's gate
                    self.turbo_mode, self.turbo_mode_utc = mode, utc
                else:
                    self.tc_refused += 1
            elif (parts[:1] == ["pid"] and len(parts) == 3
                  and parts[1] in self.sp_expr and parts[2] in ("setpoint_expr", "pv_expr")):
                expr = str(payload.get("expr", "")).strip()
                (self.sp_expr if parts[2] == "setpoint_expr" else self.pv_expr)[parts[1]] = expr
            else:
                raise RuntimeError(f"the simulator does not model {topic}")
            if parts[:1] == ["gradient"]:
                # The real gradient controller writes each zone's setpoint,
                # which replaces any setpoint expression on that zone.
                self.sp_expr = {z: "" for z in self.sp_expr}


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
