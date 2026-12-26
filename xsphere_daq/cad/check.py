"""Checks on a built assembly and on a new Fusion export.

    python -m xsphere_daq.cad check [--out DIR]        gaps and overlaps between the cold parts
    python -m xsphere_daq.cad diff OLD.step NEW.step   what moved, appeared or went between exports

check: every pair of cold solids (screws left out) whose boxes come within 2 mm: the least distance
and, where they touch, the overlap volume. Written to DIR/check.json and DIR/check.md. A gap under
2 mm between parts that are bolted or clamped together is a mate Fusion lacks; an overlap is two
parts in one place. Each takes a few minutes (about 70 parts).
"""
from __future__ import annotations

import json
import os
import time

import numpy as np

from . import step as S
from .asbuilt import config


def _vol(shape):
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    return g.Mass()


def pairs(out=None, near_mm=2.0, log=print):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    out = out or config()["out"]
    P = json.load(open(os.path.join(out, "parts.json")))["parts"]
    P = [p for p in P if not p.get("removed") and not p["warm"] and "Screw" not in p["name"]]
    shapes = {p["id"]: S.load_brep(os.path.join(out, p["file"])) for p in P}
    res = []
    t0 = time.time()
    for i, a in enumerate(P):
        for b in P[i + 1:]:
            if np.any(np.maximum(a["bbmin"], b["bbmin"]) - np.minimum(a["bbmax"], b["bbmax"]) > near_mm):
                continue
            d = BRepExtrema_DistShapeShape(shapes[a["id"]], shapes[b["id"]])
            dist = d.Value() if d.IsDone() else float("nan")
            ov = 0.0
            if dist < 1e-6:
                c = BRepAlgoAPI_Common(shapes[a["id"]], shapes[b["id"]])
                ov = _vol(c.Shape()) if c.IsDone() else float("nan")
            res.append(dict(a=a["id"], b=b["id"], na=a["name"], nb=b["name"], gap_mm=dist, overlap_mm3=ov))
    json.dump(res, open(os.path.join(out, "check.json"), "w"), indent=0)
    short = lambda n: n.split("/")[-1]  # noqa: E731
    lines = ["# Gaps and overlaps between the cold parts", "",
             f"{len(P)} parts, {len(res)} pairs within {near_mm} mm ({time.time() - t0:.0f} s).", "",
             "## Overlaps over 1 mm³", "", "| part | part | overlap mm³ |", "|---|---|---|"]
    for r in sorted(res, key=lambda r: -r["overlap_mm3"]):
        if r["overlap_mm3"] > 1:
            lines.append(f"| {r['a']} {short(r['na'])} | {r['b']} {short(r['nb'])} | {r['overlap_mm3']:.0f} |")
    lines += ["", f"## Gaps from 0.01 to {near_mm} mm", "", "| part | part | gap mm |", "|---|---|---|"]
    for r in sorted(res, key=lambda r: r["gap_mm"]):
        if 0.01 <= r["gap_mm"] < near_mm:
            lines.append(f"| {r['a']} {short(r['na'])} | {r['b']} {short(r['nb'])} | {r['gap_mm']:.3f} |")
    open(os.path.join(out, "check.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    log(f"wrote check.json and check.md ({len(res)} pairs, {time.time() - t0:.0f} s)")
    return res


def diff(old, new, tol_mm=0.01, log=print):
    """Match solids by name (Fusion's '.f3d' spelling ignored) and compare centroids and volumes."""
    A, B = S.read_step(old), S.read_step(new)
    for p in A + B:
        p.update(S.props(p["shape"]))
    ga, gb = {}, {}
    for p in A:
        ga.setdefault(p["name"], []).append(p)
    for p in B:
        gb.setdefault(p["name"], []).append(p)
    rows = []
    for n in sorted(set(ga) | set(gb)):
        a, b = ga.get(n, []), gb.get(n, [])
        if len(a) != len(b):
            rows.append(dict(name=n, what=f"count {len(a)} -> {len(b)}"))
            continue
        for x, y in zip(a, b):
            dc = float(np.linalg.norm(np.subtract(x["c"], y["c"])))
            dv = y["vol"] - x["vol"]
            if dc > tol_mm or abs(dv) > 1e-3 * max(1.0, x["vol"]):
                rows.append(dict(name=n, what=f"moved {dc:.3f} mm, volume {dv:+.1f} mm3",
                                 old_c=x["c"], new_c=y["c"]))
    log(f"{len(A)} -> {len(B)} solids; {len(rows)} differ")
    for r in rows:
        log(f"  {r['name']}: {r['what']}")
    return rows
