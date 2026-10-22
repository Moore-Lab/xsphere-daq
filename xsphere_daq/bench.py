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
from typing import List, Optional

from . import shot as shotmod

MAX_ARM_MIN = 12 * 60
MAX_WATCH_S = 120.0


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
        self.current: Optional[str] = None
        defaults = (rig.config.get("bench") or {})
        self.defaults = {
            "minutes": float(defaults.get("arm_minutes", 60)),
            "max_burst_s": float(defaults.get("max_burst_s", 3)),
            "budget_s": float(defaults.get("budget_s", 30)),
            "min_gap_s": float(defaults.get("min_gap_s", 15)),
        }
        self.arm_state = {"until": 0.0, "max_burst_s": 0.0, "budget_s": 0.0,
                          "min_gap_s": 0.0, "used_s": 0.0, "bursts": 0, "by": ""}
        self.last_burst_end = 0.0

    # ---------------------------------------------------------------- arming --
    def arming(self) -> dict:
        a = dict(self.arm_state)
        left = a["until"] - time.time()
        a["armed"] = left > 0
        a["minutes_left"] = round(max(0.0, left) / 60.0, 1)
        a["budget_left_s"] = round(max(0.0, a["budget_s"] - a["used_s"]), 2)
        gap = self.last_burst_end + a["min_gap_s"] - time.time()
        a["next_burst_in_s"] = round(max(0.0, gap), 1)
        a["defaults"] = dict(self.defaults)
        return a

    def arm(self, minutes: float, max_burst_s: float, budget_s: float,
            min_gap_s: float, by: str = "operator") -> dict:
        minutes, max_burst_s = float(minutes), float(max_burst_s)
        budget_s, min_gap_s = float(budget_s), float(min_gap_s)
        if minutes <= 0:
            return self.disarm(by)
        cap = self.rig.neb_max_s
        if not 0 < max_burst_s <= cap:
            raise ValueError(f"max_burst_s must be within 0-{cap:g} s (experiment.json)")
        if not max_burst_s <= budget_s <= 3600:
            raise ValueError("budget_s must be at least max_burst_s and at most 3600 s")
        if not 0 <= min_gap_s <= 3600:
            raise ValueError("min_gap_s must be within 0-3600 s")
        self.arm_state = {"until": time.time() + min(minutes, MAX_ARM_MIN) * 60.0,
                          "max_burst_s": max_burst_s, "budget_s": budget_s,
                          "min_gap_s": min_gap_s, "used_s": 0.0, "bursts": 0, "by": by}
        self.journal("arm", by, text=(f"AI bursts armed for {minutes:g} min: up to "
                                      f"{max_burst_s:g} s each, {budget_s:g} s in all, "
                                      f"{min_gap_s:g} s apart"))
        return self.arming()

    def disarm(self, by: str = "operator") -> dict:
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
        self.arm_state["used_s"] += float(seconds)
        self.arm_state["bursts"] += 1

    def _check_ai_burst(self, seconds: float) -> None:
        a = self.arming()
        if not a["armed"]:
            raise NotArmed("AI bursts are not armed. Ask the operator to arm them on "
                           "the Experiment tab (they choose the limits).")
        if seconds > a["max_burst_s"] + 1e-9:
            raise NotArmed(f"{seconds:g} s is longer than the armed maximum of "
                           f"{a['max_burst_s']:g} s per burst")
        if seconds > a["budget_left_s"] + 1e-9:
            raise NotArmed(f"only {a['budget_left_s']:g} s of the {a['budget_s']:g} s "
                           f"nebulizing budget is left; ask the operator to re-arm")
        if a["next_burst_in_s"] > 0:
            raise NotArmed(f"wait {a['next_burst_in_s']:g} s more: the operator asked "
                           f"for {a['min_gap_s']:g} s between bursts")

    # -------------------------------------------------------------- capture --
    def burst(self, nebulize_s: float, *, operator: bool = False, override: bool = False,
              pre_s: float = 1.5, post_s: float = 12.0,
              cameras: Optional[List[str]] = None, record: bool = True,
              note: str = "") -> dict:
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
                if not ready["ready"]:
                    raise NotReady(ready)
                if spend:
                    self.arm_state["used_s"] += nebulize_s
                    self.arm_state["bursts"] += 1
            elif not ready["ready"] and not override:
                raise NotReady(ready)
            if spend:
                decided.update(ready, override=bool(operator and not ready["ready"]))
            return ready

        return self._capture("burst", nebulize_s, by="operator" if operator else "ai",
                             pre_s=pre_s, post_s=post_s, cameras=cameras, record=record,
                             note=note, gate=lambda: check(False),
                             pre_fire=lambda: check(True), decided=decided)

    def watch(self, seconds: float, *, operator: bool = False,
              cameras: Optional[List[str]] = None, record: bool = False,
              note: str = "") -> dict:
        seconds = float(seconds)
        if not 2.0 <= seconds <= MAX_WATCH_S:
            raise ValueError(f"watch for 2-{MAX_WATCH_S:g} s")
        return self._capture("watch", 0.0, by="operator" if operator else "ai",
                             pre_s=1.0, post_s=seconds - 1.0, cameras=cameras,
                             record=record, note=note)

    def _capture(self, kind: str, neb: float, *, by: str, pre_s: float, post_s: float,
                 cameras, record: bool, note: str, gate=None, pre_fire=None,
                 decided: Optional[dict] = None) -> dict:
        roles = [r.get("role") for r in self.rig.roles]
        cams = list(cameras) if cameras else roles
        bad = [c for c in cams if c not in roles]
        if bad:
            raise ValueError(f"unknown camera role(s) {bad}; roles: {roles}")
        if not 0.5 <= float(pre_s) <= 10 or not 0 <= float(post_s) <= MAX_WATCH_S:
            raise ValueError("pre_s within 0.5-10 s, post_s within 0-120 s")
        if not self.rig.action_lock.acquire(blocking=False):
            raise Busy("busy: a run list or another capture is using the cameras and "
                       "nebulizer; try again when it finishes")
        try:
            # From here a stop is honoured: clear the flag FIRST, then name the
            # capture, so a stop pressed while the checks below run is neither
            # wiped nor reported as "nothing running".
            self._abort.clear()
            oid = datetime.now().strftime(f"{kind}_%Y%m%d_%H%M%S")
            out = os.path.join(self.obs_root, oid)
            self.current = oid
            # Checked under the lock, so two requests cannot both pass a check
            # that only one of them may.
            if gate is not None:
                gate()
            spec = {"pre_s": float(pre_s), "nebulize_s": neb, "post_s": float(post_s),
                    "cameras": cams, "record": bool(record), "sample_hz": 20.0,
                    "label": oid}
            try:
                rec = shotmod.run_shot(self.rig, spec, out, self._abort, pre_fire=pre_fire)
            except (NotReady, NotArmed) as exc:
                # Refused at the instant of firing: nothing fired, nothing spent.
                self.journal("refused", by, obs=oid,
                             text=f"{kind} not fired: {exc}")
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
                                    "checked": "at firing",
                                    "summary": decided.get("summary")}
            with open(os.path.join(out, "shot.json"), "w", encoding="utf-8") as fh:
                json.dump(rec, fh, indent=1, default=str)
            self.journal(kind, by, obs=oid, text=note, record=rec)
            return rec
        finally:
            self.current = None
            self.rig.action_lock.release()

    def stop(self) -> None:
        self._abort.set()
        self.rig.nebulizer_off()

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
