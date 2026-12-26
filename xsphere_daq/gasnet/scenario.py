"""Scenarios on this rig: a starting state, then actions at set times; record, report and plot.

The format is flow-suite's (the docstring of ``flowsuite/sim/scenario.py``). Two things are added here:
``"rig": "R3-xenon"`` stands for that rig's netlist and params, and ``plot`` draws the run.
"""

from __future__ import annotations

import math
import os
from typing import Callable, List, Optional, Tuple

from . import GasNet, rig_paths                  # first: it puts flow-suite on the path
from flowsuite.sim import scenario as flow
from flowsuite.sim.load import read_json
from flowsuite.sim.model import _hms
from flowsuite.sim.scenario import apply, to_csv, vessels          # noqa: F401 - apply: __main__
from flowsuite.textio import write_atomic

# The default categorical palette, fixed order (dataviz skill, light mode).
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def run(sc: dict, base_dir: str = ".", out: Callable[[str], None] = print, quiet: bool = False):
    """Returns (sim, rows, checks). A scenario that names no netlist runs on R3-xenon."""
    if "netlist" not in sc:
        net, params = rig_paths(sc.get("rig", "R3-xenon"))
        sc = {**sc, "netlist": net, "params": params}
    return flow.run(sc, base_dir, out, quiet)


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
    sc = read_json(path)
    sim, rows, checks = run(sc, os.path.dirname(os.path.abspath(path)),
                            (lambda s: None) if quiet else out, quiet)
    if csv_path:
        write_atomic(csv_path, to_csv(rows))
    if png_path:
        plot(sim, rows, png_path, sc.get("title", ""))
    if checks:
        out("\nCHECKS")
        for text, ok in checks:
            out(f"  {'PASS' if ok else 'FAIL'}  {text}")
    return sim, rows, checks
