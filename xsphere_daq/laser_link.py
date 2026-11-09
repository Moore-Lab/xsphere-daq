"""How the Mephisto laser is wired into the rig, and what that wiring obliges.

A second DG822 (serial DG8A253704064, separate from the nebulizer's
DG8A262801366) drives the laser's pump-diode current (operator, 2026-11-02):

    DG822 #2 CH1  ->  Mephisto "Current Laser Diode" MOD IN   +/-10 V, 0.1 A/V

The InnoLight Mephisto user's manual, section 5.2: a -10..+10 V signal on that
BNC modulates the pump diodes' injection current by **0.1 A/V**, with a
response bandwidth of about 5 kHz. The modulation ADDS to whatever the front
panel's 10-turn Injection Current dial is set to. With the dial at **1.000 A**:

    I = 1.000 A + 0.1 A/V * V        V = (I - 1.000 A) / 0.1 A/V

    -10 V -> 0.0 A (laser off)    0 V -> 1.0 A    +10 V -> 2.0 A (the cap)

Three things follow from that arithmetic, and they shape everything here.

**1. Zero volts is not "off" — it is half power.**
An output that stops, a generator that reboots, a USB cable pulled, this
process killed: MOD IN reads 0 V and the laser goes to the dial, 1.0 A. There
is no state of the generator that means "laser off" except *output enabled,
holding -10 V*. So:

- the reservation is ``on_violation="restore_dc"``: a channel found driving
  outside its envelope has its level put back rather than being switched off,
  because switching off is what turns the laser on (DG822Session.reserve);
- :func:`safe_park` ramps to -10 V and **leaves the output ON**. The panel must
  not treat this generator the way it treats the nebulizer's, where
  outputs-off is the safe landing;
- the page and the dashboard say so, because an operator who powers the
  generator down expecting darkness gets 1.0 A instead.

The laser's own OFF button and its safety interlock remain the only true off.
Nothing here replaces them.

**2. The dial is not readable.** The 1.000 A is an assumption this module is
told, not a measurement — the front panel is a potentiometer with no readback.
Every current shown is therefore "volts we commanded, plus a number the
operator typed". If the dial is moved, every reading here is wrong by the
difference and the 2.0 A cap moves with it. The manual's diagnostics connector
pin 2 reports the *actual* injection current at 1 V/A, so the honest check is
to read that (the PicoScope is already on the bench) rather than to trust this.

**3. Current is ramped, never stepped.** The manual, section 3.3: the control
electronics "feature a soft-start that smoothly increases/decreases the laser
diode's current ... Because of the limited heat conductivity inside the diode
laser's heatsink, a rapid increase of the injection current has to be avoided."
It gives no number, so :data:`DEFAULT_SLEW_V_PER_S` is set to stay in the
spirit of that soft-start: 20 V/s is 2 A/s, a full 0->2 A swing in one second.
Each step is additionally capped at :data:`MAX_STEP_V`, so a stalled SCPI write
makes the ramp take longer rather than making it jump.

**4. Nothing is commanded until the operator unlocks it.**
:meth:`LaserLink.enable` is the twin of the PLC's ``pneumatic_control_enabled``
behind the gas-valve card: while it is off, no level is commanded at all. It
takes the operator key, does not expire, and starts off on every panel start,
so a restart never comes up drivable. Locking again does not move the laser —
locking is about who may command, not about darkening a run.

On top of that the operator sets **guard rails** (:meth:`set_limits`), and the
ceiling is pushed into the channel reservation so the instrument session
enforces it too. The AI may command the laser only while the operator's one
AI-access arm — the same one that covers the nebulizer — is on, and it can
never unlock, widen a rail, change the rate, or state the dial reading.

:meth:`off` is exempt from every one of those. A guard that stops you turning
a laser off is not a guard.
"""

from __future__ import annotations

import logging
import math
import threading
import time
from typing import Optional

log = logging.getLogger(__name__)

# --- the cabling (docs/system-model.md section 5.5) -------------------------

LASER_RIGOL_CHANNEL = 1
LASER_SERIAL = "DG8A253704064"

#: Mephisto user's manual section 5.2.
MOD_IN_A_PER_V = 0.1
MOD_IN_VMIN = -10.0
MOD_IN_VMAX = 10.0
MOD_IN_BANDWIDTH_HZ = 5000.0

#: What the front-panel Injection Current dial is set to. An assumption, not a
#: reading: see the module docstring.
DEFAULT_FRONT_PANEL_A = 1.0

#: Never command more than this, whatever the arithmetic allows. The laser also
#: has its own internal current limit (manual section 3.3) which lights the
#: Clamp LED rather than letting MOD IN exceed it, but that is a fault
#: indication, not a working margin.
MAX_CURRENT_A = 2.0
MIN_CURRENT_A = 0.0

LASER_OWNER = ("the Mephisto laser's Current Laser Diode MOD IN "
               "(+/-10 V, 0.1 A/V, 0 V = front-panel current)")

# --- ramp rates ------------------------------------------------------------

#: 20 V/s = 2 A/s: a full-scale swing in one second, close to the factory
#: soft-start. Agreed with the operator 2026-11-02.
DEFAULT_SLEW_V_PER_S = 20.0

#: Refuse to be configured faster than this. 100 V/s is 10 A/s, about five
#: times the factory soft-start; beyond it the SCPI step size gets so coarse
#: (see MAX_STEP_V) that "slew rate" stops describing what the laser sees.
MAX_SLEW_V_PER_S = 100.0
MIN_SLEW_V_PER_S = 0.1

#: Largest single offset write, regardless of rate. 0.5 V is 50 mA. The point
#: is that a late SCPI write lengthens the ramp instead of turning it into a
#: step: at 5 kHz the laser follows any single write essentially instantly.
MAX_STEP_V = 0.5

#: How often the ramp thread tries to write. The DG822 over USB-TMC answers a
#: write in roughly 5-15 ms, so this is a floor, not a promise; the ramp paces
#: itself on the clock it actually observes.
RAMP_INTERVAL_S = 0.02

#: An arm expires on its own, so a session left armed does not stay armed.
DEFAULT_ARM_SECONDS = 120.0

# --- guard rails -----------------------------------------------------------

#: The reservation's lower bound is ALWAYS the hardware minimum, whatever
#: ceiling the operator sets. If a tighter floor reached the reservation, the
#: off level would fall outside the envelope and `set_dc_level` would clamp it
#: away -- the laser could no longer be turned off. The operator's floor is
#: therefore enforced one level up, in :meth:`LaserLink.request_volts`, and
#: :meth:`LaserLink.off` steps around it deliberately.
RESERVATION_VMIN = MOD_IN_VMIN


# --- conversion ------------------------------------------------------------

def volts_for_current(amps: float, front_panel_a: float = DEFAULT_FRONT_PANEL_A) -> float:
    """MOD IN volts that command *amps*, given the dial setting."""
    return (float(amps) - float(front_panel_a)) / MOD_IN_A_PER_V


def current_for_volts(volts: float,
                      front_panel_a: float = DEFAULT_FRONT_PANEL_A) -> float:
    """Injection current *volts* commands, given the dial setting."""
    return float(front_panel_a) + MOD_IN_A_PER_V * float(volts)


def current_span(front_panel_a: float = DEFAULT_FRONT_PANEL_A) -> tuple:
    """The (min, max) current reachable through MOD IN at this dial setting.

    Clamped to [MIN_CURRENT_A, MAX_CURRENT_A], so a dial set higher than
    1.0 A narrows the top of the range rather than raising the cap.
    """
    lo = max(MIN_CURRENT_A, current_for_volts(MOD_IN_VMIN, front_panel_a))
    hi = min(MAX_CURRENT_A, current_for_volts(MOD_IN_VMAX, front_panel_a))
    return lo, hi


def protect_mod_in(rigol, channel: int = LASER_RIGOL_CHANNEL,
                   vmax: float = MOD_IN_VMAX) -> bool:
    """Reserve the generator channel wired to the laser's MOD IN.

    True when the reservation stands. Installed whenever this generator is
    present, with or without anything driving the laser: the cable is there
    either way, and the DG822's power-on default (a 1 kHz sine, output off)
    is not a thing to put on a laser's current input.

    *vmax* is the operator's ceiling, so a guard rail set on the page is
    enforced by the instrument session itself -- the channel cannot be switched
    on above it, and a level that drifts above it is caught by the watchdog --
    not merely by the arithmetic in this module. The floor stays at the
    hardware minimum; see :data:`RESERVATION_VMIN`.
    """
    reserve = getattr(rigol, "reserve", None)
    if reserve is None:
        log.warning("the DG822 session has no reserve(): CH%d, which drives the "
                    "laser's MOD IN, is unguarded", channel)
        return False
    try:
        reserve(channel, owner=LASER_OWNER,
                vmin=RESERVATION_VMIN, vmax=float(vmax), load="high-z",
                dc_level=True, on_violation="restore_dc")
        return True
    except Exception as exc:
        log.error("could not reserve DG822 CH%d for the laser's MOD IN: %s",
                  channel, exc)
        return False


class LaserLink:
    """Slew-limited control of the laser's pump current through a DG822 channel.

    Owns one ramp at a time. A new target replaces the running one and the ramp
    carries on from wherever it had got to, so a change of mind mid-ramp never
    produces a jump.

    Nothing here switches the output off; see the module docstring.
    """

    def __init__(self, rigol, channel: int = LASER_RIGOL_CHANNEL,
                 front_panel_a: float = DEFAULT_FRONT_PANEL_A,
                 slew_v_per_s: float = DEFAULT_SLEW_V_PER_S) -> None:
        self._rigol = rigol
        self.channel = int(channel)
        self.front_panel_a = float(front_panel_a)
        self._slew = self._check_slew(slew_v_per_s)

        self._lock = threading.RLock()
        self._thread: Optional[threading.Thread] = None
        self._stop = threading.Event()
        self._target_v: Optional[float] = None
        #: The operator's unlock, the same idea as the PLC's
        #: pneumatic_control_enabled behind the gas-valve card: while it is
        #: off, nothing moves the laser UP or to a new level. It does not
        #: expire (an unlock that lapses mid-adjustment is its own hazard) and
        #: it starts off on every panel start, so a restart never comes up
        #: with the laser drivable.
        self._enabled = False
        self._enabled_by = ""
        self._armed_until = 0.0
        #: Operator guard rails, in MOD IN volts. The ceiling also becomes the
        #: reservation's vmax, so the instrument session enforces it too.
        self._limit_min_v = MOD_IN_VMIN
        self._limit_max_v = MOD_IN_VMAX
        self._error: Optional[str] = None
        self._last_write_s = 0.0
        #: Observed period between ramp steps. With MAX_STEP_V it sets the
        #: fastest rate this link can actually deliver: measured on the bench
        #: the DG822 answers a write about every 25 ms, so ~20 V/s. Asking for
        #: more does not jump the laser, it just takes the time it takes.
        self._step_period_s = 0.0
        self._reserved = False
        self._prepared = False

    # -- configuration ------------------------------------------------------

    @staticmethod
    def _check_slew(v_per_s: float) -> float:
        try:
            rate = float(v_per_s)
        except (TypeError, ValueError):
            raise ValueError(f"slew rate must be a number, got {v_per_s!r}")
        if not math.isfinite(rate) or not (MIN_SLEW_V_PER_S <= rate <= MAX_SLEW_V_PER_S):
            raise ValueError(
                f"slew rate must be {MIN_SLEW_V_PER_S:g}..{MAX_SLEW_V_PER_S:g} V/s "
                f"({MIN_SLEW_V_PER_S * MOD_IN_A_PER_V:g}.."
                f"{MAX_SLEW_V_PER_S * MOD_IN_A_PER_V:g} A/s), got {v_per_s!r}")
        return rate

    @property
    def slew_v_per_s(self) -> float:
        return self._slew

    def set_slew(self, v_per_s: float) -> float:
        """Change the ramp rate. Takes effect on the next step of any ramp."""
        rate = self._check_slew(v_per_s)
        with self._lock:
            self._slew = rate
        return rate

    def set_front_panel_current(self, amps: float) -> float:
        """Tell the link what the dial reads. Shifts every current, not the volts.

        Changing this does **not** move the laser: the commanded voltage stays
        where it is, and the current the link reports changes to match the new
        assumption. That is the honest behaviour — the dial moved, or the
        operator corrected a wrong number, and neither is a request to retune.
        """
        try:
            a = float(amps)
        except (TypeError, ValueError):
            raise ValueError(f"front-panel current must be a number, got {amps!r}")
        if not math.isfinite(a) or not (0.0 <= a <= MAX_CURRENT_A):
            raise ValueError(f"front-panel current must be 0..{MAX_CURRENT_A:g} A, "
                             f"got {amps!r}")
        with self._lock:
            self.front_panel_a = a
        return a

    # -- lifecycle ----------------------------------------------------------

    def protect(self) -> bool:
        """Install the channel reservation."""
        self._reserved = protect_mod_in(self._rigol, self.channel)
        return self._reserved

    def prepare(self, target_v: float = MOD_IN_VMIN) -> dict:
        """Take control of the channel without stepping the laser, then ramp.

        The ordering here is the whole point. With the output off, MOD IN sits
        at 0 V — no modulation, the laser at whatever the front-panel dial
        reads. If we applied -10 V and *then* switched the output on, the
        instant of switch-on would be a 1.0 A step down: the manual's soft-start
        exists precisely because the diode's heatsink dislikes abrupt current
        changes, and it smooths decreases as well as increases.

        So the channel comes up **neutral**: DC 0 V written with the output
        still off (an ordinary apply, checked at switch-on by the reservation),
        the output switched on — which changes nothing, because 0 V is what MOD
        IN already read — and only then a slew-limited ramp to *target_v*.

        ``target_v`` defaults to the laser's off level. Pass ``0.0`` to take
        control and leave the laser exactly as it was found.
        """
        n = self.channel
        with self._lock:
            try:
                self._rigol.set_load(n, "high-z")
                # Output off here, so this is an ordinary (checked at switch-on)
                # apply rather than a live level write.
                self._rigol.set_output(n, False)
                self._rigol.apply(n, {"waveform": "dc", "offset": 0.0})
                if not self._reserved:
                    self.protect()
                self._rigol.set_output(n, True)     # 0 V -> 0 V: not a step
                self._target_v = 0.0
                self._prepared = True
                self._error = None
                log.info("laser MOD IN taken over at 0 V (no modulation, laser at "
                         "the front-panel dial) on CH%d; this generator's output "
                         "must now STAY on, because an output that stops is that "
                         "same dial current", n)
            except Exception as exc:
                self._error = f"{type(exc).__name__}: {exc}"
                self._prepared = False
                log.error("could not bring up the laser's MOD IN channel: %s", exc)
                return self.state()

        if abs(float(target_v)) > 1e-9:
            try:
                # _off=True: the bring-up is the system choosing a resting
                # level, not an operator commanding one, so it is not subject
                # to the enable lock or the guard rails. It only ever moves
                # toward less light, and it has to work on a panel that has
                # (correctly) come up locked.
                self.request_volts(float(target_v), _off=True,
                                   reason="bring-up: ramping to the resting level")
                log.info("laser ramping to %.1f V (%.2f A)", float(target_v),
                         current_for_volts(float(target_v), self.front_panel_a))
            except Exception as exc:
                self._error = f"bring-up ramp: {type(exc).__name__}: {exc}"
                log.error("laser came up at 0 V but could not ramp to %.1f V: %s",
                          float(target_v), exc)
        return self.state()

    # -- arming -------------------------------------------------------------

    def enable(self, by: str = "operator") -> dict:
        """Unlock the laser's controls. Does not move the laser.

        The gas-valve lock's twin: until this is on, nothing sets a level. It
        stays on until it is turned off or the panel restarts.
        """
        with self._lock:
            self._enabled = True
            self._enabled_by = str(by or "operator")
        log.warning("laser control ENABLED by %s: levels can now be commanded "
                    "on CH%d", self._enabled_by, self.channel)
        return self.state()

    def disable(self, by: str = "operator") -> dict:
        """Lock the controls again. Does NOT move the laser.

        Deliberately not an off switch: locking is about who may command, and
        silently darkening a running experiment because someone re-locked the
        card would be its own surprise. Use :meth:`off` to turn the laser off.
        """
        with self._lock:
            self._enabled = False
            self._enabled_by = ""
        log.info("laser control locked on CH%d (the laser was NOT moved)",
                 self.channel)
        return self.state()

    @property
    def enabled(self) -> bool:
        return self._enabled

    def arm(self, seconds: float = DEFAULT_ARM_SECONDS) -> dict:
        """Deprecated spelling of :meth:`enable`, kept for the HTTP route."""
        return self.enable()

    def disarm(self) -> dict:
        """Deprecated spelling of :meth:`disable`."""
        return self.disable()

    @property
    def armed(self) -> bool:
        return self._enabled

    # -- guard rails --------------------------------------------------------

    def set_limits(self, min_volts: Optional[float] = None,
                   max_volts: Optional[float] = None) -> dict:
        """Narrow what may be commanded, in MOD IN volts.

        The ceiling is pushed into the channel reservation, so the instrument
        session refuses to switch the channel on above it and its watchdog
        catches a level that drifts above it — the rail is enforced by the
        thing holding the output, not only by the arithmetic here.

        The floor is enforced in :meth:`request_volts` only and is **not** a
        reservation bound: the off level has to stay reachable, and a floor
        that reached the reservation would clamp it away. :meth:`off` ignores
        the floor for the same reason.
        """
        with self._lock:
            lo = self._limit_min_v if min_volts is None else float(min_volts)
            hi = self._limit_max_v if max_volts is None else float(max_volts)
            if not (math.isfinite(lo) and math.isfinite(hi)):
                raise ValueError("limits must be finite")
            if not (MOD_IN_VMIN <= lo < hi <= MOD_IN_VMAX):
                raise ValueError(
                    f"limits must satisfy {MOD_IN_VMIN:g} <= min < max <= "
                    f"{MOD_IN_VMAX:g} V, got {lo:g}..{hi:g}")
            self._limit_min_v, self._limit_max_v = lo, hi
            # Re-reserve under the same owner so the ceiling binds the session.
            self._reserved = protect_mod_in(self._rigol, self.channel, vmax=hi)

            # A ceiling set below where the laser currently sits has to take
            # effect now, not next time someone types a number.
            here = self.present_volts()
            if here is not None and here > hi + 1e-9 and self._prepared:
                log.warning("laser ceiling set to %.2f V while holding %.2f V: "
                            "ramping down to the new limit", hi, here)
                self._target_v = hi
                self._ensure_thread()
        log.info("laser guard rails: %.2f..%.2f V (%.3f..%.3f A at dial %.3f A)",
                 lo, hi, current_for_volts(lo, self.front_panel_a),
                 current_for_volts(hi, self.front_panel_a), self.front_panel_a)
        return self.state()

    def set_limits_amps(self, min_amps: Optional[float] = None,
                        max_amps: Optional[float] = None) -> dict:
        """The same rails expressed in amps, which is how the operator thinks."""
        lo = None if min_amps is None else volts_for_current(float(min_amps),
                                                             self.front_panel_a)
        hi = None if max_amps is None else volts_for_current(float(max_amps),
                                                             self.front_panel_a)
        return self.set_limits(lo, hi)

    # -- reading ------------------------------------------------------------

    def present_volts(self) -> Optional[float]:
        """What the channel is holding now, read through the session's cache."""
        try:
            ch = self._rigol.channel(self.channel)
        except Exception:
            return None
        if (ch or {}).get("function") != "dc":
            return None
        v = ch.get("offset")
        return float(v) if isinstance(v, (int, float)) else None

    def present_current(self) -> Optional[float]:
        v = self.present_volts()
        return None if v is None else current_for_volts(v, self.front_panel_a)

    def current_limits(self) -> tuple:
        """The commandable current range: guard rails and the hard cap together."""
        lo = max(MIN_CURRENT_A,
                 current_for_volts(self._limit_min_v, self.front_panel_a))
        hi = min(MAX_CURRENT_A,
                 current_for_volts(self._limit_max_v, self.front_panel_a))
        return lo, hi

    # -- commanding ---------------------------------------------------------

    def request_volts(self, volts: float, *, reason: str = "",
                      _off: bool = False) -> dict:
        """Ramp MOD IN to *volts*, slew-limited.

        Needs the controls enabled. ``_off`` is the one internal exception:
        :meth:`off` is never gated and ignores the operator's floor, because a
        guard rail that stops you turning the laser off is not a guard rail.
        """
        try:
            want = float(volts)
        except (TypeError, ValueError):
            raise ValueError(f"volts must be a number, got {volts!r}")
        if not math.isfinite(want):
            raise ValueError(f"volts must be finite, got {volts!r}")
        want = max(MOD_IN_VMIN, min(MOD_IN_VMAX, want))

        with self._lock:
            if not self._prepared:
                raise RuntimeError(
                    "the laser's MOD IN channel is not up yet: prepare() first")
            if not _off:
                if not self._enabled:
                    raise PermissionError(
                        "laser control is locked. Press Enable on the laser page "
                        "or the dashboard card first; turning the laser OFF never "
                        "needs it.")
                lo, hi = self._limit_min_v, self._limit_max_v
                if not (lo - 1e-9 <= want <= hi + 1e-9):
                    raise ValueError(
                        f"{want:g} V ({current_for_volts(want, self.front_panel_a):.3f} A) "
                        f"is outside the guard rails set on the laser page, "
                        f"{lo:g}..{hi:g} V "
                        f"({current_for_volts(lo, self.front_panel_a):.3f}.."
                        f"{current_for_volts(hi, self.front_panel_a):.3f} A). "
                        f"Widen them there if you mean it.")

            # The absolute current cap still binds, and can bite before the
            # voltage one when the dial is not where we think it is.
            if current_for_volts(want, self.front_panel_a) > MAX_CURRENT_A:
                want = volts_for_current(MAX_CURRENT_A, self.front_panel_a)

            self._target_v = want
            self._error = None
            self._ensure_thread()
            if reason:
                log.info("laser -> %.2f V (%.3f A): %s", want,
                         current_for_volts(want, self.front_panel_a), reason)
        return self.state()

    def request_current(self, amps: float, *, reason: str = "") -> dict:
        """Ramp to an injection current, in amps."""
        try:
            a = float(amps)
        except (TypeError, ValueError):
            raise ValueError(f"current must be a number, got {amps!r}")
        if not math.isfinite(a):
            raise ValueError(f"current must be finite, got {amps!r}")
        lo, hi = self.current_limits()
        if not (lo - 1e-9 <= a <= hi + 1e-9):
            raise ValueError(
                f"{a:g} A is outside {lo:.3f}..{hi:.3f} A — what the guard "
                f"rails on the laser page allow with the dial at "
                f"{self.front_panel_a:g} A")
        return self.request_volts(volts_for_current(a, self.front_panel_a),
                                  reason=reason or f"{a:g} A requested")

    def off(self, *, reason: str = "laser off") -> dict:
        """Ramp to -10 V, the laser's off level. Never gated, ever.

        Not by the enable lock, not by the operator's guard rails, not by AI
        arming. The output stays ON: switching it off would put MOD IN at 0 V,
        which is the front-panel current — the laser coming on, not going off.
        """
        return self.request_volts(MOD_IN_VMIN, reason=reason, _off=True)

    # -- the ramp -----------------------------------------------------------

    def _ensure_thread(self) -> None:
        """Start the ramp thread if it is not already running. Lock held."""
        if self._thread is not None and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._ramp, name="laser-ramp",
                                        daemon=True)
        self._thread.start()

    def _ramp(self) -> None:
        """Walk the commanded level toward the target, one bounded step at a time."""
        last = time.monotonic()
        while not self._stop.is_set():
            with self._lock:
                target = self._target_v
                slew = self._slew
            if target is None:
                return

            now_v = self.present_volts()
            if now_v is None:
                # The channel is not reporting DC. The watchdog deals with what
                # is driving; this ramp has nothing it can safely move.
                with self._lock:
                    self._error = ("the laser channel is not reporting DC, so the "
                                   "ramp stopped; check the generator")
                log.error("laser ramp stopped: CH%d is not reporting DC", self.channel)
                return

            if abs(target - now_v) <= 1e-6:
                return                                    # arrived

            now = time.monotonic()
            dt = max(0.0, now - last)
            last = now
            if dt > 0:
                self._step_period_s = dt
            step = min(slew * dt, MAX_STEP_V)
            if step <= 0:
                self._stop.wait(RAMP_INTERVAL_S)
                continue
            nxt = (min(target, now_v + step) if target > now_v
                   else max(target, now_v - step))

            t0 = time.monotonic()
            try:
                self._rigol.set_dc_level(self.channel, nxt)
            except Exception as exc:
                with self._lock:
                    self._error = f"ramp stopped: {type(exc).__name__}: {exc}"
                log.error("laser ramp stopped at %.3f V: %s", now_v, exc)
                return
            self._last_write_s = time.monotonic() - t0
            self._stop.wait(RAMP_INTERVAL_S)

    @property
    def ramping(self) -> bool:
        t = self._thread
        return bool(t is not None and t.is_alive())

    # -- shutdown -----------------------------------------------------------

    def safe_park(self, timeout_s: float = 10.0) -> dict:
        """Ramp to -10 V and wait for it, leaving the output ON.

        What the panel calls on the way down. It is deliberately NOT
        "outputs off", which is the nebulizer generator's safe landing and this
        one's hazard. If the ramp cannot finish in time the level is written
        straight to -10 V: a step down to laser-off is a thermal transient the
        diode will survive, and is better than leaving it lit unattended.
        """
        try:
            with self._lock:
                self._target_v = MOD_IN_VMIN
                if self._prepared:
                    self._ensure_thread()
            deadline = time.time() + max(0.0, float(timeout_s))
            while time.time() < deadline:
                v = self.present_volts()
                if v is not None and abs(v - MOD_IN_VMIN) <= 1e-3:
                    log.info("laser parked at %.1f V (%.2f A), output left ON",
                             MOD_IN_VMIN, current_for_volts(MOD_IN_VMIN,
                                                            self.front_panel_a))
                    return self.state()
                time.sleep(0.05)
            self._stop.set()
            self._rigol.set_dc_level(self.channel, MOD_IN_VMIN)
            log.warning("laser ramp did not finish within %.1fs; wrote %.1f V "
                        "directly", timeout_s, MOD_IN_VMIN)
        except Exception as exc:
            log.error("could not park the laser at %.1f V: %s - the laser may "
                      "still be lit; use its own OFF button", MOD_IN_VMIN, exc)
            with self._lock:
                self._error = f"park failed: {type(exc).__name__}: {exc}"
        return self.state()

    # -- state --------------------------------------------------------------

    def state(self) -> dict:
        """One snapshot, for the page, the dashboard and the run record."""
        v = self.present_volts()
        a = None if v is None else current_for_volts(v, self.front_panel_a)
        lo, hi = self.current_limits()
        reach_lo, reach_hi = current_span(self.front_panel_a)
        target_v = self._target_v
        try:
            ch = self._rigol.channel(self.channel) or {}
        except Exception:
            ch = {}
        out_on = ch.get("output")

        notes = []
        if out_on is False:
            notes.append(
                f"CH{self.channel}'s output is OFF, which puts MOD IN at 0 V - "
                f"that is the front-panel current ({self.front_panel_a:g} A), not "
                f"laser off. Switch it back on and the level will be re-checked.")
        if not self._reserved:
            notes.append(
                f"CH{self.channel} is NOT reserved for the laser's MOD IN: its "
                f"levels are unguarded, and a wrong one is pump-diode current.")
        if self._enabled:
            notes.append(
                f"laser control is ENABLED ({self._enabled_by}): levels can be "
                f"commanded up to {hi:.3f} A. Lock it again when you are done.")
        if self._error:
            notes.append(self._error)

        # The rate the link can actually hold: one MAX_STEP_V write per
        # observed step period. Reported so a slew setting the generator cannot
        # keep up with shows as the slower thing it really is.
        achievable = (MAX_STEP_V / self._step_period_s
                      if self._step_period_s > 0 else None)
        info = []
        if achievable is not None and self._slew > achievable * 1.1:
            # Informational, not a hazard: the ramp is SLOWER than asked, which
            # is the safe direction. It goes in `info` so the page does not
            # paint it in the colour it uses for things that need acting on.
            info.append(
                f"the {self._slew:g} V/s setting is faster than this generator "
                f"sustains: writes land about every {self._step_period_s * 1000:.0f} ms "
                f"and no single step exceeds {MAX_STEP_V:g} V, so ramps run at "
                f"about {achievable:.0f} V/s ({achievable * MOD_IN_A_PER_V:.1f} A/s). "
                f"The laser is never stepped harder than "
                f"{MAX_STEP_V * MOD_IN_A_PER_V * 1000:.0f} mA; the ramp just takes longer.")

        return {
            "channel": self.channel,
            "prepared": self._prepared,
            "reserved": self._reserved,
            "output_on": out_on,
            "volts": v,
            "current_a": a,
            "target_volts": target_v,
            "target_current_a": (None if target_v is None
                                 else current_for_volts(target_v, self.front_panel_a)),
            "ramping": self.ramping,
            "enabled": self._enabled,
            "enabled_by": self._enabled_by,
            # Kept for older clients; "enabled" is the field to read.
            "armed": self._enabled,
            "armed_for_s": 0.0,
            "limit_min_v": self._limit_min_v,
            "limit_max_v": self._limit_max_v,
            "limit_min_a": current_for_volts(self._limit_min_v, self.front_panel_a),
            "limit_max_a": current_for_volts(self._limit_max_v, self.front_panel_a),
            "reachable_min_a": reach_lo,
            "reachable_max_a": reach_hi,
            "front_panel_a": self.front_panel_a,
            "slew_v_per_s": self._slew,
            "slew_a_per_s": self._slew * MOD_IN_A_PER_V,
            "min_current_a": lo,
            "max_current_a": hi,
            "volts_min": MOD_IN_VMIN,
            "volts_max": MOD_IN_VMAX,
            "a_per_v": MOD_IN_A_PER_V,
            "off_volts": MOD_IN_VMIN,
            "last_write_ms": round(self._last_write_s * 1000, 1),
            "step_period_ms": (round(self._step_period_s * 1000, 1)
                               if self._step_period_s else None),
            "max_step_v": MAX_STEP_V,
            "max_step_ma": MAX_STEP_V * MOD_IN_A_PER_V * 1000,
            "achievable_slew_v_per_s": (round(achievable, 1)
                                        if achievable is not None else None),
            "notes": notes,
            "info": info,
            "error": self._error,
        }
