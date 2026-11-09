"""The dashboard's slow-control controls: what an operator needs while running.

Slow control (Moore-Lab/xsphere-slow-control, on xbox-pi) has its own control
page, and it stays the place for everything: PID gains, autotune, the PV
interlock band, trackers, the heater supply, the sequencer. The dashboard
carries a short list taken from it, and mounts here at ``/slow``:

    LN2 solenoid valves  XV3 cryostat, XV2 primary Xe, XV1 ballast: open / close,
                         and the PLC autofill arming (auto-open, auto-close)
    pneumatic valves     ballast, pump, bottle: open / close, and the lock in
                         front of them (enable / disable control)
    chamber turbo        the GHS turbo (gas handling + science chamber): on /
                         off / release, and its lock
    temperature          per PID zone, the setpoint and PV expressions
    pressures            the five gauges (cube, both Xe bottles, the two
                         vacuum gauges) — read only

Why a proxy rather than the browser calling the Pi: the Pi's web app sends no
CORS headers, so a page served from this panel cannot read its replies; and a
remote browser may reach this panel but not the lab network. It goes through
the same ``slowlink`` client the experiment surface uses, so there is one
connection to slow control, one cache and one ``--slow`` setting.

Nothing here decides anything about safety. The command for a state is built
from the Pi's own schema (that state's ``control`` block, exactly as its
control page builds it), and the locks are enforced on the Pi by the drivers
that own the valves and the pump: a pneumatic open while control is disabled
is refused there, whoever sends it. What this module adds is a narrow door:
only the states listed in ``SETTABLE`` (plus the two locks) can be written
through it, with values checked for type, so the dashboard cannot set PID
gains or the interlock band even by a hand-made request.

Like every mutating endpoint in the panel this is unauthenticated: with
``--host 0.0.0.0`` anyone who can reach the panel can work these valves —
as anyone who can reach the Pi's control page already can.
"""

from __future__ import annotations

import re

ZONES = ("top", "bottom", "nozzle")
VESSELS = ("cryostat", "primary_xe", "ballast")
PNEUMATIC = ("ballast", "pump", "bottle")
TURBO = "ghs"            # the chamber's pump: gas handling system + science chamber

# What the dashboard reads. Records are trimmed to what it renders.
SHOWN = (
    [f"valve_{v}{s}" for v in VESSELS
     for s in ("", "_desired", "_auto_open", "_auto_close")]
    + [f"pneumatic_{v}{s}" for v in PNEUMATIC for s in ("", "_desired", "_relay")]
    + ["pneumatic_control_enabled", "turbo_control_enabled"]
    + [f"turbo_{TURBO}_{s}" for s in ("connected", "state", "frequency", "setpoint",
                                      "mode", "power", "fault", "warning",
                                      "last_error")]
    + [f"pid_{z}_{s}" for z in ZONES
       for s in ("pv", "setpoint", "output", "mode", "setpoint_expr",
                 "setpoint_expr_value", "pv_expr", "pv_expr_value")]
    + ["gradient_mode", "interlocks_ok", "pv_interlock_tripped", "service_alive"]
    # The five gauges: three Setra manometers, two PenningVAC (Pirani / cold
    # cathode). Read only.
    + ["p_xe_cube", "p_primary_bottle", "p_backup_bottle", "vac_ghs", "vac_outer"]
)

# What the dashboard may write: state id -> the kind of value it takes.
SETTABLE = {}
for _v in VESSELS:
    SETTABLE[f"valve_{_v}"] = "bool"
    SETTABLE[f"valve_{_v}_auto_open"] = "bool"
    SETTABLE[f"valve_{_v}_auto_close"] = "bool"
for _v in PNEUMATIC:
    SETTABLE[f"pneumatic_{_v}"] = "bool"
SETTABLE[f"turbo_{TURBO}_mode"] = ("local", "on", "off")
for _z in ZONES:
    SETTABLE[f"pid_{_z}_setpoint_expr"] = "expr"
    SETTABLE[f"pid_{_z}_pv_expr"] = "expr"

# The two locks are not states with a control block; these are the topics the
# Pi's control page sends for its enable / disable buttons.
LOCKS = {
    "pneumatic_control_enabled": "xsphere/commands/pneumatic_control/enable",
    "turbo_control_enabled": "xsphere/commands/turbo_control/enable",
}

# Raw status payloads the dashboard needs beyond the states: whether turbo
# control is allowed at all (config.yaml), and since when each lock was set.
RAW = {
    "pneumatic_control": "xsphere/status/pneumatic_control",
    "turbo_control": "xsphere/status/turbo_control",
    f"turbo_{TURBO}": f"xsphere/status/turbo/{TURBO}",
}

# ----------------------------------------------------------------- history --
# The cards draw the last hour of what changes in real time. The long record
# is InfluxDB on the Pi (what Grafana plots), but it is not reachable from
# here — port 8086 is only open inside the Pi's docker network — and Grafana
# needs a login and refuses to be framed. So the panel keeps its own short
# record of these readings, sampled from the same shared link. It starts with
# the panel (or with the first request, if the lifespan did not start it) and
# lives in memory: a restart begins an empty hour. For anything longer, each
# card links to its Grafana panel.
HISTORY_IDS = (
    ["p_xe_cube", "p_primary_bottle", "p_backup_bottle", "vac_ghs", "vac_outer"]
    + [f"pid_{z}_{s}" for z in ZONES for s in ("pv", "setpoint", "output")]
    + [f"pneumatic_{v}" for v in PNEUMATIC] + [f"valve_{v}" for v in VESSELS]
    + [f"turbo_{TURBO}_frequency"]
)
HISTORY_EVERY_S = 5.0
HISTORY_KEEP_S = 2 * 3600.0

# Grafana panels on the slow-control dashboard, for the cards' "↗ Grafana" links.
GRAFANA_DASHBOARD = "xsphere-slowcontrol"
GRAFANA_PANELS = {"pressure": 8, "vacuum": 9, "valves": 11, "temperature": 13,
                  "heaters": 17}


class History:
    """A ring of (time, values) samples of HISTORY_IDS from a slow link.

    Booleans are stored as 1 / 0 and anything missing, invalid or non-numeric as
    None, so a gap in the record shows as a gap, not as a value."""

    def __init__(self, link, every_s: float = HISTORY_EVERY_S,
                 keep_s: float = HISTORY_KEEP_S) -> None:
        import collections
        import threading
        self.link = link
        self.every_s = every_s
        self._rows = collections.deque(maxlen=int(keep_s / every_s) + 1)
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None

    @staticmethod
    def _num(rec):
        if not rec or rec.get("freshness") == "invalid":
            return None
        v = rec.get("value")
        if isinstance(v, bool):
            return 1 if v else 0
        if isinstance(v, (int, float)):
            return float(v)
        return None

    def sample(self, now=None) -> None:
        import time
        snap = self.link.snapshot()
        # Only a live snapshot is recorded: a frozen one (ok False, every state
        # stale) becomes a gap, not an hour of flat lines.
        states = (snap.get("states") or {}) if snap.get("ok") else {}
        row = tuple(self._num(states.get(i)) for i in HISTORY_IDS)
        with self._lock:
            self._rows.append((now if now is not None else time.time(), row))

    def start(self) -> None:
        import threading
        if self._thread is not None:
            return
        self._stop.clear()

        def loop():
            while not self._stop.is_set():
                try:
                    self.sample()
                except Exception:
                    pass                      # a sampler must never die
                self._stop.wait(self.every_s)

        self._thread = threading.Thread(target=loop, name="slowpanel-history", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        t, self._thread = self._thread, None
        if t is not None:
            t.join(timeout=self.every_s + 2)

    def series(self, minutes: float = 60.0, points: int = 180) -> dict:
        """The last `minutes`, in at most `points` bins: the mean of each bin for
        a reading, the max for a valve (open at any time in the bin shows)."""
        import time
        minutes = max(1.0, min(float(minutes), HISTORY_KEEP_S / 60.0))
        points = max(10, min(int(points), 2000))
        t1 = time.time()
        t0 = t1 - minutes * 60.0
        with self._lock:
            rows = [r for r in self._rows if r[0] >= t0]
        # A record younger than the window (the panel just started) is drawn
        # across the whole plot rather than as a sliver at its right edge.
        if rows and rows[0][0] > t0:
            t0 = min(rows[0][0], t1 - 60.0)
        # Never more bins than samples: a bin narrower than the sampling
        # interval is mostly empty, and a line of lone points draws nothing.
        points = max(10, min(points, int((t1 - t0) / self.every_s)))
        width = (t1 - t0) / points
        bins = [[] for _ in range(points)]
        for t, row in rows:
            bins[min(points - 1, int((t - t0) / width))].append(row)
        boolean = {i: i.startswith(("pneumatic_", "valve_")) for i in HISTORY_IDS}
        out = {i: [] for i in HISTORY_IDS}
        ts = []
        for k, b in enumerate(bins):
            ts.append(round(t0 + (k + 1) * width, 1))
            for j, sid in enumerate(HISTORY_IDS):
                vals = [r[j] for r in b if r[j] is not None]
                if not vals:
                    out[sid].append(None)
                elif boolean[sid]:
                    out[sid].append(max(vals))
                else:
                    out[sid].append(sum(vals) / len(vals))
        first = rows[0][0] if rows else None
        return {"t0": round(t0, 1), "t1": round(t1, 1), "every_s": self.every_s,
                "since": first, "t": ts, "series": out}


def grafana_links(link) -> dict:
    """Deep links to the slow-control Grafana panels, or {} if there is no Pi.

    XSPHERE_GRAFANA_URL overrides the base (a remote hostname, say); otherwise
    it is the slow-control host on Grafana's port."""
    import os
    from urllib.parse import urlsplit
    base = os.environ.get("XSPHERE_GRAFANA_URL", "").rstrip("/")
    if not base:
        d = link.describe() if link is not None else {}
        if d.get("kind") != "http" or not d.get("url"):
            return {}
        host = urlsplit(d["url"]).hostname
        if not host:
            return {}
        base = f"http://{host}:3000"
    dash = f"{base}/d/{GRAFANA_DASHBOARD}"
    links = {"dashboard": f"{dash}?from=now-6h&to=now"}
    for name, pid in GRAFANA_PANELS.items():
        links[name] = f"{dash}?viewPanel=panel-{pid}&from=now-6h&to=now"
    return links

# An expression is evaluated by slow control over its own aliases (rtd1..6,
# tc1..4, DF<n>, ...). This only keeps out what could not be one. Empty is
# refused too: on the Pi an empty expression clears the zone's, and a stray
# Enter in a blank box must not do that.
_EXPR = re.compile(r"(?:\s*(?:\d+(?:\.\d*)?|\.\d+|rtd[1-6]|tc[1-4]|D[FS]\d+|C\d+"
                   r"|[-+*/()]))+\s*")

_KEEP = ("value", "unit", "label", "freshness", "kind", "values", "age_s")


def _trim(rec: dict) -> dict:
    return {k: rec[k] for k in _KEEP if k in rec}


def _coerce(kind, value):
    """The value for a SETTABLE kind, or ValueError. Strict: no truthy strings."""
    if kind == "bool":
        if isinstance(value, bool):
            return value
        raise ValueError("expected true or false")
    if kind == "expr":
        if not isinstance(value, str):
            raise ValueError("expected an expression, e.g. 165 or rtd3+3")
        value = value.strip()
        if not (0 < len(value) <= 64 and _EXPR.fullmatch(value)):
            raise ValueError("an expression is up to 64 characters of numbers, "
                             "rtd1..rtd6, tc1..tc4, DF<n> / DS<n> / C<n> and "
                             "+ - * / ( )")
        return value
    if isinstance(kind, tuple):
        if value in kind:
            return value
        raise ValueError(f"expected one of {', '.join(kind)}")
    raise ValueError(f"unknown kind {kind!r}")


def build_payload(template: dict, value) -> dict:
    """The Pi's control-page rule: "$value" -> value, "$value01" -> 1 or 0."""
    out = {}
    for k, v in template.items():
        out[k] = value if v == "$value" else (1 if value else 0) if v == "$value01" else v
    return out


def create_app(link):
    """The /slow sub-app over a ``slowlink.SlowLink``."""
    from fastapi import Body, FastAPI, HTTPException

    app = FastAPI(title="slow control (dashboard subset)")
    app.state.link = link
    history = History(link)
    app.state.history = history
    # The panel's lifespan starts the recorder with the rig (panel.py); a
    # request starts it too, so a panel built some other way still records.
    app.state.start = history.start
    app.state.stop = history.stop
    links = grafana_links(link)

    @app.get("/api/state")
    def state():
        history.start()
        snap = link.snapshot()
        states = snap.get("states") or {}
        raw = snap.get("raw") or {}
        return {
            "ok": bool(snap.get("ok")),
            "error": snap.get("error") or "",
            "age_s": snap.get("age_s"),
            "link": link.describe(),
            "grafana": links,
            "states": {i: _trim(states[i]) for i in SHOWN if i in states},
            "raw": {name: (raw.get(topic) or {}).get("payload")
                    for name, topic in RAW.items()},
        }

    @app.get("/api/history")
    def get_history(minutes: float = 60.0, points: int = 180):
        """The last hour (by default) of HISTORY_IDS, binned for sparklines."""
        history.start()
        return history.series(minutes, points)

    @app.post("/api/set")
    def set_state(payload: dict = Body(default_factory=dict)):
        sid = str(payload.get("id", ""))
        if sid in LOCKS:
            kind = "bool"
        elif sid in SETTABLE:
            kind = SETTABLE[sid]
        else:
            raise HTTPException(403, f"{sid or 'that'} cannot be set from the "
                                     "dashboard — use the slow-control page")
        try:
            value = _coerce(kind, payload.get("value"))
        except ValueError as exc:
            raise HTTPException(422, f"{sid}: {exc}")

        if sid in LOCKS:
            topic, body = LOCKS[sid], {"enabled": value}
        else:
            snap = link.snapshot()
            if not snap.get("ok"):
                raise HTTPException(503, f"slow control: {snap.get('error') or 'unavailable'}")
            control = ((snap.get("states") or {}).get(sid) or {}).get("control")
            if not control or not control.get("topic"):
                raise HTTPException(409, f"slow control offers no control for {sid}")
            topic, body = control["topic"], build_payload(control.get("payload") or {}, value)
        try:
            link.command(topic, body)
        except (RuntimeError, ValueError) as exc:
            raise HTTPException(502, str(exc))
        return {"ok": True, "id": sid, "topic": topic, "payload": body}

    return app
