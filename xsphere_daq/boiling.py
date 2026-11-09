"""Is the xenon boiling? Two ways to tell from the cameras (read-only).

Boiling at the bottom window shows on the TOP-DOWN camera as small bright
events (bubbles breaking, glints on an agitated surface) that flicker fast but
keep coming back at the same places, mostly along the rim of the bottom window.
Calibrated on 2026-10-25 (runs/obs: boiling at 02:18, 02:21 and 02:51-02:54;
quiet at 00:37, 01:52, 05:34 and burst pre-rolls):

* the flicker decorrelates within 1-2 frames at 30 fps (events last about
  2 frames), so frames 0.3 s apart are independent looks;
* a pair of frames differs by about 18 events (top-down, 480 px wide) when it
  boils hard, 3-10 at onset or under freezing, and exactly 0 in every quiet
  capture tried (hundreds of looks); wide and scatter showed nothing reliable.

QUICK LOOK: K frames dt apart (default 4 x 0.3 s, about 1 s), count events in
each neighbouring pair, and the ones that recur at the same spot. Verdict on
the mean events per pair: >= 2 boiling, 0.3-2 possible (look again, or watch
long), below 0.3 not boiling. Faint boiling (the 02:14 episode) can score 0 in
one look: repeat a few looks before calling it absent.

LONG WATCH: a capture of N seconds (a bench watch, with full-rate video if
asked), scored by a quick look every 2 s along its 10 Hz film: when it
boiled, how hard, and where (an event map over the median frame).

An event: |frame_a - frame_b| > 6 sigma after a 3x3 blur, at least 4 px, where
sigma is the frame noise by brightness (from flat pixels) plus 0.35 px of
jitter times the local gradient, so edges have to move more to count. The
burned-in timestamp corner and the image border are masked.

    python -m xsphere_daq.boiling quick [--role topdown] [--frames 4] [--dt 0.3]
    python -m xsphere_daq.boiling long  [--seconds 20] [--record] [--role topdown]
    python -m xsphere_daq.boiling analyze --obs watch_YYYYMMDD_HHMMSS [--role topdown]

Each prints a JSON verdict and the path of a picture to look at.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.request
from datetime import datetime
from typing import Dict, List, Optional, Sequence

import cv2
import numpy as np

Z_THRESH = 6.0
MIN_AREA_PX = 4
RECUR_PX = 6
JITTER_PX = 0.35
BOILING_AT = 2.0                      # mean events per frame pair
POSSIBLE_AT = 0.3
WIDTH = 480                           # the calibration's frame width (the panel's film)
PANEL = os.environ.get("XSPHERE_PANEL_URL", "http://127.0.0.1:8000").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(os.path.dirname(HERE), "runs")


def _valid(shape) -> np.ndarray:
    h, w = shape
    v = np.ones((h, w), bool)
    v[:4, :] = v[-4:, :] = False
    v[:, :4] = v[:, -4:] = False
    v[h - max(14, int(0.05 * h)):, w - min(w, max(150, int(0.38 * w))):] = False   # timestamp
    return v


def _noise(M: np.ndarray, diffs: List[np.ndarray], valid: np.ndarray) -> np.ndarray:
    """Per-pixel sigma of a frame difference: brightness-dependent noise from
    flat pixels, plus jitter on edges."""
    gx = cv2.Sobel(M, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(M, cv2.CV_32F, 0, 1, ksize=3) / 8
    grad = np.hypot(gx, gy)
    flat = (grad < np.percentile(grad[valid], 50)) & valid
    bins = np.clip((M // 16).astype(int), 0, 15)
    med = np.median(np.stack(diffs), axis=0)
    sig = np.full(16, 1.0, np.float32)
    for b in range(16):
        m = (bins == b) & flat
        if m.sum() > 30:
            sig[b] = max(1.0, 1.4826 * float(np.median(med[m])) / math.sqrt(2))
    return np.sqrt(sig[bins] ** 2 + (JITTER_PX * grad) ** 2) * math.sqrt(2)


def quick_metrics(frames: Sequence[np.ndarray], mask: Optional[np.ndarray] = None) -> dict:
    """Events between neighbouring frames, and those that recur at one place.
    ``frames``: 2 or more grey images of one camera, a fraction of a second
    apart. ``mask``: pixels to ignore (True = ignore), e.g. overlay text."""
    F = [np.asarray(f, np.float32) for f in frames]
    if len(F) < 2:
        raise ValueError("need at least 2 frames")
    if F[0].shape[1] != WIDTH:                       # compare like with the calibration
        h = int(round(F[0].shape[0] * WIDTH / F[0].shape[1]))
        F = [cv2.resize(f, (WIDTH, h), interpolation=cv2.INTER_AREA) for f in F]
        if mask is not None:
            mask = cv2.resize(mask.astype(np.uint8), (WIDTH, h),
                              interpolation=cv2.INTER_NEAREST) > 0
    valid = _valid(F[0].shape)
    if mask is not None:
        valid &= ~mask
    M = np.median(np.stack(F), axis=0)
    D = [np.abs(F[i + 1] - F[i]) for i in range(len(F) - 1)]
    sigma = _noise(M, D, valid)
    cents: List[np.ndarray] = []
    for d in D:
        z = d / sigma
        z[~valid] = 0
        m = (cv2.GaussianBlur(z, (3, 3), 0) > Z_THRESH).astype(np.uint8)
        _, _, st, c = cv2.connectedComponentsWithStats(m)
        keep = st[1:, cv2.CC_STAT_AREA] >= MIN_AREA_PX
        cents.append(c[1:][keep])
    per_pair = [int(len(c)) for c in cents]
    recurring = []
    for i, ci in enumerate(cents):
        for p in ci:
            if any(j != i and len(cj) and float(np.min(np.hypot(*(cj - p).T))) <= RECUR_PX
                   for j, cj in enumerate(cents)):
                recurring.append([float(p[0]), float(p[1])])
    mean = float(np.mean(per_pair))
    return {"frames": len(F), "events_per_pair": per_pair, "mean_events": round(mean, 2),
            "recurring": len(recurring), "verdict": verdict(mean),
            "points": [[round(x, 1), round(y, 1)] for c in cents for x, y in c],
            "recurring_points": recurring, "median": M}


def verdict(mean_events: float) -> str:
    if mean_events >= BOILING_AT:
        return "boiling"
    if mean_events >= POSSIBLE_AT:
        return "possible"
    return "not boiling"


def picture(m: dict, title: str) -> np.ndarray:
    """The median frame with every event dotted and recurring ones circled."""
    base = cv2.cvtColor(np.clip(m["median"], 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    for x, y in m["points"]:
        cv2.circle(base, (int(x), int(y)), 2, (0, 140, 255), -1)
    for x, y in m["recurring_points"]:
        cv2.circle(base, (int(x), int(y)), 7, (0, 0, 255), 1)
    lab = f"{title}: {m['verdict'].upper()}  {m['mean_events']} events/pair, {m['recurring']} recurring"
    cv2.putText(base, lab, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(base, lab, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (80, 220, 255), 1, cv2.LINE_AA)
    return base


# ------------------------------------------------------------------ live --
def overlay_mask(bgr: np.ndarray) -> np.ndarray:
    """Coloured pixels (labels, timestamps), grown a little: the camera image
    itself is grey, so anything coloured is drawn on top of it."""
    spread = bgr.max(axis=2).astype(np.int16) - bgr.min(axis=2).astype(np.int16)
    m = (spread > 30).astype(np.uint8)
    return cv2.dilate(m, np.ones((7, 7), np.uint8)) > 0


def grab(role: str, n: int, dt: float, width: int = WIDTH):
    """n frames of one role from the panel, dt apart (GET /experiment/api/look),
    as grey images, plus a mask of the overlays drawn on any of them."""
    out, mask = [], None
    for k in range(n):
        t0 = time.monotonic()
        url = f"{PANEL}/experiment/api/look/{role}?width={width}"
        with urllib.request.urlopen(url, timeout=10) as r:
            buf = np.frombuffer(r.read(), np.uint8)
        bgr = cv2.imdecode(buf, cv2.IMREAD_COLOR)
        if bgr is None:
            raise RuntimeError(f"no frame from {role}")
        m = overlay_mask(bgr)
        mask = m if mask is None else (mask | m)
        out.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY))
        if k < n - 1:
            time.sleep(max(0.0, dt - (time.monotonic() - t0)))
    return out, mask


def _outdir() -> str:
    d = os.path.join(RUNS, "boiling")
    os.makedirs(d, exist_ok=True)
    return d


def quick(role: str = "topdown", n: int = 4, dt: float = 0.3) -> dict:
    frames, mask = grab(role, n, dt)
    m = quick_metrics(frames, mask)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(_outdir(), f"quick_{role}_{stamp}.jpg")
    cv2.imwrite(path, picture(m, f"quick look {role} {stamp[-6:]}"))
    out = {k: v for k, v in m.items() if k not in ("median", "points", "recurring_points")}
    out.update({"role": role, "time": stamp, "picture": path})
    return out


# -------------------------------------------------------------- recorded --
def load_film(obs_dir: str, role: str):
    d = os.path.join(obs_dir, "frames", role)
    idx = json.load(open(os.path.join(d, "index.json"), encoding="utf-8"))
    ts = np.array([f[0] for f in idx["frames"]])
    imgs = [cv2.imread(os.path.join(d, f[1]), cv2.IMREAD_GRAYSCALE) for f in idx["frames"]]
    return ts, imgs


def analyze(obs_dir: str, role: str = "topdown", every_s: float = 2.0,
            n: int = 4, dt: float = 0.3) -> dict:
    """Score a recorded capture: a quick look every ``every_s`` along its film,
    plus where the events were over the whole capture."""
    rec = json.load(open(os.path.join(obs_dir, "shot.json"), encoding="utf-8"))
    t_start = datetime.fromisoformat(rec["started"]).timestamp() if rec.get("started") else None
    ts, imgs = load_film(obs_dir, role)
    timeline, pts, base = [], [], None
    for a in np.arange(ts[0], ts[-1] - (n - 1) * dt + 1e-6, every_s):
        pick = [int(np.argmin(np.abs(ts - (a + k * dt)))) for k in range(n)]
        if len(set(pick)) < n:
            continue
        m = quick_metrics([imgs[i] for i in pick])
        base = m["median"] if base is None else base
        pts.extend(m["points"])
        clock = (datetime.fromtimestamp(t_start + a).strftime("%H:%M:%S") if t_start else None)
        timeline.append({"t": round(float(a), 2), "clock": clock, "mean_events": m["mean_events"],
                         "verdict": m["verdict"]})
    boiling = [x for x in timeline if x["verdict"] == "boiling"]
    out = {"obs": os.path.basename(obs_dir), "role": role, "looks": len(timeline),
           "boiling_looks": len(boiling), "possible_looks":
               sum(1 for x in timeline if x["verdict"] == "possible"),
           "first_boiling": boiling[0]["clock"] if boiling else None,
           "last_boiling": boiling[-1]["clock"] if boiling else None,
           "peak_events": max((x["mean_events"] for x in timeline), default=None),
           "verdict": ("boiling" if boiling else
                       "possible" if any(x["verdict"] == "possible" for x in timeline)
                       else "not boiling"),
           "timeline": timeline}
    if base is not None:
        heat = np.zeros(base.shape, np.float32)
        for x, y in pts:
            cv2.circle(heat, (int(x), int(y)), 4, 1.0, -1)
        heat = cv2.GaussianBlur(heat, (0, 0), 4)
        col = cv2.applyColorMap(np.clip(heat / max(heat.max(), 1e-6) * 255, 0, 255)
                                .astype(np.uint8), cv2.COLORMAP_INFERNO)
        img = cv2.addWeighted(cv2.cvtColor(np.clip(base, 0, 255).astype(np.uint8),
                                           cv2.COLOR_GRAY2BGR), 0.55, col, 0.75, 0)
        lab = (f"{out['obs']} {role}: {out['verdict'].upper()} in {out['boiling_looks']}/"
               f"{out['looks']} looks, first {out['first_boiling']}, peak {out['peak_events']}/pair")
        cv2.putText(img, lab, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(img, lab, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (80, 220, 255), 1, cv2.LINE_AA)
        path = os.path.join(_outdir(), f"long_{out['obs']}_{role}.jpg")
        cv2.imwrite(path, img)
        out["picture"] = path
    return out


def long_watch(seconds: float = 20.0, role: str = "topdown", record: bool = False) -> dict:
    """Capture now (a bench watch: nothing is fired) and analyze it."""
    body = {"seconds": float(seconds), "wait": True, "record": bool(record),
            "note": f"boiling long watch ({role})"}
    req = urllib.request.Request(f"{PANEL}/experiment/api/watch", method="POST",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=seconds + 120) as r:
        rec = json.loads(r.read().decode())
    out = analyze(os.path.join(RUNS, "obs", rec["id"]), role)
    out["video"] = record
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m xsphere_daq.boiling", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("quick", help="a few frames now")
    q.add_argument("--role", default="topdown")
    q.add_argument("--frames", type=int, default=4)
    q.add_argument("--dt", type=float, default=0.3)
    lw = sub.add_parser("long", help="capture N seconds now and analyze it")
    lw.add_argument("--seconds", type=float, default=20.0)
    lw.add_argument("--role", default="topdown")
    lw.add_argument("--record", action="store_true", help="also save full-rate video")
    an = sub.add_parser("analyze", help="a recorded capture (runs/obs/<id>)")
    an.add_argument("--obs", required=True)
    an.add_argument("--role", default="topdown")
    a = ap.parse_args(argv)
    if a.cmd == "quick":
        res = quick(a.role, a.frames, a.dt)
    elif a.cmd == "long":
        res = long_watch(a.seconds, a.role, a.record)
    else:
        d = a.obs if os.path.isdir(a.obs) else os.path.join(RUNS, "obs", a.obs)
        res = analyze(d, a.role)
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
