"""A shot: nebulize while the cameras watch, keep the film, measure the mist.

Timeline, relative to the moment the cameras start being sampled (t = 0):

    0 ........ pre_s ............ pre_s + nebulize_s ............... + post_s
    |  pre-roll  |  nebulizer ON   |  nebulizer OFF, mist decays     |  end
       (baseline)  (generator timer)  (the part the experiment is about)

A shot with nebulize_s = 0 is a WATCH: the same capture with nothing fired,
for when the operator nebulizes by hand or just wants a look.

During the whole shot every camera is sampled from its acquisition engine's
latest-frame slot (no HTTP, no JPEG), at ``sample_hz``. Two things are kept:

* **the film**: every frame at up to FILM_HZ, 8-bit, FILM_WIDTH px wide, as
  JPEG. It is written to ``frames/<role>/`` so a person or a model can look at
  any moment of the shot afterwards (``filmstrip``), not just at the moments
  someone thought to pick in advance;
* **the curves**, from area-downsampled ANALYSIS_WIDTH px frames:
  - baseline B = per-pixel median of the pre-roll frames (no mist in it),
  - diffuse(t) = mean |I - B|: how much of the picture the mist changed (the
    wide and top-down views, where mist is a haze),
  - spot(t) = max of a blurred (I - B): the brightest new point (the scatter
    camera, where one droplet in the beam is a single blob a mean washes out).

Each curve becomes numbers, in seconds ("off" = nebulizer off):
``t_rise`` and ``t_peak`` from on; ``t_decay_1e`` (to baseline + (peak -
baseline)/e) and ``t_clear`` (under threshold for 0.5 s) from off; and
``persisting``: still above threshold over the last second, i.e. something
outlived the shot. The threshold is baseline + max(5 sigma of the pre-roll,
0.3 DN) in 8-bit units.

Recording, if asked for, is the dock's own full-rate recorder, given a
max_seconds limit so the dock finalizes the file even if this thread dies.
"""

from __future__ import annotations

import csv
import json
import math
import os
import threading
import time
from datetime import datetime
from time import perf_counter
from typing import Callable, Dict, List, Optional, Sequence

import cv2
import numpy as np

ANALYSIS_WIDTH = 320
FILM_WIDTH = 480
FILM_HZ = 10.0
SHEET_TILE = 320
THRESH_SIGMA = 5.0
THRESH_FLOOR_DN = 0.3
CLEAR_HOLD_S = 0.5


def _round(v, n=3):
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if not math.isfinite(f) else round(f, n)


class Sampler:
    """One camera through one shot -> curves + a film."""

    def __init__(self, role: str, label: str, dn_scale: float, to8: Callable,
                 film_hz: float = FILM_HZ) -> None:
        self.role, self.label = role, label
        self.dn_scale = float(dn_scale) or 1.0        # raw counts per 8-bit DN
        self.to8 = to8
        self.t_on: Optional[float] = None             # set when the shot fires
        self.t: List[float] = []
        self.mean: List[float] = []
        self.diffuse: List[Optional[float]] = []
        self.spot: List[Optional[float]] = []
        self._pre: List[np.ndarray] = []
        self.B: Optional[np.ndarray] = None
        self.size = None
        self.film: List[tuple] = []                   # [(t, jpeg bytes)]
        self._film_dt = 1.0 / film_hz if film_hz > 0 else 0.0
        self._film_last = -1e9

    def _small(self, data: np.ndarray) -> np.ndarray:
        h, w = data.shape[:2]
        if self.size is None:
            sw = min(ANALYSIS_WIDTH, w)
            self.size = (sw, max(1, int(round(h * sw / w))))
        small = cv2.resize(data, self.size, interpolation=cv2.INTER_AREA)
        return small.astype(np.float32) / self.dn_scale

    def _stats(self, small: np.ndarray):
        d = small - self.B
        blur = cv2.GaussianBlur(d, (5, 5), 0)
        return float(np.mean(np.abs(d))), float(blur.max())

    def _set_baseline(self) -> None:
        if not self._pre:
            return
        self.B = np.median(np.stack(self._pre), axis=0).astype(np.float32)
        for i, small in enumerate(self._pre):         # back-fill the pre-roll
            self.diffuse[i], self.spot[i] = self._stats(small)
        self._pre = []

    def add(self, t: float, data: np.ndarray) -> None:
        small = self._small(data)
        pre = self.t_on is None or t < self.t_on
        if self.B is None and not pre:
            self._set_baseline()
        self.t.append(t)
        self.mean.append(float(small.mean()))
        if self.B is None:
            self._pre.append(small)
            self.diffuse.append(None)
            self.spot.append(None)
        else:
            dfu, spt = self._stats(small)
            self.diffuse.append(dfu)
            self.spot.append(spt)
        if t - self._film_last >= self._film_dt * 0.95:
            self._film_last = t
            img = self.to8(data)
            h, w = img.shape[:2]
            fw = min(FILM_WIDTH, w)
            img = cv2.resize(img, (fw, max(1, int(round(h * fw / w)))),
                             interpolation=cv2.INTER_AREA)
            ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 90])
            if ok:
                self.film.append((t, buf.tobytes()))

    def finish(self) -> None:
        if self.B is None:
            self._set_baseline()

    def arrays(self):
        t = np.asarray(self.t, dtype=float)
        dfu = np.asarray([np.nan if v is None else v for v in self.diffuse], dtype=float)
        spt = np.asarray([np.nan if v is None else v for v in self.spot], dtype=float)
        return t, dfu, spt


def summarize(t: np.ndarray, x: np.ndarray, t_on: Optional[float],
              t_off: Optional[float], t_end: float) -> dict:
    """Reduce one curve to the shot's numbers. Never raises."""
    out: dict = {"n": int(len(t))}
    ok = np.isfinite(x)
    if t_on is None or ok.sum() < 3:
        out["note"] = "too few samples to measure"
        return out
    pre = ok & (t < t_on)
    if pre.sum() < 2:
        pre = ok & (t <= (t[ok][min(2, ok.sum() - 1)]))
        out["note"] = "pre-roll too short for a clean baseline"
    base = float(np.mean(x[pre]))
    noise = float(np.std(x[pre])) if pre.sum() > 1 else 0.0
    thr = base + max(THRESH_SIGMA * noise, THRESH_FLOOR_DN)
    out.update({"baseline": _round(base), "noise": _round(noise, 4),
                "threshold": _round(thr)})
    after_on = ok & (t >= t_on)
    if not after_on.any():
        out["note"] = "no samples after the start"
        return out
    i_pk = np.flatnonzero(after_on)[np.argmax(x[after_on])]
    peak = float(x[i_pk])
    contrast = peak - base
    out.update({"peak": _round(peak), "contrast": _round(contrast),
                "t_peak": _round(t[i_pk] - t_on),
                "detected": bool(peak > thr)})
    above = after_on & (x > thr)
    out["t_rise"] = _round(t[np.flatnonzero(above)[0]] - t_on) if above.any() else None
    last = ok & (t >= t_end - 1.0)
    end_mean = float(np.mean(x[last])) if last.any() else float("nan")
    out["end_level"] = _round(end_mean)
    out["end_fraction"] = _round((end_mean - base) / contrast) if contrast > 0 else None
    out["persisting"] = bool(out["detected"] and end_mean > thr)
    if not out["detected"] or t_off is None:
        out["t_decay_1e"] = out["t_clear"] = None
        return out
    level = base + contrast / math.e
    after = ok & (t >= max(t_off, t[i_pk]))
    idx = np.flatnonzero(after & (x <= level))
    out["t_decay_1e"] = _round(t[idx[0]] - t_off) if len(idx) else None
    # Cleared: under threshold from some time on, for CLEAR_HOLD_S (or to the end).
    out["t_clear"] = None
    cand = np.flatnonzero(ok & (t >= t_off))
    for j, i in enumerate(cand):
        if x[i] > thr:
            continue
        rest = cand[j:]
        span = rest[t[rest] <= t[i] + CLEAR_HOLD_S]
        if np.all(x[span] <= thr) and (t[span[-1]] - t[i] >= CLEAR_HOLD_S * 0.8
                                       or span[-1] == cand[-1]):
            out["t_clear"] = _round(t[i] - t_off)
            break
    return out


# ----------------------------------------------------------------- film --
def default_times(t_on: float, t_off: float, t_end: float) -> List[float]:
    """Moments for a shot's standing contact sheet (shot-relative seconds):
    dense just after the nebulizer stops, where the mist does its falling."""
    want = [max(0.0, t_on - 0.5), t_on + 0.25]
    if t_off - t_on > 0.6:
        want.append((t_on + t_off) / 2)
    want.append(t_off)
    for d in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0):
        if t_off + d < t_end - 0.15:
            want.append(t_off + d)
    want.append(t_end - 0.1)
    out: List[float] = []
    for t in sorted(want):
        if not out or t - out[-1] > 0.05:
            out.append(t)
    return out


def label(t: float, t_on: float, t_off: float, nebulized: bool) -> str:
    if not nebulized:
        return f"t {t - t_on:+.2f} s"
    if t < t_on - 0.01:
        return f"pre {t - t_on:+.2f} s"
    if t < t_off - 0.01:
        return f"ON +{t - t_on:.2f} s"
    return f"off +{t - t_off:.2f} s"


def write_film(s: Sampler, out_dir: str, t_on: float, t_off: float,
               nebulized: bool) -> str:
    d = os.path.join(out_dir, "frames", s.role)
    os.makedirs(d, exist_ok=True)
    index = []
    for k, (t, jpg) in enumerate(s.film):
        name = f"f{k:04d}.jpg"
        with open(os.path.join(d, name), "wb") as fh:
            fh.write(jpg)
        index.append([round(t, 4), name])
    with open(os.path.join(d, "index.json"), "w", encoding="utf-8") as fh:
        json.dump({"role": s.role, "label": s.label, "t_on": t_on, "t_off": t_off,
                   "nebulized": nebulized, "frames": index}, fh)
    return os.path.relpath(d, out_dir).replace(os.sep, "/")


def load_film(out_dir: str, role: str) -> dict:
    p = os.path.join(out_dir, "frames", role, "index.json")
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _read(out_dir: str, role: str, name: str) -> Optional[np.ndarray]:
    p = os.path.join(out_dir, "frames", role, name)
    buf = np.fromfile(p, dtype=np.uint8)
    return cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE) if buf.size else None


def _grid(tiles: List[np.ndarray], labels: List[str], title: str, cols: int) -> np.ndarray:
    th = max(im.shape[0] for im in tiles)
    tw = max(im.shape[1] for im in tiles)
    cols = max(1, min(cols, len(tiles)))
    rows = int(math.ceil(len(tiles) / cols))
    head = 24
    sheet = np.full((head + rows * (th + 3), cols * (tw + 3), 3), 24, np.uint8)
    cv2.putText(sheet, title, (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (230, 230, 230),
                1, cv2.LINE_AA)
    for k, (im, lab) in enumerate(zip(tiles, labels)):
        r, c = divmod(k, cols)
        y, x = head + r * (th + 3), c * (tw + 3)
        bgr = im if im.ndim == 3 else cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
        sheet[y:y + bgr.shape[0], x:x + bgr.shape[1]] = bgr
        cv2.putText(sheet, lab, (x + 5, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                    (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(sheet, lab, (x + 5, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                    (80, 220, 255), 1, cv2.LINE_AA)
    return sheet


def compose(out_dir: str, role: str, times: Optional[Sequence[float]] = None, *,
            diff: bool = False, tile: int = SHEET_TILE, cols: int = 4,
            title: str = "") -> Optional[np.ndarray]:
    """A contact sheet from a shot's film: the frame nearest each requested
    (shot-relative) time, or the shot's standing moments if ``times`` is None.
    ``diff`` shows |frame - pre-roll median| so faint mist stands out."""
    film = load_film(out_dir, role)
    frames = film.get("frames") or []
    if not frames:
        return None
    t_on, t_off = film["t_on"], film["t_off"]
    neb = bool(film.get("nebulized"))
    ft = np.asarray([f[0] for f in frames])
    if times is None:
        times = default_times(t_on, t_off, float(ft[-1]))
    picks, seen = [], set()
    for t in times:
        i = int(np.argmin(np.abs(ft - t)))
        if i not in seen:
            seen.add(i)
            picks.append(i)
    imgs = [_read(out_dir, role, frames[i][1]) for i in picks]
    keep = [(i, im) for i, im in zip(picks, imgs) if im is not None]
    if not keep:
        return None
    labels = [label(ft[i], t_on, t_off, neb) for i, _ in keep]
    gain_note = ""
    if diff:
        pre = [_read(out_dir, role, frames[i][1]) for i in np.flatnonzero(ft < t_on)]
        pre = [p for p in pre if p is not None]
        base = (np.median(np.stack(pre), axis=0) if pre
                else keep[0][1]).astype(np.float32)
        ds = [np.abs(im.astype(np.float32) - base) for _, im in keep]
        gain = 255.0 / max(6.0, float(np.percentile(np.stack(ds), 99.9)))
        tiles = [cv2.applyColorMap(np.clip(d * gain, 0, 255).astype(np.uint8),
                                   cv2.COLORMAP_INFERNO) for d in ds]
        gain_note = f"  |frame - pre-roll| x{gain:.1f}"
    else:
        tiles = [im for _, im in keep]
    out = []
    for im in tiles:
        h, w = im.shape[:2]
        tw = min(int(tile), w)
        out.append(cv2.resize(im, (tw, max(1, int(round(h * tw / w)))),
                              interpolation=cv2.INTER_AREA))
    head = f"{title}  {role} ({film.get('label', '')}){gain_note}".strip()
    return _grid(out, labels, head, cols)


def jpeg(img: np.ndarray, quality: int = 88) -> bytes:
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return buf.tobytes() if ok else b""


def write_outputs(s: Sampler, out_dir: str, title: str, t_on: float, t_off: float,
                  nebulized: bool) -> Dict[str, str]:
    """Film, time series and the two standing contact sheets for one camera."""
    files = {}
    t, dfu, spt = s.arrays()
    name = f"{s.role}_timeseries.csv"
    with open(os.path.join(out_dir, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["t_s", "t_from_on_s", "mean_dn", "diffuse_dn", "spot_dn"])
        for i in range(len(t)):
            w.writerow([f"{t[i]:.4f}", f"{t[i] - t_on:.4f}", f"{s.mean[i]:.4f}",
                        "" if not np.isfinite(dfu[i]) else f"{dfu[i]:.4f}",
                        "" if not np.isfinite(spt[i]) else f"{spt[i]:.4f}"])
    files["timeseries"] = name
    if not s.film:
        return files
    files["film"] = write_film(s, out_dir, t_on, t_off, nebulized)
    for kind, diff in (("sheet", False), ("diff", True)):
        img = compose(out_dir, s.role, None, diff=diff, title=title)
        if img is not None:
            files[kind] = f"{s.role}_{kind}.jpg"
            with open(os.path.join(out_dir, files[kind]), "wb") as fh:
                fh.write(jpeg(img))
    return files


# ----------------------------------------------------------------- shot --
class CannotStart(RuntimeError):
    """The shot could not begin (no camera, no generator): nothing was fired."""


def _wait_recorders_idle(sessions: dict, timeout: float, abort: threading.Event) -> None:
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout and not abort.is_set():
        if all(s.rec_state == "idle" for s in sessions.values()):
            return
        time.sleep(0.25)


def run_shot(rig, spec: dict, out_dir: str, abort: threading.Event,
             log: Callable[[str], None] = lambda m: None,
             pre_fire: Optional[Callable[[], Optional[dict]]] = None) -> dict:
    """Execute one shot (nebulize_s may be 0: a watch). Returns the shot record,
    also written to ``out_dir/shot.json``. Raises CannotStart when the shot
    cannot begin at all; the nebulizer is switched off on every exit path after
    it fires.

    ``pre_fire`` is the go/no-go, called at the instant of firing, after any
    wait for the recorders and the pre-roll (which together can take minutes).
    If it raises, nothing is fired: the capture is still filed, with
    ``refused``, and then that exception is re-raised. Whatever it returns is
    kept as ``readiness_at_fire``."""
    os.makedirs(out_dir, exist_ok=True)
    pre = float(spec["pre_s"])
    neb = float(spec["nebulize_s"])
    post = float(spec["post_s"])
    hz = float(spec.get("sample_hz", 20.0))
    title = spec.get("label") or os.path.basename(out_dir)
    warnings: List[str] = []

    sessions = {}
    for role in spec["cameras"]:
        s = rig.session(role)
        if s is None:
            warnings.append(f"{role}: no such camera in this panel")
        elif not s.ok:
            warnings.append(f"{role}: camera not connected ({s.error or 'no reason given'})")
        else:
            sessions[role] = s
    if not sessions:
        raise CannotStart("none of the shot's cameras is available")
    neb_state = rig.nebulizer()
    if neb > 0 and not neb_state.get("available"):
        raise CannotStart(f"nebulizer unavailable: {neb_state.get('error') or 'not connected'}")

    before = rig.conditions()
    recordings: Dict[str, str] = {}
    if spec.get("record", True):
        # A previous shot's files may still be encoding; the recorder takes one
        # recording at a time, so give it a while to finish first.
        _wait_recorders_idle(sessions, 120.0, abort)
        for role, s in sessions.items():
            try:
                r = s.record_start(max_seconds=pre + neb + post + 1.0)
                recordings[role] = r.get("path")
            except Exception as exc:
                warnings.append(f"{role}: not recorded ({exc})")

    t0 = perf_counter()
    started = datetime.now().astimezone().isoformat(timespec="milliseconds")
    samplers = {}
    for role, s in sessions.items():
        bit = int(getattr(s, "bit_depth", 8) or 8)
        r = rig.role(role) or {}
        samplers[role] = Sampler(role, r.get("label", ""), 2 ** max(bit - 8, 0), s.to8)
    last_idx = {role: -1 for role in sessions}
    t_on: Optional[float] = None
    t_off: Optional[float] = None
    t_end = pre + neb + post
    fired, aborted, error = False, False, ""
    refused: Optional[BaseException] = None
    at_fire = None
    period = 1.0 / max(1.0, hz)
    try:
        while True:
            tick = perf_counter()
            now = tick - t0
            if abort.is_set():
                aborted = True
                log("shot aborted")
                break
            if not fired and now >= pre:
                if neb > 0 and pre_fire is not None:
                    try:
                        at_fire = pre_fire()
                    except Exception as exc:          # no-go: nothing is fired
                        refused = exc
                        log(f"not fired: {exc}")
                        break
                fired = True
                if neb > 0:
                    a = perf_counter()
                    rig.nebulize(neb)
                    b = perf_counter()
                    t_on = (a + b) / 2 - t0
                    log(f"nebulizer on for {neb:g} s")
                else:
                    t_on = now
                t_off = t_on + neb
                t_end = t_off + post
                for smp in samplers.values():
                    smp.t_on = t_on
            if now >= t_end:
                break
            for role, s in sessions.items():
                f, idx = s.engine.latest()
                if f is None or idx == last_idx[role]:
                    continue
                last_idx[role] = idx
                ft = getattr(f.meta, "t_sw", None)
                ft = (ft - t0) if ft is not None and ft >= t0 - 1.0 else now
                try:
                    samplers[role].add(ft, f.data)
                except Exception as exc:          # a geometry change mid-shot, say
                    warnings.append(f"{role}: frame skipped ({exc})")
            time.sleep(max(0.0, period - (perf_counter() - tick)))
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        log(f"shot failed: {error}")
    finally:
        if aborted or error:
            rig.nebulizer_off()
        for role in recordings:
            try:
                sessions[role].record_stop()
            except Exception:
                pass                                  # the dock's limit got there first

    if t_on is None:                                  # aborted inside the pre-roll
        t_on = t_off = pre
    after = rig.conditions()
    roles_out = {}
    for role, smp in samplers.items():
        smp.finish()
        t, dfu, spt = smp.arrays()
        files = {}
        try:
            files = write_outputs(smp, out_dir, title, t_on, t_off, neb > 0)
        except Exception as exc:
            warnings.append(f"{role}: outputs not written ({exc})")
        n = len(t)
        dur = (t[-1] - t[0]) if n > 1 else 0.0
        roles_out[role] = {
            "camera": (rig.role(role) or {}).get("camera", role),
            "samples": n,
            "sample_hz": _round(n / dur, 1) if dur > 0 else None,
            "film_frames": len(smp.film),
            "diffuse": summarize(t, dfu, t_on, t_off, t_end),
            "spot": summarize(t, spt, t_on, t_off, t_end),
            "recording": recordings.get(role),
            "files": files,
        }
    record = {
        "label": spec.get("label", ""),
        "started": started,
        "spec": {k: spec[k] for k in ("pre_s", "nebulize_s", "post_s", "cameras",
                                      "record", "sample_hz") if k in spec},
        "timeline_s": {"nebulizer_on": _round(t_on), "nebulizer_off": _round(t_off),
                       "end": _round(t_end)},
        "aborted": aborted, "error": error, "warnings": warnings,
        "refused": None if refused is None else str(refused),
        "readiness_at_fire": at_fire,
        "nebulizer": neb_state,
        "conditions_before": _lean(before),
        "conditions_after": _lean(after),
        "cameras": roles_out,
    }
    with open(os.path.join(out_dir, "shot.json"), "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=1, default=str)
    if refused is not None:
        raise refused
    if error:
        raise RuntimeError(error)
    return record


def digest(rec: dict) -> dict:
    """The few numbers per camera a summary (and the AI) needs first: for each
    camera, whichever curve saw more (the haze, or a point)."""
    cams = {}
    for role, c in (rec.get("cameras") or {}).items():
        d, s = c.get("diffuse") or {}, c.get("spot") or {}
        use, which = (s, "spot") if (s.get("contrast") or 0) > 3 * (d.get("contrast") or 0) \
            else (d, "diffuse")
        cams[role] = {
            "seen": bool(d.get("detected") or s.get("detected")),
            "persisting": bool(d.get("persisting") or s.get("persisting")),
            "curve": which,
            **{k: use.get(k) for k in ("contrast", "t_rise", "t_peak", "t_decay_1e",
                                       "t_clear", "end_fraction")},
        }
    return cams


def _lean(cond: dict) -> dict:
    """Conditions without per-signal labels: what a shot record needs to keep."""
    slow = cond.get("slow") or {}
    return {
        "time": cond.get("time"),
        "slow_ok": slow.get("ok"), "slow_error": slow.get("error"),
        "signals": {k: v.get("value") for k, v in (slow.get("signals") or {}).items()},
        "saturation": cond.get("saturation"),
    }
