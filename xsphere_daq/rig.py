"""The rig as an experiment sees it: cameras by role, the nebulizer, slow control.

One object, built by the panel from what it already owns (the camera sessions,
the DG822 session) plus a link to slow control, and shared by the /experiment
API, the run executor and, through them, the AI. It turns experiment.json into
behaviour:

* cameras are addressed by ROLE (closeup, wide, topdown, scatter), never by
  serial, so a run list or an AI prompt survives a camera being swapped;
* ``conditions()`` is the one consolidated status: the curated slow-control
  signals, the saturation picture computed from them, the nebulizer, and each
  camera's health;
* ``set_control`` is the only path to an actuator, and it re-checks the
  experiment.json limits itself, so a bug upstream in run validation still
  cannot push a setpoint out of bounds.

The camera side leans on the dock's CameraSession directly (engine.latest,
render, record_start/stop): the same in-process objects the dock's own
endpoints call, which keeps a shot's frame sampling free of HTTP and JPEG.
"""

from __future__ import annotations

import collections
import fnmatch
import json
import os
import threading
import time
from typing import Dict, List, Optional, Tuple

from . import readiness, saturation

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "experiment.json")
# What each slow-control register physically is, from the 2026-10-22 system study
# (docs/system-model.md). The register view joins it onto the live values.
SENSOR_MAP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sensor_map.json")


# The Pi's registers carry their group; a simulated one may not. Same names.
_GROUPS = (("p_", "pressure"), ("vac_", "vacuum"), ("t_", "temperature"),
           ("r_", "temperature"), ("dt_vertical", "derived"), ("dt_longitudinal", "derived"),
           ("dt_", "temperature"), ("pid_", "pid"), ("gradient_", "gradient"),
           ("level_", "level"), ("valve_", "valve"), ("pneumatic_", "pneumatic"),
           ("nge_", "heater_supply"), ("turbo_", "turbo"), ("env_", "environment"),
           ("pv_interlock", "interlock"), ("interlocks_", "service"), ("service_", "service"))


def _guess_group(sid: str) -> str:
    for prefix, g in _GROUPS:
        if sid.startswith(prefix):
            return g
    return "other"


def load_sensor_map(path: str = SENSOR_MAP_PATH) -> List[dict]:
    try:
        with open(path, encoding="utf-8") as fh:
            return list(json.load(fh).get("rows") or [])
    except (OSError, ValueError):
        return []


def _mtime(path: str) -> Optional[float]:
    try:
        return os.path.getmtime(path)
    except OSError:
        return None

HISTORY_EVERY_S = 5.0
HISTORY_HOURS = 24


def load_config(path: str = CONFIG_PATH) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if f == f else None                    # NaN -> None


class Rig:
    def __init__(self, sessions: dict, rigol, slow, config: Optional[dict] = None, *,
                 chopper=None) -> None:
        self.sessions = sessions or {}
        self.rigol = rigol                          # DG822Session or None
        self.slow = slow                            # slowlink.SlowLink
        # chopper_link.ChopperLink or None. Read through its snapshot only: a
        # condition read runs before and after every shot, and must never wait
        # on the chopper's serial link.
        self.chopper_link = chopper
        self.config = config if config is not None else load_config()
        self.roles: List[dict] = list(self.config.get("cameras", []))
        self.controls: Dict[str, dict] = dict(self.config.get("controls", {}))
        neb = self.config.get("nebulizer") or {}
        self.neb_channel = int(neb.get("rigol_channel", 1))
        self.neb_max_s = float(neb.get("max_seconds", 30))
        self._hist = collections.deque(maxlen=int(HISTORY_HOURS * 3600 / HISTORY_EVERY_S))
        self._hist_stop = threading.Event()
        self._hist_thread: Optional[threading.Thread] = None
        self.runner = None                          # set by experiment.create_app
        # One capture or run at a time: a burst, a watch and a run list's steps
        # all drive the same cameras and nebulizer (bench.py, runs.py).
        self.action_lock = threading.Lock()
        # When each measured reading last changed, for the stuck-sensor flag;
        # fed by the history sampler every HISTORY_EVERY_S (readiness.py).
        self.tracker = readiness.StuckTracker()
        self.sensor_map = load_sensor_map()
        self._sensor_map_mtime = _mtime(SENSOR_MAP_PATH)

    # ------------------------------------------------------------ cameras --
    def override_roles(self, spec: str) -> None:
        """Re-point roles at other cameras: "wide=sim-2,closeup=sim" (--roles).

        For a simulated panel, or a camera swapped for the day, without editing
        experiment.json. A role not yet in the file is added.
        """
        for part in filter(None, (p.strip() for p in (spec or "").split(","))):
            role, _, cam = part.partition("=")
            role, cam = role.strip(), cam.strip()
            if not role or not cam:
                raise ValueError(f"--roles wants role=camera pairs, got {part!r}")
            r = self.role(role)
            if r is None:
                self.roles.append({"role": role, "camera": cam, "label": role})
            else:
                r["camera"] = cam

    def role(self, role: str) -> Optional[dict]:
        for r in self.roles:
            if r.get("role") == role:
                return r
        return None

    def session(self, role: str):
        """The CameraSession playing ``role``, or None (not configured / not in the roster)."""
        r = self.role(role)
        if r is None:
            # Accept a raw camera name too, so a rig without roles still works.
            return self.sessions.get(role)
        return self.sessions.get(r.get("camera"))

    def camera_status(self) -> List[dict]:
        out = []
        for r in self.roles:
            s = self.sessions.get(r.get("camera"))
            d = {"role": r.get("role"), "label": r.get("label", ""),
                 "camera": r.get("camera"), "present": s is not None}
            if s is not None:
                d.update({"ok": bool(s.ok), "error": s.error or "",
                          "rec_state": s.rec_state,
                          "fps": round(s.engine.acquisition_fps, 1),
                          "exposure_us": s.status_exposure_us})
            out.append(d)
        return out

    def frame(self, role: str):
        s = self.session(role)
        if s is None or not s.ok:
            return None
        return s.fresh_frame()

    def to8(self, role: str, data):
        s = self.session(role)
        return s.to8(data) if s is not None else data

    def look_image(self, role: str, width: int = 800):
        """One downscaled BGR frame of ``role`` now, or None."""
        import cv2
        s = self.session(role)
        if s is None or not s.ok:
            return None
        frame = s.fresh_frame()
        if frame is None:
            return None
        try:
            bgr = s.render(frame, status=False, max_width=int(width))
        except TypeError:                           # a dock without max_width
            bgr = s.render(frame, status=False)
        if bgr.shape[1] > width:
            h = int(round(bgr.shape[0] * width / bgr.shape[1]))
            bgr = cv2.resize(bgr, (int(width), h), interpolation=cv2.INTER_AREA)
        return bgr

    def look_jpeg(self, role: str, width: int = 800, quality: int = 85) -> Optional[bytes]:
        """One labelled, downscaled frame for a person or a model to look at."""
        import cv2
        bgr = self.look_image(role, width)
        if bgr is None:
            return None
        r = self.role(role) or {"role": role, "label": ""}
        label = f"{r.get('role')}: {r.get('label', '')}  ({r.get('camera', role)})"
        cv2.putText(bgr, label, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(bgr, label, (8, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                    (80, 220, 255), 1, cv2.LINE_AA)
        ok, jpg = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, int(quality)])
        return jpg.tobytes() if ok else None

    # ---------------------------------------------------------- nebulizer --
    def chopper_state(self) -> dict:
        """The optical chopper as the records keep it. Never raises, no I/O.

        A failure here would cost the shot record it is part of (conditions()
        runs unguarded around every shot), so anything unexpected becomes an
        error string instead.
        """
        if self.chopper_link is None:
            return {"available": False, "error": "no chopper in this panel"}
        try:
            return self.chopper_link.summary()
        except Exception as exc:
            return {"available": False, "error": f"{type(exc).__name__}: {exc}"}

    def nebulizer(self, fresh: bool = False) -> dict:
        """The nebulizer channel's state. ``fresh`` asks the instrument itself
        whether the output is on (one SCPI query), and ``output`` is None when
        it cannot: the session's cache does not see the output switched at the
        generator's front panel until a page polls /rigol/api/state, and keeps
        old values when reads start failing. Decisions to fire, conditions()
        and the history ask; settings and availability checks use the cache."""
        d = {"available": False, "channel": self.neb_channel,
             "label": (self.config.get("nebulizer") or {}).get("label", "")}
        if self.rigol is None:
            d["error"] = "no signal generator in this panel (--rigol off or unavailable)"
            return d
        try:
            ch = self.rigol.channel(self.neb_channel)
            st = self.rigol.state(refresh=False)
        except Exception as exc:
            d["error"] = f"{type(exc).__name__}: {exc}"
            return d
        d.update({
            "available": bool(st.get("connected")), "sim": bool(st.get("sim")),
            "error": st.get("error", ""),
            "output": bool(ch.get("output")), "off_at": ch.get("off_at"),
            "function": ch.get("function"), "frequency": ch.get("frequency"),
            "amplitude": ch.get("amplitude"), "offset": ch.get("offset"),
        })
        if fresh and d["available"] and hasattr(self.rigol, "require"):
            try:
                with self.rigol.lock:
                    _, out = self.rigol.require()
                    on = out.get_state(self.neb_channel)
                    # No reply is how a dead session (the generator re-arrived
                    # on USB) shows when no /rigol page is polling: let the
                    # session check, and close itself if the link is gone, so
                    # every view stops reporting a connected generator.
                    if on is None and hasattr(self.rigol, "check_link") and not \
                            self.rigol.check_link(f"the panel's read of CH{self.neb_channel}'s "
                                                  f"output got no reply"):
                        d["error"] = self.rigol.error
            except Exception as exc:
                on, d["error"] = None, f"could not read CH{self.neb_channel}: {exc}"
            if on is None:
                d["available"], d["output"] = False, None
                d["error"] = d.get("error") or f"could not read CH{self.neb_channel}'s output"
            else:
                d["output"] = bool(on)
            d["read_from_instrument"] = True
        return d

    def nebulize(self, seconds: float) -> dict:
        """Switch the nebulizer on for ``seconds``. The generator session's own
        timer switches it off, so a runner that dies mid-shot cannot leave it
        driving."""
        if self.rigol is None:
            raise RuntimeError("no signal generator: cannot nebulize")
        seconds = float(seconds)
        if not 0 < seconds <= self.neb_max_s:
            raise ValueError(f"nebulize for 0 < s <= {self.neb_max_s:g} (experiment.json)")
        return self.rigol.set_output(self.neb_channel, True, seconds=seconds)

    def nebulizer_off(self) -> None:
        if self.rigol is None:
            return
        try:
            self.rigol.set_output(self.neb_channel, False)
        except Exception:
            pass

    # ------------------------------------------------------- slow control --
    def slow_snapshot(self) -> dict:
        return self.slow.snapshot()

    @staticmethod
    def _value(states: dict, sid: str, need_fresh: bool = False):
        st = states.get(sid) or {}
        if need_fresh and st.get("freshness") not in ("fresh", None):
            return None
        return st.get("value")

    @staticmethod
    def _steady(states: dict, sid: str):
        """A fresh reading's 60 s mean when the store keeps one, else its value.

        Single cube-RTD samples scatter 0.25-0.85 K, more than the superheats
        and spreads that matter; 60 s means are good to <0.1 K. A stale or
        invalid reading gives None (docs/system-model.md §6.2)."""
        st = states.get(sid) or {}
        if st.get("freshness") not in ("fresh", None):
            return None
        avg = (st.get("avg") or {}).get("avg_60s")
        return avg if isinstance(avg, (int, float)) and not isinstance(avg, bool) \
            else st.get("value")

    def saturation(self, states: Optional[dict] = None) -> dict:
        cfg = self.config.get("saturation") or {}
        if states is None:
            states = self.slow_snapshot().get("states", {})
        p = _num(self._steady(states, cfg.get("pressure", "p_xe_cube")))
        walls = {name: _num(self._steady(states, sid))
                 for name, sid in (cfg.get("walls") or {}).items()}
        return saturation.assess(p, walls, cfg.get("gas", "xenon"))

    # ----------------------------------------------------------- controls --
    def control_value(self, name: str, snap: Optional[dict] = None) -> Tuple[Optional[float], str]:
        """(current value, "" or why it is unknown) for a control in experiment.json."""
        c = self.controls.get(name)
        if c is None:
            return None, f"unknown control {name!r}"
        if c["kind"] == "slow":
            snap = snap or self.slow_snapshot()
            st = (snap.get("states") or {}).get(c["readback"])
            if not st:
                return None, snap.get("error") or f"slow control has no {c['readback']}"
            if st.get("freshness") not in ("fresh", None):
                return None, f"{c['readback']} is {st.get('freshness')}"
            return _num(st.get("value")), ""
        if c["kind"] == "rigol":
            if self.rigol is None:
                return None, "no signal generator"
            try:
                return _num(self.rigol.channel(self.neb_channel).get(c["param"])), ""
            except Exception as exc:
                return None, f"{type(exc).__name__}: {exc}"
        return None, f"control {name!r} has unknown kind {c.get('kind')!r}"

    def check_value(self, name: str, value: float) -> str:
        """'' if ``value`` is inside the control's hard limits, else the reason."""
        c = self.controls.get(name)
        if c is None:
            return f"unknown control {name!r} (allowed: {', '.join(self.controls)})"
        if not isinstance(value, (int, float)) or value != value:
            return f"{name}: value must be a number"
        if not c["min"] <= value <= c["max"]:
            return (f"{name} = {value:g} {c.get('unit', '')} is outside "
                    f"[{c['min']:g}, {c['max']:g}]")
        return ""

    def set_control(self, name: str, value: float, *, prev: Optional[float] = None) -> None:
        """Write one setpoint. Limits and step size are re-checked here."""
        why = self.check_value(name, value)
        if why:
            raise ValueError(why)
        c = self.controls[name]
        if prev is not None and abs(value - prev) > c["max_step"] + 1e-9:
            raise ValueError(f"{name}: a {abs(value - prev):g} {c.get('unit', '')} jump "
                             f"exceeds max_step {c['max_step']:g}")
        if c["kind"] == "slow":
            req = self.config.get("requires") or {}
            snap = self.slow_snapshot()
            states = snap.get("states") or {}
            for sid, want in req.items():
                have = self._value(states, sid)
                if have != want:
                    raise RuntimeError(f"slow control {sid} is {have!r}, need {want!r}")
            self.slow.command(c["topic"], {c["key"]: float(value)})
        elif c["kind"] == "rigol":
            if self.rigol is None:
                raise RuntimeError("no signal generator")
            self.rigol.set_params(self.neb_channel, {c["param"]: float(value)})
        else:
            raise RuntimeError(f"control {name!r} has unknown kind {c.get('kind')!r}")

    # ------------------------------------------- plausibility, readiness --
    def flags(self, states: Optional[dict] = None) -> List[dict]:
        if states is None:
            states = self.slow_snapshot().get("states") or {}
        return readiness.flags(self.config, states, self.tracker)

    def readiness(self, snap: Optional[dict] = None, fresh: bool = True) -> dict:
        """Is the rig fit to nebulize now? See readiness.py. ``fresh`` (the
        default, for decisions to fire) reads the generator's output from the
        instrument rather than the session's cache."""
        snap = snap if snap is not None else self.slow_snapshot()
        states = snap.get("states") or {}
        fl = self.flags(states)
        res = readiness.evaluate(self.config, snap, self.saturation(states), fl,
                                 self.nebulizer(fresh=fresh))
        res["flags"] = fl
        res["summary"] = readiness.summary(res)
        return res

    # --------------------------------------------------------- conditions --
    def conditions(self) -> dict:
        snap = self.slow_snapshot()
        states = snap.get("states") or {}
        signals = {}
        for sig in self.config.get("signals", []):
            sid = sig["id"]
            st = states.get(sid)
            if st is None:
                signals[sid] = {"value": None, "freshness": "missing",
                                "group": sig.get("group", "")}
                continue
            signals[sid] = {"value": st.get("value"), "unit": st.get("unit") or "",
                            "label": st.get("label") or sid,
                            "freshness": st.get("freshness"),
                            "group": sig.get("group", "")}
        sat = self.saturation(states)
        neb = self.nebulizer(fresh=True)            # what rig_status and the tabs show
        fl = self.flags(states)
        ready = readiness.evaluate(self.config, snap, sat, fl, neb)
        ready["summary"] = readiness.summary(ready)
        return {
            "time": time.time(),
            "slow": {**self.slow.describe(), "ok": snap.get("ok"),
                     "error": snap.get("error", ""), "age_s": snap.get("age_s"),
                     "signals": signals},
            "saturation": sat,
            "flags": fl,
            "readiness": ready,
            "nebulizer": neb,
            "chopper": self.chopper_state(),
            "cameras": self.camera_status(),
        }

    def _compact(self) -> dict:
        snap = self.slow_snapshot()
        states = snap.get("states") or {}
        self.tracker.update(states, readiness.watched_signals(self.config))
        sat = self.saturation(states)
        row = {"t": round(time.time(), 1)}
        cfg = self.config.get("saturation") or {}
        row["p_mbar"] = _num(self._value(states, cfg.get("pressure", "p_xe_cube"), True))
        for name, w in (sat.get("walls") or {}).items():
            row[f"t_{name}"] = w.get("t_k")
        row["tsat_k"] = sat.get("tsat_k")
        row["max_superheat_k"] = sat.get("max_superheat_k")
        row["min_superheat_k"] = sat.get("min_superheat_k")
        for sid in ("gradient_base", "gradient_dv", "gradient_dl"):
            row[sid] = _num(self._value(states, sid))
        # Asked of the generator, not its session's cache: runs and lab-book
        # entries time the mist by this column, and on 2026-10-29 the cache kept
        # an output switched off outside the panel at "on" for a minute. One
        # query a tick under the session's lock (ready below uses it too); None
        # when the generator cannot be asked.
        neb = self.nebulizer(fresh=True)
        row["nebulizer_on"] = neb.get("output") if neb.get("available") else None
        row["liquid_possible"] = sat.get("liquid_possible")
        fl = readiness.flags(self.config, states, self.tracker)
        # A string, not a list: history is also served as CSV (agent_mcp history).
        row["flags"] = ";".join(sorted({f["id"] for f in fl})) or None
        row["ready"] = readiness.evaluate(self.config, snap, sat, fl, neb)["ready"]
        run = self.runner.current_summary() if self.runner is not None else None
        row["run"] = run.get("id") if run else None
        return row

    # ------------------------------------------------------------ history --
    def start(self) -> None:
        if self._hist_thread is not None:
            return
        self._hist_stop.clear()

        def loop():
            while not self._hist_stop.is_set():
                try:
                    self._hist.append(self._compact())
                except Exception:
                    pass                            # a status sampler must not die
                self._hist_stop.wait(HISTORY_EVERY_S)

        self._hist_thread = threading.Thread(target=loop, name="experiment-history",
                                             daemon=True)
        self._hist_thread.start()

    def stop(self) -> None:
        self._hist_stop.set()
        t, self._hist_thread = self._hist_thread, None
        if t is not None:
            t.join(timeout=HISTORY_EVERY_S + 5)

    # -------------------------------------------------------- proprioception --
    def _sensor_rows(self) -> List[dict]:
        """sensor_map.json, re-read when the file changes, so a corrected
        annotation shows without a panel restart. A file that fails to parse
        (say, mid-edit) keeps the rows already loaded."""
        mtime = _mtime(SENSOR_MAP_PATH)
        if mtime is not None and mtime != self._sensor_map_mtime:
            self._sensor_map_mtime = mtime
            rows = load_sensor_map(SENSOR_MAP_PATH)
            if rows:
                self.sensor_map = rows
        return self.sensor_map

    def annotation(self, sid: str) -> dict:
        """The sensor-map row for a register: an exact id beats a pattern."""
        rows = self._sensor_rows()
        exact = [r for r in rows if sid in (r.get("match") or [])]
        if exact:
            return exact[0]
        for r in rows:
            if any(fnmatch.fnmatchcase(sid, pat) for pat in r.get("match") or []):
                return r
        return {}

    def registers(self, group: Optional[str] = None) -> dict:
        """The slow-control register matrix, grouped, with what each register
        physically is (sensor_map.json) and any plausibility flag on it now.
        "fresh" only means a message arrived: the flags and the notes say
        whether to believe it (docs/system-model.md §6)."""
        snap = self.slow_snapshot()
        states = snap.get("states") or {}
        fl = self.flags(states)
        on: Dict[str, List[str]] = {}
        for f in fl:
            for sid in f.get("signals") or []:
                on.setdefault(sid, []).append(f"{f['id']}:{f['severity']}")
        groups: Dict[str, List[dict]] = {}
        counts = {"fresh": 0, "stale": 0, "invalid": 0}
        for sid, st in sorted(states.items(), key=lambda kv: ((kv[1] or {}).get("group") or "",
                                                              kv[0])):
            st = st or {}
            fr = st.get("freshness")
            if fr in counts:
                counts[fr] += 1
            g = st.get("group") or _guess_group(sid)
            if group and g != group:
                continue
            a = self.annotation(sid)
            groups.setdefault(g, []).append({
                "id": sid, "value": st.get("value"), "unit": st.get("unit") or "",
                "freshness": fr, "age_s": st.get("age_s"),
                "avg60": (st.get("avg") or {}).get("avg_60s"),
                "label": st.get("label") or "",
                "physical": a.get("physical", ""), "location": a.get("location", ""),
                "device": a.get("device", ""), "known": a.get("health", ""),
                "use_for": a.get("use_for", ""), "flags": on.get(sid, []),
            })
        raw = snap.get("raw") or {}
        extra = {}
        for topic in ("xsphere/sensors/pressure/ghs/setra/4",):
            if topic in raw:
                extra[topic] = (raw[topic] or {}).get("payload")
        return {"slow": {**self.slow.describe(), "ok": snap.get("ok"),
                         "error": snap.get("error", ""), "age_s": snap.get("age_s")},
                "counts": counts, "groups": groups, "flags": fl, "extra": extra,
                "notes_from": "2026-10-22 system study (docs/system-model.md)"}

    def history(self, minutes: float = 60.0, every: int = 1) -> List[dict]:
        cut = time.time() - float(minutes) * 60.0
        rows = [r for r in list(self._hist) if r.get("t", 0) >= cut]
        return rows[::max(1, int(every))]
