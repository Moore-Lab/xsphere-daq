"""Scenarios: a starting state, then actions at set times; record the sensors; report and plot.

A scenario is JSON:

    {
      "title": "Cryopump the cube into the main bottle, then let the flask run dry",
      "rig": "R3-xenon",                    # or "netlist": "path.psch", "params": "path.json"
      "gas": "xenon", "room_k": 296,        # optional overrides
      "dt": 1, "record_every": 10, "until": 7200,
      "initial": { ...actions... },         # applied at t = 0, before anything else
      "events": [ {"t": 60, ...actions...}, ... ]
    }

Actions (any of these keys in one object, applied in this order):

    "valves": {"XV-1": "open", ...}, "others": "closed"    every valve not named goes to `others`
    "open": "XV-1" | [...],  "close": "XV-1" | [...]
    "set": {"PV-2": 0.3, "RG-1": 230, "VP-2": "on", "HTR-1": 165, "MFC-1": 20}
    "temperature": {"TI-1": 165, "XB-2": 77.3}           pin; null releases
    "ln2": {"DW-1": 100, "JK-1": 2.0}                    litres
    "add_gas": {"XB-1": 143}, "add_air": {"XB-2": 5}     mmol
    "pressure": {"XB-3": 51000}                          fill that zone to this many mbar
    "pressure_air": {"OVC-1": 1013}                      the same, with air
    "settle": true                                        equalise across open needle valves now
    "power_fail": true
    "note": "text"
    "report": true                                        print the full state here
    "expect": {"PI-1": [3000, 4000], "cond:XB-1": [140, 150]}   check a reading, PASS/FAIL
"""

from __future__ import annotations

import csv
import json
import math
import os
from typing import Callable, Dict, List, Optional, Tuple

from . import load, load_rig
from .model import GasNet, _hms, _natkey, fmt_p

ORDER = ("valves", "open", "close", "set", "temperature", "ln2", "add_gas", "add_air",
         "pressure", "pressure_air", "settle", "power_fail", "note", "report", "expect")
# The default categorical palette, fixed order (dataviz skill, light mode).
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def build(sc: dict, base_dir: str = ".") -> GasNet:
    kw = {"gas": sc.get("gas"), "room_k": sc.get("room_k")}
    if "netlist" in sc:
        net = os.path.join(base_dir, sc["netlist"])
        params = os.path.join(base_dir, sc["params"]) if sc.get("params") else None
        return load(net, params, **kw)
    return load_rig(sc.get("rig", "R3-xenon"), **kw)


def _list(v) -> List[str]:
    return [v] if isinstance(v, str) else list(v)


def apply(sim: GasNet, act: dict, out: Callable[[str], None] = print) -> List[Tuple[str, bool]]:
    """Apply one action object. Returns the expectation results [(text, passed)]."""
    unknown = set(act) - set(ORDER) - {"t", "others", "comment", "_comment"}
    if unknown:
        raise ValueError(f"unknown action keys {sorted(unknown)} at t={act.get('t', 0)}")
    results = []
    for key in ORDER:
        if key not in act:
            continue
        v = act[key]
        if key == "valves":
            sim.set_valves(v, others=act.get("others"))
        elif key == "open":
            sim.open(*_list(v))
        elif key == "close":
            sim.close(*_list(v))
        elif key == "set":
            for ref, val in v.items():
                sim.set(ref, val)
        elif key == "temperature":
            for ref, val in v.items():
                sim.set_temperature(ref, val)
        elif key == "ln2":
            for ref, val in v.items():
                sim.set_ln2(ref, val)
        elif key in ("add_gas", "add_air"):
            for ref, mmol in v.items():
                sim.add_gas(ref, mmol, species="gas" if key == "add_gas" else "air")
        elif key in ("pressure", "pressure_air"):
            for ref, mbar in v.items():
                sim.set_pressure(ref, mbar, species="gas" if key == "pressure" else "air")
        elif key == "settle" and v:
            sim.settle()
        elif key == "power_fail" and v:
            sim.power_fail()
        elif key == "note":
            sim.event("note", str(v))
        elif key == "report" and v:
            out("\n" + "=" * 78 + f"\nSTATE AT {_hms(sim.t)}\n" + "=" * 78)
            out(sim.report(events=False))
        elif key == "expect":
            for name, (lo, hi) in v.items():
                val = _value(sim, name)
                ok = val is not None and lo <= val <= hi
                txt = f"{name} = {_fmt(name, val)} (expected {lo:g}..{hi:g})"
                results.append((txt, ok))
                sim.event("check", ("PASS " if ok else "FAIL ") + txt)
    return results


def _value(sim: GasNet, name: str) -> Optional[float]:
    """A number by name: a sensor tag, P:<part>, cond:<part> (mmol), T:<part>, lost, in_system."""
    if name in sim.sensors:
        v = sim.read(name)
        return v if not isinstance(v, dict) else None
    if ":" in name:
        kind, ref = name.split(":", 1)
        if kind == "P":
            return sim.pressure(ref)
        if kind == "cond":
            return sim.condensed().get(ref, 0.0) * 1e3
        if kind == "T":
            return sim.bodies[ref].t_cond() if ref in sim.bodies else sim.room_k
    inv = sim.inventory()
    if name in ("lost", "in_system", "condensed"):
        return inv[f"{name}_mmol"]
    raise KeyError(f"nothing called {name!r} to check")


def _fmt(name: str, v) -> str:
    if v is None:
        return "?"
    if name.startswith("P:") or name.startswith("PI"):
        return fmt_p(v)
    return f"{v:.4g}"


def vessels(sim: GasNet) -> List[str]:
    return sorted([r for r in sim.ports_of if sim.kind.get(r) in ("bottle", "chamber")],
                  key=_natkey)


def record(sim: GasNet) -> dict:
    row = {"t_s": round(sim.t, 3)}
    for ref, val in sim.readings().items():
        if not isinstance(val, dict):
            row[ref] = val
    cond = sim.condensed()
    for ref in vessels(sim):
        row[f"P:{ref}"] = sim.pressure(ref)
        row[f"cond:{ref}"] = cond.get(ref, 0.0) * 1e3
        row[f"T:{ref}"] = sim.bodies[ref].t_cond() if ref in sim.bodies else sim.room_k
    other = sum(v for k, v in cond.items() if k not in row and f"cond:{k}" not in row) * 1e3
    row["cond:elsewhere"] = other
    for ref, v in sim.vessels.items():
        row[f"LN2:{ref}"] = v.level
    inv = sim.inventory()
    row["in_system_mmol"] = inv["in_system_mmol"]
    row["lost_mmol"] = inv["lost_mmol"]
    return row


def run(sc: dict, base_dir: str = ".", out: Callable[[str], None] = print,
        quiet: bool = False) -> Tuple[GasNet, List[dict], List[Tuple[str, bool]]]:
    sim = build(sc, base_dir)
    dt = float(sc.get("dt", 1.0))
    every = float(sc.get("record_every", max(dt, 10.0)))
    events = sorted(sc.get("events", []), key=lambda e: float(e.get("t", 0)))
    until = float(sc.get("until", (events[-1]["t"] if events else 0) + 600))
    checks = []
    if sc.get("title") and not quiet:
        out(sc["title"])
    checks += apply(sim, sc.get("initial", {}), out)
    rows = [record(sim)]
    next_rec = every
    i = 0
    while True:
        while i < len(events) and float(events[i].get("t", 0)) <= sim.t + 1e-9:
            checks += apply(sim, events[i], out)
            rows.append(record(sim))
            i += 1
        if sim.t >= until - 1e-9:
            break
        nxt = min([until, next_rec] + ([float(events[i]["t"])] if i < len(events) else []))
        while sim.t < nxt - 1e-9:
            sim.step(min(dt, nxt - sim.t))
        if sim.t >= next_rec - 1e-9:
            rows.append(record(sim))
            next_rec += every
    if not quiet:
        out("\n" + "=" * 78 + f"\nFINAL STATE AT {_hms(sim.t)}\n" + "=" * 78)
        out(sim.report(events=False))
        out("\nTIMELINE")
        for t, kind, text in sim.events:
            out(f"  {_hms(t):>8}  {text}")
    return sim, rows, checks


def write_csv(rows: List[dict], path: str) -> None:
    keys: List[str] = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def plot(sim: GasNet, rows: List[dict], path: str, title: str = "") -> None:
    """Stacked panels on one time axis: pressure in each vessel, condensed moles, temperatures,
    LN2 levels (a panel with nothing changing is left out). Each vessel keeps one colour
    throughout; events are numbered grey lines with a key underneath."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    t = [r["t_s"] / 60.0 for r in rows]
    vs = vessels(sim)
    color = {ref: SERIES[i % len(SERIES)] for i, ref in enumerate(vs)}
    cools = {}
    for ref, b in sim.bodies.items():
        vessel = getattr(b, "vessel", None)
        if vessel is not None:
            cools[vessel.ref] = ref

    def series(key):
        ys = [r.get(key) for r in rows]
        vals = [y for y in ys if y is not None]
        if not vals or (max(vals) - min(vals) < 1e-9 and abs(vals[0]) < 1e-9):
            return None                              # nothing there all run
        if key.startswith("T:") and max(vals) - min(vals) < 1e-6 and vals[0] == sim.room_k:
            return None                              # at room temperature all run
        return [math.nan if y is None else y for y in ys]

    chamber = lambda r: " (coldest TI)" if sim.kind[r] == "chamber" else ""
    panels = [
        ("pressure (mbar)", 1.5,
         [(f"P:{r}", r, f"{r} {sim.net.components[r].label}".strip()) for r in vs]),
        (f"condensed {sim.gas.symbol}\n(mmol)", 1.0, [(f"cond:{r}", r, r) for r in vs]),
        ("temperature (K)", 0.8, [(f"T:{r}", r, r + chamber(r)) for r in vs]),
        ("LN2 (L)", 0.7, [(f"LN2:{v}", cools[v], f"{v} (cools {cools[v]})")
                          for v in sim.vessels if cools.get(v) in color]),
    ]
    drawn = []
    for ylabel, h, lines in panels:
        got = [(series(k), ref, lab) for k, ref, lab in lines]
        got = [g for g in got if g[0] is not None]
        if got:
            drawn.append((ylabel, h, got))
    if not drawn:
        return
    fig, axes = plt.subplots(len(drawn), 1, figsize=(10, 2.2 + 2.0 * sum(d[1] for d in drawn)),
                             sharex=True, squeeze=False,
                             gridspec_kw={"height_ratios": [d[1] for d in drawn]})
    axes = [a[0] for a in axes]
    for ax, (ylabel, _, got) in zip(axes, drawn):
        ax.grid(True, color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(ink2)
        ax.tick_params(colors=ink2, labelsize=9)
        for ys, ref, lab in got:
            ax.plot(t, ys, lw=2, color=color[ref], label=lab)
        ax.set_ylabel(ylabel, color=ink)
        if ylabel.startswith("pressure"):
            pos = [y for ys, _, _ in got for y in ys if y == y and y > 0]
            if pos and max(pos) / min(pos) > 100:
                ax.set_yscale("log")
        ax.legend(loc="best", fontsize=8.5, frameon=False, labelcolor=ink)
    axes[-1].set_xlabel("time (min)", color=ink)

    # Events: one numbered dashed line per moment, the words in a key under the plot.
    moments: List[Tuple[float, List[str]]] = []
    for te, kind, text in sim.events:
        if te <= 0 or kind not in ("valve", "set", "ln2", "burst", "power", "note", "relief"):
            continue
        text = text.split(": the two sides")[0].replace(" temperature ", " ")
        if moments and abs(moments[-1][0] - te) < 1e-6:
            moments[-1][1].append(text)
        else:
            moments.append((te, [text]))
    key = []
    for i, (te, texts) in enumerate(moments[:24], 1):
        for a in axes:
            a.axvline(te / 60.0, color="#9c9c9c", lw=0.8, ls=(0, (3, 3)), zorder=0)
        axes[0].annotate(str(i), (te / 60.0, 1.0), xycoords=("data", "axes fraction"),
                         xytext=(0, 3), textcoords="offset points", fontsize=8, color=ink,
                         ha="center", va="bottom", annotation_clip=False)
        line = f"{i:>2}  {_hms(te):>7}  " + "; ".join(texts)
        key.append(line if len(line) <= 118 else line[:117] + "\u2026")
    if title:
        fig.suptitle(title, color=ink, fontsize=11, x=0.06, ha="left")
    h_in = fig.get_size_inches()[1]
    foot = (0.16 * len(key) + 0.2) / h_in if key else 0.0
    if key:
        fig.text(0.06, 0.01, "\n".join(key), fontsize=8, color=ink2, va="bottom", ha="left",
                 family="monospace")
    fig.tight_layout(rect=(0, foot, 1, 0.97))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def run_file(path: str, csv_path: Optional[str] = None, png_path: Optional[str] = None,
             out: Callable[[str], None] = print, quiet: bool = False):
    with open(path, encoding="utf-8") as f:
        sc = json.load(f)
    sim, rows, checks = run(sc, os.path.dirname(os.path.abspath(path)), out, quiet)
    if csv_path:
        write_csv(rows, csv_path)
    if png_path:
        plot(sim, rows, png_path, sc.get("title", ""))
    if checks:
        out("\nCHECKS")
        for text, ok in checks:
            out(f"  {'PASS' if ok else 'FAIL'}  {text}")
    return sim, rows, checks
