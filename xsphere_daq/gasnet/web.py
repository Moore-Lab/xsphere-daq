"""The gas page: the P&ID drawn from the netlist, with the rig's states on it, and a demo of the model.

Mounted by the DAQ panel at /gasnet (panel.py), or run on its own beside a running panel:

    python -m xsphere_daq.gasnet serve --port 8020        # reads the panel's registers at :8000

Two modes, one drawing:

- **Read states**: what the slow control reads and commands, on the drawing and in a table; the
  hand-set states nobody can read (hand valves, needles, the gas in a sealed bottle) set by
  clicking; the model's view of where the gas is; checks of the gauges against the valve states;
  and what-ifs from the live state ("if SV-1 opened now..."), the same ones the AI's forecast tool
  runs. Nothing on this page, in either mode, writes to the rig.
- **Demo**: a simulator of its own, from a preset or a copy of the live state, run on a clock
  (1x to 1800x); click any actuator and watch the LN2, the temperatures and the pressures move.

API (JSON): GET api/layout, api/live, api/presets, api/demo/{sid}; POST api/hand, api/forecast,
api/demo, api/demo/{sid}/act, api/demo/{sid}/clock.
"""

# No `from __future__ import annotations` here: FastAPI must resolve the endpoint
# annotations (Request, imported inside create_app) at definition time.

import json
import math
import os
import secrets
import threading
import time
from typing import Callable, Dict, List, Optional

from . import RIGS, actuate, rig_paths, teach
from .live import (HandStates, LiveModel, apply_action, flatten, parse_hand, record,
                   run_forecast, _utc)
from flowsuite.sim.model import (BurstDisk, ChamberBody, CooledBody, GasNet, MFC, Needle, Pump,
                                 Regulator, Valve, fmt_p)
from flowsuite.sim.scenario import apply as apply_scenario

STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


# --------------------------------------------------------------------------- the drawing

def load_layout(rig: str = "R3-xenon", params: Optional[dict] = None) -> dict:
    """The drawing: every part where the netlist places it, its ports, and every route's
    polyline, from the flow-suite JSON export beside the netlist (rigs/<rig>/<rig>.json)."""
    path = os.path.join(RIGS, rig, f"{rig}.json")
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    place = {p["ref"]: p for p in d.get("placement", [])}
    ports: Dict[str, dict] = {}
    for n in d.get("nodes", []):
        ports.setdefault(n["ref"], {})[n["port"]] = {
            "at": n["at"], "dir": n.get("dir", 0), "kind": n.get("kind", "process"),
            "connected": n.get("connected", True)}
    comps = []
    xs, ys = [], []
    for c in d["components"]:
        p = place.get(c["ref"], {})
        at = p.get("at", [0, 0])
        xs.append(at[0])
        ys.append(at[1])
        comps.append({"ref": c["ref"], "type": c["type"], "label": c.get("label") or "",
                      "at": at, "rot": p.get("rot", 0), "ports": ports.get(c["ref"], {})})
    routes = []
    for r in d.get("routes", []):
        routes.append({"a": f"{r['a']['ref']}.{r['a']['port']}",
                       "b": f"{r['b']['ref']}.{r['b']['port']}",
                       "kind": r.get("kind", "pipe"), "points": r.get("points", [])})
        for x, y in r.get("points", []):
            xs.append(x)
            ys.append(y)
    extras = []
    for x in (params or {}).get("live", {}).get("extras", []):
        if "at" in x:
            extras.append({k: x[k] for k in ("id", "label", "kind", "at", "lead_to", "note")
                           if k in x})
            xs.append(x["at"][0])
            ys.append(x["at"][1])
    return {"rig": rig, "components": comps, "routes": routes, "extras": extras,
            "bounds": [min(xs), min(ys), max(xs), max(ys)],
            "source": os.path.basename(path)}


def _ln2_wet(sim: GasNet, layout: dict) -> List[bool]:
    """Which LN2 routes hold liquid now: reached from a dewar with LN2 through open valves."""
    adj: Dict[str, set] = {}
    for r in layout["routes"]:
        if r["kind"] != "pipe":
            continue
        adj.setdefault(r["a"], set()).add(r["b"])
        adj.setdefault(r["b"], set()).add(r["a"])
    by_ref: Dict[str, List[str]] = {}
    for p in adj:
        by_ref.setdefault(p.split(".")[0], []).append(p)
    wet = set()
    stack = [p for d, lv in sim.dewars.items() if lv > 0 for p in by_ref.get(d, [])]
    while stack:
        p = stack.pop()
        if p in wet:
            continue
        wet.add(p)
        stack.extend(q for q in adj.get(p, ()) if q not in wet)
        ref = p.split(".")[0]
        k = sim.kind.get(ref)
        through = True
        if ref in sim.ln2_valves:
            through = sim.ln2_valves[ref].open
        elif k == "vessel":
            through = False
        if through:
            stack.extend(q for q in by_ref.get(ref, []) if q not in wet)
    return [r["kind"] == "pipe" and r["a"] in wet and r["b"] in wet
            and r["a"].split(".")[0] in sim.ln2_refs for r in layout["routes"]]


def view(sim: GasNet, layout: dict, events_since: int = 0) -> dict:
    """The simulator's state in the shape the page draws: zones, which zone every port and route
    belongs to, and per-part state."""
    zones = []
    zix = {}
    for z in sim.zones:
        zix[id(z)] = len(zones)
        where: Dict[str, float] = {}
        for e in z.elems:
            if e.cond > 1e-15:
                where[e.owner] = where.get(e.owner, 0.0) + e.cond * 1e3
        zones.append({"label": z.label, "P": z.P, "pg": z.pg, "pa": z.pa,
                      "res": z.reservoir,
                      "gas_mmol": z.N["gas"] * 1e3, "air_mmol": z.N["air"] * 1e3,
                      "cond_mmol": z.cond * 1e3, "cond_at": where,
                      "coldest_k": None if z.reservoir else z.tmin,
                      "phase": sim.gas.phase(z.tmin) if (not z.reservoir and z.cond > 0) else None,
                      "parts": [o for o in z.owners() if o in sim.net.components]})
    ports = {f"{r}.{p}": zix[id(sim.zone_of[nid])] for (r, p), nid in sim.node_of.items()}
    routes = []
    wet = _ln2_wet(sim, layout)
    for i, r in enumerate(layout["routes"]):
        if r["kind"] != "pipe":
            routes.append(None)
        elif r["a"] in ports:
            routes.append(ports[r["a"]])
        else:
            routes.append("wet" if wet[i] else "dry")
    comps: Dict[str, dict] = {}
    for ref, d in sim.devices.items():
        c = {"kind": d.kind, "text": d.state(), "zones": [zix[id(sim.zone_of[d.na])],
                                                          zix[id(sim.zone_of[d.nb])]]}
        if isinstance(d, Valve):
            c["open"] = d.open
        elif isinstance(d, Pump):
            c["on"] = d.on
            c["moved_mmol"] = d.moved * 1e3
            c["damaged"] = d.damaged
            if math.isfinite(d.damage_at):
                c["damage_at"] = d.damage_at
                c["at_speed"] = d.running_at_speed()
                c["damage"] = d.damage
        elif isinstance(d, Needle):
            c["opening"] = d.opening
        elif isinstance(d, BurstDisk):
            c["ruptured"] = d.ruptured
            c["rating_mbar"] = d.rating
        elif isinstance(d, Regulator):
            c["setpoint"] = d.setpoint
        elif isinstance(d, MFC):
            c["setpoint"] = d.setpoint
            c["flowing"] = d.flowing
        comps[ref] = c
    for ref, v in sim.ln2_valves.items():
        comps[ref] = {"kind": "valve", "circuit": "ln2", "open": v.open,
                      "text": "open" if v.open else "closed"}
    for ref, v in sim.vessels.items():
        comps[ref] = {"kind": "vessel", "level": v.level, "capacity": v.capacity,
                      "liquid": v.liquid, "feeding": sim._ln2_source(ref) is not None,
                      "coldness": v.coldness, "minutes_left": v.minutes_left()}
    for ref, lv in sim.dewars.items():
        comps[ref] = {"kind": "dewar", "litres": None if lv == math.inf else lv}
    cond = sim.condensed()
    seen = set()
    for ref, b in sim.bodies.items():
        k = sim.kind.get(ref)
        if k not in ("bottle", "chamber"):
            continue
        c = {"kind": k, "T": b.t_gas(), "T_cold": b.t_cond(),
             "cond_mmol": cond.get(ref, 0.0) * 1e3, "zone": zix[id(sim.zone(ref))],
             "P": sim.pressure(ref)}
        if isinstance(b, ChamberBody):
            c["sensors"] = {ti: b.reading(p) for p, ti in b.sensors.items()}
            c["pinned"] = sorted(b.sensors[p] for p in b.override)
        elif isinstance(b, CooledBody):
            c["cooled_by"] = b.vessel.ref
        comps[ref] = c
        seen.add(ref)
    for ref, k in sim.kind.items():
        if k in ("bottle", "chamber") and ref not in seen:
            comps[ref] = {"kind": k, "T": sim.room_k, "T_cold": sim.room_k,
                          "cond_mmol": cond.get(ref, 0.0) * 1e3,
                          "zone": zix[id(sim.zone(ref))], "P": sim.pressure(ref)}
    for ref, h in sim.heaters.items():
        comps[ref] = {"kind": "heater", "setpoint": h.setpoint}
    readings = {}
    for ref, v in sim.readings().items():
        kind = sim.sensors[ref][0]
        if kind == "analyser":
            readings[ref] = {"kind": kind, "value": v}
        else:
            readings[ref] = {"kind": kind, "value": float(v)}
            if kind == "level":
                readings[ref]["liquid"] = v > 0
    events = [{"t_s": t, "kind": k, "text": s} for t, k, s in sim.events[events_since:]]
    return {"t_s": sim.t, "room_k": sim.room_k, "gas": sim.gas.name, "zones": zones,
            "ports": ports, "routes": routes, "comps": comps, "readings": readings,
            "inventory": sim.inventory(), "warm_check": sim.warm_check(),
            "guards": sim.turbo_guards(), "events": events, "events_total": len(sim.events)}


# --------------------------------------------------------------------------- demo sessions

def load_presets(rig: str = "R3-xenon") -> dict:
    path = os.path.join(RIGS, rig, f"{rig}.demos.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f).get("presets", {})


SPEEDS = (1, 10, 60, 300, 1800)


class Demo:
    """One page's simulator, on a clock of its own: it advances when the page asks for it, by the
    wall time since then times the speed (at most 2 s of wall time per ask, so a hidden page does
    not make it race)."""

    def __init__(self, sim: GasNet, title: str, speed: float = 60.0):
        self.sim = sim
        self.title = title
        self.speed = float(speed)
        self.running = True
        self.lock = threading.Lock()
        self.last = time.monotonic()
        self.touched = time.monotonic()
        self.rows: List[dict] = []
        self.next_rec = 0.0
        self._record()

    def rec_every(self) -> float:
        return max(1.0, self.speed / 4.0)

    def _record(self) -> None:
        self.rows.append(record(self.sim))
        if len(self.rows) > 4000:
            self.rows = self.rows[::2]
        self.next_rec = self.sim.t + self.rec_every()

    def advance(self) -> None:
        now = time.monotonic()
        wall = min(now - self.last, 2.0)
        self.last = now
        self.touched = now
        if not self.running or wall <= 0:
            return
        todo = wall * self.speed
        dt = max(1.0, self.speed / 300.0)
        end = self.sim.t + todo
        while self.sim.t < end - 1e-9:
            self.sim.step(min(dt, end - self.sim.t, max(self.next_rec - self.sim.t, 1e-3)))
            if self.sim.t >= self.next_rec - 1e-9:
                self._record()

    def act(self, ref: str, value) -> str:
        done = apply_action(self.sim, ref, value)
        self._record()
        return done


class DemoStore:
    MAX = 12
    IDLE_S = 3600.0

    def __init__(self):
        self.lock = threading.Lock()
        self.demos: Dict[str, Demo] = {}

    def add(self, demo: Demo) -> str:
        with self.lock:
            now = time.monotonic()
            for sid in [s for s, d in self.demos.items() if now - d.touched > self.IDLE_S]:
                self.demos.pop(sid, None)
            while len(self.demos) >= self.MAX:
                oldest = min(self.demos, key=lambda s: self.demos[s].touched)
                self.demos.pop(oldest)
            sid = secrets.token_urlsafe(9)
            self.demos[sid] = demo
            return sid

    def get(self, sid: str) -> Optional[Demo]:
        with self.lock:
            return self.demos.get(sid)


# --------------------------------------------------------------------------- the app

def default_hand_path() -> str:
    """The rig's hand-set states: on the data drive when there is one, else ~/.xsphere."""
    d = r"D:\xsphere-data"
    if os.path.isdir(d):
        return os.path.join(d, "gasnet", "hand_states.json")
    return os.path.join(os.path.expanduser("~"), ".xsphere", "gasnet_hand_states.json")


def http_registers(url: str, timeout: float = 3.0) -> Callable[[], dict]:
    """A register source that asks a running panel (its experiment API) for the matrix."""
    import urllib.request

    def get() -> dict:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    return get


def cached(fn: Callable[[], dict], seconds: float = 1.0) -> Callable[[], dict]:
    box = {"t": -1e9, "v": None, "err": None}
    lock = threading.Lock()

    def get():
        with lock:
            if time.monotonic() - box["t"] < seconds:
                if box["err"] is not None:
                    raise box["err"]
                return box["v"]
            try:
                box["v"], box["err"] = fn(), None
            except Exception as exc:              # noqa: BLE001 - re-raised to the caller
                box["v"], box["err"] = None, exc
            box["t"] = time.monotonic()
            if box["err"] is not None:
                raise box["err"]
            return box["v"]
    return get


def _clean(o):
    """JSON-safe: inf and nan become None."""
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    return o


# ------------------------------------------------------------------------------ the dewar scale

TARE_MAX_KG = 1000.0          # the slow control's scale.max_tare_kg
LB_PER_KG = 2.20462262


def parse_tare(value, unit) -> tuple:
    """(value, "kg"|"lb") for a tare as printed on the dewar, or ValueError. The slow control's
    own rules: a finite number >= 0 (a numeric string too), at most 1000 kg in either unit, the
    unit required (kg, lb or lbs, any case); booleans, null, "" and NaN/inf refused."""
    if value is None or isinstance(value, bool):
        raise ValueError("the tare is a number, as printed on the dewar")
    if isinstance(value, str):
        s = value.strip()
        try:
            value = float(s)
        except ValueError:
            raise ValueError("the tare is a number, as printed on the dewar") from None
    if not isinstance(value, (int, float)):
        raise ValueError("the tare is a number, as printed on the dewar")
    v = float(value)
    if not math.isfinite(v) or v < 0:
        raise ValueError("the tare is a finite number, 0 or more (0 means LN2 = gross)")
    u = {"kg": "kg", "lb": "lb", "lbs": "lb"}.get(str(unit or "").strip().lower())
    if u is None:
        raise ValueError("give the tare's unit as printed: kg or lb")
    if (v if u == "kg" else v / LB_PER_KG) > TARE_MAX_KG:
        raise ValueError(f"a tare is at most {TARE_MAX_KG:g} kg ({TARE_MAX_KG * LB_PER_KG:.1f} lb)")
    return v, u


def create_app(registers: Callable[[], dict], hand_path: Optional[str] = None,
               rig: str = "R3-xenon", slow_link=None, person=None):
    """The gas page's FastAPI app. ``registers()`` returns the register matrix (rig.registers()
    in the panel, or http_registers(...) beside one). ``hand_path``: the JSON file of hand-set
    states (None keeps them in memory only).

    It writes to the rig only for a signed-in person, through ``slow_link`` (the panel's
    slowlink.SlowLink): the dewar scale's tare and the actuators on the drawing (actuate.py;
    Lucas, 12-21). ``person(request)`` names them (the panel's accounts), or is None. The AI
    has no tool for either. Beside a panel (no slow_link), the page only reads."""
    from fastapi import Body, FastAPI, HTTPException, Request
    from fastapi.responses import FileResponse, JSONResponse

    app = FastAPI(title="Gas handling (gasnet)")
    hand = HandStates(hand_path)
    live = LiveModel(cached(registers, 1.0), hand, rig=rig)
    demos = DemoStore()
    layout_box = {"stamp": None, "layout": None}

    def layout() -> dict:
        path = os.path.join(RIGS, rig, f"{rig}.json")
        stamp = (os.path.getmtime(path), live._stamp)
        if layout_box["stamp"] != stamp:
            live._load()
            layout_box["layout"] = load_layout(rig, live.params)
            layout_box["stamp"] = stamp
        return layout_box["layout"]

    app.state.live = live
    app.state.hand = hand
    app.state.demos = demos

    def ok(data) -> JSONResponse:
        return JSONResponse(_clean(data))

    def _page(path):
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    @app.get("/")
    def page():
        return _page(os.path.join(STATIC, "gasnet.html"))

    @app.get("/static/{fname}")
    def static(fname: str):
        path = os.path.join(STATIC, os.path.basename(fname))
        if not os.path.isfile(path):
            raise HTTPException(404, fname)
        return _page(path)

    @app.get("/api/layout")
    def get_layout():
        lay = layout()
        sim = live.new_sim()
        kinds = {ref: sim.kind.get(ref) for ref in sim.net.components}
        ln2 = sorted(sim.ln2_refs)
        hand_parts = {}
        for ref, k in kinds.items():
            if k in ("valve", "needle", "burst", "regulator") and ref in sim.devices and \
                    not live.p(ref, "register"):
                hand_parts[ref] = k
            elif k == "pump" and not live.p(ref, "register_prefix"):
                hand_parts[ref] = k
        ctl = actuate.all_controls(live.params)
        info = {ref: {k: v for k, v in live.params.get("components", {}).get(ref, {}).items()
                      if k in ("register", "where", "why", "normally", "range_mbar", "volume", "ln2_l", "capacity_l", "contents",
                               "burst_psig", "register_prefix")}
                for ref in sim.net.components}
        for ref, ids in ctl.items():
            if ref in info:
                info[ref]["controls"] = ids
        return ok({**lay, "kinds": kinds, "ln2": ln2, "hand_parts": hand_parts, "info": info,
                   "gas": sim.gas.name, "speeds": SPEEDS})

    @app.get("/api/live")
    def get_live():
        flat, status = live.registers()
        sim, info = live.build(flat)
        return ok({"utc": _utc(), "slow": status, "view": view(sim, layout()),
                   "tags": info["tags"], "source": info["source"], "zones": info["zones"],
                   "assumed": info["assumed"], "checks": info["checks"],
                   "extras": live.extras(flat), "hand": hand.all(), "room_k": info["room_k"]})

    @app.post("/api/hand")
    def set_hand(request: Request, body: dict = Body(...)):
        key = str(body.get("key", ""))
        try:
            value = parse_hand(live.new_sim(), key, body.get("value"))
        except (ValueError, KeyError) as exc:
            raise HTTPException(400, str(exc))
        who = body.get("by") or (request.client.host if request.client else "")
        hand.set(key, value, by=str(who))
        return ok({"key": key, "value": value})

    # ---------------------------------------------------------------- the dewar scale
    def _scale_ref() -> Optional[str]:
        for ref, c in (live.params.get("components") or {}).items():
            if isinstance(c, dict) and isinstance(c.get("scale"), dict):
                return ref
        return None

    def _scale_status(ref) -> Optional[dict]:
        """The scale's raw status (tare in force, the last tare's result, the live reading)."""
        if slow_link is None:
            return None
        try:
            snap = slow_link.snapshot()
        except Exception:
            return None
        topic = live.p(ref, "scale_status_topic")
        return ((snap.get("raw") or {}).get(topic) or {}).get("payload")

    def _who(request) -> Optional[dict]:
        if person is None:
            return None
        try:
            return person(request)
        except Exception:
            return None

    def _why_not(who) -> str:
        if slow_link is None:
            return ("this copy of the page runs beside the panel and only reads: use the panel's "
                    "Gas handling tab")
        if person is None:
            return ("this panel has no sign-in (started with --instrument off): use the "
                    "slow-control Control page")
        if who is None:
            return ("changing the rig from this page is a person's job: sign in on the Instrument "
                    "page (/instrument/) first")
        return ""

    tare_log = (os.path.join(os.path.dirname(hand_path), "scale_tare.log.jsonl")
                if hand_path else None)
    act_log = (os.path.join(os.path.dirname(hand_path), "actuate.log.jsonl")
               if hand_path else None)

    # ---------------------------------------------------------------- actuators (12-21)
    @app.get("/api/controls")
    def controls(request: Request, ref: str):
        """What a part commands on slow control, its values now, and whether you may."""
        ids = actuate.ids_for(live.params, ref)
        if not ids:
            raise HTTPException(404, f"{ref} commands nothing from this page")
        who = _who(request)
        snap = slow_link.snapshot() if slow_link is not None else {}
        out = {"ref": ref, "controls": actuate.describe(ref, ids, snap), "you": who["name"] if who else None,
               "why_not": _why_not(who), "slow_ok": bool(snap.get("ok")),
               "slow_error": snap.get("error") or ""}
        out["can_set"] = not out["why_not"] and out["slow_ok"]
        if out["why_not"] == "" and not out["slow_ok"]:
            out["why_not"] = f"slow control is not answering: {out['slow_error']}"
        return ok(out)

    @app.post("/api/actuate")
    def do_actuate(request: Request, body: dict = Body(...)):
        """Command one of a part's slow-control states: {ref, id, value, confirm}. A signed-in
        person only. The gas model checks the move first; a warning holds it until confirm."""
        ref, cid = str(body.get("ref", "")), str(body.get("id", ""))
        who = _who(request)
        why = _why_not(who)
        if why:
            raise HTTPException(403 if slow_link is not None else 503, why)
        if cid not in actuate.ids_for(live.params, ref):
            raise HTTPException(403, f"{ref} does not command {cid or 'that'} from this page")
        snap = slow_link.snapshot()
        if not snap.get("ok"):
            raise HTTPException(503, f"slow control: {snap.get('error') or 'unavailable'}")
        kind = actuate.kind_of(cid, (snap.get("states") or {}).get(cid))
        if kind is None:
            raise HTTPException(409, f"slow control offers no control for {cid}")
        try:
            value = actuate.coerce(kind, cid, body.get("value"))
        except ValueError as exc:
            raise HTTPException(422, f"{cid}: {exc}")
        try:
            model = actuate.check_with_model(live, ref, cid, value)
        except Exception as exc:                  # the model must never stop a person
            model = {"modelled": False, "warnings": [], "expects": [],
                     "error": f"{type(exc).__name__}: {exc}"}
        what = f"{ref} {actuate.word(kind, cid, value)}"
        if model["warnings"] and not body.get("confirm"):
            return ok({"sent": False, "needs_confirm": True, "what": what, "model": model,
                       "text": "Not sent. The gas model warns: " + " | ".join(model["warnings"])})
        try:
            topic, payload = actuate.send(slow_link, cid, kind, value)
        except (RuntimeError, ValueError) as exc:
            raise HTTPException(502, str(exc))
        st = actuate.read_back(slow_link, cid, kind, value)
        entry = {"utc": _utc(), "by": who.get("name"), "by_id": who.get("id"), "ref": ref,
                 "id": cid, "value": value, "topic": topic, "payload": payload,
                 "confirmed": st is not None, "warnings": model["warnings"],
                 "confirmed_despite_warning": bool(model["warnings"])}
        if act_log:
            try:
                with open(act_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry) + "\n")
            except OSError:
                pass
        text = (f"{what}: slow control reads it back" if st is not None else
                f"{what}: sent, but slow control does not read it back yet (a lock on the Pi, or "
                f"an interlock, may have refused it): check its state")
        return ok({"sent": True, "confirmed": st is not None, "what": what, "text": text,
                   "model": model})

    @app.get("/api/scale")
    def scale(request: Request):
        ref = _scale_ref()
        if ref is None:
            raise HTTPException(404, "this rig has no dewar scale in its params")
        flat, status = live.registers()
        who = _who(request)
        why = _why_not(who)
        return ok({"ref": ref, "scale": live._scale(flat, ref), "status": _scale_status(ref),
                   "slow": status, "you": who["name"] if who else None,
                   "can_set": not why, "why_not": why,
                   "kg_per_l": float(live.p(ref, "ln2_kg_per_l", 0.807))})

    @app.post("/api/scale/tare")
    def set_tare(request: Request, body: dict = Body(...)):
        """Set the dewar's tare: {value, unit} as printed on the dewar. A signed-in person
        only. /api/cmd's ok means only that the command was relayed; this waits (up to ~8 s)
        for the scale's own status to report the tare accepted or refused."""
        ref = _scale_ref()
        if ref is None:
            raise HTTPException(404, "this rig has no dewar scale in its params")
        who = _who(request)
        why = _why_not(who)
        if why:
            raise HTTPException(403 if slow_link is not None else 503, why)
        try:
            value, unit = parse_tare(body.get("value"), body.get("unit"))
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        before = (_scale_status(ref) or {}).get("last_tare")
        topic = live.p(ref, "tare_topic")
        try:
            slow_link.command(topic, {"value": value, "unit": unit})
        except (RuntimeError, ValueError) as exc:
            raise HTTPException(502, str(exc))
        st, result = {}, None
        end = time.monotonic() + 8.0
        while time.monotonic() < end:
            time.sleep(0.7)
            st = _scale_status(ref) or {}
            lt = st.get("last_tare")
            if lt and lt != before:
                result = lt
                break
        entry = {"utc": _utc(), "by": who.get("name"), "by_id": who.get("id"), "value": value,
                 "unit": unit, "result": result,
                 "in_force": {k: st.get(k) for k in ("tare_value", "tare_unit", "tare_set_utc")}}
        if tare_log:
            try:
                with open(tare_log, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry) + "\n")
            except OSError:
                pass
        if result is None:
            text = ("relayed to slow control, but the scale has not reported it yet: check the "
                    "tare shown here in a few seconds")
        elif result.get("ok"):
            text = f"the scale took it: tare {st.get('tare_value')} {st.get('tare_unit')} in force"
        else:
            text = f"the scale refused it, and the old tare stays: {result.get('text')}"
        return ok({"sent": {"value": value, "unit": unit}, "confirmed": result is not None
                   and bool(result.get("ok")), "result": result, "text": text, "status": st})

    @app.post("/api/forecast")
    def forecast(body: dict = Body(...)):
        actions = body.get("actions") or []
        horizon = float(body.get("horizon_s") or 60.0 * float(body.get("horizon_min", 30)))
        try:
            res = live.forecast(actions, horizon, expect=body.get("expect"))
        except (ValueError, KeyError) as exc:
            raise HTTPException(400, str(exc))
        return ok(res)

    @app.get("/api/netlist")
    def netlist(part: Optional[str] = None, hops: int = 2):
        """The netlist as the model sees it, its rules, and the demo presets: for an AI to read
        before it predicts (teach.py)."""
        try:
            doc = teach.netlist_doc(live.new_sim(), part, max(0, min(int(hops), 10)))
        except KeyError as exc:
            raise HTTPException(404, str(exc))
        doc["presets"] = [{"id": k, "title": v.get("title", k), "about": v.get("about", "")}
                          for k, v in load_presets(rig).items()]
        doc["key_help"] = teach.KEY_HELP
        return ok(teach.finite(doc))

    @app.post("/api/demo/run")
    def demo_run(body: dict = Body(...)):
        """One self-contained case, for testing a prediction: start from a preset, "live" (the
        rig as it reads now) or "blank" (every valve shut, pumps off, nothing inside); apply
        `initial` (scenario keys: valves/others/set/ln2/add_gas/add_air/pressure/pressure_air/
        temperature/settle); then `actions` at their times; run `horizon_min`; score `expect`.
        Nothing is kept and nothing reaches the rig."""
        pid = str(body.get("preset") or "blank")
        try:
            info = None
            if pid == "live":
                sim, info = live.build()
                title = "the rig as it reads now"
            elif pid == "blank":
                sim = live.new_sim()
                title = "blank: every valve shut, pumps off, nothing inside"
            else:
                p = load_presets(rig).get(pid)
                if p is None:
                    raise HTTPException(404, f"no preset {pid!r}; presets: blank, live, "
                                             + ", ".join(load_presets(rig)))
                sim = live.new_sim()
                for act in ([p.get("initial", {})] + list(p.get("then", []))):
                    apply_scenario(sim, act, out=lambda s: None)
                title = p.get("title", pid)
            if body.get("initial"):
                apply_scenario(sim, dict(body["initial"]), out=lambda s: None)
            sim.settle_pumps()
            sim.events.clear()
            sim.warnings.clear()
            guards = sim.turbo_guards()
            horizon = float(body.get("horizon_s") or 60.0 * float(body.get("horizon_min", 30)))
            res = run_forecast(sim, body.get("actions") or [], horizon, info=info,
                               expect=body.get("expect"))
        except (ValueError, KeyError) as exc:
            raise HTTPException(400, str(exc))
        res["start"] = {"preset": pid, "title": title, "guards_at_start": guards}
        return ok(res)

    @app.get("/api/presets")
    def presets():
        p = load_presets(rig)
        out = [{"id": k, "title": v.get("title", k), "about": v.get("about", "")}
               for k, v in p.items()]
        out.append({"id": "live", "title": "The rig as it reads now",
                    "about": "a copy of the Read states model: the registers, and what you set "
                             "for the hand valves"})
        return ok({"presets": out, "speeds": SPEEDS})

    @app.post("/api/demo")
    def new_demo(body: dict = Body(default={})):
        pid = body.get("preset") or "film"
        if pid == "live":
            sim, _ = live.build()
            title = "The rig as it read at " + _utc()
        else:
            p = load_presets(rig).get(pid)
            if p is None:
                raise HTTPException(404, f"no preset {pid!r}")
            sim = live.new_sim()
            for act in ([p.get("initial", {})] + list(p.get("then", []))):
                apply_scenario(sim, act, out=lambda s: None)
            sim.events.clear()
            sim.event("start", p.get("title", pid))
            title = p.get("title", pid)
        d = Demo(sim, title, speed=float(body.get("speed", 60)))
        sid = demos.add(d)
        return ok({"sid": sid, "title": title, "view": view(sim, layout()), "rows": d.rows,
                   "clock": {"speed": d.speed, "running": d.running}})

    def _demo(sid) -> Demo:
        d = demos.get(sid)
        if d is None:
            raise HTTPException(404, "that demo has ended (idle for an hour, or the server "
                                     "restarted): start another")
        return d

    @app.get("/api/demo/{sid}")
    def get_demo(sid: str, since_t: float = -1.0, since_ev: int = 0):
        d = _demo(sid)
        with d.lock:
            d.advance()
            rows = [r for r in d.rows if r["t_s"] > since_t]
            return ok({"title": d.title, "view": view(d.sim, layout(), since_ev), "rows": rows,
                       "clock": {"speed": d.speed, "running": d.running}})

    @app.post("/api/demo/{sid}/act")
    def act(sid: str, body: dict = Body(...)):
        d = _demo(sid)
        with d.lock:
            d.advance()
            try:
                done = d.act(str(body.get("ref", "")), body.get("value"))
            except (ValueError, KeyError) as exc:
                raise HTTPException(400, str(exc).strip("'\""))
            return ok({"done": done})

    @app.post("/api/demo/{sid}/clock")
    def clock(sid: str, body: dict = Body(...)):
        d = _demo(sid)
        with d.lock:
            d.advance()
            if "speed" in body:
                d.speed = float(max(0.1, min(float(body["speed"]), 36000.0)))
            if "running" in body:
                d.running = bool(body["running"])
            if body.get("step_s"):
                d.sim.run(float(body["step_s"]), dt=max(1.0, float(body["step_s"]) / 300.0))
                d._record()
            return ok({"speed": d.speed, "running": d.running})

    @app.post("/api/demo/{sid}/forecast")
    def demo_forecast(sid: str, body: dict = Body(...)):
        """A what-if from the demo's state, leaving the demo as it is."""
        import copy
        d = _demo(sid)
        with d.lock:
            sim = copy.deepcopy(d.sim)
        sim.t = 0.0
        sim.events.clear()
        horizon = float(body.get("horizon_s") or 60.0 * float(body.get("horizon_min", 30)))
        return ok(run_forecast(sim, body.get("actions") or [], horizon))

    return app


def serve(port: int = 8020, panel: str = "http://127.0.0.1:8000", host: str = "127.0.0.1",
          hand_path: Optional[str] = None, rig: str = "R3-xenon") -> None:
    """Run the gas page on its own, reading a running panel's registers (read-only)."""
    import uvicorn
    url = panel.rstrip("/") + "/experiment/api/registers"
    app = create_app(http_registers(url), hand_path or default_hand_path(), rig=rig)
    print(f"[gasnet] gas page on http://{host}:{port}/  (registers from {url}; hand-set states "
          f"in {hand_path or default_hand_path()})")
    uvicorn.run(app, host=host, port=port, log_level="warning")
