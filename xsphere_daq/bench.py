"""The AI at the bench: one burst, watch the mist, say what it saw, go again.

This is the everyday way the AI takes part, and it is deliberately small. The
operator runs the experiment: sets temperatures and pressure, and does the
procedures only a person at the rig knows (getting xenon back off the walls,
say). The AI is an extra pair of eyes. It fires one short nebulizer burst while
every camera is sampled, looks at the result, comments, and asks to see it again,
under these conditions or the next ones. Nothing has to be exported: each burst
is filed with the conditions it was taken at.

    burst   nebulize for a few seconds and capture (shot.py), then file it as an
            observation: film, contact sheets, curves, conditions, metrics.
            The AI may only burst while the operator has ARMED it, and only
            when the rig is READY (readiness.py: liquid possible, readings
            believable, the operator's thresholds met), within the limits
            chosen when arming:
              max_burst_s  longest single burst
              budget_s     total nebulizing time for the whole arming
              min_gap_s    pause between bursts
              minutes      when the arming expires by itself
            Nebulizing for long enough puts xenon on the walls, which takes a
            procedure to undo, so the budget is the guard that matters.
            Arming is the operator's "AI access" switch (one button on the
            dashboard and on the Experiment tab, with the default limits).
            It also VOUCHES for the conditions: readiness thresholds the
            operator has not set stop blocking the AI while access is on.
            Thresholds they did set still bind, and so do the built-in checks
            (slow control answering, readings fresh and believable,
            interlocks, liquid physically possible, generator ready).
            The operator's own burst needs no arming. It needs the operator
            key (experiment.py), and it may override a failed readiness check
            (the override is filed in the journal). Who is calling is decided
            by that key and nothing else: a request that says "by: operator"
            without it is treated as the AI.
    watch   the same capture with nothing fired, for when the operator
            nebulizes by hand, or just to look. Needs no arming.
    note    a line in the journal: the AI's reading of a burst, a suggestion,
            or what the operator changed between bursts.

The journal (runs/journal.jsonl) is the shared record: every burst and watch
with its conditions and numbers, every note, in time order. It is what a new
conversation reads to catch up.

One capture at a time: bursts, watches and run lists share the rig's
action_lock, so a burst never collides with a run list's shot.
"""

from __future__ import annotations

import json
import os
import threading
import time
from datetime import datetime
from typing import Callable, List, Optional

from . import shot as shotmod

MAX_ARM_MIN = 24 * 60   # Lucas 11-26: arms last 24 h (aicontrol rails arm_hours 24)
NEB_WINDOW_S = 24 * 3600.0   # with Instrument On: the budget is a share of any 24 h
MAX_WATCH_S = 120.0


def default_budget_s(bench_cfg: dict, minutes: Optional[float] = None) -> float:
    """The nebulizing budget for an arm of ``minutes`` (default: the config's own
    arm time), from experiment.json "bench". ``budget_fraction`` is a share of
    the arm time (Lucas 2026-11-26: 10 %, so 24 h allows 144 min of nebulizing);
    a fixed ``budget_s`` is the older form and wins when given."""
    cfg = bench_cfg or {}
    if "budget_s" in cfg:
        return float(cfg["budget_s"])
    if minutes is None:
        minutes = float(cfg.get("arm_minutes", 60))
    frac = cfg.get("budget_fraction")
    if frac is None:
        return 30.0
    return round(float(frac) * float(minutes) * 60.0, 1)
# A burst ends this long after every camera has gone quiet (post_s is only the
# most it runs): as soon as the event is over, the way a person watching would.
QUIET_S = 3.0
# Long runs are watched by snapshots this often, not by one long video.
MONITOR_EVERY_S = 20.0


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


class Busy(RuntimeError):
    """Something else is capturing or driving the nebulizer right now."""


class NotArmed(PermissionError):
    """The AI asked to nebulize outside what the operator armed."""


class NotReady(RuntimeError):
    """The rig is not fit to nebulize (readiness.py); ``.readiness`` says why."""

    def __init__(self, res: dict) -> None:
        self.readiness = res
        super().__init__(res.get("summary") or "not ready to nebulize")


class Bench:
    def __init__(self, rig, root: str) -> None:
        self.rig = rig
        self.root = root                              # runs/ ; created on first write
        self.obs_root = os.path.join(root, "obs")
        self.journal_path = os.path.join(root, "journal.jsonl")
        self._jlock = threading.Lock()
        self._abort = threading.Event()
        self._finish = threading.Event()              # "seen enough": end and file
        self.current: Optional[str] = None
        self._live: dict = {}                         # the running capture, as it runs
        self.last_done: Optional[dict] = None         # how the last capture ended
        self._mon_stop = threading.Event()
        self._mon_thread: Optional[threading.Thread] = None
        self._mon_live: dict = {}
        self._mon_last: Optional[dict] = None
        defaults = (rig.config.get("bench") or {})
        self._bench_cfg = dict(defaults)
        self.defaults = {
            "minutes": float(defaults.get("arm_minutes", 60)),
            "max_burst_s": float(defaults.get("max_burst_s", 3)),
            "budget_s": default_budget_s(defaults),
            "min_gap_s": float(defaults.get("min_gap_s", 15)),
        }
        if "budget_s" not in defaults and defaults.get("budget_fraction") is not None:
            self.defaults["budget_fraction"] = float(defaults["budget_fraction"])
        self.arm_state = {"until": 0.0, "max_burst_s": 0.0, "budget_s": 0.0,
                          "min_gap_s": 0.0, "used_s": 0.0, "bursts": 0, "by": "",
                          "vouch": False}
        self.last_burst_end = 0.0
        # Instrument On/Off (instrument.py, Lucas 2026-12-20): when the panel
        # sets this to a callable returning (allowed, why, by), the arm IS the
        # instrument's nebulizer tick, with no expiry, and the budget is
        # budget_fraction of any 24 h (the AI's spending is kept here).
        self.instrument_gate: Optional[Callable[[], tuple]] = None
        self._ai_spent: List[tuple] = []              # (time, seconds), last 24 h

    # ---------------------------------------------------------------- arming --
    def _spend(self, seconds: float) -> None:
        self.arm_state["used_s"] += float(seconds)
        self.arm_state["bursts"] += 1
        now = time.time()
        self._ai_spent = [(t, s) for t, s in self._ai_spent if now - t < NEB_WINDOW_S]
        self._ai_spent.append((now, float(seconds)))

    def _instrument_arming(self) -> dict:
        try:
            ok, why, by = self.instrument_gate()
        except Exception as exc:                      # never open up on an error
            ok, why, by = False, f"could not read the instrument: {exc}", ""
        now = time.time()
        recent = [(t, s) for t, s in self._ai_spent if now - t < NEB_WINDOW_S]
        used = round(sum(s for _, s in recent), 2)
        budget = default_budget_s(self._bench_cfg, NEB_WINDOW_S / 60.0)
        gap_s = self.defaults["min_gap_s"]
        gap = self.last_burst_end + gap_s - now
        return {"mode": "instrument", "until": None, "indefinite": True,
                "armed": bool(ok), "on": bool(ok), "why_not": "" if ok else why,
                "minutes_left": None, "max_burst_s": self.defaults["max_burst_s"],
                "budget_s": budget, "budget_window_h": NEB_WINDOW_S / 3600.0,
                "used_s": used, "bursts": len(recent),
                "budget_left_s": round(max(0.0, budget - used), 2),
                "min_gap_s": gap_s, "next_burst_in_s": round(max(0.0, gap), 1),
                "by": by or "", "vouch": bool(ok), "defaults": dict(self.defaults)}

    def arming(self) -> dict:
        if self.instrument_gate is not None:
            return self._instrument_arming()
        a = dict(self.arm_state)
        left = a["until"] - time.time()
        a["armed"] = left > 0
        a["on"] = a["armed"]                          # "AI access" on the dashboard
        a["minutes_left"] = round(max(0.0, left) / 60.0, 1)
        a["budget_left_s"] = round(max(0.0, a["budget_s"] - a["used_s"]), 2)
        gap = self.last_burst_end + a["min_gap_s"] - time.time()
        a["next_burst_in_s"] = round(max(0.0, gap), 1)
        a["defaults"] = dict(self.defaults)
        return a

    def budget_for(self, minutes: float) -> float:
        """The default nebulizing budget for an arm of this many minutes."""
        return default_budget_s(self._bench_cfg, min(float(minutes), MAX_ARM_MIN))

    def arm(self, minutes: float, max_burst_s: float, budget_s: float,
            min_gap_s: float, by: str = "operator", vouch: bool = True) -> dict:
        minutes, max_burst_s = float(minutes), float(max_burst_s)
        budget_s, min_gap_s = float(budget_s), float(min_gap_s)
        if minutes <= 0:
            return self.disarm(by)
        cap = self.rig.neb_max_s
        if not 0 < max_burst_s <= cap:
            raise ValueError(f"max_burst_s must be within 0-{cap:g} s (experiment.json)")
        if not max_burst_s <= budget_s <= MAX_ARM_MIN * 60:
            raise ValueError(f"budget_s must be at least max_burst_s and at most "
                             f"{MAX_ARM_MIN * 60:g} s")
        if not 0 <= min_gap_s <= 3600:
            raise ValueError("min_gap_s must be within 0-3600 s")
        self.arm_state = {"until": time.time() + min(minutes, MAX_ARM_MIN) * 60.0,
                          "max_burst_s": max_burst_s, "budget_s": budget_s,
                          "min_gap_s": min_gap_s, "used_s": 0.0, "bursts": 0, "by": by,
                          "vouch": bool(vouch)}
        self.journal("arm", by, text=(f"AI access on for {minutes:g} min: bursts up to "
                                      f"{max_burst_s:g} s each, {budget_s:g} s in all, "
                                      f"{min_gap_s:g} s apart"
                                      + ("; the operator vouches for unset thresholds"
                                         if vouch else "")))
        return self.arming()

    def vouched(self, ready: dict) -> bool:
        """True when the only thing keeping ``ready`` from READY is thresholds the
        operator has not set, and their AI access (with vouching) is on. A check
        that fails, built in or set, is never vouched for."""
        a = self.arming()
        return bool(a["armed"] and a.get("vouch") and not ready.get("ready")
                    and not ready.get("failing") and ready.get("unset"))

    def ai_may_fire(self, ready: dict) -> bool:
        return bool(ready.get("ready")) or self.vouched(ready)

    def ai_verdict(self, ready: dict) -> dict:
        """May the AI burst right now, and if not, why: arming, limits, readiness."""
        try:
            self._check_ai_burst(min(0.1, self.arming()["max_burst_s"] or 0.1))
        except NotArmed as exc:
            return {"allowed": False, "why": str(exc)}
        if ready.get("ready"):
            return {"allowed": True, "why": "AI access on and the rig is READY"}
        if self.vouched(ready):
            return {"allowed": True,
                    "why": "AI access on; the operator vouches for the thresholds they "
                           "have not set (" + ", ".join(ready.get("unset") or []) + "), "
                           "and every built-in check passes"}
        return {"allowed": False,
                "why": "not ready: " + ", ".join(ready.get("failing") or [])
                       + (" failing" if ready.get("failing") else "")}

    def disarm(self, by: str = "operator") -> dict:
        if self.instrument_gate is not None:          # nothing to disarm: see instrument.py
            return self.arming()
        was = self.arming()
        self.arm_state["until"] = 0.0
        if was["armed"]:
            self.journal("arm", by, text=f"AI bursts disarmed after {was['bursts']} "
                                         f"burst(s), {was['used_s']:g} s nebulized")
        return self.arming()

    def charge_ai(self, seconds: float) -> None:
        """Check AI nebulizing against the arming and spend it. For a run list's
        shot step from an AI-submitted run (runs.py), so run lists draw on the
        same budget as bursts. The caller holds rig.action_lock."""
        self._check_ai_burst(seconds)
        self._spend(seconds)

    def _check_controls(self) -> None:
        """The controls lock (controls.py): while the operator holds the
        controls, or has returned them and the AI has not yet re-checked, the
        AI does not nebulize or record, by HTTP or from a run list."""
        gate = getattr(self, "controls_gate", None)
        if gate is None:
            return
        ok, why = gate()
        if not ok:
            raise NotArmed(why)

    def _check_ai_burst(self, seconds: float) -> None:
        self._check_controls()
        a = self.arming()
        if not a["armed"] and a.get("mode") == "instrument":
            raise NotArmed(a.get("why_not") or "the instrument does not allow AI bursts")
        if not a["armed"]:
            raise NotArmed("AI bursts are not armed: AI access is off. Ask the operator "
                           "to turn on AI access (the button on the dashboard, or arm "
                           "on the Experiment tab with their own limits).")
        if seconds > a["max_burst_s"] + 1e-9:
            raise NotArmed(f"{seconds:g} s is longer than the armed maximum of "
                           f"{a['max_burst_s']:g} s per burst")
        if seconds > a["budget_left_s"] + 1e-9:
            if a.get("mode") == "instrument":
                raise NotArmed(f"only {a['budget_left_s']:g} s of the {a['budget_s']:g} s "
                               f"the AI may nebulize in any 24 h is left")
            raise NotArmed(f"only {a['budget_left_s']:g} s of the {a['budget_s']:g} s "
                           f"nebulizing budget is left; ask the operator to re-arm")
        if a["next_burst_in_s"] > 0:
            raise NotArmed(f"wait {a['next_burst_in_s']:g} s more: the operator asked "
                           f"for {a['min_gap_s']:g} s between bursts")

    # -------------------------------------------------------------- capture --
    def burst(self, nebulize_s: float, *, operator: bool = False, override: bool = False,
              pre_s: float = 1.5, post_s: float = 12.0,
              cameras: Optional[List[str]] = None, record: bool = True,
              note: str = "", wait: bool = True,
              until_quiet_s: Optional[float] = QUIET_S,
              quiet_on: Optional[List[str]] = None) -> dict:
        """One burst. ``operator`` must come from a verified operator key, never
        from what the request says about itself. The AI needs arming and a
        READY rig; the operator needs a READY rig unless ``override``.

        Decided twice: once before anything is recorded (fail fast), and again
        at the instant of firing (``pre_fire``), because waiting for the
        recorders plus the pre-roll can take minutes, and a rig that was READY
        then may not be now. The AI's budget is spent only at that second
        check, so a burst that never fires costs nothing."""
        nebulize_s = float(nebulize_s)
        if not 0 < nebulize_s <= self.rig.neb_max_s:
            raise ValueError(f"nebulize_s must be within 0-{self.rig.neb_max_s:g} s")
        decided: dict = {}                            # the readiness that let it fire

        def check(spend: bool) -> dict:
            ready = self.rig.readiness()
            if not operator:
                self._check_ai_burst(nebulize_s)
                if not self.ai_may_fire(ready):
                    raise NotReady(ready)
                if spend:
                    self._spend(nebulize_s)
            elif not ready["ready"] and not override:
                raise NotReady(ready)
            if spend:
                decided.update(ready, override=bool(operator and not ready["ready"]),
                               vouched=bool(not operator and not ready["ready"]))
            return ready

        return self._capture("burst", nebulize_s, by="operator" if operator else "ai",
                             pre_s=pre_s, post_s=post_s, cameras=cameras, record=record,
                             note=note, gate=lambda: check(False),
                             pre_fire=lambda: check(True), decided=decided, wait=wait,
                             until_quiet_s=until_quiet_s, quiet_on=quiet_on)

    def watch(self, seconds: float, *, operator: bool = False,
              cameras: Optional[List[str]] = None, record: bool = False,
              note: str = "", wait: bool = True, until_quiet_s: Optional[float] = None,
              quiet_on: Optional[List[str]] = None) -> dict:
        """A capture with nothing fired. With ``until_quiet_s`` it ends that long
        after the last thing seen, but only once something has been seen: a
        watch is usually waiting for the operator's hand burst."""
        seconds = float(seconds)
        if not 2.0 <= seconds <= MAX_WATCH_S:
            raise ValueError(f"watch for 2-{MAX_WATCH_S:g} s")
        if not operator and record:
            self._check_controls()            # recording is a control (controls.py)
        return self._capture("watch", 0.0, by="operator" if operator else "ai",
                             pre_s=1.0, post_s=seconds - 1.0, cameras=cameras,
                             record=record, note=note, wait=wait,
                             until_quiet_s=until_quiet_s, quiet_on=quiet_on)

    def _capture(self, kind: str, neb: float, *, by: str, pre_s: float, post_s: float,
                 cameras, record: bool, note: str, gate=None, pre_fire=None,
                 decided: Optional[dict] = None, wait: bool = True,
                 until_quiet_s: Optional[float] = None,
                 quiet_on: Optional[List[str]] = None) -> dict:
        roles = [r.get("role") for r in self.rig.roles]
        cams = list(cameras) if cameras else roles
        bad = [c for c in cams if c not in roles]
        if bad:
            raise ValueError(f"unknown camera role(s) {bad}; roles: {roles}")
        if not 0.5 <= float(pre_s) <= 10 or not 0 <= float(post_s) <= MAX_WATCH_S:
            raise ValueError("pre_s within 0.5-10 s, post_s within 0-120 s")
        bad = [c for c in (quiet_on or []) if c not in cams]
        if bad:
            raise ValueError(f"quiet_on names camera(s) not in this capture: {bad}")
        if until_quiet_s is not None and not 0.5 <= float(until_quiet_s) <= MAX_WATCH_S:
            raise ValueError("until_quiet_s within 0.5-120 s (or none: run to post_s)")
        if not self.rig.action_lock.acquire(blocking=False):
            raise Busy("busy: a run list or another capture is using the cameras and "
                       "nebulizer; try again when it finishes")
        try:
            # From here a stop is honoured: clear the flag FIRST, then name the
            # capture, so a stop pressed while the checks below run is neither
            # wiped nor reported as "nothing running".
            self._abort.clear()
            self._finish.clear()
            oid = datetime.now().strftime(f"{kind}_%Y%m%d_%H%M%S")
            out = os.path.join(self.obs_root, oid)
            self.current = oid
            self._live = {"id": oid, "kind": kind, "by": by, "note": note,
                          "started": _now_iso(), "phase": "starting"}
            # Checked under the lock, so two requests cannot both pass a check
            # that only one of them may.
            if gate is not None:
                gate()
            spec = {"pre_s": float(pre_s), "nebulize_s": neb, "post_s": float(post_s),
                    "cameras": cams, "record": bool(record), "sample_hz": 20.0,
                    "label": oid, "until_quiet_s": until_quiet_s, "quiet_on": quiet_on,
                    "quiet_needs_event": kind == "watch"}
        except BaseException:
            self.current = None
            self.rig.action_lock.release()
            raise
        if wait:
            return self._run(kind, oid, out, spec, by, note, pre_fire, decided)

        def background():
            try:
                self._run(kind, oid, out, spec, by, note, pre_fire, decided)
            except Exception:                         # _run filed it in last_done
                pass

        threading.Thread(target=background, name=f"bench-{oid}", daemon=True).start()
        return {"id": oid, "kind": kind, "by": by, "running": True,
                "max_s": round(float(pre_s) + neb + float(post_s), 2),
                "until_quiet_s": until_quiet_s}

    def _run(self, kind: str, oid: str, out: str, spec: dict, by: str, note: str,
             pre_fire, decided: Optional[dict]) -> dict:
        """Run a capture that _capture has claimed (the lock is held) and file it.
        Releases the lock however it ends; the outcome lands in ``last_done``."""
        try:
            try:
                rec = shotmod.run_shot(self.rig, spec, out, self._abort, pre_fire=pre_fire,
                                       finish=self._finish, live=self._live)
            except (NotReady, NotArmed) as exc:
                # Refused at the instant of firing: nothing fired, nothing spent.
                self.journal("refused", by, obs=oid,
                             text=f"{kind} not fired: {exc}")
                self.last_done = {"id": oid, "kind": kind, "by": by, "ended": "refused",
                                  "error": str(exc)}
                raise
            except Exception as exc:
                self.last_done = {"id": oid, "kind": kind, "by": by, "ended": "error",
                                  "error": f"{type(exc).__name__}: {exc}"}
                raise
            finally:
                if kind == "burst" and decided:
                    self.last_burst_end = time.time()
            rec.update({"id": oid, "kind": kind, "by": by, "note": note})
            if decided:
                rec["readiness"] = {"ready": decided.get("ready"),
                                    "failing": decided.get("failing"),
                                    "unset": decided.get("unset"),
                                    "override": bool(decided.get("override")),
                                    "vouched": bool(decided.get("vouched")),
                                    "checked": "at firing",
                                    "summary": decided.get("summary")}
            with open(os.path.join(out, "shot.json"), "w", encoding="utf-8") as fh:
                json.dump(rec, fh, indent=1, default=str)
            self.journal(kind, by, obs=oid, text=note, record=rec)
            self.last_done = {"id": oid, "kind": kind, "by": by, "ended": rec.get("ended"),
                              "end_s": (rec.get("timeline_s") or {}).get("end"),
                              "metrics": shotmod.digest(rec), "error": None}
            return rec
        finally:
            self.current = None
            self.rig.action_lock.release()

    def stop(self) -> None:
        self._abort.set()
        self._mon_stop.set()
        self.rig.nebulizer_off()

    def finish(self) -> bool:
        """End the running capture now and file it normally (not aborted): the
        observer has seen enough. True when something was running."""
        running = self.current is not None
        self._finish.set()
        return running

    def live(self) -> dict:
        """What a person glancing over would want: the running capture (phase,
        elapsed, each camera's activity now and how long all have been quiet),
        the last one's outcome, and any monitor."""
        cur = dict(self._live) if self.current else None
        return {"capturing": self.current, "capture": cur, "last": self.last_done,
                "monitor": self.monitor_status()}

    # -------------------------------------------------------------- monitor --
    def monitor_start(self, minutes: float = 30.0, every_s: float = MONITOR_EVERY_S,
                      cameras: Optional[List[str]] = None, by: str = "ai",
                      note: str = "") -> dict:
        """Snapshots of every camera every ``every_s`` for a run of minutes or
        more, without video (shot.run_monitor). Runs beside bursts: it only
        reads frames, so it does not take the action lock."""
        if self._mon_thread is not None and self._mon_thread.is_alive():
            raise Busy(f"a monitor is already running ({self._mon_live.get('id')}); "
                       "stop it first")
        minutes, every_s = float(minutes), float(every_s)
        if not 0 < minutes <= shotmod.MONITOR_MAX_MIN:
            raise ValueError(f"minutes within 0-{shotmod.MONITOR_MAX_MIN}")
        if not 1.0 <= every_s <= 600:
            raise ValueError("every_s within 1-600 s")
        roles = [r.get("role") for r in self.rig.roles]
        cams = list(cameras) if cameras else roles
        bad = [c for c in cams if c not in roles]
        if bad:
            raise ValueError(f"unknown camera role(s) {bad}; roles: {roles}")
        oid = datetime.now().strftime("monitor_%Y%m%d_%H%M%S")
        out = os.path.join(self.obs_root, oid)
        spec = {"every_s": every_s, "minutes": minutes, "cameras": cams, "label": oid}
        self._mon_stop.clear()
        self._mon_live = {"id": oid, "by": by, "note": note, "started": _now_iso(),
                          "every_s": every_s, "minutes": minutes}

        def run():
            try:
                rec = shotmod.run_monitor(self.rig, spec, out, self._mon_stop,
                                          live=self._mon_live)
                rec.update({"id": oid, "by": by, "note": note})
                with open(os.path.join(out, "shot.json"), "w", encoding="utf-8") as fh:
                    json.dump(rec, fh, indent=1, default=str)
                ch = rec.get("changing_at") or []
                summary = (f"monitor: {rec.get('snapshots')} snapshots every {every_s:g} s, "
                           f"ended {rec.get('ended')}; "
                           + (f"cameras changing at {len(ch)} snapshot(s), first at "
                              f"{ch[0]['t']:g} s ({', '.join(ch[0]['cameras'])})"
                              if ch else "no camera changing between snapshots"))
                self.journal("monitor", by, obs=oid,
                             text=(note + " | " if note else "") + summary)
                self._mon_last = {"id": oid, "ended": rec.get("ended"),
                                  "snapshots": rec.get("snapshots"), "summary": summary,
                                  "error": None}
            except Exception as exc:
                self._mon_last = {"id": oid, "ended": "error",
                                  "error": f"{type(exc).__name__}: {exc}"}

        self._mon_thread = threading.Thread(target=run, name=f"bench-{oid}", daemon=True)
        self._mon_thread.start()
        return {"id": oid, "running": True, "every_s": every_s, "minutes": minutes,
                "cameras": cams}

    def monitor_stop(self) -> dict:
        self._mon_stop.set()
        th = self._mon_thread
        if th is not None:
            th.join(timeout=10)
        return self.monitor_status()

    def monitor_status(self) -> dict:
        running = self._mon_thread is not None and self._mon_thread.is_alive()
        return {"running": running, "live": dict(self._mon_live) if running else None,
                "last": self._mon_last}

    # --------------------------------------------------------------- glance --
    def glance_jpeg(self, width: int = 400) -> Optional[bytes]:
        """Every camera now, in one picture, each labelled with what the running
        capture or monitor says about it: the thing to look at every few seconds."""
        import cv2
        import numpy as np
        cap = self._live if self.current else None
        mon = self._mon_live if self.monitor_status()["running"] else None
        tiles, labels = [], []
        for r in self.rig.roles:
            role = r.get("role")
            img = self.rig.look_image(role, width=int(width))
            if img is None:
                img = np.full((int(width * 0.75), int(width), 3), 30, np.uint8)
            lab = role
            c = ((cap or {}).get("cameras") or {}).get(role)
            if c:
                lab += (f"  {'ACTIVE' if c.get('active') else 'quiet'}  "
                        f"spot {c.get('spot')}  haze {c.get('diffuse')} DN")
            elif mon:
                m = (((mon.get("last") or {}).get("cameras") or {}).get(role) or {})
                sl = m.get("since_last") or {}
                lab += (f"  {'CHANGING' if m.get('changing') else 'steady'}  "
                        f"since last: haze {sl.get('diffuse')} DN")
            tiles.append(img)
            labels.append(lab)
        if not tiles:
            return None
        if cap:
            head = (f"{cap.get('id')}  {cap.get('phase')}  t={cap.get('elapsed_s')} s  "
                    f"quiet for {cap.get('quiet_for_s')} s")
        elif mon:
            head = (f"{mon.get('id')}  snapshot {mon.get('snapshots')}  "
                    f"t={mon.get('elapsed_s')} s  changing: {mon.get('changing') or 'none'}")
        else:
            head = "nothing capturing"
        head += "  " + datetime.now().strftime("%H:%M:%S")
        return shotmod.jpeg(shotmod._grid(tiles, labels, head, 2))

    # -------------------------------------------------------------- journal --
    def journal(self, kind: str, by: str, *, text: str = "", obs: Optional[str] = None,
                record: Optional[dict] = None) -> dict:
        e = {"t": _now_iso(), "ts": round(time.time(), 2), "kind": kind, "by": by}
        if obs:
            e["obs"] = obs
        if text:
            e["text"] = str(text)
        cond = None
        if record is not None:
            # Filed when the capture ends; dated when it started, which is when
            # the operator saw it happen.
            if record.get("started"):
                e["t"] = str(record["started"])[:19] + str(record["started"])[23:]
            cond = (record.get("conditions_before") or {})
            e["nebulize_s"] = (record.get("spec") or {}).get("nebulize_s")
            neb = record.get("nebulizer") or {}
            e["nebulizer"] = {k: neb.get(k) for k in ("frequency", "amplitude", "offset")}
            e["metrics"] = shotmod.digest(record)
            if record.get("readiness"):
                e["readiness"] = record["readiness"]
            if record.get("aborted"):
                e["aborted"] = True
            if record.get("warnings"):
                e["warnings"] = record["warnings"]
        elif kind == "note":
            cond = shotmod._lean(self.rig.conditions())
        if cond is not None:
            e["conditions"] = _conditions_line(cond)
        os.makedirs(self.root, exist_ok=True)
        with self._jlock, open(self.journal_path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(e, default=str) + "\n")
        return e

    def entries(self, limit: int = 50) -> List[dict]:
        if not os.path.isfile(self.journal_path):
            return []
        with self._jlock, open(self.journal_path, encoding="utf-8") as fh:
            lines = fh.readlines()
        out = []
        for line in lines[-max(1, int(limit)):]:
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
        return out

    def obs_dir(self, oid: str) -> Optional[str]:
        d = os.path.realpath(os.path.join(self.obs_root, oid))
        root = os.path.realpath(self.obs_root)
        if not d.startswith(root + os.sep) or not os.path.isfile(os.path.join(d, "shot.json")):
            return None
        return d

    def obs(self, oid: str) -> Optional[dict]:
        d = self.obs_dir(oid)
        if d is None:
            return None
        with open(os.path.join(d, "shot.json"), encoding="utf-8") as fh:
            return json.load(fh)


def _conditions_line(cond: dict) -> dict:
    """The conditions a journal entry keeps: enough to compare bursts by."""
    sat = cond.get("saturation") or {}
    sig = cond.get("signals") or {}
    walls = {k: {"t_k": w.get("t_k"), "superheat_k": w.get("superheat_k")}
             for k, w in (sat.get("walls") or {}).items()}
    return {
        "p_mbar": sat.get("p_mbar"), "tsat_k": sat.get("tsat_k"), "walls": walls,
        "spread_k": sat.get("spread_k"), "summary": sat.get("summary"),
        "liquid_possible": sat.get("liquid_possible"),
        "gradient": {k: sig.get(k) for k in ("gradient_mode", "gradient_base",
                                             "gradient_dv", "gradient_dl")},
        "slow_ok": cond.get("slow_ok"),
    }
