"""The live rig on the netlist: registers mapped onto the P&ID's tags, plus what a person says about
the parts nobody can read, plus a simulator started from both.

Three things live here:

- ``read_tags``: every tag the slow control reads or commands (gauges, TIs, level sensors, the LN2
  solenoids, the pneumatics, the turbo, the heaters), with its register, freshness and plausibility,
  and the commanded value beside the actual one where there are both.
- ``HandStates``: what a person sets on the gas page for what has no register: hand valves, needle
  openings, burst disks, the backing pump, the regulator's knob, a dead level sensor, the gas in a
  volume no gauge sees, and how much is condensed where a gauge can only see the vapour pressure.
  Kept in a JSON file, every change appended to a log beside it.
- ``LiveModel``: builds a ``GasNet`` from the two (``build``), checks the gauges against the valve
  states (``checks``: two gauges in one zone that disagree mean a valve set open is really shut, or a
  gauge is wrong), and runs what-ifs from the live state (``forecast``): "if SV-1 opened now, what
  would the gauges do over the next hour?". Nothing here writes to the rig.
"""

from __future__ import annotations

import json
import math
import os
import threading
import heapq
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Tuple

from . import load_netlist, rig_paths            # first: it puts flow-suite on the path
from flowsuite.sim.explain import check
from flowsuite.sim.model import (BurstDisk, ChamberBody, GasNet, Needle, Pump, Regulator, Valve,
                                 _natkey, _truthy, fmt_p)

# The manometers (the Setras: positive-pressure gauges) bottom out around 1 mbar (Lucas 12-21):
# below this a reading is offset, not pressure. A gauge's own floor_mbar overrides it.
MANOMETER_FLOOR_MBAR = 1.0
# How far two Setras in one volume may disagree, as a fraction of the larger full scale.
SETRA_TOL = 0.005
# A heater setpoint outside this band is an interlock placeholder (3 K / 500 K), not a setpoint.
SETPOINT_BAND = (50.0, 400.0)
LN2_KG_PER_L = 0.807          # liquid nitrogen at 77 K, 1 atm


def _utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def flatten(regs: Optional[dict]) -> Dict[str, dict]:
    """The register matrix (rig.registers()) as {id: row}."""
    out: Dict[str, dict] = {}
    for rows in ((regs or {}).get("groups") or {}).values():
        for r in rows:
            if isinstance(r, dict) and "id" in r:
                out[r["id"]] = r
    return out


def usable(row: Optional[dict]) -> bool:
    return bool(row) and row.get("freshness") == "fresh" and row.get("value") is not None


def _num(v) -> Optional[float]:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


# --------------------------------------------------------------------------- hand-set states

HAND_KINDS = {
    "valve": "open / closed",
    "needle": "opening 0-1 (0 = shut)",
    "burst": "intact / ruptured",
    "pump": "on / off",
    "regulator": "delivery pressure, mbar abs",
    "vessel": "liquid / dry (for a level sensor that is dead)",
    "dewar": "litres of LN2",
    "gas": "pressure in a volume no gauge sees, mbar",
    "cond": "condensed xenon, mmol",
}


class HandStates:
    """What a person says about the parts nobody can read. Keys are tags ("XV-7", "PV-2", "BD-3",
    "VP-1", "RG-1", "JK-2", "DW-1"), or "gas:<tag>" (the pressure in that part's volume) and
    "cond:<tag>" (mmol condensed there). A value of None forgets the key."""

    def __init__(self, path: Optional[str] = None):
        self.path = path
        self.lock = threading.Lock()
        self.values: Dict[str, dict] = {}
        if path and os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    self.values = json.load(f).get("values", {})
            except (OSError, ValueError):
                self.values = {}

    def get(self, key: str, default=None):
        with self.lock:
            v = self.values.get(key)
        return default if v is None else v["value"]

    def all(self) -> Dict[str, dict]:
        with self.lock:
            return {k: dict(v) for k, v in self.values.items()}

    def set(self, key: str, value, by: str = "") -> dict:
        with self.lock:
            if value is None or value == "":
                self.values.pop(key, None)
                entry = {"value": None}
            else:
                entry = {"value": value, "utc": _utc(), "by": by}
                self.values[key] = entry
            self._save(key, value, by)
        return entry

    def _save(self, key, value, by) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"about": "gas page: what a person set for the parts nobody can read",
                       "values": self.values}, f, indent=1)
        os.replace(tmp, self.path)
        log = os.path.splitext(self.path)[0] + ".log.jsonl"
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps({"utc": _utc(), "key": key, "value": value, "by": by}) + "\n")


def parse_hand(sim: GasNet, key: str, value):
    """Check and normalise a hand-set value for `key`; raises ValueError with a reason."""
    if value is None or value == "":
        return None
    if key.startswith(("gas:", "cond:")):
        what, ref = key.split(":", 1)
        if ref not in sim.net.components:
            raise ValueError(f"{ref} is not in the netlist")
        v = _num(value)
        if v is None or v < 0:
            raise ValueError(f"{key}: give a number >= 0 ({HAND_KINDS[what]})")
        return v
    if key not in sim.net.components:
        raise ValueError(f"{key} is not in the netlist")
    kind = sim.kind.get(key)
    if kind == "valve":
        return "open" if _truthy(value) else "closed"
    if kind == "needle":
        if isinstance(value, str) and _num(value) is None:
            return 1.0 if _truthy(value) else 0.0
        v = _num(value)
        if v is None or not 0 <= v <= 1:
            raise ValueError(f"{key}: an opening from 0 (shut) to 1 (fully open)")
        return v
    if kind == "burst":
        s = str(value).lower()
        if s not in ("intact", "ruptured"):
            raise ValueError(f"{key}: intact or ruptured")
        return s
    if kind == "pump":
        return "on" if _truthy(value) else "off"
    if kind == "regulator":
        v = _num(value)
        if v is None or v <= 0:
            raise ValueError(f"{key}: a delivery pressure in mbar abs")
        return v
    if kind == "vessel":
        s = str(value).lower()
        if s not in ("liquid", "dry"):
            raise ValueError(f"{key}: liquid or dry")
        return s
    if kind == "dewar":
        v = _num(value)
        if v is None or v < 0:
            raise ValueError(f"{key}: litres of LN2")
        return v
    raise ValueError(f"{key} ({sim.net.components[key].type}) is not something you set here")


# --------------------------------------------------------------------------- the live model

def _yes(v) -> Optional[bool]:
    if isinstance(v, bool):
        return v
    if v is None:
        return None
    try:
        return _truthy(v)
    except ValueError:
        return None


class LiveModel:
    """The rig as the registers and the hand-set states describe it, on the netlist."""

    def __init__(self, registers: Callable[[], dict], hand: HandStates, rig: str = "R3-xenon",
                 netlist: Optional[str] = None, params: Optional[str] = None):
        if netlist is None:
            netlist, params = rig_paths(rig)
        self.rig = rig
        self.netlist_path, self.params_path = netlist, params
        self.registers_fn = registers
        self.hand = hand
        self._stamp = None
        self._load()

    def _load(self) -> None:
        stamp = tuple(os.path.getmtime(p) for p in (self.netlist_path, self.params_path) if p)
        if stamp == self._stamp:
            return
        self.net = load_netlist(self.netlist_path)
        self.params = {}
        if self.params_path:
            with open(self.params_path, encoding="utf-8") as f:
                self.params = json.load(f)
        self.params.setdefault("gas", "xenon")
        self._stamp = stamp

    def new_sim(self, room_k: Optional[float] = None) -> GasNet:
        self._load()
        return GasNet(self.net, self.params, room_k=room_k)

    def registers(self) -> Tuple[Dict[str, dict], dict]:
        """({id: row}, status). Never raises: an unreachable slow control is a status."""
        try:
            regs = self.registers_fn() or {}
        except Exception as exc:                      # noqa: BLE001 - reported, not raised
            return {}, {"ok": False, "error": f"cannot read the registers: {exc}"}
        status = dict(regs.get("slow") or {})
        status.setdefault("ok", bool(regs.get("groups")))
        return flatten(regs), status

    # ------------------------------------------------------------------ the tags
    def p(self, ref: str, key: str, default=None):
        return self.params.get("components", {}).get(ref, {}).get(key, default)

    def _row(self, flat, reg) -> dict:
        r = flat.get(reg) if reg else None
        if not r:
            return {"register": reg, "freshness": "missing" if reg else "none"}
        return {"register": reg, "value": r.get("value"), "unit": r.get("unit") or "",
                "freshness": r.get("freshness"), "age_s": r.get("age_s"),
                "flags": r.get("flags") or [], "label": r.get("label") or ""}

    def read_tags(self, sim: GasNet, flat: Dict[str, dict]) -> Dict[str, dict]:
        """What the slow control says about every tag it reads or commands."""
        tags: Dict[str, dict] = {}
        for ref, c in sim.net.components.items():
            kind = sim.kind.get(ref)
            reg = self.p(ref, "register")
            if kind in ("gauge", "analyser") and reg:
                row = self._row(flat, reg)
                row.update(kind="gauge", range_mbar=self.p(ref, "range_mbar"))
                v = _num(row.get("value"))
                dead = _num(self.p(ref, "dead_below_mbar"))
                if v is not None and dead is not None and v < dead:
                    row.update(dead=True, text=f"{v:.3g} mbar: below what it can read, so dead")
                elif v is not None and self.at_ceiling(ref, v):
                    row["ceiling"] = True
                    row["text"] = f"at its ceiling for xenon: at least {v:.2g} mbar"
                elif v is not None and (_num(row.get("range_mbar")) or 0) > 0 and v < self.floor(ref):
                    row.update(floor=True, floor_mbar=self.floor(ref))
                    row["text"] = f"at its floor: below ~{self.floor(ref):g} mbar"
                tags[ref] = row
            elif kind == "thermometer" and reg:
                row = self._row(flat, reg)
                row.update(kind="thermometer", where=self.p(ref, "where", ""))
                tags[ref] = row
            elif kind == "level" and reg:
                row = self._row(flat, reg)
                row.update(kind="level", vessel=sim.sensors.get(ref, (None, None))[1])
                v = _num(row.get("value"))
                e, f = self.p(ref, "empty_v"), self.p(ref, "full_v")
                dead = self.p(ref, "dead_below_v")
                if v is not None and dead is not None and v < float(dead):
                    row.update(dead=True, liquid=None,
                               text=f"{v:.3f} V: dead sensor, so it cannot say")
                elif v is not None and e is not None and f is not None:
                    frac = (v - float(e)) / (float(f) - float(e))
                    row.update(fraction=frac, liquid=bool(frac > 0.15),
                               text=f"{v:.3f} V: {'LN2' if frac > 0.15 else 'no LN2'}"
                                    f" ({max(frac, 0):.0%} of full)")
                tags[ref] = row
            elif kind == "valve" and reg:
                row = self._row(flat, reg)
                row.update(kind=c.type)
                st = _yes(row.get("value"))
                want = flat.get(reg + "_desired", {}).get("value")
                row["state"] = None if st is None else ("open" if st else "closed")
                if want is not None:
                    row["commanded"] = "open" if _yes(want) else "closed"
                for extra in ("relay", "auto_open", "auto_close"):
                    if reg + "_" + extra in flat:
                        row[extra] = flat[reg + "_" + extra].get("value")
                if self.p(ref, "normally"):
                    row["normally"] = self.p(ref, "normally")
                tags[ref] = row
            elif kind == "dewar" and isinstance(self.p(ref, "scale"), dict):
                tags[ref] = self._scale(flat, ref)
            elif kind == "pump" and self.p(ref, "register_prefix"):
                tags[ref] = self._turbo(flat, self.p(ref, "register_prefix"),
                                        float(self.p(ref, "on_above_hz", 600)))
                tags[ref]["label"] = c.label
            elif kind == "heater" and reg:
                row = self._row(flat, reg)
                sp = _num(row.get("value"))
                ok = (usable(flat.get(reg)) and sp is not None and
                      SETPOINT_BAND[0] < sp < SETPOINT_BAND[1] and
                      not _yes(flat.get("pv_interlock_tripped", {}).get("value")))
                row.update(kind="heater", where=self.p(ref, "where", ""), setpoint=sp,
                           active=ok,
                           mode=flat.get(self.p(ref, "mode_register") or "", {}).get("value"),
                           output=_num(flat.get(self.p(ref, "output_register") or "", {}).get("value")),
                           power_w=_num(flat.get(self.p(ref, "power_register") or "", {}).get("value")))
                row["commanded"] = (f"{sp:g} K" if ok else
                                    ("off" if sp is None else f"{sp:g} K: an interlock placeholder, "
                                                              f"so the heater is off"))
                tags[ref] = row
        return tags

    def _scale(self, flat, ref: str) -> dict:
        """The dewar's scale: LN2 = the minute's median gross minus the tare a person entered.
        Only a fresh value counts: a stale minute (someone on the platform, the scale down) is no
        current value, and there is none until a tare is set."""
        sc = self.p(ref, "scale") or {}
        rho = float(self.p(ref, "ln2_kg_per_l", LN2_KG_PER_L))

        def val(key):
            r = flat.get(sc.get(key) or "")
            return _num(r.get("value")) if usable(r) else None

        def flag(key):
            r = flat.get(sc.get(key) or "")
            return _yes(r.get("value")) if usable(r) else None
        ln_row = flat.get(sc.get("ln_kg") or "") or {}
        row = {"kind": "scale", "register": sc.get("ln_kg"),
               "freshness": ln_row.get("freshness", "missing"), "age_s": ln_row.get("age_s"),
               **{k: val(k) for k in ("ln_kg", "ln_lb", "gross_kg", "gross_lb", "tare_kg",
                                      "tare_lb", "live_kg", "live_lb", "samples")},
               "connected": flag("connected"), "stable": flag("stable"), "kg_per_l": rho}
        row["value"] = row["ln_kg"]
        row["litres"] = None if row["ln_kg"] is None else max(0.0, row["ln_kg"]) / rho
        if row["ln_kg"] is not None:
            row["text"] = f"{row['ln_kg']:.1f} kg LN2 ({row['litres']:.0f} L)"
        elif row["connected"] is False:
            row["text"] = "the scale is not answering"
        elif row["tare_kg"] is None:
            row["text"] = ("no tare set" + (f": gross {row['gross_kg']:.1f} kg"
                                           if row["gross_kg"] is not None else ""))
        else:
            row["text"] = ("no current value: the last minute's median is stale (someone on the "
                           "platform, or too few stable readings)")
        return row

    def _turbo(self, flat, prefix: str, on_hz: float) -> dict:
        g = lambda k: flat.get(f"{prefix}_{k}", {}).get("value")      # noqa: E731
        hz = _num(g("frequency"))
        state = g("state")
        fresh = usable(flat.get(f"{prefix}_frequency"))
        on = bool(fresh and hz is not None and hz >= on_hz and not _yes(g("fault")))
        row = {"kind": "turbo", "register": prefix + "_*", "freshness":
               flat.get(f"{prefix}_frequency", {}).get("freshness", "missing"),
               "age_s": flat.get(f"{prefix}_frequency", {}).get("age_s"),
               "on": on if fresh else None, "state": state, "hz": hz,
               "setpoint_hz": _num(g("setpoint")), "power_w": _num(g("power")),
               "mode": g("mode"), "fault": _yes(g("fault")), "warning": _yes(g("warning")),
               "last_error": g("last_error"), "connected": _yes(g("connected"))}
        row["commanded"] = (f"{row['setpoint_hz']:g} Hz ({row['mode']})"
                            if row["setpoint_hz"] is not None else row["mode"])
        row["text"] = ("no data" if not fresh else
                       f"{state}, {hz:g} Hz, {row['power_w']:g} W" if hz is not None and
                       row["power_w"] is not None else str(state))
        return row

    def extras(self, flat: Dict[str, dict]) -> List[dict]:
        out = []
        for x in self.params.get("live", {}).get("extras", []):
            row = dict(x)
            if x.get("kind") == "turbo":
                row.update(self._turbo(flat, x["register_prefix"], float(x.get("on_above_hz", 600))))
                row["kind"] = "turbo"
            else:
                row.update(self._row(flat, x.get("register")))
            out.append(row)
        return out

    # ------------------------------------------------------------------ the simulator
    def build(self, flat: Optional[Dict[str, dict]] = None) -> Tuple[GasNet, dict]:
        """A simulator set to the live state. Returns (sim, info): info says, per tag and per zone,
        where each value came from (register, hand-set, or assumed) and what was assumed."""
        if flat is None:
            flat, _ = self.registers()
        live = self.params.get("live", {})
        room = None
        rr = flat.get(live.get("room_register", ""))
        if usable(rr):
            t = _num(rr["value"])
            if t is not None:
                room = t + 273.15 if live.get("room_unit", "K") == "C" else t
        sim = self.new_sim(room_k=room)
        tags = self.read_tags(sim, flat)
        src: Dict[str, dict] = {}
        assumed: List[str] = []
        hand = self.hand

        def note(ref, source, text):
            src[ref] = {"source": source, "text": text}
            if source == "assumed":
                assumed.append(f"{ref}: {text}")

        # Valves, pumps, needles, burst disks, the regulator.
        for ref in sorted(list(sim.devices) + list(sim.ln2_valves), key=_natkey):
            d = sim._device(ref)
            t = tags.get(ref)
            if isinstance(d, Valve):
                if t and t.get("state") and usable(flat.get(t["register"])):
                    d.set(t["state"] == "open")
                    note(ref, "register", t["state"])
                elif hand.get(ref) is not None:
                    d.set(hand.get(ref) == "open")
                    note(ref, "hand", hand.get(ref))
                else:
                    d.set(False)
                    why = "its register has no fresh value" if t else "nobody has said"
                    note(ref, "assumed", f"closed ({why})")
            elif isinstance(d, Pump):
                if t is not None and t.get("on") is not None:
                    d.set(t["on"])
                    note(ref, "register", "on" if t["on"] else "off")
                elif hand.get(ref) is not None:
                    d.set(hand.get(ref) == "on")
                    note(ref, "hand", hand.get(ref))
                else:
                    # A backing pump: on while the turbo whose outlet it takes runs normally.
                    backs = [r for r, x in sim.devices.items() if isinstance(x, Pump)
                             and x.nb == d.na and (tags.get(r) or {}).get("kind") == "turbo"]
                    turbo_on = any(tags[r].get("on") for r in backs)
                    d.set(turbo_on)
                    who = ", ".join(backs) or "the turbo it backs"
                    note(ref, "assumed", (f"on ({who} runs normally)" if turbo_on
                                          else f"off ({who} is not running)"))
            elif isinstance(d, Needle):
                v = hand.get(ref)
                if v is not None:
                    d.set(float(v))
                    note(ref, "hand", f"{float(v):.0%} open")
                else:
                    d.set(0.0)
                    note(ref, "assumed", "shut (nobody has said)")
            elif isinstance(d, BurstDisk):
                v = hand.get(ref)
                d.set(v or "intact")
                note(ref, "hand" if v else "assumed", v or "intact")
            elif isinstance(d, Regulator):
                v = hand.get(ref)
                if v is not None:
                    d.set(float(v))
                    note(ref, "hand", f"{float(v):g} mbar")
                else:
                    note(ref, "params", f"{d.setpoint:g} mbar (params file)")

        # Heaters.
        for ref, h in sim.heaters.items():
            t = tags.get(ref)
            if t and t.get("active"):
                h.setpoint = float(t["setpoint"])
                note(ref, "register", f"{h.setpoint:g} K")
            else:
                h.setpoint = None
                note(ref, "register" if t else "assumed",
                     "off" + (f" ({t['commanded']})" if t else ""))

        # LN2: the level sensors decide liquid or not; the dewar is hand-set or the params value.
        for ref, (kind, target) in sim.sensors.items():
            if kind != "level":
                continue
            v = sim.vessels[target]
            t = tags.get(ref, {})
            hv = hand.get(target)
            if t.get("liquid") is not None and usable(flat.get(t.get("register"))):
                frac = max(0.0, min(1.0, t.get("fraction", 0.0)))
                level = (max(frac, 0.3) * v.capacity) if t["liquid"] else 0.0
                note(target, "register", f"{'LN2' if t['liquid'] else 'dry'} ({ref})")
            elif hv is not None:
                level = 0.5 * v.capacity if hv == "liquid" else 0.0
                note(target, "hand", hv)
            else:
                level = 0.0
                note(target, "assumed", f"dry ({ref} cannot say, and nobody has said)")
            v.level = level
            v.coldness = 1.0 if level > 0 else 0.0
        for ref in sim.dewars:
            t = tags.get(ref) or {}
            hv = hand.get(ref)
            if t.get("litres") is not None:
                sim.dewars[ref] = float(t["litres"])
                note(ref, "register", f"{t['ln_kg']:.1f} kg LN2 = {t['litres']:.0f} L (the dewar scale)")
            elif hv is not None:
                sim.dewars[ref] = float(hv)
                note(ref, "hand", f"{float(hv):g} L" + (f" (the scale: {t['text']})" if t else ""))
            else:
                note(ref, "params", f"{sim.dewars[ref]:g} L (params file; nobody has said"
                                    + (f"; the scale: {t['text']}" if t else "") + ")")

        # The chamber's thermometers: pinned to the live readings.
        for ref, (kind, target) in sim.sensors.items():
            if kind != "temperature":
                continue
            t = tags.get(ref)
            if t and usable(flat.get(t["register"])) and _num(t.get("value")) is not None:
                sim.set_temperature(ref, float(t["value"]))
                note(ref, "register", f"{float(t['value']):.2f} K")
            else:
                note(ref, "assumed", "the model's own temperature (no fresh reading)")
        sim._settle_bodies()
        sim._refresh()

        # Gas: each zone from its best gauge, else the hand-set pressure, else empty.
        zinfo = self._fill_gas(sim, tags, flat, note, assumed)
        sim.settle_pumps()
        sim.events.clear()
        sim.warnings.clear()
        info = {"tags": tags, "source": src, "zones": zinfo, "assumed": assumed,
                "room_k": sim.room_k, "checks": self.checks(sim, tags, flat)}
        return sim, info

    def _usable_gauges(self, sim: GasNet, tags, flat) -> Dict[str, Tuple[float, float, str, int]]:
        """Every pressure gauge with a fresh reading: {ref: (mbar, full scale (0 for a vacuum
        gauge), its register, its node)}."""
        out = {}
        for ref, (kind, tgt) in sim.sensors.items():
            if kind != "pressure":
                continue
            t = tags.get(ref)
            if not t or t.get("dead") or not usable(flat.get(t["register"])):
                continue
            v = _num(t.get("value"))
            if v is None:
                continue
            nid = tgt[1] if tgt[0] == "node" else sim._node_for(tgt[1])
            out[ref] = (v, _num(self.p(ref, "range_mbar")) or 0.0, t["register"], nid)
        return out

    def _gauges_in(self, sim: GasNet, z, tags, flat) -> List[Tuple[str, float, float]]:
        return [(r, g[0], g[1]) for r, g in self._usable_gauges(sim, tags, flat).items()
                if sim.zone_of[g[3]] is z]

    def floor(self, ref: str) -> float:
        f = _num(self.p(ref, "floor_mbar"))
        return MANOMETER_FLOOR_MBAR if f is None else f

    def in_range(self, ref: str, value: float, full_scale: float) -> bool:
        """A manometer above its floor (~1 mbar) and below full scale; a vacuum gauge below its
        ceiling (the PTR 90 tops out at ~1 mbar with xenon)."""
        if full_scale > 0:
            return self.floor(ref) <= value < 0.999 * full_scale
        return not self.at_ceiling(ref, value)

    @staticmethod
    def _paths(sim: GasNet) -> Dict[int, List[Tuple[int, int, str]]]:
        """For measuring: which lines see each other. Open valves and stopped turbos join lines
        (weight 0); so does an open needle (weight 1): once the flow through it settles, a gauge
        on one side reads the other (Lucas 12-21)."""
        adj: Dict[int, List[Tuple[int, int, str]]] = defaultdict(list)
        for d in sim.devices.values():
            if d.is_instant():
                w = 0
            elif isinstance(d, Needle) and d.opening > 0 and not d.touches_reservoir:
                w = 1
            else:
                continue
            adj[d.na].append((d.nb, w, d.ref))
            adj[d.nb].append((d.na, w, d.ref))
        return adj

    def _pick(self, sim: GasNet, start: int, allg, adj) -> Optional[dict]:
        """The gauge that gives a volume its pressure (Lucas 12-21). First by range: a manometer
        above ~1 mbar, the CCG below. Then by nearness: the volume's own gauges first, then those
        through the fewest open needles, then the fewest parts away. So the ballast's Setra gives
        the ballast and the bottle's Setra the bottle, even with every valve open, while below
        1 mbar, where the Setras sit at their floor, the CCG gives every volume it sees."""
        # Dijkstra from the volume: (needles crossed, parts crossed, the needles on the way).
        best = {start: (0, 0, ())}
        heap = [(0, 0, start, ())]
        while heap:
            nd, hops, n, via = heapq.heappop(heap)
            if best.get(n, (math.inf, math.inf))[:2] < (nd, hops):
                continue
            for m, w, ref in adj.get(n, ()):
                cand = (nd + w, hops + 1, via + ((ref,) if w else ()))
                if cand[:2] < best.get(m, (math.inf, math.inf))[:2]:
                    best[m] = cand
                    heapq.heappush(heap, (cand[0], cand[1], m, cand[2]))
        seen = [(best[g[3]], r, g) for r, g in allg.items() if g[3] in best]
        if not seen:
            return None
        inr = [s for s in seen if self.in_range(s[1], s[2][0], s[2][1])]
        out_of = [s for s in seen if s not in inr]

        def why_not(skip) -> List[str]:
            txt = []
            for (_, _, _), r, (v, fs, _, _) in skip:
                if fs > 0 and v < self.floor(r):
                    txt.append(f"{r} reads {fmt_p(v)}, at its floor (~{self.floor(r):g} mbar)")
                elif fs == 0 and self.at_ceiling(r, v):
                    txt.append(f"{r} reads {fmt_p(v)}, at its ceiling: at least that")
            return txt

        if inr:
            lvl = min(s[0][0] for s in inr)
            at = [s for s in inr if s[0][0] == lvl]
            vac = [s for s in at if s[2][1] == 0]
            (nd, hops, via), ref, (v, fs, reg, _) = min(vac or at, key=lambda s: s[0][1])
            why = []
            if fs == 0 and any(s[2][1] > 0 for s in at):
                why.append("below 1 mbar: the CCG, not a manometer")
            elif fs > 0 and len(at) > 1:
                why.append("the nearest gauge in range")
            why += why_not([s for s in out_of if s[0][0] <= lvl])
            return {"by": ref, "mbar": v, "register": reg, "via": list(via),
                    "why": "; ".join(why)}
        # Nothing in range: the nearest gauge's reading, for what it says.
        lvl = min(s[0][0] for s in seen)
        near = [(r, g[0], g[1]) for (d, r, g) in seen if d[0] == lvl]
        ref, v, _ = self._best(near)
        (d, _, g) = next(s for s in seen if s[1] == ref)
        return {"by": ref, "mbar": v, "register": g[2], "via": list(d[2]),
                "why": "; ".join(["no gauge in range"] + why_not(seen))}

    def at_ceiling(self, ref: str, value: float) -> bool:
        """A gauge that tops out below its range for this gas (a PTR 90 with xenon): a reading
        there means 'at least this much'."""
        c = _num(self.p(ref, "ceiling_mbar"))
        return c is not None and value >= 0.9 * c

    def _best(self, gauges: List[Tuple[str, float, float]]) -> Optional[Tuple[str, float, float]]:
        """When no gauge is in range: a Setra between its floor and full scale, the smallest range
        first; else a vacuum gauge below its ceiling; else whatever there is."""
        setras = [g for g in gauges if g[2] > 0 and self.floor(g[0]) <= g[1] < 0.999 * g[2]]
        if setras:
            return min(setras, key=lambda g: g[2])
        vac = [g for g in gauges if g[2] == 0 and not self.at_ceiling(g[0], g[1])]
        if vac:
            return vac[0]
        if any(g[2] == 0 for g in gauges) and any(g[2] > 0 for g in gauges):
            # a vacuum gauge at its ceiling and a Setra at its floor: the Setra, above 1 mbar
            return max((g for g in gauges if g[2] > 0), key=lambda g: g[1])
        return min(gauges, key=lambda g: g[2]) if gauges else None

    def _fill_gas(self, sim, tags, flat, note, assumed) -> Dict[str, dict]:
        allg = self._usable_gauges(sim, tags, flat)
        adj = self._paths(sim)
        plan = []
        for z in sim.zones:
            if z.reservoir:
                continue
            owners = [o for o in z.owners() if o in sim.net.components]
            big = [o for o in owners if sim.kind.get(o) in ("bottle", "chamber")]
            ports = [p for n in z.nodes for p in n.ports]
            if not ports:
                continue
            # A port of this zone's own: a two-port part's tag alone means its "a" side.
            anchor = big[0] if big else ports[0]
            own = [r for r, g in allg.items() if sim.zone_of[g[3]] is z]
            entry = {"anchor": anchor, "label": z.label, "gauges": own}
            pick = self._pick(sim, sim._node_for(anchor), allg, adj)
            if pick:
                entry.update(source="register", **pick)
            else:
                hv = None
                for o in big + owners:
                    if self.hand.get("gas:" + o) is not None:
                        hv = (o, self.hand.get("gas:" + o))
                        break
                if hv:
                    entry.update(source="hand", by="gas:" + hv[0], mbar=float(hv[1]))
                else:
                    entry.update(source="assumed", mbar=0.0)
                    if any(sim.kind.get(o) in ("bottle", "chamber", "gauge", "junction")
                           for o in owners) and len(owners) > 1:
                        assumed.append(f"{z.label}: no gauge sees it and nobody has said: "
                                       f"taken as empty")
            cond_keys = [(o, self.hand.get("cond:" + o)) for o in owners
                         if self.hand.get("cond:" + o) is not None]
            entry["cond"] = {o: float(v) for o, v in cond_keys}
            entry["cold_k"] = z.tmin
            entry["psat_mbar"] = sim.gas.psat(z.tmin) if z.tmin < sim.gas.tc else None
            plan.append(entry)
        out = {}
        for e in plan:
            target = e["mbar"]
            z = sim.zone(e["anchor"])
            # A volume that holds air (the OVC), not the working gas.
            species = "air" if any(self.p(o, "contents") == "air" for o in z.owners()
                                   if o in sim.net.components) else "gas"
            e["species"] = species
            cap = min(z.p_cap, z.p_eos_max)
            e["saturated"] = bool(cap < math.inf and target >= 0.97 * cap)
            if cap < math.inf:
                target = min(target, 0.999 * cap)
            if target > 0:
                try:
                    sim.set_pressure(e["anchor"], target, species=species)
                except ValueError as exc:
                    e["error"] = str(exc)
            for o, mmol in e["cond"].items():
                if mmol > 0:
                    sim.add_gas(o, mmol)
            if e["saturated"] and not e["cond"]:
                assumed.append(f"{e['label']}: at the vapour pressure of its coldest spot "
                               f"({e['cold_k']:.1f} K), so liquid or ice may be there; how much "
                               f"is not readable: taken as none (set it with cond:<tag>)")
            out[e["label"]] = e
        return out

    # ------------------------------------------------------------------ checks
    def checks(self, sim: GasNet, tags, flat) -> List[dict]:
        """Gauges against the valve states: what cannot all be true at once."""
        out = []
        for z in sim.zones:
            if z.reservoir:
                continue
            gauges = self._gauges_in(sim, z, tags, flat)
            if len(gauges) >= 2:
                for i in range(len(gauges)):
                    for j in range(i + 1, len(gauges)):
                        (ra, va, fa), (rb, vb, fb) = gauges[i], gauges[j]
                        if (fa == 0 and vb < 20) or (fb == 0 and va < 20):
                            continue          # a vacuum gauge beside a Setra at its floor
                        if ((self.at_ceiling(ra, va) and vb >= va) or
                                (self.at_ceiling(rb, vb) and va >= vb)):
                            continue          # a vacuum gauge at its ceiling: "at least"
                        tol = max(0.05 * max(va, vb), SETRA_TOL * max(fa, fb), 3.0)
                        if abs(va - vb) > tol:
                            out.append({"kind": "gauges disagree", "zone": z.label,
                                        "tags": [ra, rb],
                                        "text": f"{ra} reads {fmt_p(va)} and {rb} {fmt_p(vb)}, but "
                                                f"with the valves as set they see one volume "
                                                f"({z.label}). A valve set open between them is "
                                                f"shut, or one gauge is wrong."})
            if z.tmin < sim.gas.tc:
                ps = sim.gas.psat(z.tmin)
                for ref, v, fs in gauges:
                    tol = max(0.05 * ps, SETRA_TOL * fs, 3.0)
                    if v > ps + tol and not self.at_ceiling(ref, v):
                        out.append({"kind": "above the vapour pressure", "zone": z.label,
                                    "tags": [ref],
                                    "text": f"{ref} reads {fmt_p(v)}, above P_sat "
                                            f"({fmt_p(ps)}) at the coldest spot in {z.label} "
                                            f"({z.tmin:.1f} K). Xenon cannot stay that far above "
                                            f"it: a valve set open is shut, or the cold reading "
                                            f"is wrong."})
        for ref, d in sim.devices.items():
            if not isinstance(d, Pump) or not d.on or not math.isfinite(d.damage_at):
                continue
            p_in = sim.zone_of[d.na].P
            if p_in > d.damage_at:
                t = tags.get(ref) or {}
                hz = f" at {t['hz']:.0f} Hz" if t.get("hz") is not None else ""
                out.append({"kind": "turbo inlet above its limit", "zone": sim.zone_of[d.na].label,
                            "tags": [ref],
                            "text": f"{ref} runs{hz}, but with the valves as set the model puts "
                                    f"{fmt_p(p_in)} at its inlet ({sim.zone_of[d.na].label}), "
                                    f"above the {fmt_p(d.damage_at)} a turbo at speed survives. A "
                                    f"valve set open is shut, or the turbo is in trouble."})
        return out

    # ------------------------------------------------------------------ what if
    def forecast(self, actions: List[dict], horizon_s: float = 1800.0,
                 points: int = 150, dt: Optional[float] = None,
                 expect: Optional[dict] = None) -> dict:
        """Run the model forward from the live state with `actions` [{ref, value, t_s}] applied at
        their times (default 0). Returns the series, the events, the end state and every
        assumption made; with `expect`, how those predictions fared (flowsuite.sim.explain.check). Nothing is
        sent to the rig."""
        sim, info = self.build()
        return run_forecast(sim, actions, horizon_s, points, dt, info, expect=expect)


# --------------------------------------------------------------------------- running a what-if

def _chamber_refs(sim: GasNet) -> Dict[str, List[str]]:
    """For each chamber: the parts whose change moves its temperatures (its vessel, the LN2
    valves feeding it, its heaters), and its thermometers."""
    out = {}
    for ref, b in sim.bodies.items():
        if isinstance(b, ChamberBody) and b.ref == ref:
            movers = list(b.heaters.values())
            if b.vessel is not None:
                movers.append(b.vessel.ref)
                movers += sorted(sim._ln2_path_valves(b.vessel.ref))
            out[ref] = {"movers": movers, "sensors": list(b.sensors.values())}
    return out


def apply_action(sim: GasNet, ref: str, value) -> str:
    """One action on the model, as the gas page or the AI gives it. Returns what was done."""
    if ref in ("power_fail", "power-fail"):
        sim.power_fail()
        return "power failure"
    if ref == "settle":
        sim.settle()
        return "settled across the needle valves"
    if ref.startswith("add_gas:"):
        sim.add_gas(ref.split(":", 1)[1], float(value))
        return f"{float(value):g} mmol added at {ref.split(':', 1)[1]}"
    if ref.startswith("add_air:"):
        sim.add_gas(ref.split(":", 1)[1], float(value), species="air")
        return f"{float(value):g} mmol of air added at {ref.split(':', 1)[1]}"
    if ref.startswith("pressure:"):
        sim.set_pressure(ref.split(":", 1)[1], float(value))
        return f"{ref.split(':', 1)[1]} filled to {float(value):g} mbar"
    if ref not in sim.net.components:
        raise KeyError(f"{ref} is not in the netlist")
    kind = sim.kind.get(ref)
    if kind == "heater" and value in (None, "off", ""):
        value = None
    if kind == "thermometer" and value in ("", "release", "auto"):
        value = None
    if kind in ("valve", "pump") and isinstance(value, str) and value.lower() == "toggle":
        d = sim._device(ref)
        value = not (d.open if isinstance(d, Valve) else d.on)
    if kind == "burst" and isinstance(value, str) and value.lower() == "toggle":
        value = "intact" if sim.devices[ref].ruptured else "ruptured"
    sim.set(ref, value)
    return f"{ref} -> {value}"


def record(sim: GasNet) -> Dict[str, float]:
    """One row of the series the page and the AI plot: every gauge, thermometer and level, the
    temperature and pressure of each bottle and chamber, the condensate where it is, what was
    lost and what is left in each dewar."""
    row: Dict[str, float] = {"t_s": sim.t}
    for ref, v in sim.readings().items():
        kind = sim.sensors[ref][0]
        if kind in ("pressure", "temperature", "level"):
            row[ref] = float(v)
    for ref, k in sim.kind.items():
        if k in ("bottle", "chamber"):
            row["P:" + ref] = sim.pressure(ref)
            b = sim.bodies.get(ref)
            row["T:" + ref] = b.t_cond() if b is not None else sim.room_k
    cond = sim.condensed()
    for ref, k in sim.kind.items():
        if k in ("bottle", "chamber"):
            row["cond:" + ref] = cond.get(ref, 0.0) * 1e3
    row["cond:elsewhere"] = sum(v for r, v in cond.items()
                                if sim.kind.get(r) not in ("bottle", "chamber")) * 1e3
    inv = sim.inventory()
    row["lost"] = inv["lost_mmol"]
    for ref, lv in sim.dewars.items():
        row["LN2:" + ref] = lv if lv != math.inf else -1.0
    return row


def _differ(a: float, b: float, rel: float = 0.02, floor: float = 1e-3) -> bool:
    return abs(a - b) > max(rel * max(abs(a), abs(b)), floor)


def _mins(t: float) -> str:
    return f"{t / 60:.0f} min" if t < 5400 else f"{t / 3600:.1f} h"


def summarize(rows: List[Dict[str, float]]) -> List[str]:
    """What a run did, in words: each pressure's start and end, and its lowest or highest point
    when that is not where it started or ended; the condensate the same way; what was lost."""
    out: List[str] = []
    if len(rows) < 2:
        return out
    start, end = rows[0], rows[-1]
    seen = set()
    keys = sorted((k for k in start if k.startswith(("PI-", "P:", "cond:"))),
                  key=lambda k: (not k.startswith("PI-"), k.startswith("cond:"), k))
    for k in keys:
        vals = [(r.get(k), r["t_s"]) for r in rows if r.get(k) is not None]
        if not vals:
            continue
        v0, v1 = vals[0][0], vals[-1][0]
        lo, hi = min(v for v, _ in vals), max(v for v, _ in vals)
        tol = 0.005 * max(abs(lo), abs(hi), 1e-9)
        t_lo = next(t for v, t in vals if v <= lo + tol)      # when it first got there
        t_hi = next(t for v, t in vals if v >= hi - tol)
        cond = k.startswith("cond:")
        f = (lambda v: f"{v:.1f} mmol") if cond else fmt_p
        floor = 0.05 if cond else 1e-3
        parts = []
        if _differ(v0, v1, floor=floor):
            parts.append(f"{f(v0)} -> {f(v1)}")
        if _differ(lo, v0, floor=floor) and _differ(lo, v1, floor=floor):
            parts.append(f"lowest {f(lo)} at {_mins(t_lo)}")
        if _differ(hi, v0, floor=floor) and _differ(hi, v1, floor=floor):
            parts.append(f"highest {f(hi)} at {_mins(t_hi)}")
        if not parts:
            continue
        what = ", ".join(parts) if _differ(v0, v1, floor=floor) else f"{f(v0)}, " + ", ".join(parts) + f", back to {f(v1)}"
        if k.startswith("P:") and what in seen:
            continue                # the same story its gauge already tells
        seen.add(what)
        name = (k if k.startswith("PI-") else f"{k[2:]} itself" if k.startswith("P:")
                else f"condensed at {k[5:]}")
        out.append(f"{name}: {what}")
    if end.get("lost", 0) > start.get("lost", 0) + 0.01:
        out.append(f"lost to the room or the pumps: {end['lost'] - start['lost']:.1f} mmol")
    return out


def run_forecast(sim: GasNet, actions: List[dict], horizon_s: float = 1800.0, points: int = 150,
                 dt: Optional[float] = None, info: Optional[dict] = None,
                 expect: Optional[dict] = None) -> dict:
    horizon_s = float(max(10.0, min(horizon_s, 48 * 3600.0)))
    acts = []
    for a in actions or []:
        if "ref" not in a:
            raise ValueError("each action needs a ref (a tag, or power_fail)")
        t = float(a.get("t_s", 60.0 * float(a.get("at_min", 0.0))))
        acts.append((max(0.0, t), a["ref"], a.get("value")))
    acts.sort(key=lambda x: x[0])
    if expect:                       # a mistyped key fails now, not after the run
        check(sim, [record(sim)], [], expect)
    chambers = _chamber_refs(sim)
    dt = float(dt or max(0.5, min(10.0, horizon_s / 1500.0)))
    every = horizon_s / max(10, points)
    start = record(sim)
    rows = [start]
    done = []
    i = 0
    next_rec = every
    released = set()
    while True:
        while i < len(acts) and acts[i][0] <= sim.t + 1e-9:
            t, ref, value = acts[i]
            for ch, c in chambers.items():
                if ref in c["movers"] and ch not in released:
                    for ti in c["sensors"]:
                        sim.set_temperature(ti, None)
                    released.add(ch)
                    done.append({"t_s": sim.t, "text": f"{ch}'s thermometers now follow the model "
                                                       f"(heater setpoints with LN2, room "
                                                       f"temperature without), not the live "
                                                       f"readings"})
            done.append({"t_s": sim.t, "text": apply_action(sim, ref, value)})
            rows.append(record(sim))
            i += 1
        if sim.t >= horizon_s - 1e-9:
            break
        stop = min(horizon_s, next_rec, acts[i][0] if i < len(acts) else math.inf)
        while sim.t < stop - 1e-9:
            sim.step(min(dt, stop - sim.t))
        if sim.t >= next_rec - 1e-9:
            rows.append(record(sim))
            next_rec += every
    if rows[-1]["t_s"] < sim.t - 1e-9:
        rows.append(record(sim))
    end = rows[-1]
    changes = summarize(rows)
    events = [{"t_s": t, "kind": k, "text": s} for t, k, s in sim.events]
    warm = sim.warm_check()
    prediction = check(sim, rows, events, expect) if expect else None
    return {"horizon_s": horizon_s, "dt_s": dt, "actions": done, "series": rows,
            "prediction": prediction,
            "changes": changes, "events": events, "warm_check": warm,
            "damaged": [{"pump": r, **d.damage} for r, d in sim.devices.items()
                        if isinstance(d, Pump) and d.damage],
            "guards_at_end": sim.turbo_guards(),
            "end": sim.snapshot(), "report": sim.report(events=True),
            "assumed": (info or {}).get("assumed", []),
            "checks": (info or {}).get("checks", []),
            "notes": ["The model knows nothing of the PLC's automatic LN2 fills or timers, or of "
                      "how fast walls really cool: an LN2 flask's bottle is 77 K the moment its "
                      "flask holds liquid, and the chamber's thermometers jump to their heater "
                      "setpoints (77 K with a heater off) once the cryostat has LN2.",
                      "Evaporation is not limited by heat flow: a warmed volume releases its "
                      "condensate at once."]}
