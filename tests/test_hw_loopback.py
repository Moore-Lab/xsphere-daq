"""Hardware loopback: Rigol DG822 -> PicoScope 4824A, through the running panel.

**Opt-in, and it drives real hardware.** Skipped unless ``XSPHERE_HW_LOOPBACK=1``,
so a plain ``pytest tests/`` stays hardware-free like the rest of this suite::

    $env:XSPHERE_HW_LOOPBACK = "1"
    python -m pytest tests/test_hw_loopback.py -v -rs

What it needs, and will skip without:

* a panel running against a **real** DG822 and a **real** 4824A
  (``launch_daq.bat``, or ``python -m xsphere_daq.panel ... --rigol auto
  --scope auto``) at ``XSPHERE_PANEL_URL`` (default ``http://127.0.0.1:8000``);
* the scope idle -- no stream, sweep, DAQ run or recording. It skips rather than
  drive the generator into somebody's acquisition.

What it assumes, and cannot check: a BNC from generator channel
``XSPHERE_LOOP_RIGOL_CH`` (default 2) to scope input ``XSPHERE_LOOP_SCOPE_CH``
(default E), and **nothing else** on that generator channel. The test drives it
from 0.1 to 10 Vpp and up to 5 MHz.

It goes through the panel's HTTP API rather than opening the instruments, because
the panel owns both and that is the path the rig actually uses. Everything it
touches is restored at the end: the generator channel's waveform, amplitude, load
and output state, and all eight scope inputs. Every *other* generator channel is
snapshotted and asserted unchanged -- on this rig CH1 drives the experiment.

Thresholds are set well clear of a healthy run and well clear of the fault that
motivated the test, a BNC not fully seated. "Healthy" is this test's own
metrics on the rig, 2026-10-14 (isolation is limited by input H, the noisiest
of the other seven):

==========================  ==========  ===============  ===============
check                       threshold   healthy          unseated BNC
==========================  ==========  ===============  ===============
tone on the expected input  >= 40 dB    67 dB            ~20 dB (10x)
frequency                   +-1 bin     exact (0 ppm)    exact
amplitude at 1 Vpp          +-3 %       -0.34 %          -99.9 %
SNR, 10 Hz bins             >= 80 dB    101 dB           26-37 dB
THD                         <= 0.5 %    0.02 %           --
linearity, 0.1-10 Vpp       +-3 %       <= 0.5 %         --
flatness, 100 Hz-5 MHz      +-1 dB      +-0.2 dB         --
output on -> off            >= 60 dB    95 dB            29 dB
==========================  ==========  ===============  ===============

Frequency is the one check a bad cable does *not* fail -- the leaked tone still
lands on the commanded bin -- which is why amplitude, SNR and on/off suppression
are all here: any one of them catches it.
"""
import copy
import json
import os
import time
import urllib.request
from urllib.error import HTTPError, URLError

import numpy as np
import pytest

ENABLED = os.environ.get("XSPHERE_HW_LOOPBACK", "").strip().lower() not in (
    "", "0", "false", "no", "off")
BASE = os.environ.get("XSPHERE_PANEL_URL", "http://127.0.0.1:8000").rstrip("/")
GEN_CH = int(os.environ.get("XSPHERE_LOOP_RIGOL_CH", "2"))
SCOPE_CH = os.environ.get("XSPHERE_LOOP_SCOPE_CH", "E").strip().upper()

pytestmark = pytest.mark.skipif(
    not ENABLED,
    reason="drives real hardware - set XSPHERE_HW_LOOPBACK=1 to run "
           "(see the module docstring for what it needs)")

SCOPE_INPUTS = "ABCDEFGH"

# (name, full-scale volts) -- the 4824A's input ranges, smallest first
RANGES = (("R_10MV", 0.01), ("R_20MV", 0.02), ("R_50MV", 0.05), ("R_100MV", 0.1),
          ("R_200MV", 0.2), ("R_500MV", 0.5), ("R_1V", 1.0), ("R_2V", 2.0),
          ("R_5V", 5.0), ("R_10V", 10.0), ("R_20V", 20.0), ("R_50V", 50.0))

ISOLATION_DB = 40.0
FREQ_BINS = 1
AMP_TOL_PCT = 3.0
SNR_MIN_DB = 80.0
THD_MAX_PCT = 0.5
FLAT_DB = 1.0
OFF_SUPPRESSION_DB = 60.0

SETTLE_S = 0.6          # generator settling after a change, before capturing
NSAMP = 100_000         # samples per capture (0.1 s at 1 MS/s -> 10 Hz bins)


# ---------------------------------------------------------------- HTTP ------
def _req(path, payload=None, timeout=120):
    data = None if payload is None else json.dumps(payload).encode()
    r = urllib.request.Request(BASE + path, data=data,
                               method="GET" if data is None else "POST",
                               headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as fh:
            return json.loads(fh.read().decode())
    except HTTPError as e:
        raise AssertionError(
            f"{path} -> HTTP {e.code}: {e.read().decode()[:300]}") from None


# ------------------------------------------------------------ spectra -------
# 5-term flat-top (the same coefficients as scipy.signal.windows.flattop): its
# passband is flat to ~0.01 dB, so a tone's amplitude reads correctly wherever it
# falls between bins. Hann scalloping can cost up to 1.4 dB (15 %), which is half
# this test's amplitude tolerance -- so amplitudes use flat-top, and Hann (narrow
# main lobe, low noise bandwidth) is kept for frequency and SNR.
_FLATTOP = (0.21557895, 0.41663158, 0.277263158, 0.083578947, 0.006947368)


def _flattop(n):
    k = np.arange(n) * (2.0 * np.pi / (n - 1))
    a = _FLATTOP
    return (a[0] - a[1] * np.cos(k) + a[2] * np.cos(2 * k)
            - a[3] * np.cos(3 * k) + a[4] * np.cos(4 * k))


def _spectrum(v, fs, window):
    """One-sided amplitude spectrum in volts-peak, coherent-gain corrected."""
    w = window(v.size)
    sp = np.abs(np.fft.rfft((v - v.mean()) * w)) / w.sum()
    sp[1:-1] *= 2.0
    return np.fft.rfftfreq(v.size, 1.0 / fs), sp


def _peak(freqs, amp, f0, bins):
    """(volts-peak, Hz) of the largest bin within +-bins of f0."""
    df = freqs[1] - freqs[0]
    sel = np.abs(freqs - f0) <= bins * df
    if not sel.any():
        return 0.0, float("nan")
    i = np.flatnonzero(sel)[int(np.argmax(amp[sel]))]
    return float(amp[i]), float(freqs[i])


def _range_for(vpp):
    """Smallest input range that clears the peak with 25 % headroom."""
    need = vpp / 2.0 * 1.25
    return next((name for name, fs in RANGES if fs >= need), RANGES[-1][0])


class Measurement:
    """Averaged spectra of SCOPE_CH around a tone at f0."""

    def __init__(self, f0, freqs, hann, flat, overflow):
        self.f0 = f0
        self.freqs = freqs
        self.bin_hz = float(freqs[1] - freqs[0])
        self.overflow = overflow
        fs = 2.0 * freqs[-1]
        pk_flat, _ = _peak(freqs, flat, f0, 6)
        pk_hann, self.f_meas = _peak(freqs, hann, f0, 3)
        self.vpp = 2.0 * pk_flat
        # Harmonics read with flat-top too: they are small, so scalloping matters.
        harm = [_peak(freqs, flat, k * f0, 6)[0]
                for k in (2, 3, 4, 5) if k * f0 < 0.45 * fs]
        self.thd_pct = (100.0 * float(np.sqrt(np.sum(np.square(harm)))) / pk_flat
                        if pk_flat > 0 else float("nan"))
        band = (freqs > max(200.0, 5 * self.bin_hz)) & (freqs < 0.45 * fs)
        noise = float(np.median(hann[band]))
        self.snr_db = (20.0 * np.log10(pk_hann / noise)
                       if noise > 0 and pk_hann > 0 else float("nan"))


# ---------------------------------------------------------------- rig -------
class Rig:
    """The two instruments, as the panel exposes them, plus what it found."""

    def __init__(self, gen_before, scope_before):
        self.gen_before = gen_before          # {"1": {...}, "2": {...}}
        self.scope_before = scope_before      # [{channel, enabled, range, ...}]

    # generator ---------------------------------------------------------
    def drive(self, freq, vpp):
        _req(f"/rigol/api/ch/{GEN_CH}/apply",
             {"waveform": "sine", "frequency": freq, "amplitude": vpp, "offset": 0.0})
        self.output(True)

    def set_frequency(self, freq):
        _req(f"/rigol/api/ch/{GEN_CH}/set", {"frequency": freq})
        time.sleep(SETTLE_S)

    def set_amplitude(self, vpp):
        _req(f"/rigol/api/ch/{GEN_CH}/set", {"amplitude": vpp})
        time.sleep(SETTLE_S)

    def output(self, on):
        _req(f"/rigol/api/ch/{GEN_CH}/output", {"on": bool(on)})
        time.sleep(SETTLE_S + (0.4 if on else 0.2))

    # scope -------------------------------------------------------------
    def scope_only(self, range_name):
        """SCOPE_CH on at range_name, every other input off -- so the full
        sample rate is available and nothing else shares the capture."""
        for c in SCOPE_INPUTS:
            on = c == SCOPE_CH
            _req("/scope/api/channel-set",
                 {"channel": c, "enabled": on, "range": range_name if on else "R_5V",
                  "coupling": "DC", "offset": 0.0})

    def scope_all(self, range_name):
        for c in SCOPE_INPUTS:
            _req("/scope/api/channel-set", {"channel": c, "enabled": True,
                                            "range": range_name, "coupling": "DC",
                                            "offset": 0.0})

    def capture(self, rate, n=NSAMP):
        """One undecimated block capture: max_points >= samples means step 1."""
        cap = _req("/scope/api/capture", {"samples": n, "rate": rate, "timeout": 30,
                                          "max_points": n})["capture"]
        fs = float(cap["sample_rate_hz"])
        volts = {c: np.asarray(v, dtype=np.float64) for c, v in cap["volts"].items()}
        for c, v in volts.items():
            assert v.size == n, f"{c}: got {v.size} samples, expected {n} (decimated?)"
        return volts, fs, cap.get("overflow", {})

    def measure(self, f0, rate=1e6, n=NSAMP, navg=4):
        """Average power spectra of SCOPE_CH over navg captures."""
        acc_h = acc_f = None
        overflow = False
        for _ in range(navg):
            volts, fs, ovf = self.capture(rate, n)
            v = volts[SCOPE_CH]
            overflow = overflow or bool(ovf.get(SCOPE_CH, False))
            freqs, h = _spectrum(v, fs, np.hanning)
            _, f = _spectrum(v, fs, _flattop)
            acc_h = h ** 2 if acc_h is None else acc_h + h ** 2
            acc_f = f ** 2 if acc_f is None else acc_f + f ** 2
        return Measurement(f0, freqs, np.sqrt(acc_h / navg), np.sqrt(acc_f / navg),
                           overflow)

    # teardown ----------------------------------------------------------
    def restore(self):
        """Put back everything the test touched. Collects failures rather than
        stopping at the first, so one bad step cannot strand the rest."""
        errors = []

        def step(what, fn):
            try:
                fn()
            except Exception as exc:          # noqa: BLE001 - report, keep going
                errors.append(f"{what}: {exc}")

        g = self.gen_before[str(GEN_CH)]
        step("generator output off",
             lambda: _req(f"/rigol/api/ch/{GEN_CH}/output", {"on": False}))
        payload = {"waveform": g["function"], "frequency": g["frequency"],
                   "amplitude": g["amplitude"], "offset": g["offset"],
                   "phase": g["phase"]}
        for k in ("duty_cycle", "symmetry", "pulse_width"):
            if g.get(k) is not None:
                payload[k] = g[k]
        step("generator settings", lambda: _req(f"/rigol/api/ch/{GEN_CH}/apply", payload))
        if g.get("impedance") is not None:
            step("generator load", lambda: _req(f"/rigol/api/ch/{GEN_CH}/load",
                                                {"impedance": g["impedance"]}))
        if g.get("output"):
            step("generator output on",
                 lambda: _req(f"/rigol/api/ch/{GEN_CH}/output", {"on": True}))
        for c in self.scope_before:
            step(f"scope {c['channel']}", lambda c=c: _req(
                "/scope/api/channel-set",
                {"channel": c["channel"], "enabled": c["enabled"], "range": c["range"],
                 "coupling": c["coupling"], "offset": c["analogue_offset"]}))
        if errors:
            raise RuntimeError("could not fully restore the rig:\n  " + "\n  ".join(errors))


@pytest.fixture(scope="module")
def rig():
    try:
        gen = _req("/rigol/api/state", timeout=15)
        scope = _req("/scope/api/status", timeout=30)
    except (URLError, OSError, AssertionError) as exc:
        pytest.skip(f"no panel with both instruments at {BASE}: {exc}")

    if not gen.get("connected"):
        pytest.skip(f"generator not connected: {gen.get('error')}")
    if gen.get("sim"):
        pytest.skip("generator is the simulator - this test needs the real DG822")
    if str(GEN_CH) not in gen.get("channels", {}):
        pytest.skip(f"generator has no channel {GEN_CH}")
    if gen["channels"][str(GEN_CH)].get("function") == "arbitrary":
        pytest.skip(f"generator CH{GEN_CH} holds an arbitrary waveform, which this "
                    "test could not restore faithfully - switch it to a standard "
                    "function first")
    if not scope.get("open") or scope.get("simulated"):
        pytest.skip("scope is not open on real hardware")
    if SCOPE_CH not in SCOPE_INPUTS:
        pytest.skip(f"XSPHERE_LOOP_SCOPE_CH={SCOPE_CH!r} is not one of A-H")
    busy = [k for k in ("stream", "sweep", "daq", "recorder")
            if (scope.get(k) or {}).get("running")]
    if busy:
        pytest.skip(f"scope is busy ({', '.join(busy)} running) - not driving the "
                    "generator into somebody's acquisition")

    r = Rig(gen_before=copy.deepcopy(gen["channels"]),
            scope_before=copy.deepcopy(_req("/scope/api/channels")["channels"]))
    try:
        # The scope input is 1 MOhm: with the generator set for a 50 Ohm load its
        # output would be twice the commanded amplitude.
        _req(f"/rigol/api/ch/{GEN_CH}/output", {"on": False})
        _req(f"/rigol/api/ch/{GEN_CH}/load", {"impedance": "high-z"})
        yield r
    finally:
        r.restore()


# --------------------------------------------------------------- tests ------
def test_tone_arrives_on_the_expected_input_and_nowhere_else(rig):
    """A tone on the generator shows up on SCOPE_CH, and only there.

    The check that found the original fault in one capture: with the BNC not
    fully seated, E read only ~10x above the other inputs instead of ~10^4x -- the
    right input, barely connected. It also catches the cable being in the wrong
    input, and says where the tone actually is.
    """
    f0 = 12_340.0
    rig.scope_all("R_5V")
    rig.drive(f0, 1.0)
    volts, fs, _ = rig.capture(1e6)
    level = {}
    for c in SCOPE_INPUTS:
        freqs, amp = _spectrum(volts[c], fs, _flattop)
        level[c] = 2.0 * _peak(freqs, amp, f0, 6)[0]
    table = "  ".join(f"{c}={v * 1e3:.3f}" for c, v in level.items())

    loudest = max(level, key=level.get)
    assert loudest == SCOPE_CH, (
        f"the {f0:g} Hz tone is loudest on input {loudest}, not {SCOPE_CH} - is the "
        f"cable in the right input? mVpp: {table}")
    other = max(v for c, v in level.items() if c != SCOPE_CH)
    isolation = 20.0 * np.log10(level[SCOPE_CH] / other) if other > 0 else float("inf")
    assert isolation >= ISOLATION_DB, (
        f"{SCOPE_CH} is only {isolation:.1f} dB above the other inputs (need "
        f"{ISOLATION_DB:g}). Right input, poor contact - reseat or swap the BNC. "
        f"mVpp: {table}")


@pytest.mark.parametrize("f_set", [1_000.0, 7_000.0, 23_000.0, 50_000.0])
def test_frequency_lands_on_the_commanded_bin(rig, f_set):
    rig.scope_only("R_1V")
    rig.drive(f_set, 1.0)
    m = rig.measure(f_set, navg=2)
    assert abs(m.f_meas - f_set) <= FREQ_BINS * m.bin_hz, (
        f"commanded {f_set:g} Hz, peak at {m.f_meas:g} Hz ({m.bin_hz:g} Hz bins)")


def test_amplitude_snr_and_distortion_at_1vpp(rig):
    f0 = 10_000.0
    rig.scope_only("R_1V")
    rig.drive(f0, 1.0)
    m = rig.measure(f0, navg=8)
    assert not m.overflow, f"{SCOPE_CH} overflowed on the +-1 V range at 1 Vpp"
    err = (m.vpp - 1.0) * 100.0
    assert abs(err) <= AMP_TOL_PCT, (
        f"commanded 1.000 Vpp, measured {m.vpp:.4f} Vpp ({err:+.2f} %). Near -100 % "
        f"means the signal is barely arriving (cable); near +100 % means the "
        f"generator thinks it is driving 50 Ohm")
    assert m.snr_db >= SNR_MIN_DB, f"SNR {m.snr_db:.1f} dB, need {SNR_MIN_DB:g}"
    assert m.thd_pct <= THD_MAX_PCT, f"THD {m.thd_pct:.3f} %, need <= {THD_MAX_PCT:g}"


def test_amplitude_is_linear_over_a_hundredfold_range(rig):
    """Each point on a range matched to it. Range first, then amplitude, so the
    input is never driven past its full scale -- an earlier version of this
    check left the input on +-1 V at 5 Vpp and read the ADC's clipping, not the
    signal path."""
    f0 = 10_000.0
    rig.scope_only(_range_for(0.1))
    rig.drive(f0, 0.1)
    rows = []
    for vpp in (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0):
        rng = _range_for(vpp)
        rig.scope_only(rng)
        rig.set_amplitude(vpp)
        m = rig.measure(f0, navg=3)
        rows.append((vpp, rng, m.vpp, (m.vpp - vpp) / vpp * 100.0, m.overflow))
    table = "\n".join(f"  {a:6.2f} Vpp on {r:8s} -> {v:.5f} Vpp ({e:+.2f} %)"
                      f"{'  OVERFLOW' if o else ''}" for a, r, v, e, o in rows)
    bad = [row for row in rows if row[4] or abs(row[3]) > AMP_TOL_PCT]
    assert not bad, f"amplitude off by more than {AMP_TOL_PCT:g} %:\n{table}"


def test_frequency_response_is_flat_from_100hz_to_5mhz(rig):
    rig.scope_only("R_1V")
    rig.drive(1_000.0, 1.0)
    rows = []
    for f in (100.0, 1e3, 10e3, 100e3, 500e3, 1e6, 2e6, 5e6):
        rate = min(80e6, max(200e3, 20.0 * f))     # >= 20 samples per cycle
        rig.set_frequency(f)
        rows.append((f, rate, rig.measure(f, rate=rate, navg=3).vpp))
    ref = dict((f, v) for f, _, v in rows)[1e3]
    table = "\n".join(f"  {f:>10.0f} Hz at {r / 1e6:5.2f} MS/s -> {v:.5f} Vpp "
                      f"({20 * np.log10(v / ref):+.2f} dB)" for f, r, v in rows)
    worst = max(abs(20.0 * np.log10(v / ref)) for _, _, v in rows)
    assert worst <= FLAT_DB, f"response not flat to +-{FLAT_DB:g} dB:\n{table}"


def test_switching_the_output_off_silences_the_input(rig):
    """The control that proves the loop is a loop: what we measure is what we
    drive. The unseated BNC failed this at 29 dB -- the tone leaked across."""
    f0 = 50_000.0
    rig.scope_only("R_1V")
    rig.drive(f0, 1.0)
    on = rig.measure(f0, navg=2).vpp
    rig.output(False)
    off = rig.measure(f0, navg=2).vpp
    suppression = 20.0 * np.log10(on / off) if off > 0 else float("inf")
    assert suppression >= OFF_SUPPRESSION_DB, (
        f"tone fell only {suppression:.1f} dB when the output went off "
        f"({on * 1e3:.3f} -> {off * 1e6:.1f} uVpp)")


def test_the_other_generator_channels_were_never_touched(rig):
    """Runs last. On this rig CH1 drives the experiment."""
    now = _req("/rigol/api/state")["channels"]
    for ch, before in rig.gen_before.items():
        if ch == str(GEN_CH):
            continue
        moved = {k: (before[k], now.get(ch, {}).get(k)) for k in before
                 if now.get(ch, {}).get(k) != before[k]}
        assert not moved, f"generator CH{ch} changed during the test: {moved}"
