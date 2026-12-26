"""What an AI needs to use the gas model: the netlist as the model sees it, the model's rules, and a
way to score its own predictions against a run (from the live state or from a demo preset).

The intended loop (Lucas, 2026-12-20: "the AI control session should understand it ... use the netlist
to predict what will happen, and test its understanding using the demo"):

1. read the netlist (``netlist_doc``): lines, the parts between them, how each part's state is known;
2. write down what you expect a change to do, as ``expect`` (``check`` knows the keys);
3. run it: on a demo preset to learn the model, or from the live state before touching the rig;
4. read what you got wrong, and why, before acting.
"""

from __future__ import annotations

import math
from collections import defaultdict, deque
from typing import Dict, List, Optional

from .model import GasNet, Pump, _natkey, fmt_p

# The model in rules an AI can reason from. docs/gasnet.md has the long version.
RULES = [
    "Lines: fittings, tees, tubes and short pipes always share one pressure; the netlist below "
    "merges them into lines (L-numbers). Valves, needles, regulators, MFCs, pumps and burst disks "
    "sit between lines.",
    "Zones: an open on/off valve joins its two lines into one zone at once (no line impedance): "
    "pressures equalise instantly, by volume, as ideal-ish gas (second virial). A shut valve keeps "
    "them apart. A stopped turbo passes gas like an open valve; a running pump does not.",
    "Rates: needle valves, MFCs, the regulator (up to its setpoint, one way), pumps (speed x "
    "inlet density, down to their ultimate) and a ruptured burst disk move gas between zones at "
    "a finite rate. Nothing else takes time.",
    "Condensation: each zone sits at or below P_sat of its coldest spot. Gas beyond that "
    "condenses AT that spot and is booked to that volume; shut a valve and it stays there; warm "
    "it and it comes back as gas at once. Xenon: triple point 816 mbar / 161.4 K; at 77.3 K it "
    "is solid at 2.2e-3 mbar; above 289.7 K it never condenses.",
    "LN2: an open solenoid feeds its flask from the dewar; once the flask holds liquid (after a "
    "cool-down allowance), whatever it cools sits at 77.3 K; a dry flask leaves it at room "
    "temperature. The PLC's automatic LN2 fills are not modelled: a solenoid stays as set. The "
    "dewar's LN2 comes from the scale under it (kg / 0.807 kg/L) while that has a current value.",
    "Science chamber: while the cryostat holds LN2, each wall thermometer TI-n sits at its "
    "heater HTR-n's setpoint (77.3 K with the heater off); xenon condenses at the coldest TI. On "
    "the live model the TIs start pinned to their readings and follow the model once the "
    "cryostat's cooling changes.",
    "Burst disks rupture above their rating (pressure difference across them) and then vent; "
    "a ruptured disk stays ruptured.",
    "Turbos: a turbo at speed is DAMAGED if its inlet goes above 1 mbar (a valve opened onto it "
    "with gas behind, Lucas 12-20). It stops, gas then passes through it, and it stays broken. "
    "One switched on against more than 1 mbar only starts: it pumps throttled until its inlet "
    "is below 1 mbar. A backing pump with no register is taken as on while its turbo runs.",
    "Air: every volume also carries air, which never condenses. The outer vacuum (OVC-1) holds "
    "air, not xenon, and has no gas path to the xenon side.",
    "Gauges (Lucas 12-21): on the live model each volume takes its pressure first by range, then "
    "by nearness. The Setras (manometers) read from ~1 mbar up and sit at their floor below it; "
    "the CCG (PI-3, PTR 90) reads below 1 mbar and tops out at ~1 mbar with xenon. So below 1 "
    "mbar the CCG gives every volume it sees, and above it each volume takes its nearest Setra: "
    "its own first, then through the fewest open needles. An open needle does not stop a gauge "
    "reading the other side. gas_state says which gauge gave each volume, and through what.",
    "What the live model cannot read it assumes: hand valves shut, needles shut, disks intact, "
    "a volume no gauge sees empty. A person can set these on the gas page; gas_state lists "
    "every assumption. Check the ones your prediction depends on.",
]

# Parts that only carry gas: merged into lines, not listed on their own.
PASSIVE_TYPES = {"vcr_fitting", "tee", "cross", "tube", "welded_tube", "mnpt_thread",
                 "vcr_cf_adapter", "cf_flange", "junction"}

PARAM_KEYS = ("volume", "normally", "register", "register_prefix", "range_mbar", "burst_psig",
              "burst_mbar", "setpoint_mbar", "speed_lps", "ultimate_mbar", "damage_inlet_mbar",
              "flow_sccm_at_1bar", "capacity_l", "ln2_l", "contents", "dead_below_mbar",
              "ceiling_mbar", "floor_mbar", "where", "why")


def _passive(sim: GasNet, ref: str) -> bool:
    return sim.net.components[ref].type in PASSIVE_TYPES and sim.kind.get(ref) == "junction"


def _known(sim: GasNet, ref: str) -> str:
    """How the live page learns this part's state."""
    p = lambda k: sim.param(ref, k, None, note=False)          # noqa: E731
    k = sim.kind.get(ref)
    if p("register"):
        return f"read: register {p('register')}"
    if isinstance(p("scale"), dict):
        return (f"read: the dewar scale, {p('scale').get('ln_kg')} (LN2 kg; litres = kg / "
                f"{p('ln2_kg_per_l') or 0.807}); with no current value, set by hand or the params guess")
    if p("register_prefix"):
        return f"read: registers {p('register_prefix')}_*"
    if k in ("valve", "needle", "burst", "regulator", "pump", "mfc"):
        dflt = {"valve": "shut", "needle": "shut", "burst": "intact", "pump": "on with its turbo",
                "regulator": "its params setpoint", "mfc": "closed"}[k]
        return f"nobody reads it: set by hand on the gas page, else assumed {dflt}"
    if k in ("bottle", "chamber"):
        return "its gas comes from a gauge on its zone, else set by hand (gas:<tag>), else empty"
    if k == "vessel":
        return "liquid or dry from its level sensor"
    return ""


def netlist_doc(sim: GasNet, part: Optional[str] = None, hops: int = 2) -> dict:
    """The netlist as the model sees it: lines (merged passive volumes) and the parts on them.
    With `part`, only the lines within `hops` parts of it (and the parts on those lines)."""
    comps = sim.net.components
    line_of_port: Dict[str, str] = {}
    lines = {}
    for n in sim.nodes:
        lid = f"L{n.id}"
        owners, seen = [], set()
        for pt in n.ports:
            r = pt.split(".")[0]
            if r not in seen:
                seen.add(r)
                owners.append(r)
            line_of_port[pt] = lid
        on = [pt for pt in n.ports if not _passive(sim, pt.split(".")[0])]
        passive = sorted({r for r in owners if _passive(sim, r)}, key=_natkey)
        named = [r for r in owners if sim.kind.get(r) in ("bottle", "chamber", "reservoir")]
        lines[lid] = {"id": lid, "volume_l": round(sum(e.V for e in n.elems), 4),
                      "ports": on, "fittings": passive,
                      "name": named[0] if named else (passive[0] if passive else on[0] if on else lid),
                      "atmosphere": bool(n.reservoir)}
    parts = {}
    for ref, c in comps.items():
        if _passive(sim, ref):
            continue
        k = sim.kind.get(ref, "junction")
        ports = {}
        for (r, pt), nid in sim.node_of.items():
            if r == ref:
                ports[pt] = f"L{nid}"
        prm = {}
        for key in PARAM_KEYS:
            v = sim.param(ref, key, None, note=False)
            if v is not None:
                prm[key] = v
        parts[ref] = {"tag": ref, "type": c.type, "kind": k, "label": c.label or "",
                      "ports": ports, "known": _known(sim, ref),
                      "ln2": ref in sim.ln2_refs, "params": prm}
    # Thermal and signal links, in words.
    links = []
    for L in sim.net.thermal:
        (ra, pa), (rb, pb) = L.a, L.b
        ka, kb = sim.kind.get(ra), sim.kind.get(rb)
        if ka == "heater":
            links.append(f"{ra} heats {rb} ({pb})")
        elif kb == "heater":
            links.append(f"{rb} heats {ra} ({pa})")
        elif kb == "vessel":
            links.append(f"{rb} (LN2) cools {ra}")
        elif ka == "vessel":
            links.append(f"{ra} (LN2) cools {rb}")
    for ref, (kind, tgt) in sorted(sim.sensors.items(), key=lambda x: _natkey(x[0])):
        if kind == "temperature":
            links.append(f"{ref} reads the temperature of {tgt[0]} ({tgt[1]})")
        elif kind == "level":
            links.append(f"{ref} reads the LN2 level of {tgt}")
    ln2 = []
    for v in sorted(sim.vessels, key=_natkey):
        path = sorted(sim._ln2_path_valves(v), key=_natkey)
        ln2.append(f"{v} fills from the dewar through {', '.join(path) or 'nothing'}")
    doc = {"rules": RULES, "lines": lines, "parts": parts, "links": links, "ln2": ln2,
           "gas": sim.gas.name, "room_k": sim.room_k}
    if part:
        if part not in comps:
            raise KeyError(f"{part} is not in the netlist")
        doc = focus(doc, part, hops)
    return doc


def focus(doc: dict, part: str, hops: int) -> dict:
    """Keep the lines within `hops` parts of `part`, and the parts touching them."""
    by_line = defaultdict(set)
    for ref, p in doc["parts"].items():
        for lid in p["ports"].values():
            by_line[lid].add(ref)
    start = set(doc["parts"].get(part, {}).get("ports", {}).values())
    if not start:                         # a passive part: the line it is merged into
        start = {lid for lid, ln in doc["lines"].items() if part in ln["fittings"]}
    keep, frontier = set(start), deque((lid, 0) for lid in start)
    while frontier:
        lid, d = frontier.popleft()
        if d >= hops:
            continue
        for ref in by_line[lid]:
            for other in doc["parts"][ref]["ports"].values():
                if other not in keep:
                    keep.add(other)
                    frontier.append((other, d + 1))
    out = dict(doc)
    out["lines"] = {k: v for k, v in doc["lines"].items() if k in keep}
    out["parts"] = {r: p for r, p in doc["parts"].items()
                    if set(p["ports"].values()) & keep or r == part}
    out["focus"] = {"part": part, "hops": hops}
    return out


# ------------------------------------------------------------------------------ predictions

KEY_HELP = ("Expectation keys: any series key (PI-n, TI-n, LI-n, P:<bottle|chamber>, "
            "T:<bottle|chamber>, cond:<bottle|chamber>, cond:elsewhere, lost, LN2:<dewar>) at the "
            "end; max:<series key> / min:<series key> over the run; P:<any tag> (the pressure of "
            "its zone at the end); cond:<any tag> (mmol condensed there); damaged:<pump>, "
            "ruptured:<disk>, on:<pump>, open:<valve>, liquid:<flask>, event:<kind> (burst, "
            "damage, relief, ln2, power, warning) as true/false. A value is [low, high] (null for "
            "open-ended), true/false, or one number (within 10 %).")


def _value(sim: GasNet, rows: List[dict], events: List[dict], key: str):
    end = rows[-1] if rows else {}
    if key.startswith(("max:", "min:")):
        k = key[4:]
        vals = [r[k] for r in rows if isinstance(r.get(k), (int, float))]
        if not vals:
            raise KeyError(f"{k} is not in the series")
        return max(vals) if key.startswith("max:") else min(vals)
    if key in end:
        return end[key]
    kind, _, ref = key.partition(":")
    if kind == "event":
        return any(e["kind"] == ref for e in events)
    if kind == "P" and ref in sim.net.components:
        return sim.pressure(ref)
    if kind == "cond" and ref in sim.net.components:
        return sim.condensed().get(ref, 0.0) * 1e3
    if kind == "liquid" and ref in sim.vessels:
        return bool(sim.vessels[ref].liquid)
    d = sim.devices.get(ref) or sim.ln2_valves.get(ref)
    if kind == "damaged" and isinstance(d, Pump):
        return bool(d.damaged)
    if kind == "on" and isinstance(d, Pump):
        return bool(d.on)
    if kind == "ruptured" and d is not None and hasattr(d, "ruptured"):
        return bool(d.ruptured)
    if kind == "open" and d is not None and hasattr(d, "open"):
        return bool(d.open)
    raise KeyError(f"cannot read {key!r}. " + KEY_HELP)


def _fmt(key: str, v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        k = key[4:] if key.startswith(("max:", "min:")) else key
        if k.startswith(("PI-", "P:")):
            return fmt_p(float(v))
        if k.startswith(("TI-", "T:")):
            return f"{float(v):.1f} K"
        if k.startswith(("cond", "lost")):
            return f"{float(v):.3g} mmol"
        if k.startswith(("LI-", "LN2:")):
            return f"{float(v):.3g} L"
        return f"{float(v):.4g}"
    return str(v)


def check(sim: GasNet, rows: List[dict], events: List[dict], expect: Dict[str, object]) -> dict:
    """Score `expect` against the end of a run. Returns {"results": [...], "right", "of"}."""
    results = []
    for key, want in (expect or {}).items():
        got = _value(sim, rows, events, key)
        if isinstance(want, bool):
            ok = bool(got) == want
            said = "true" if want else "false"
        elif isinstance(want, (int, float)):
            ok = isinstance(got, (int, float)) and abs(got - want) <= 0.1 * abs(want) + 1e-12
            said = f"about {_fmt(key, want)}"
        elif isinstance(want, (list, tuple)) and len(want) == 2:
            lo, hi = want
            ok = isinstance(got, (int, float)) and not isinstance(got, bool) and \
                (lo is None or got >= lo) and (hi is None or got <= hi)
            said = ("between " + _fmt(key, lo) + " and " + _fmt(key, hi) if lo is not None and hi is not None
                    else ("at least " + _fmt(key, lo) if lo is not None else "at most " + _fmt(key, hi)))
        else:
            raise ValueError(f"{key}: give [low, high], true/false or a number. " + KEY_HELP)
        results.append({"key": key, "expected": want, "said": said, "got": got,
                        "got_text": _fmt(key, got), "pass": bool(ok)})
    return {"results": results, "right": sum(r["pass"] for r in results), "of": len(results)}


def finite(o):
    """JSON-safe: inf and nan to None, recursively."""
    if isinstance(o, float):
        return o if math.isfinite(o) else None
    if isinstance(o, dict):
        return {k: finite(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [finite(v) for v in o]
    return o
