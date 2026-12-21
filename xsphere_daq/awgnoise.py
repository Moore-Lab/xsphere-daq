"""Band-limited white noise for the rig's two arbitrary waveform generators.

The page (``/awgnoise``, rail entry "AWG noise", under "Waveforms DG1022Z")
builds a noise buffer for a frequency band, shows it, and uploads it to one of
four generator channels (cabling as of 2026-12-03):

    DG1022Z CH1    the laser's MOD IN, 0.1 A/V (also teed to scope D)
    DG1022Z CH2    the tip-tilt's Z modulation input, 7.5 piezo V per V
    DG822 #2 CH1   the tip-tilt's X modulation input (also teed to scope E)
    DG822 #2 CH2   the tip-tilt's Y modulation input

THE BUFFER. A generator plays its arbitrary buffer round and round, so the
noise is built as exactly one period. Every frequency line from f_lo to f_hi,
spaced by the repeat rate f0 = sample rate / points, gets the same amplitude,
and nothing outside the band gets anything. Built in the frequency domain on
whole bins, the buffer is periodic by construction, so the wrap is as smooth
as the inside: every derivative matches, C1 and C2 included (the argument and
its numerical check are in rigol_dg1022z.waveforms; ``seam`` reports it here).

MAX RMS. A generator's ceiling is a PEAK (its +-10 V, or the device's window),
so the RMS that fits is that peak divided by the crest factor (peak / RMS).
Random phases give a Gaussian-looking signal with a crest of ~3-4.5.
"optimized" starts from Schroeder's phases and iterates clip-and-restore: clip
in time, put the flat magnitudes back in frequency, keep the new phases. That
brings the crest to ~1.2-1.8 with the spectrum still exactly flat, so 2-3x the
RMS fits the same window. Random phases remain for when Gaussian amplitude
statistics matter more than power.

UPLOADING NEVER DRIVES. An upload goes only to a channel whose output is off
(read fresh), and leaves it off. Switching on is a separate, checked step. On
the laser's CH1 neither is offered: the laser card owns that output. A
stopped output on MOD IN is the front-panel dial current, so the laser keeps
CH1 driving, and an upload there is refused while it does.

THE LASER (2026-12-04) instead PLAYS a build through the laser view
(rigol_dg1022z.laser.LaserPower.modulate_noise), about the level the laser
holds: DC -> a 0.01 Vpp sine -> the buffer at 0.01 Vpp, all with the output
driving, then the amplitude walked up 0.5 V (50 mA) of peak a write at most;
stopping, laser off, park and the panel's shutdown walk it back down to DC
first. It needs the laser card enabled, like any raise, and the band inside
MOD IN's ~5 kHz.

LIMITS, per channel, in generator volts (EMF into High-Z):

* piezo inputs: 0..+10 V (they follow only positive volts, tiptilt.GEN_MIN_V),
  the MDT693A output (DC level + 7.5 x input) inside 0..75 V, so it never
  clips, and the band's top at most tiptilt.MAX_FREQUENCY_HZ;
* the laser: within +-2 V of the offset (Lucas's 0.2 A peak modulation limit,
  2026-11-15) and inside CH1's reservation envelope;
* both generators: +-10 V, at most 20 Vpp, 8..8192 points, their sample rates.

RECORD. Every upload writes the buffer and its parameters to
``<data root>/awg/waveforms/<day>/``, and every upload and switch is a line in
``<data root>/awg/<day>.jsonl``. Record-all manifests carry the snapshot. A
simulated panel records nothing (``record_dir`` None).

The HTTP API under /awgnoise (the page uses only this):

    GET  /api/state                         generators, the four targets: each
                                            one's channel, window, default
                                            offset, scale and what is loaded
    POST /api/build  {f_lo, f_hi, gen?, points?, line_hz?, oversample?,
                      phases?, seed?}       synthesise; returns an id + preview
    POST /api/upload {id, target, rms_v, offset_v}   load it, output stays off
    POST /api/output {target, on}           switch a piezo channel on or off
    POST /api/laser  {on: true, id, rms_v}  play a DG1022Z build on the laser,
                                            walked in about its present level
    POST /api/laser  {on: false}            walk it out (never gated)
"""

from __future__ import annotations

import json
import math
import os
import secrets
import threading
import time
import uuid
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import numpy as np

from .tiptilt import GEN_MAX_V, GEN_MIN_V, MAX_FREQUENCY_HZ as PIEZO_MAX_HZ, _high_z

# ------------------------------------------------------------------ limits --
#: Each generator's arbitrary playback, from its own package (a test pins them
#: equal): rigol_dg1022z.device / .waveforms (measured on the unit 2026-11-03)
#: and rigol_dg822.arbitrary. ``rate_verified``: whether a scope has confirmed
#: that the buffer repeats at the rate this module asks for. On the DG1022Z it
#: has (SRATE mode, 100.00 Hz at every length); the DG822 #2 sets ``:FREQuency``
#: in USER mode and nobody has put that on a scope yet.
GENERATORS = {
    "dg1022z": {"label": "DG1022Z", "min_points": 8, "max_points": 8192,
                "srate_min": 1e-6, "srate_max": 6e7, "vmax": 10.0, "vpp_max": 20.0,
                "rate_verified": True},
    "dg822": {"label": "DG822 #2", "min_points": 8, "max_points": 8192,
              "srate_min": 2e3, "srate_max": 30e6, "vmax": 10.0, "vpp_max": 20.0,
              "rate_verified": False},
}

#: The four channels this page can load. ``scope``: the PicoScope input teed to
#: it on 2026-12-03 (Lucas: "the laser mod signal is in picoscope channel D and
#: the X piezo is in picoscope E").
TARGETS = OrderedDict([
    ("dg1022z:1", {"gen": "dg1022z", "channel": 1, "role": "laser", "axis": None,
                   "label": "DG1022Z CH1 · laser MOD IN", "scope": "D"}),
    ("dg1022z:2", {"gen": "dg1022z", "channel": 2, "role": "piezo", "axis": "z",
                   "label": "DG1022Z CH2 · tip-tilt Z", "scope": None}),
    ("dg822:1", {"gen": "dg822", "channel": 1, "role": "piezo", "axis": "x",
                 "label": "DG822 #2 CH1 · tip-tilt X", "scope": "E"}),
    ("dg822:2", {"gen": "dg822", "channel": 2, "role": "piezo", "axis": "y",
                 "label": "DG822 #2 CH2 · tip-tilt Y", "scope": None}),
])

LASER_A_PER_V = 0.1           # MOD IN: 0.1 A per volt, added to the dial
LASER_MAX_PEAK_A = 0.2        # Lucas 2026-11-15: "mod A < 0.2 A is fine"
LASER_MAX_DEV_V = LASER_MAX_PEAK_A / LASER_A_PER_V
LASER_MAX_HZ = 5000.0         # MOD IN's bandwidth (rigol_dg1022z.laser.MAX_MOD_HZ)
LASER_MAX_A = 2.0             # the laser view's cap (rigol_dg1022z.laser.MAX_CURRENT_A)
#: The DG1022Z holds each sample (SRATE mode), so a buffer reaches MOD IN as a
#: staircase. No step of it may move the laser more than the laser card ever
#: steps it (rigol_dg1022z.laser.MAX_STEP_V, 0.5 V = 50 mA): a coarse sample
#: rate at full scale would otherwise step it by ~120 mA every sample.
LASER_MAX_STEP_V = 0.5

#: With no line spacing given, the buffer plays at this many times the band's
#: top. The same default as rigol_dg1022z.waveforms.NOISE_OVERSAMPLE: the DAC's
#: zero-order hold then droops 0.14 dB at the top of the band, and its strongest
#: image (at the sample rate minus the top) is ~19 dB down.
DEFAULT_OVERSAMPLE = 10.0
MIN_OVERSAMPLE = 2.5          # the top line must sit well inside Nyquist
LOW_OVERSAMPLE = 4.0          # below this the images are worth a warning

#: The phase search: blocks of clip-and-restore, each block clipping a little
#: below the best crest found so far, restarting from the best phases.
SEARCH_BLOCK = 100
SEARCH_TOTAL = 1500
SEARCH_FRACTION = 0.9
SEARCH_FLOOR = 1.02

#: How closely a read-back must agree with what was written (the generators
#: hold levels to 1 mV, so this is rounding, not slack).
LEVEL_TOL_V = 0.003
BUILD_CACHE = 8


class Refused(Exception):
    """Well formed, but not safe or not possible now (HTTP 409)."""


class Unavailable(Exception):
    """The instrument this needs is not connected (HTTP 503)."""


def data_dir() -> Optional[str]:
    """``<data root>/awg``, or None if the data root is not there (never C:)."""
    root = os.environ.get("XSPHERE_DATA_ROOT") or r"D:\xsphere-data"
    if not os.path.isdir(root):
        return None
    return os.path.join(root, "awg")


def _num(payload: dict, key: str, default=None) -> Optional[float]:
    v = payload.get(key, default)
    if v is None or v == "":
        return default
    try:
        f = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a number, got {v!r}")
    if not math.isfinite(f):
        raise ValueError(f"{key} must be finite, got {v!r}")
    return f


# ---------------------------------------------------------------- the grid --
def plan_grid(f_lo: float, f_hi: float, *, gen: str = "dg1022z",
              points: Optional[int] = None, line_hz: Optional[float] = None,
              oversample: Optional[float] = None) -> dict:
    """Where the lines fall: points, line spacing (= repeat rate), sample rate.

    ``line_hz`` names the spacing outright. Without it the sample rate is
    ``oversample`` x the band's top, and the spacing is that rate / points:
    as fine as the buffer allows at that oversampling. A rate below the
    generator's minimum is raised to it (the spacing gets coarser, the
    oversampling higher); a rate above its maximum is refused.
    """
    if gen not in GENERATORS:
        raise ValueError(f"generator must be one of {', '.join(GENERATORS)}, got {gen!r}")
    g = GENERATORS[gen]
    lo = float(f_lo or 0.0)
    hi = float(f_hi)
    if not (math.isfinite(lo) and math.isfinite(hi)):
        raise ValueError("the band's edges must be finite")
    if hi <= 0 or lo < 0 or lo >= hi:
        raise ValueError(f"the band must satisfy 0 <= f_lo < f_hi, got {lo:g}..{hi:g} Hz")
    n = int(points) if points else g["max_points"]
    if not g["min_points"] <= n <= g["max_points"]:
        raise ValueError(f"the {g['label']} takes {g['min_points']}..{g['max_points']} "
                         f"points, got {n}")
    notes = []
    if line_hz:
        f0 = float(line_hz)
        if not (math.isfinite(f0) and f0 > 0):
            raise ValueError("the line spacing must be positive")
    else:
        os_ = float(oversample) if oversample else DEFAULT_OVERSAMPLE
        if not os_ >= MIN_OVERSAMPLE:
            raise ValueError(f"oversampling must be at least {MIN_OVERSAMPLE:g} "
                             f"(the band's top must sit well inside Nyquist)")
        f0 = os_ * hi / n
    rate = f0 * n
    if rate < g["srate_min"] * (1 - 1e-12):
        if line_hz:
            raise ValueError(
                f"{n} points at {f0:g} Hz spacing is {rate:g} Sa/s, below the "
                f"{g['label']}'s {g['srate_min']:g} Sa/s. Use a coarser spacing "
                f"(at least {g['srate_min'] / n:g} Hz) or fewer points.")
        f0 = g["srate_min"] / n
        rate = g["srate_min"]
        notes.append(f"the sample rate was raised to the {g['label']}'s minimum, "
                     f"{rate:g} Sa/s, so the lines are {f0:.4g} Hz apart")
    if rate > g["srate_max"] * (1 + 1e-12):
        raise ValueError(
            f"{n} points at {f0:g} Hz spacing needs {rate:,.0f} Sa/s, above the "
            f"{g['label']}'s {g['srate_max']:,.0f} Sa/s. Use fewer points.")
    k_lo = max(1, int(math.ceil(lo / f0 - 1e-9)))
    k_hi = int(math.floor(hi / f0 + 1e-9))
    if k_hi >= n // 2:
        raise ValueError(
            f"the band's top ({hi:g} Hz) is at or past Nyquist ({rate / 2:g} Hz at "
            f"{n} points x {f0:g} Hz). Raise the sample rate: a coarser line "
            f"spacing, or more points.")
    if k_hi < k_lo:
        raise ValueError(
            f"no line falls inside {lo:g}..{hi:g} Hz: the lines are {f0:g} Hz apart. "
            f"Widen the band or use a finer spacing (more points, less oversampling).")
    lines = k_hi - k_lo + 1
    top = k_hi * f0
    x_top = top / rate
    over = rate / top
    droop_db = 20 * math.log10(float(np.sinc(x_top)))
    image_db = 20 * math.log10(abs(float(np.sinc(1 - x_top)) / float(np.sinc(x_top))))
    if over < LOW_OVERSAMPLE:
        notes.append(f"only {over:.1f}x oversampled: the DAC's strongest image, at "
                     f"{rate - top:g} Hz, is just {-image_db:.0f} dB down")
    return {
        "gen": gen, "points": n, "line_hz": f0, "sample_rate_hz": rate,
        "period_s": 1.0 / f0, "k_lo": k_lo, "k_hi": k_hi, "lines": lines,
        "band_hz": [k_lo * f0, top], "requested_hz": [lo, hi],
        "bandwidth_hz": lines * f0, "oversample": over,
        "droop_db": droop_db, "image_db": image_db, "image_hz": rate - top,
        "nyquist_hz": rate / 2, "notes": notes,
    }


def check_grid(grid: dict, gen: str) -> None:
    """Refuse a grid the generator ``gen`` cannot play (a build made for the
    other generator: the DG822 cannot go below 2 kSa/s)."""
    g = GENERATORS[gen]
    if not g["min_points"] <= grid["points"] <= g["max_points"]:
        raise Refused(f"{grid['points']} points is outside the {g['label']}'s "
                      f"{g['min_points']}..{g['max_points']}; build it again for this channel")
    rate = grid["sample_rate_hz"]
    if not g["srate_min"] * (1 - 1e-9) <= rate <= g["srate_max"] * (1 + 1e-9):
        raise Refused(f"this buffer plays at {rate:g} Sa/s, outside the {g['label']}'s "
                      f"{g['srate_min']:g}..{g['srate_max']:,.0f} Sa/s; build it again "
                      f"for this channel")


# ---------------------------------------------------------------- synthesis --
def _build(n: int, band: np.ndarray, phases: np.ndarray) -> np.ndarray:
    spec = np.zeros(n // 2 + 1, dtype=complex)
    spec[band] = np.exp(1j * phases)
    return np.fft.irfft(spec, n=n)


def _crest(x: np.ndarray) -> float:
    r = float(np.sqrt(np.mean(x * x)))
    return float(np.max(np.abs(x)) / r) if r > 0 else float("inf")


def _search(n: int, band: np.ndarray, start: np.ndarray, total: int) -> tuple:
    """Clip-and-restore from ``start``: (best crest, its phases, iterations).

    Each block clips at SEARCH_FRACTION of the best crest so far (times the
    RMS), then puts the flat magnitudes back on the band and keeps the
    clipped signal's phases. The clipping's distortion lands partly outside the
    band, where it is thrown away, which is why the crest falls. Each block
    restarts from the best phases, so the search never ends worse than it
    began.
    """
    ph = np.array(start, dtype=float)
    x = _build(n, band, ph)
    best_c, best_ph = _crest(x), ph.copy()
    done = 0
    while done < total:
        c = max(SEARCH_FLOOR, SEARCH_FRACTION * best_c)
        for _ in range(min(SEARCH_BLOCK, total - done)):
            r = float(np.sqrt(np.mean(x * x)))
            y = np.clip(x, -c * r, c * r)
            ph = np.angle(np.fft.rfft(y)[band])
            x = _build(n, band, ph)
            done += 1
            cr = _crest(x)
            if cr < best_c:
                best_c, best_ph = cr, ph.copy()
        x = _build(n, band, best_ph)
    return best_c, best_ph, done


@dataclass
class Noise:
    """One built buffer: normalised samples (peak 1) and how they were made."""
    samples: np.ndarray
    grid: dict
    phases: str
    seed: int
    phases_rad: np.ndarray
    detail: dict = field(default_factory=dict)
    id: str = ""

    @property
    def line_hz(self) -> float:
        return self.grid["line_hz"]

    @property
    def rms(self) -> float:
        return float(np.sqrt(np.mean(self.samples ** 2)))

    @property
    def crest(self) -> float:
        return _crest(self.samples)

    @property
    def slew_per_s(self) -> float:
        """The fastest step between samples (wrap included), in full scales per
        second: times half the Vpp gives volts per second at the generator.
        What a piezo driver's current limit has to keep up with."""
        x = self.samples
        return float(np.max(np.abs(np.diff(np.concatenate([x, x[:1]])))) * self.grid["sample_rate_hz"])

    def summary(self) -> dict:
        x = self.samples
        return {"id": self.id, "phases": self.phases, "seed": self.seed,
                "rms": self.rms, "crest": self.crest,
                "min": float(np.min(x)), "max": float(np.max(x)),
                "mean": float(np.mean(x)), "slew_per_s": self.slew_per_s,
                "grid": self.grid, **self.detail}

    def preview(self, columns: int = 900) -> dict:
        """What the page draws, decimated: never the whole buffer."""
        x = self.samples
        n = x.size
        g = self.grid
        dt = 1.0 / g["sample_rate_hz"]
        # The whole period as a min/max envelope, so no spike hides between columns.
        cols = max(1, min(columns, n))
        edges = np.linspace(0, n, cols + 1).astype(int)
        lo = [float(x[a:b].min()) for a, b in zip(edges[:-1], edges[1:]) if b > a]
        hi = [float(x[a:b].max()) for a, b in zip(edges[:-1], edges[1:]) if b > a]
        t = [float(a * dt) for a, b in zip(edges[:-1], edges[1:]) if b > a]
        # A close look: enough samples for ~6 cycles of the band's top.
        z = int(min(n, max(64, math.ceil(6 * g["sample_rate_hz"] / g["band_hz"][1]))))
        z = min(z, 1200)
        hist, hedges = np.histogram(x, bins=41, range=(-1.0, 1.0))
        # Line amplitudes in dB re the band's lines, out to 3x the band's top.
        spec = np.abs(np.fft.rfft(x))
        ref = float(np.max(spec[g["k_lo"]:g["k_hi"] + 1])) or 1.0
        kmax = int(min(spec.size - 1, max(3 * g["k_hi"], g["k_hi"] + 40)))
        db = 20 * np.log10(np.maximum(spec[:kmax + 1] / ref, 1e-8))
        step = max(1, int(math.ceil((kmax + 1) / 1500)))
        dbr = [float(db[i:i + step].max()) for i in range(0, kmax + 1, step)]
        fr = [float(i * g["line_hz"]) for i in range(0, kmax + 1, step)]
        return {"trace": {"t": t, "lo": lo, "hi": hi},
                "zoom": {"dt": dt, "y": [float(v) for v in x[:z]]},
                "hist": {"edges": [float(e) for e in hedges], "counts": [int(c) for c in hist]},
                "spectrum": {"f": fr, "db": dbr, "floor_db": -160.0}}


def synthesize(f_lo: float, f_hi: float, *, gen: str = "dg1022z",
               points: Optional[int] = None, line_hz: Optional[float] = None,
               oversample: Optional[float] = None, phases: str = "optimized",
               seed: Optional[int] = None, iterations: int = SEARCH_TOTAL) -> Noise:
    """A flat band of lines, normalised to a peak of 1.

    ``phases``: "optimized" (the lowest crest found, so the most RMS in a
    window) or "random" (uniform random phases: Gaussian-like amplitudes).
    ``seed`` makes the random phases, and so the whole buffer, reproducible;
    one is drawn and reported when none is given.
    """
    phases = (phases or "optimized").strip().lower()
    if phases not in ("optimized", "random"):
        raise ValueError(f"phases must be 'optimized' or 'random', got {phases!r}")
    grid = plan_grid(f_lo, f_hi, gen=gen, points=points, line_hz=line_hz,
                     oversample=oversample)
    n = grid["points"]
    band = np.arange(grid["k_lo"], grid["k_hi"] + 1)
    k = band.size
    if seed is None or seed == "":
        seed = secrets.randbelow(2 ** 31)
    seed = int(seed)
    rng = np.random.default_rng(seed)
    random_ph = rng.uniform(0.0, 2 * np.pi, size=k)
    crest_random = _crest(_build(n, band, random_ph))
    t0 = time.perf_counter()
    detail = {"crest_random": crest_random}
    if phases == "random":
        ph = random_ph
        detail["start"] = "random"
    else:
        idx = np.arange(k, dtype=float)
        schroeder = -np.pi * idx * (idx + 1) / k
        best = None
        for name, start in (("schroeder", schroeder), ("random", random_ph)):
            c, p, it = _search(n, band, start, int(iterations))
            if best is None or c < best[0]:
                best = (c, p, name)
        ph = best[1]
        detail["start"] = best[2]
        detail["iterations"] = int(iterations)
    x = _build(n, band, ph)
    peak = float(np.max(np.abs(x)))
    x = x / peak if peak > 0 else x
    detail["build_s"] = round(time.perf_counter() - t0, 3)
    detail["rms_gain_vs_random"] = (crest_random / _crest(x)) if _crest(x) > 0 else None
    detail["seam"] = _seam(x)
    return Noise(samples=x, grid=grid, phases=phases, seed=seed, phases_rad=ph,
                 detail=detail)


def _seam(x: np.ndarray) -> dict:
    """The wrap against the interior, as rigol_dg1022z.waveforms measures it:
    ~1 means the join is like anywhere else (C0, C1 and C2 alike)."""
    n = x.size
    if n < 12:
        return {}
    ring = np.concatenate([x, x[:4]])
    out = {}
    for order, name in ((1, "c0"), (2, "c1"), (3, "c2")):
        d = np.diff(ring, n=order)
        wrap, interior = d[n - order:n], d[:n - order]
        s = float(np.sqrt(np.mean(interior ** 2)))
        out[name] = float(np.max(np.abs(wrap)) / s) if s > 0 else 0.0
    return out


def levels(noise: Noise, rms_v: float, offset_v: float) -> dict:
    """Generator volts for an RMS (about the offset) and an offset."""
    if not rms_v > 0:
        raise ValueError("the RMS must be positive")
    half = rms_v / noise.rms              # the buffer's full scale, +-1 -> +-half
    x = noise.samples
    lines = noise.grid["lines"]
    return {"rms_v": rms_v, "offset_v": offset_v, "vpp": 2 * half, "half_v": half,
            "envelope_v": [offset_v - half, offset_v + half],
            "swing_v": [offset_v + half * float(np.min(x)), offset_v + half * float(np.max(x))],
            "line_amplitude_v": rms_v * math.sqrt(2.0 / lines),
            "asd_v_per_rthz": rms_v / math.sqrt(noise.grid["bandwidth_hz"]),
            "slew_v_per_s": noise.slew_per_s * half,
            # the largest step from one held sample to the next
            "sample_step_v": noise.slew_per_s * half / noise.grid["sample_rate_hz"]}


# ------------------------------------------------------------------ ports --
class _DG1022ZPort:
    """One DG1022Z channel through the panel's WfgSession (its lock and checks)."""

    def __init__(self, session, n: int):
        self.s, self.n = session, n

    @property
    def ok(self) -> bool:
        return bool(self.s is not None and getattr(self.s, "ok", False))

    @property
    def error(self) -> str:
        if self.s is None:
            return "not in this panel"
        return getattr(self.s, "error", "") or ("" if self.ok else "not connected")

    @property
    def lock(self):
        return self.s.lock

    def read(self, fresh: bool = True) -> dict:
        # The DG1022Z keeps no cache: every read asks it (and runs its
        # reservation watchdog, as the /wfg page's poll does).
        with self.s.lock:
            st = self.s.gen.channel_state(self.n)
            pts = self.s.gen.loaded.get(self.n, {}).get("points") if hasattr(self.s.gen, "loaded") else None
        fn = str(st.get("function") or "").upper()
        canon = ("arbitrary" if fn.startswith(("USER", "ARB")) else
                 "dc" if fn.startswith("DC") else "sine" if fn.startswith("SIN") else fn.lower())
        return {"function": canon, "on": bool(st.get("output_on")),
                "vpp": st.get("amplitude_vpp"),
                "offset": st.get("offset_v") if st.get("offset_v") is not None else st.get("dc_volts"),
                "high_z": _high_z(st.get("load")), "frequency": st.get("frequency_hz"),
                "points": pts, "reservation": st.get("reservation")}

    def set_high_z(self) -> None:
        with self.s.lock:
            self.s.gen.set_load(self.n, "INF")

    def upload(self, noise: Noise, vpp: float, offset: float) -> None:
        from rigol_dg1022z.waveforms import Waveform
        wave = Waveform(noise.samples, noise.line_hz, "noise",
                        {"band_hz": noise.grid["band_hz"], "source": "awgnoise"})
        with self.s.lock:
            self.s.gen.upload(wave, amplitude_vpp=vpp, offset_v=offset,
                              frequency_hz=noise.line_hz, channel=self.n)

    def set_levels(self, vpp: float, offset: float) -> None:
        """Offset to 0, amplitude, offset: no intermediate state can clamp."""
        g, n = self.s.gen, self.n
        with self.s.lock:
            g.write(f":SOUR{n}:VOLT:OFFS 0")
            g.write(f":SOUR{n}:VOLT {vpp:.6f}")
            g.write(f":SOUR{n}:VOLT:OFFS {offset:.6f}")
            g.check("noise levels")

    def output(self, on: bool) -> None:
        with self.s.lock:
            self.s.gen.set_output(self.n, on)


class _DG822Port:
    """One DG822 #2 channel through the panel's DG822Session."""

    def __init__(self, session, n: int):
        self.s, self.n = session, n

    @property
    def ok(self) -> bool:
        return bool(self.s is not None and getattr(self.s, "ok", False))

    @property
    def error(self) -> str:
        if self.s is None:
            return "not in this panel"
        return getattr(self.s, "error", "") or ("" if self.ok else "not connected")

    @property
    def lock(self):
        return self.s.lock

    def read(self, fresh: bool = True) -> dict:
        c = self.s.read_channel(self.n) if fresh else self.s.channel(self.n)
        fn = str(c.get("function") or "").lower()
        return {"function": fn, "on": bool(c.get("output")), "vpp": c.get("amplitude"),
                "offset": c.get("offset"), "high_z": _high_z(c.get("impedance")),
                "frequency": c.get("frequency"), "points": c.get("points"),
                "reservation": self.s.reservation(self.n)}

    def set_high_z(self) -> None:
        self.s.set_load(self.n, "high-z")

    def upload(self, noise: Noise, vpp: float, offset: float) -> None:
        # Volatile memory only: no .RAF written to the instrument's store.
        self.s.upload_arb(self.n, noise.samples, name="NOISE", frequency=noise.line_hz,
                          amplitude=vpp, offset=offset, phase=0.0, save_raf=False)

    def set_levels(self, vpp: float, offset: float) -> None:
        self.s.set_params(self.n, {"offset": 0.0})
        self.s.set_params(self.n, {"amplitude": vpp})
        self.s.set_params(self.n, {"offset": offset})

    def output(self, on: bool) -> None:
        self.s.set_output(self.n, on)


# ------------------------------------------------------------- the service --
class AwgNoise:
    """Builds, checks, uploads and records; one per panel."""

    def __init__(self, wfg_session=None, xy_session=None, tiptilt=None,
                 laser_view=None, *, record_dir: Optional[str] = None):
        self.sessions = {"dg1022z": wfg_session, "dg822": xy_session}
        self.tt = tiptilt
        self.laser_view = laser_view
        self.record_dir = record_dir
        self.lock = threading.RLock()
        self._builds: "OrderedDict[str, Noise]" = OrderedDict()
        self.loaded: dict = {}          # target -> what this page last uploaded there
        self.last_action: Optional[dict] = None

    # --- builds -------------------------------------------------------------
    def build(self, payload: dict) -> dict:
        gen = str(payload.get("gen") or "dg1022z")
        target = payload.get("target")
        if target:
            if target not in TARGETS:
                raise ValueError(f"target must be one of {', '.join(TARGETS)}, got {target!r}")
            gen = TARGETS[target]["gen"]
        f_lo = _num(payload, "f_lo", 0.0)
        f_hi = _num(payload, "f_hi")
        if f_hi is None:
            raise ValueError("f_hi (the band's top, Hz) is required")
        pts = _num(payload, "points")
        seed = payload.get("seed")
        if seed not in (None, ""):
            try:
                seed = int(seed)
            except (TypeError, ValueError):
                raise ValueError(f"seed must be a whole number, got {seed!r}")
            if seed < 0:
                raise ValueError("seed must not be negative")
        noise = synthesize(f_lo, f_hi, gen=gen,
                           points=int(pts) if pts else None,
                           line_hz=_num(payload, "line_hz"),
                           oversample=_num(payload, "oversample"),
                           phases=str(payload.get("phases") or "optimized"),
                           seed=seed if seed not in (None, "") else None)
        noise.id = uuid.uuid4().hex[:12]
        with self.lock:
            self._builds[noise.id] = noise
            while len(self._builds) > BUILD_CACHE:
                self._builds.popitem(last=False)
        return {**noise.summary(), "preview": noise.preview()}

    def _noise(self, wid) -> Noise:
        with self.lock:
            noise = self._builds.get(str(wid or ""))
        if noise is None:
            raise Refused("that build is no longer held (the panel keeps the last "
                          f"{BUILD_CACHE}, and forgets them on restart); build it again")
        return noise

    # --- targets ------------------------------------------------------------
    def _target(self, target) -> dict:
        t = TARGETS.get(str(target or ""))
        if t is None:
            raise ValueError(f"target must be one of {', '.join(TARGETS)}, got {target!r}")
        return t

    def _port(self, t: dict):
        s = self.sessions.get(t["gen"])
        port = (_DG1022ZPort if t["gen"] == "dg1022z" else _DG822Port)(s, t["channel"])
        return port

    def _need_port(self, t: dict):
        port = self._port(t)
        if not port.ok:
            raise Unavailable(f"{GENERATORS[t['gen']]['label']} is not connected"
                              + (f": {port.error}" if port.error else ""))
        return port

    def _window(self, t: dict, cur: Optional[dict]) -> dict:
        """The generator volts this channel may swing through, and why."""
        g = GENERATORS[t["gen"]]
        lo, hi = -g["vmax"], g["vmax"]
        why = [f"the generator's ±{g['vmax']:g} V into High-Z"]
        out = {"max_half_v": g["vpp_max"] / 2, "max_hz": None, "error": "",
               "scale": None, "default_offset_v": 0.0}
        if t["role"] == "piezo":
            lo, hi = max(lo, GEN_MIN_V), min(hi, GEN_MAX_V)
            why.append(f"the piezo input follows only {GEN_MIN_V:g}..+{GEN_MAX_V:g} V")
            out["max_hz"] = getattr(self.tt, "max_frequency_hz", PIEZO_MAX_HZ) if self.tt else PIEZO_MAX_HZ
            ax = None
            try:
                st = self.tt.state() if self.tt is not None else None
                ax = st["axes"][t["axis"]] if st else None
                rng, gain = (st or {}).get("range_v"), (st or {}).get("gain")
            except Exception as exc:
                st, rng, gain = None, None, None
                out["error"] = f"could not read the tip-tilt: {exc}"
            # "bias" is the output less any DC drive: the level the input adds to.
            bias = ax.get("bias") if ax else None
            if self.tt is None:
                out["error"] = "the tip-tilt is not in this panel, so the MDT693A's range cannot be checked"
            elif not (rng and gain) or bias is None:
                out["error"] = out["error"] or ("the MDT693A is not connected or its DC level "
                                                "is not known, so clipping cannot be checked")
            else:
                mlo, mhi = (0.0 - bias) / gain, (rng - bias) / gain
                if mlo > lo:
                    lo = mlo
                if mhi < hi:
                    hi = mhi
                why.append(f"the MDT693A output, DC {bias:.2f} V + {gain:g} x input, "
                           f"inside 0..{rng:g} V")
                out["scale"] = {"unit": "piezo V", "per_v": gain, "dc": bias, "range_v": rng}
            out["default_offset_v"] = (lo + hi) / 2 if hi > lo else max(lo, 0.0)
        else:                                            # the laser
            res = (cur or {}).get("reservation")
            if res:
                vmin, vmax = res.get("vmin"), res.get("vmax")
                if vmin is not None and vmin > lo:
                    lo = float(vmin)
                if vmax is not None and vmax < hi:
                    hi = float(vmax)
                why.append(f"CH1's reservation by {res.get('owner', '?')}: "
                           f"{lo:g}..{hi:g} V")
            out["max_half_v"] = min(out["max_half_v"], LASER_MAX_DEV_V)
            out["max_hz"] = LASER_MAX_HZ
            out["max_step_v"] = LASER_MAX_STEP_V
            why.append(f"at most ±{LASER_MAX_DEV_V:g} V about the offset "
                       f"(±{LASER_MAX_PEAK_A:g} A, Lucas 11-15)")
            dc = (cur or {}).get("offset")
            out["default_offset_v"] = float(dc) if isinstance(dc, (int, float)) else 0.0
            dial = 1.0
            ls = self._laser_state()
            if ls:
                # The laser card's guard rails and 0..2 A, in MOD IN volts.
                dial = float(ls.get("front_panel_a") or 1.0)
                a_lo = max(0.0, float(ls.get("limit_min_a") or 0.0))
                a_hi = min(LASER_MAX_A, float(ls.get("limit_max_a") or LASER_MAX_A))
                lo = max(lo, (a_lo - dial) / LASER_A_PER_V)
                hi = min(hi, (a_hi - dial) / LASER_A_PER_V)
                why.append(f"the laser card's rails {a_lo:.3f}..{a_hi:.3f} A "
                           f"(dial {dial:.3f} A)")
                why.append(f"in and out at 0 V on MOD IN ({dial:.3f} A, the dial), where "
                           f"the generator's 43 ms blank is no step")
                out["switch_inside_rails"] = a_lo - 1e-9 <= dial <= a_hi + 1e-9
                level = ls.get("target_volts")
                if level is None:
                    level = ls.get("volts")
                if isinstance(level, (int, float)):
                    out["default_offset_v"] = float(level)
            out["scale"] = {"unit": "A", "per_v": LASER_A_PER_V, "dc": None, "dial_a": dial,
                            "note": f"added to the front-panel dial ({dial:.3f} A assumed)"}
        out.update({"lo_v": lo, "hi_v": hi, "why": why})
        return out

    def _check(self, t: dict, noise: Noise, lv: dict, win: dict) -> None:
        """Every rule for this channel; the first that fails refuses."""
        g = GENERATORS[t["gen"]]
        check_grid(noise.grid, t["gen"])
        if win.get("error"):
            raise Refused(win["error"])
        if win.get("max_hz") and noise.grid["band_hz"][1] > win["max_hz"] + 1e-9:
            what = ("MOD IN follows at most" if t["role"] == "laser"
                    else "the piezo inputs take at most")
            raise Refused(f"the band reaches {noise.grid['band_hz'][1]:g} Hz; {what} "
                          f"{win['max_hz']:g} Hz")
        step = lv.get("sample_step_v")
        if win.get("max_step_v") and step is not None and step > win["max_step_v"] + 1e-9:
            raise Refused(
                f"the buffer steps by up to {step:.3f} V ({step * LASER_A_PER_V * 1e3:.0f} mA) "
                f"from one sample to the next at {noise.grid['sample_rate_hz']:g} Sa/s; the "
                f"laser is never stepped more than {win['max_step_v']:g} V "
                f"({win['max_step_v'] * LASER_A_PER_V * 1e3:.0f} mA). Build it at a higher "
                f"sample rate (oversample), or lower the RMS")
        if lv["vpp"] > g["vpp_max"] + 1e-9:
            raise Refused(f"{lv['vpp']:.3f} Vpp is more than the {g['label']}'s {g['vpp_max']:g} Vpp")
        if lv["half_v"] > win["max_half_v"] + 1e-9:
            raise Refused(f"±{lv['half_v']:.3f} V about the offset is more than this channel's "
                          f"±{win['max_half_v']:g} V")
        elo, ehi = lv["envelope_v"]
        if elo < win["lo_v"] - 1e-6 or ehi > win["hi_v"] + 1e-6:
            raise Refused(f"the buffer's full scale spans {elo:.3f}..{ehi:.3f} V, outside this "
                          f"channel's {win['lo_v']:.3f}..{win['hi_v']:.3f} V "
                          f"({'; '.join(win['why'])})")

    def max_rms(self, noise: Noise, win: dict, offset: float) -> float:
        room = min(offset - win["lo_v"], win["hi_v"] - offset, win["max_half_v"])
        if win.get("max_step_v") and noise.slew_per_s > 0:
            room = min(room, win["max_step_v"] * noise.grid["sample_rate_hz"] / noise.slew_per_s)
        return max(0.0, room) * noise.rms

    # --- writes -------------------------------------------------------------
    def upload(self, payload: dict) -> dict:
        t = self._target(payload.get("target"))
        tid = str(payload.get("target"))
        noise = self._noise(payload.get("id"))
        rms = _num(payload, "rms_v")
        off = _num(payload, "offset_v")
        if rms is None or off is None:
            raise ValueError("rms_v and offset_v (generator volts) are required")
        lv = levels(noise, rms, off)
        port = self._need_port(t)
        with port.lock:
            cur = port.read()
            if cur["on"]:
                raise Refused(self._on_refusal(t, cur))
            win = self._window(t, cur)
            self._check(t, noise, lv, win)
            if not cur["high_z"]:
                port.set_high_z()
            port.upload(noise, lv["vpp"], off)
            after = port.read()
            if not self._levels_match(after, lv):
                port.set_levels(lv["vpp"], off)
                after = port.read()
            if after["on"]:                   # an upload never switches on; if it did, undo it
                port.output(False)
                after = port.read()
                raise Refused(f"the output came on during the upload and was switched off again; "
                              f"nothing is driving. Instrument: {after}")
            if after["function"] != "arbitrary" or not self._levels_match(after, lv):
                raise Refused(f"the upload did not take as asked: the instrument holds "
                              f"{after['function']} {after['vpp']} Vpp on {after['offset']} V "
                              f"(wanted arbitrary {lv['vpp']:.4f} Vpp on {off:.4f} V). The "
                              f"output is off.")
        files = self._save(tid, t, noise, lv)
        entry = {"target": tid, "label": t["label"], "band_hz": noise.grid["band_hz"],
                 "line_hz": noise.line_hz, "points": noise.grid["points"],
                 "sample_rate_hz": noise.grid["sample_rate_hz"], "phases": noise.phases,
                 "seed": noise.seed, "crest": noise.crest, "rms_norm": noise.rms,
                 "rms_v": rms, "offset_v": off, "vpp": lv["vpp"], "build": noise.id,
                 "file": files.get("npz"), "output": False}
        with self.lock:
            self.loaded[tid] = {**entry, "uploaded_at": datetime.now().isoformat(timespec="seconds")}
        self._log("upload", **entry)
        return {"ok": True, "target": tid, "channel": after, "levels": lv, "files": files,
                "recorded": bool(files), "window": win}

    def output(self, payload: dict) -> dict:
        t = self._target(payload.get("target"))
        tid = str(payload.get("target"))
        on = payload.get("on")
        if not isinstance(on, bool):
            raise ValueError("on must be true or false")
        if t["role"] == "laser":
            raise Refused("CH1's output belongs to the laser card: on MOD IN a stopped "
                          "output is the front-panel dial current, so the laser keeps it "
                          "driving. This page does not switch it, on or off.")
        port = self._need_port(t)
        with port.lock:
            cur = port.read()
            if on:
                loaded = self.loaded.get(tid)
                if not loaded:
                    raise Refused("nothing has been uploaded to this channel from this page "
                                  "since the panel started")
                if cur["function"] != "arbitrary" or not self._levels_match(
                        cur, {"vpp": loaded["vpp"], "offset_v": loaded["offset_v"]}):
                    raise Refused(
                        f"the channel no longer holds this page's upload (it reads "
                        f"{cur['function']} {cur['vpp']} Vpp on {cur['offset']} V); upload again")
                noise_like = _Loaded(loaded)
                win = self._window(t, cur)
                lv = {"vpp": loaded["vpp"], "half_v": loaded["vpp"] / 2,
                      "envelope_v": [loaded["offset_v"] - loaded["vpp"] / 2,
                                     loaded["offset_v"] + loaded["vpp"] / 2]}
                self._check(t, noise_like, lv, win)
            port.output(on)
            after = port.read()
        with self.lock:
            if tid in self.loaded:
                self.loaded[tid]["output"] = bool(after["on"])
        self._log("output", target=tid, label=t["label"], on=on, read_on=after["on"],
                  file=(self.loaded.get(tid) or {}).get("file"))
        return {"ok": True, "target": tid, "channel": after}

    # --- the laser: played through the laser view, never uploaded -----------
    def _laser_state(self) -> Optional[dict]:
        lv = self.laser_view
        if lv is None or getattr(lv, "released", False):
            return None
        try:
            return lv.state()
        except Exception:
            return None

    def _laser(self):
        lv = self.laser_view
        if lv is None:
            raise Unavailable("the laser view is not in this panel, so CH1 has no "
                              "owner to play noise through")
        if getattr(lv, "released", False):
            raise Refused("CH1 is released to the waveform page, so the laser view "
                          "does not drive it; reserve it for the laser again first")
        if not hasattr(lv, "modulate_noise"):
            raise Unavailable("this panel's laser driver has no noise path yet "
                              "(it needs a panel restart onto the new code)")
        return lv

    def _laser_blocked(self) -> Optional[str]:
        """The laser view's reason live noise is refused, or None."""
        import sys
        lv = self.laser_view
        if lv is None:
            return None
        if hasattr(lv, "noise_block"):
            return lv.noise_block
        mod = sys.modules.get(type(lv).__module__)
        return getattr(mod, "LIVE_NOISE_BLOCKED", None)

    def laser(self, payload: dict) -> dict:
        """Play a build on the laser (on: true), walk it out (on: false), or
        lift / restore the noise block for this panel run (unblock / block)."""
        if "switch" in payload:
            lv = self._laser()
            sw = str(payload.get("switch") or "")
            if sw not in ("zero", "level"):
                raise ValueError('switch must be "zero" (in and out at 0 V on MOD IN) '
                                 'or "level" (at the laser\'s own level; needs the range held)')
            try:
                st = lv.set_noise_switch(sw == "zero")
            except PermissionError as exc:
                raise Refused(str(exc))
            self._log("laser_switch", switch=sw)
            return {"ok": True, "switch": sw, "laser": st}
        if "unblock" in payload or "block" in payload:
            lv = self._laser()
            if payload.get("unblock") is True:
                import sys
                was = self._laser_blocked()
                st = lv.set_noise_block(None)
                self._log("laser_unblock", was=was, why=str(payload.get("why") or ""))
                return {"ok": True, "laser_blocked": None, "laser": st}
            if payload.get("block") is True:
                import sys
                reason = getattr(sys.modules.get(type(lv).__module__), "LIVE_NOISE_BLOCKED",
                                 None) or "blocked from the AWG noise page"
                st = lv.set_noise_block(reason)
                self._log("laser_block", reason=reason)
                return {"ok": True, "laser_blocked": reason, "laser": st}
            raise ValueError("unblock / block must be true")
        on = payload.get("on")
        if not isinstance(on, bool):
            raise ValueError("on must be true or false")
        tid = "dg1022z:1"
        t = TARGETS[tid]
        lv = self._laser()
        if not on:
            st = lv.unmodulate()                     # never gated
            self._log("laser_stop", target=tid, label=t["label"])
            with self.lock:
                if tid in self.loaded:
                    self.loaded[tid]["output"] = False
            return {"ok": True, "target": tid, "laser": st}
        blocked = self._laser_blocked()
        if blocked:
            raise Refused(blocked)
        noise = self._noise(payload.get("id"))
        rms = _num(payload, "rms_v")
        if rms is None or rms <= 0:
            raise ValueError("rms_v (MOD IN volts rms, 0.1 A per V) is required")
        st = lv.state()
        if not st.get("enabled"):
            raise Refused("laser control is locked: the operator enables it on the "
                          "laser card first. Stopping never needs it.")
        mod = st.get("modulation") or {}
        if mod.get("kind") == "sine" or (mod.get("target_frequency_hz") and not mod.get("noise")):
            raise Refused("the laser is modulating with a sine: stop it first")
        centre = st.get("target_volts")
        if centre is None:
            centre = st.get("volts")
        if not isinstance(centre, (int, float)):
            raise Unavailable(f"the laser's level is not known ({st.get('error') or 'no reply'})")
        cur = {"reservation": None, "offset": centre}
        port = self._port(t)
        if port.ok:
            try:
                cur = port.read(fresh=False)
            except Exception:
                pass
        win = self._window(t, cur)
        win["default_offset_v"] = float(centre)
        if st.get("range_held") is False:
            raise Refused("the laser's output range is not held yet (auto-ranging blanks it "
                          "for ~40 ms at about +/-2 V on MOD IN); it is held the first time "
                          "the laser passes +/-2.5 V on MOD IN")
        at_zero = (st.get("modulation") or {}).get("switch_at_zero", True)
        if at_zero and win.get("switch_inside_rails") is False:
            raise Refused("the noise goes in and out at 0 V on MOD IN (the dial current), "
                          "and that is outside the laser card's rails: widen them first")
        lvl = levels(noise, rms, float(centre))
        self._check(t, noise, lvl, win)
        peak_a = lvl["half_v"] * LASER_A_PER_V
        b = noise.grid["band_hz"]
        info = {"build": noise.id, "band_hz": list(b), "line_hz": noise.line_hz,
                "points": noise.grid["points"], "sample_rate_hz": noise.grid["sample_rate_hz"],
                "phases": noise.phases, "seed": noise.seed, "crest": noise.crest,
                "rms_norm": noise.rms, "rms_v": rms, "rms_a": rms * LASER_A_PER_V,
                "peak_a": peak_a}
        try:
            out = lv.modulate_noise(noise.samples, noise.grid["sample_rate_hz"], peak_a,
                                    top_hz=b[1], info=info)
        except PermissionError as exc:
            raise Refused(str(exc))
        files = self._save(tid, t, noise, lvl)
        entry = {"target": tid, "label": t["label"], "band_hz": b, "line_hz": noise.line_hz,
                 "points": noise.grid["points"], "sample_rate_hz": noise.grid["sample_rate_hz"],
                 "phases": noise.phases, "seed": noise.seed, "crest": noise.crest,
                 "rms_norm": noise.rms, "rms_v": rms, "offset_v": float(centre),
                 "vpp": lvl["vpp"], "build": noise.id, "file": files.get("npz"),
                 "rms_a": rms * LASER_A_PER_V, "peak_a": peak_a,
                 "current_a": st.get("current_a"), "output": True, "laser": True}
        with self.lock:
            self.loaded[tid] = {**entry, "uploaded_at": datetime.now().isoformat(timespec="seconds")}
        self._log("laser_play", **entry)
        return {"ok": True, "target": tid, "laser": out, "levels": lvl, "files": files,
                "recorded": bool(files), "window": win}

    @staticmethod
    def _levels_match(cur: dict, lv: dict) -> bool:
        try:
            return (abs(float(cur["vpp"]) - float(lv["vpp"])) <= LEVEL_TOL_V + 1e-4 * float(lv["vpp"])
                    and abs(float(cur["offset"]) - float(lv["offset_v"])) <= LEVEL_TOL_V)
        except (TypeError, ValueError, KeyError):
            return False

    def _on_refusal(self, t: dict, cur: dict) -> str:
        n = t["channel"]
        what = (f"{cur['function']} {cur['vpp']} Vpp on {cur['offset']} V"
                if cur["function"] != "dc" else f"DC {cur['offset']} V")
        if t["role"] == "laser":
            return (f"CH{n} is driving ({what}): it is the laser's MOD IN, and the laser keeps "
                    f"it on. This page uploads only to a channel whose output is off. Noise on "
                    f"the laser is PLAYED instead (POST /api/laser), walked in from its DC level.")
        return (f"{t['label']} is ON ({what}). This page uploads only to a channel whose "
                f"output is off, and leaves it off. Stop it first (the tip-tilt tab's Stop, "
                f"or Output off here).")

    # --- the record ---------------------------------------------------------
    def _log(self, action: str, **fields) -> None:
        entry = {"t": round(time.time(), 3),
                 "time": datetime.now().isoformat(timespec="milliseconds"),
                 "action": action, **fields}
        self.last_action = entry
        d = self.record_dir
        if not d:
            return
        try:
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, datetime.now().strftime("%Y-%m-%d") + ".jsonl"), "a",
                      encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except Exception:
            pass

    def _save(self, tid: str, t: dict, noise: Noise, lv: dict) -> dict:
        """The uploaded buffer, as the generator plays it: npz + json sidecar."""
        d = self.record_dir
        if not d:
            return {}
        now = datetime.now()
        day = os.path.join(d, "waveforms", now.strftime("%Y-%m-%d"))
        b = noise.grid["band_hz"]
        base = (f"{now.strftime('%H%M%S')}_{tid.replace(':', '-ch')}_"
                f"{b[0]:.6g}-{b[1]:.6g}Hz_{noise.phases}")
        meta = {"target": tid, "label": t["label"], "generator": GENERATORS[t["gen"]]["label"],
                "channel": t["channel"], "role": t["role"], "axis": t["axis"], "scope": t["scope"],
                "uploaded_at": now.isoformat(timespec="milliseconds"),
                "grid": noise.grid, "phases": noise.phases, "seed": noise.seed,
                "crest": noise.crest, "rms_norm": noise.rms, "detail": noise.detail,
                "levels": lv, "build": noise.id,
                "volts": "offset_v + vpp/2 * samples, sample i at i / sample_rate_hz, "
                         "the buffer repeating every period_s"}
        try:
            os.makedirs(day, exist_ok=True)
            npz = os.path.join(day, base + ".npz")
            np.savez_compressed(npz, samples=noise.samples, phases_rad=noise.phases_rad,
                                lines=np.arange(noise.grid["k_lo"], noise.grid["k_hi"] + 1),
                                meta=json.dumps(meta))
            js = os.path.join(day, base + ".json")
            with open(js, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=1)
            return {"npz": npz, "json": js}
        except Exception as exc:
            return {"error": f"{type(exc).__name__}: {exc}"}

    # --- reads --------------------------------------------------------------
    def state(self) -> dict:
        gens = {}
        for k, g in GENERATORS.items():
            port = self._port({"gen": k, "channel": 1})
            gens[k] = {**g, "connected": port.ok, "error": "" if port.ok else port.error}
        targets = []
        for tid, t in TARGETS.items():
            port = self._port(t)
            row = {"id": tid, **t, "connected": port.ok, "error": "" if port.ok else port.error,
                   "channel_state": None, "loaded": self.loaded.get(tid),
                   "output_control": t["role"] != "laser"}
            cur = None
            if port.ok:
                try:
                    # The DG822's cache is kept fresh by the tip-tilt's poll.
                    cur = port.read(fresh=False)
                    row["channel_state"] = cur
                except Exception as exc:
                    row["error"] = f"{type(exc).__name__}: {exc}"
            row["window"] = self._window(t, cur)
            if t["role"] == "laser" and self.laser_view is not None:
                row["laser_released"] = bool(getattr(self.laser_view, "released", False))
                row["laser_control"] = (hasattr(self.laser_view, "modulate_noise")
                                        and not row["laser_released"])
                # Always present (None = allowed): the page plays only on an
                # explicit None, so a panel predating the block stays shut.
                row["laser_blocked"] = self._laser_blocked()
                ls = self._laser_state()
                if ls:
                    row["laser"] = {k: ls.get(k) for k in (
                        "enabled", "current_a", "volts", "target_volts", "ramping",
                        "modulation", "front_panel_a", "limit_min_a", "limit_max_a",
                        "output_on", "error", "notes", "range_held")}
            targets.append(row)
        return {"generators": gens, "targets": targets,
                "record_dir": self.record_dir, "last_action": self.last_action,
                "defaults": {"oversample": DEFAULT_OVERSAMPLE, "phases": "optimized",
                             "laser_max_peak_a": LASER_MAX_PEAK_A}}

    def snapshot(self) -> dict:
        """What this page last loaded on each channel (no instrument I/O)."""
        with self.lock:
            return {tid: dict(v) for tid, v in self.loaded.items()}


class _Loaded:
    """Enough of a Noise for :meth:`AwgNoise._check` from a loaded record."""

    def __init__(self, loaded: dict):
        self.grid = {"band_hz": loaded["band_hz"], "points": loaded["points"],
                     "sample_rate_hz": loaded["sample_rate_hz"]}


# ---------------------------------------------------------------- the app --
def create_app(awg: Optional[AwgNoise], reason: str = ""):
    from fastapi import Body, FastAPI, HTTPException
    from fastapi.responses import FileResponse, HTMLResponse

    app = FastAPI(title="xsphere AWG noise")
    app.state.awgnoise = awg
    page = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "awgnoise.html")

    @app.get("/")
    def index():
        if awg is None:
            return HTMLResponse(f"<p style='font:14px system-ui;color:#ccc;background:#111;"
                                f"padding:20px'>AWG noise is not available: {reason}</p>",
                                status_code=503)
        return FileResponse(page, headers={"Cache-Control": "no-cache"})

    def need() -> AwgNoise:
        if awg is None:
            raise HTTPException(503, f"AWG noise is not available: {reason}")
        return awg

    def call(fn, *args):
        try:
            return fn(*args)
        except HTTPException:
            raise
        except Refused as exc:
            raise HTTPException(409, str(exc))
        except Unavailable as exc:
            raise HTTPException(503, str(exc))
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        except Exception as exc:
            raise HTTPException(500, f"{type(exc).__name__}: {exc}")

    @app.get("/api/state")
    def get_state():
        return call(need().state)

    @app.post("/api/build")
    def post_build(payload: dict = Body(default_factory=dict)):
        return call(need().build, payload)

    @app.post("/api/upload")
    def post_upload(payload: dict = Body(default_factory=dict)):
        return call(need().upload, payload)

    @app.post("/api/output")
    def post_output(payload: dict = Body(default_factory=dict)):
        return call(need().output, payload)

    @app.post("/api/laser")
    def post_laser(payload: dict = Body(default_factory=dict)):
        return call(need().laser, payload)

    return app
