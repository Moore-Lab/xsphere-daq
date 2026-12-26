"""xsphere-daq fast-control panel — the top-level web surface.

Composes the fast-control subsystems into one app so the whole rig runs from a
single process (one uvicorn, one browser window):

    /            shell — persistent tabs over everything below
    /dashboard   every camera and the generator on one screen, packed to fit
                 the window (-> static/dashboard.html; built on the subsystems'
                 own APIs)
    /cameras     camera dock (camera_dock.webapp): live streams, controls,
                 recording, timelapse, presets; timelapse all / record all;
                 the always-on archive (every camera at 1 Hz onto
                 D:\\xsphere-data\\camera\\archive, camera_dock/archive.py)
    /analysis    droplet analysis (analysis.droplab.server): detect, track,
                 distributions, longitudinal — on the dock's recordings
    /rigol       Rigol DG822 signal generator (rigol_dg822.webapp): per-channel
                 waveform setup, arbitrary waveforms, output enable
    /scope       PicoScope 4824A oscilloscope (picoscope_4824a.webapp): channel
                 setup, live min/max envelope, streaming capture to HDF5
    /experiment  the experiment surface (xsphere_daq.experiment): whether the
                 rig is ready to nebulize, slow-control conditions and vapour
                 saturation, nebulizer bursts (the operator's, or the AI's
                 while armed) filed with their conditions in a journal, and
                 run lists the operator approves. The Experiment tab, and the
                 API the AI's tools (xsphere_daq.agent_mcp) talk to
    /slow        the dashboard's slow-control subset (xsphere_daq.slowpanel):
                 valves, chamber turbo, zone setpoint / PV — proxied to the Pi
    /chopper     Thorlabs MC2000B optical chopper (mc2000b.webapp): run/stop,
                 frequency, phase, reference mode, and DG822 CH2 as its
                 external reference (xsphere_daq.chopper_link)
    /kcube       Thorlabs KPA101 K-Cube beam position aligners (kpa101.webapp),
                 one card per quadrant diode: sum/X/Y live, mode, loop and
                 output settings, the settings behind a per-cube lock
    /tiptilt     the KC1-PZ tip-tilt mirror (xsphere_daq.tiptilt): MDT693A DC
                 levels over serial, sines and offsets on X/Y from DG822
                 DG8A253704064 and on Z from the DG1022Z's CH2, in piezo volts;
                 and the IR pickoff QPD (K-Cube 69254645) as a pointing figure
    /laserpower  the laser's power, both knobs (xsphere_daq.laserpower): the
                 DG1022Z laser current on MOD IN (green + IR) and the IR
                 waveplate, a PRM1-Z8 on KDC101 27006288 before a PBS (IR
                 only); the cube's own front panel at /laserpower/waveplate
    /awgnoise    band-limited white noise for the AWGs (xsphere_daq.awgnoise):
                 build a flat band of lines with the most RMS a channel's window
                 allows, preview it, and upload it (output left off) to the
                 DG1022Z's CH1/CH2 or DG822 #2's CH1/CH2; each upload saved
    /lens        the lens Z stage (xsphere_daq.lens; pololu-a4988): steppers on
                 an Arduino Mega running lens_z, positions in mm from the MIN
                 switch. API only; its controls are a card on the Tip-tilt tab
    /rga         the SRS RGA200 residual gas analyzer (srsrga.webapp; srs-rga):
                 analog and histogram scans, trends, single masses and mass
                 lock, the ionizer and multiplier, degas, stored parameters,
                 peak tuning and a raw terminal, behind a pressure interlock on
                 vac_ghs (filament and degas < 1e-4 Torr, CDEM < 1e-5 Torr)
    /gasnet      the gas handling on its P&ID (xsphere_daq.gasnet.web): the
                 netlist drawn with every register on it (gauges, TIs, LN2
                 levels and solenoids, pneumatics, both turbos, heaters), the
                 hand valves nobody reads set by clicking, checks of the gauges
                 against the valve states, what-ifs from the live state, and a
                 Demo mode running the gas model on its own clock. It writes
                 nothing to the rig, so neither the lock nor Instrument gates it
    /thermal     the cryostat's thermal model on its CAD (xsphere_daq.thermal.web):
                 every cold part painted with the model's temperatures, the RTDs
                 and heaters on it, the model kept beside the rig (driven by the
                 measured heater watts and tree) against the RTDs, the trap's
                 temperature, where the walls settle and what-ifs for new
                 setpoints, and a Demo of the model on its own clock. Its
                 setpoint and XV3 controls post to /slow/api/set (signed-in
                 people only); the app itself writes nothing to the rig
    /trap        the magnetic trap's dipole model (xsphere_daq.trapmodel.web):
                 for a xenon drop of a given size (free, or held at a measured
                 place along the slot) its rest place, three frequencies and
                 the depth of the trap; the size that fits measured
                 frequencies. 1,940 dipoles fitted to the field simulation of
                 17-20 Dec. Pure calculation: touches nothing on the rig
    /optics      the laser table (xsphere_daq.optics.web): the IR push beam and
                 the green readout drawn from their netlist, with what the laser,
                 waveplate, tip-tilt mirror and both QPDs read against what the
                 settings should give, and a Demo of the light, the push on a
                 droplet and the scope's traces. Reads only
    /controls    who holds the experiment's controls (xsphere_daq.controls):
                 the AI, or the operator after pressing Controls in the shell's
                 header. While the operator holds them, the AI's writes to the
                 instruments are refused (409); `python -m xsphere_daq.controls
                 watch` tells the AI sessions

The shell keeps a tab bar across the top: Home, Analysis, and one tab per
camera, created when that camera connects. Tabs hold their state (each is a
live iframe onto the subsystem), any tab can be popped out into its own
window, and only the visible pane streams video.

The panel owns the lifecycle: it connects the cameras on startup and releases
them on shutdown, mounting the dock with ``manage_lifecycle=False`` so there is
a single, top-level place that brings the rig up and down. The DG822 session is
owned the same way — opened on startup, and on shutdown switched to outputs-off
before the VISA resource is released (see _rigol_safe_stop for why that is the
safe state and not merely the tidy one). The scope is owned the same way, and
its teardown matters more than most: a process that exits while the ps4000a
driver is mid-transfer can leave a thread spinning inside the DLL that survives
taskkill /F and holds the device until it is physically re-plugged (see
_scope_safe_stop). The chopper too: opened on startup, and on shutdown its
blade stopped before the serial port is released (_chopper_safe_stop). Its
cables tie it to the generator and the scope — DG822 CH2 drives its EXT REF IN,
its REF OUT goes to scope input E — and xsphere_daq.chopper_link is where that
wiring is kept: CH2 is reserved to a 0-5 V envelope whenever the generator is
here, with or without the chopper. Subsystems are mounted defensively —
an analysis stack that fails to import (missing scipy, say), or a generator with
no VISA backend, leaves a tab that explains itself instead of taking the rig
down.

Run it::

    python -m xsphere_daq.panel zelux --host 0.0.0.0 --port 8000
    python -m xsphere_daq.panel sim --port 8000        # hardware-free
    python -m xsphere_daq.panel sim --port 8000 --rigol sim
    python -m xsphere_daq.panel zelux --rigol USB0::0x1AB1::0x0643::DG8A00::INSTR
    python -m xsphere_daq.panel zelux --rigol off      # cameras only
    python -m xsphere_daq.panel sim --scope sim        # simulated scope too
    python -m xsphere_daq.panel zelux --scope off      # no scope
    python -m xsphere_daq.panel sim --rigol sim --chopper sim   # simulated chopper on sim CH2
    python -m xsphere_daq.panel zelux --chopper COM9   # name the chopper's port
    python -m xsphere_daq.panel sim --kcube sim        # two simulated KPA101s
    python -m xsphere_daq.panel zelux --kcube 69254645,69254669   # these K-Cubes
    python -m xsphere_daq.panel sim --rga sim          # a simulated RGA200
    python -m xsphere_daq.panel zelux:32943 --roster cameras.json

Cameras can be added and removed from the dashboard while the panel runs
(camera_dock.webapp's roster endpoints). With --roster FILE the panel keeps that
list: the command-line cameras are only the seed for a FILE that does not exist
yet, and from the first add or remove on, FILE is what a restart brings up.

Then open http://<host>:<port>/.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import threading
import time
from datetime import datetime

# The camera dock is a submodule at <repo>/xsphere-camera-dock; put it on the path
# so ``camera_dock`` (and the ``analysis`` package beside it) import.
# Dependency direction is top -> subsystems.
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DOCK = os.path.join(_REPO, "xsphere-camera-dock")
if _DOCK not in sys.path:
    sys.path.insert(0, _DOCK)

# The Rigol DG822 is the same arrangement at <repo>/xsphere-rigol-dg822; put it
# on the path so ``rigol_dg822`` imports. Dependency direction is top ->
# subsystems. Unlike the dock it is NOT imported here: it is optional, so the
# import happens inside _rigol_app where a failure becomes a page.
# The DG1022Z that replaced the DG822 on the laser, and now carries the
# arbitrary-waveform work as well. Same arrangement as every other subsystem.
_WFG = os.path.join(_REPO, "xsphere-rigol-dg1022z")
if _WFG not in sys.path:
    sys.path.insert(0, _WFG)

_RIGOL = os.path.join(_REPO, "xsphere-rigol-dg822")
if _RIGOL not in sys.path:
    sys.path.insert(0, _RIGOL)

# The PicoScope 4824A is the same arrangement at <repo>/picoscope-4824a. Also
# optional, also imported inside its _scope_app so a missing ps4000a runtime
# becomes a page rather than a panel that will not start.
_SCOPE = os.path.join(_REPO, "picoscope-4824a")
if _SCOPE not in sys.path:
    sys.path.insert(0, _SCOPE)

# The Thorlabs MC2000B chopper is the same arrangement at <repo>/thorlabs-mc2000b
# (package ``mc2000b``, not ``thorlabs_mc2000b``: that name belongs to an
# unrelated package on PyPI). Optional, imported inside _chopper_app.
_CHOPPER = os.path.join(_REPO, "thorlabs-mc2000b")
if _CHOPPER not in sys.path:
    sys.path.insert(0, _CHOPPER)

# The Thorlabs KPA101 K-Cubes (beam position aligners, one per quadrant diode)
# are the same arrangement at <repo>/thorlabs-kpa101, package ``kpa101``.
# Optional, imported inside _kcube_app.
_KCUBE = os.path.join(_REPO, "thorlabs-kpa101")
if _KCUBE not in sys.path:
    sys.path.insert(0, _KCUBE)

# The Thorlabs MDT693A piezo controller behind the tip-tilt mirror is the same
# arrangement at <repo>/thorlabs-mdt693a, package ``mdt693a``. Optional,
# imported inside _tiptilt_app.
_MDT = os.path.join(_REPO, "thorlabs-mdt693a")
if _MDT not in sys.path:
    sys.path.insert(0, _MDT)

# The Thorlabs KDC101 K-Cube turning the IR waveplate (PRM1-Z8) is the same
# arrangement at <repo>/thorlabs-kdc101, package ``kdc101``. Optional,
# imported inside _laserpower_app.
_KDC = os.path.join(_REPO, "thorlabs-kdc101")
if _KDC not in sys.path:
    sys.path.insert(0, _KDC)

# The lens Z stage (two PK243M steppers on Pololu A4988 carriers, driven by an
# Arduino Mega running the lens_z firmware) is the same arrangement at
# <repo>/pololu-a4988, package ``a4988``. Optional, imported inside _lens_app.
_A4988 = os.path.join(_REPO, "pololu-a4988")
if _A4988 not in sys.path:
    sys.path.insert(0, _A4988)

# The SRS RGA200 residual gas analyzer is the same arrangement at <repo>/srs-rga,
# package ``srsrga``. Optional, imported inside _rga_app.
_RGA = os.path.join(_REPO, "srs-rga")
if _RGA not in sys.path:
    sys.path.insert(0, _RGA)

from camera_dock import webapp  # noqa: E402  (after sys.path wiring)

_STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
_DOCK_STATIC = os.path.join(_DOCK, "camera_dock", "static")


def _unavailable_app(title: str, reason: str):
    """Stand-in for a subsystem that could not be imported.

    Mirrors the dock's never-raise driver policy at the subsystem level: the
    panel still starts, and the tab explains what is missing.
    """
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse

    stub = FastAPI(title=f"{title} (unavailable)")
    # "disabled with --wfg off" is a launch choice, not a missing package:
    # say where to switch it on rather than sending anyone to pip.
    if reason.startswith("disabled with --"):
        hint = ("It was switched off when the panel was launched. Turn it on "
                "in launch_daq.bat (or on the command line) and restart.")
    else:
        hint = "Install the missing dependency and restart."

    @stub.get("/")
    def index():
        return HTMLResponse(
            "<!doctype html><meta charset='utf-8'>"
            "<body style=\"margin:0;background:#111;color:#ddd;"
            "font-family:system-ui,sans-serif;padding:24px\">"
            f"<h2 style='color:#c77'>{title} is unavailable</h2>"
            f"<pre style='white-space:pre-wrap;color:#bbb'>{reason}</pre>"
            "<p style='color:#888'>The rest of the panel is unaffected. "
            f"{hint}</p></body>",
            status_code=503)

    return stub


def _analysis_app():
    """The droplab analysis app, or a stub explaining why it is missing."""
    try:
        from analysis.droplab.server import create_app as create_analysis
        return create_analysis()
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Droplet analysis", f"{type(exc).__name__}: {exc}")


def _rigol_app(spec: str):
    """The Rigol DG822 app and its session, or a stub explaining what is missing.

    ``spec`` is the --rigol value: a VISA resource string, "sim", "auto" or
    "off". Returns ``(app, session)``; the session is None whenever there is
    nothing for the panel's lifecycle to open and close.

    The object handed to create_app is a ``DG822Session``, not a bare
    DG822Controller: the session is what owns the lock, the last-known state the
    instrument has no getter for, and the timed-output timers, and every endpoint
    calls session methods. Passing the controller instead type-checks nowhere and
    fails at the first request with ``'DG822Controller' object has no attribute
    'state'`` — a 503 on every poll, on a page that otherwise looks fine.

    Same shape as _analysis_app, and for the same reason: a missing pyvisa, an
    absent VISA runtime, or a rigol_dg822 that is mid-rewrite has to become a
    tab that says so, never a panel that will not start.
    """
    if spec == "off":
        # The rail lists this entry unconditionally (static addEntry in
        # shell.js), so "off" still needs something at /rigol: an unmounted
        # prefix puts a bare 404 in the pane, which reads as a broken panel
        # rather than as a deliberate configuration.
        return _unavailable_app("Rigol DG822", "disabled with --rigol off"), None
    try:
        from rigol_dg822.webapp import DG822Session, create_app as create_rigol
        # "auto" leaves the resource unset, which is what makes session.start()
        # discover the bus; "sim" asks for the simulator by name. Constructing
        # the session opens nothing — the instrument is the lifespan's business.
        if spec == "sim":
            session = DG822Session(simulate=True)
        elif spec == "auto":
            # NOT "the first DG822 on the bus" any more: a second one drives the
            # laser's current input, and discovery order is not a promise. Take
            # the nebulizer's own serial when it is there, and otherwise
            # anything that is demonstrably not the laser's.
            picked = _pick_generator(exclude=TIPTILT_GEN_SERIAL)
            if picked is _NO_SAFE_GENERATOR:
                return _unavailable_app(
                    "Rigol DG822",
                    f"the only DG822 on the bus is the tip-tilt's "
                    f"({TIPTILT_GEN_SERIAL}), whose outputs drive the piezo "
                    f"controller's X and Y inputs and must never be driven as a "
                    f"nebulizer.\n\n"
                    f"Plug in the nebulizer's generator ({NEBULIZER_SERIAL}), or "
                    f"name one explicitly with --rigol <serial>."), None
            session = DG822Session(picked)
        else:
            session = DG822Session(spec if "::" in spec else _visa_for_serial(spec))
        return create_rigol(session, manage_lifecycle=False), session
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Rigol DG822", f"{type(exc).__name__}: {exc}"), None


def _rigol_connect(session) -> None:
    """Open the DG822 session. Never raises.

    An instrument that is unplugged, a machine with no VISA backend installed,
    or a SCPI timeout leaves the session marked not-ok and the tab explaining
    why — exactly what an unreachable camera does. None of it may reach the CLI
    as a traceback.

    Note what "auto" deliberately does NOT do: ``session.start()`` discovers
    hardware and takes the first real instrument, and stops there rather than
    falling through to the simulator. An operator who believes they are driving
    a coil must never be handed a simulation because the USB cable was loose;
    the simulator is chosen on purpose, with --rigol sim or from the page.
    """
    if session is None:
        return
    from rigol_dg822.webapp import start as rigol_start
    rigol_start(session)                      # never raises; records ok/error


def _rigol_safe_stop(session) -> None:
    """Put the generator in its safe state, then release the VISA session.

    SAFE HERE MEANS OUTPUTS OFF, and that is a choice, not housekeeping. The two
    failure modes point opposite ways: an output left driving after the last
    process that could switch it off has exited is a hardware hazard on a rig
    that is often unattended, while cutting an output mid-measurement destroys
    the run. This takes outputs-off because the panel's graceful path (POST
    /shutdown) finalizes recordings first, so by the time this runs the
    measurement is already over — and because a lost run can be repeated whereas
    a hazard with no owner left to clear it cannot. launch_daq.bat tells the
    operator that outputs drop at shutdown so it is never a surprise.

    Waveform, frequency, amplitude and phase are deliberately left alone: they
    are the operator's setup, harmless with the outputs off, and resetting the
    instrument would make every restart begin by re-entering the run.

    Delegated to ``webapp.stop`` rather than reimplemented here, because the
    session owns two things the panel cannot see: the pending timed-output
    timers, which must be cancelled or a live threading.Timer outlives the
    server and fires at a closed session, and the order — outputs off BEFORE the
    resource is released, since releasing first leaves no route to the outputs
    at all.
    """
    if session is None:
        return
    from rigol_dg822.webapp import stop as rigol_stop
    rigol_stop(session)                       # never raises


#: The generator that drives the nebulizer (and, on CH2, the chopper's EXT REF).
#: Pinned because a second, identical DG822 is on the bench: see _pick_generator.
NEBULIZER_SERIAL = "DG8A262801366"

#: The second DG822. It drove the laser's current input until 2026-11-03 (the
#: DG1022Z took over); since 2026-11-17 its CH1 / CH2 drive the MDT693A's X / Y
#: modulation inputs, the tip-tilt mirror. --laser auto no longer opens it.
TIPTILT_GEN_SERIAL = "DG8A253704064"

#: The MDT693A's own USB-serial adapter (an FTDI FT232R, serial FTCL27DS, on
#: COM3 when it was plugged in on 2026-11-17). --tiptilt auto finds the port by it.
MDT_FTDI_SERIAL = "FTCL27DS"


def _laser_serial() -> str:
    """The laser generator's serial, or "" if laser_link cannot be imported."""
    try:
        from .laser_link import LASER_SERIAL
        return LASER_SERIAL
    except Exception:
        return ""


#: _pick_generator's "there is a generator here but none of them may be opened
#: as the nebulizer's". Distinct from None, which means "nothing to choose
#: between, discover as before" — returning None in the refusing case would
#: hand discovery the very instrument being protected.
_NO_SAFE_GENERATOR = object()


def _pick_generator(exclude: str = ""):
    """Which DG822 ``--rigol auto`` should open.

    Two identical generators are on this bench and only one of them may be
    driven as a nebulizer: the other is wired to a laser's pump-current input,
    where a 113 kHz burst is not a mistake you get to undo. So "auto" is
    resolved here instead of by first-found discovery:

    1. the nebulizer's own serial, if that resource is on the bus;
    2. otherwise any DG822 that is not *exclude* — a rig with one generator,
       or a replacement box, still comes up;
    3. :data:`_NO_SAFE_GENERATOR` if the only generators present are excluded;
    4. None when nothing is listed at all (no VISA backend, no instruments),
       which leaves the session to discover exactly as it always did — there
       is nothing on the bus for discovery to get wrong.

    Listing resources does not open them, so this costs nothing and touches
    no instrument.
    """
    try:
        import pyvisa
        names = list(pyvisa.ResourceManager().list_resources())
    except Exception:
        return None
    dg = [r for r in names if "0x1AB1::0x0643" in r]
    if not dg:
        return None
    for r in dg:
        if NEBULIZER_SERIAL in r:
            return r
    others = [r for r in dg if not (exclude and exclude in r)]
    if not others:
        return _NO_SAFE_GENERATOR
    print(f"[panel] --rigol auto: {NEBULIZER_SERIAL} is not on the bus; "
          f"taking {others[0]}", flush=True)
    return others[0]


#: The DG1022Z on this rig. It took over from the DG822 (DG8A253704064) as the
#: laser's generator on 2026-11-03; note the different USB PID, 0x0642 where
#: the DG800 series is 0x0643.
WFG_SERIAL = "DG1ZA262302976"


def _wfg_app(spec: str):
    """The /wfg app and its session: the DG1022Z, waveforms and laser power.

    ``spec`` is the --wfg value: a VISA resource, a bare serial, "sim", "auto"
    or "off". Returns ``(app, session)``.

    "auto" means :data:`WFG_SERIAL`, not "the first generator found": there are
    three Rigol generators on this bench now and discovery order is not a
    promise. This one's CH1 is cabled to the laser's current input (presently
    to PicoScope input D instead), which is not a thing to reach by luck.
    """
    if spec == "off":
        return _unavailable_app("Rigol DG1022Z", "disabled with --wfg off"), None
    try:
        from rigol_dg1022z.webapp import WfgSession, create_app as create_wfg
        if spec == "sim":
            session = WfgSession(simulate=True)
        else:
            resource = spec
            if spec == "auto":
                resource = f"USB0::0x1AB1::0x0642::{WFG_SERIAL}::INSTR"
            elif "::" not in spec:
                resource = f"USB0::0x1AB1::0x0642::{spec}::INSTR"
            session = WfgSession(resource)
        # laser=True adds /wfg/api/laser/*, which the dashboard's Laser power
        # card drives. One owner of the VISA session, two views of it.
        return create_wfg(session, manage_lifecycle=False, laser=True), session
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Rigol DG1022Z",
                                f"{type(exc).__name__}: {exc}"), None


def _wfg_connect(app, session) -> None:
    """Open the DG1022Z and take its laser channel over. Never raises.

    ``prepare`` leaves a channel that is already driving DC inside its
    envelope exactly where it is — a panel restart under a running laser then
    disturbs nothing — and otherwise claims it at 0 V, which is what MOD IN
    already reads with the output off. Either way it then RESERVES the channel
    in the instrument session, which is what stops the waveform page putting a
    20 Vpp buffer on the laser's current input.

    ``target_v=0.0`` rather than the off level for the same reason as the
    DG822 version: bringing the panel up is not an instruction to change the
    laser.
    """
    if session is None:
        return
    from rigol_dg1022z.webapp import start as wfg_start
    wfg_start(session)
    lp = getattr(getattr(app, "state", None), "laser", None)
    if lp is None or not getattr(session, "ok", False):
        return
    try:
        lp.prepare(target_v=0.0)
    except Exception as exc:
        print(f"[wfg] could not take the laser channel over: {exc}", flush=True)


def _wfg_safe_stop(app, session) -> None:
    """Park the laser dark, then release the generator. Never raises.

    The laser channel is parked at -10 V with its output STILL DRIVING, for
    the reason the DG822 version documents at length: MOD IN reads an output
    that has stopped as the front-panel current, so switching it off is how
    the laser comes ON. The other channel goes off as usual.

    Both halves are needed. ``lp.park`` ramps it dark; the generator's own
    ``park`` underneath used to then switch the output off, undoing exactly
    that. It now has an exception for a channel reserved with
    ``on_violation="restore_dc"``, which is why the ordering here is safe
    rather than merely conventional.
    """
    if session is None:
        return
    lp = getattr(getattr(app, "state", None), "laser", None)
    if lp is not None:
        try:
            lp.park(timeout_s=8.0)
        except Exception as exc:
            print(f"[wfg] could not park the laser channel: {exc}", flush=True)
    try:
        from rigol_dg1022z.webapp import stop as wfg_stop
        wfg_stop(session)
    except Exception:
        pass


def _laser_app(spec: str, ai_gate=None, is_operator=None):
    """The /laser app, the second DG822's session, and the LaserLink.

    ``ai_gate`` / ``is_operator`` carry the operator's one AI-access arm down
    to the laser, so a single arm covers the nebulizer and the laser and
    nothing else needs arming separately. See laserpanel.create_app.

    ``spec`` is the --laser value: a VISA resource string, a bare serial, "sim",
    "auto" or "off". Returns ``(app, session, link)``; session and link are None
    whenever there is nothing for the lifecycle to open.

    "auto" deliberately means *the serial this laser's generator has*
    (laser_link.LASER_SERIAL), not "the first DG822 on the bus". There are two
    identical DG822s on this rig now and discovery order is not a promise: a
    first-found rule could put the nebulizer's drive on the laser's current
    input, or the laser's ramp on the nebulizer. Both are hardware events, so
    neither generator is addressed by discovery any more.
    """
    if spec == "off":
        from .laserpanel import create_app as create_laser
        return create_laser(None, reason="disabled with --laser off"), None, None
    if spec == "auto" or TIPTILT_GEN_SERIAL in spec:
        # "auto" meant DG8A253704064, which is the tip-tilt's generator since
        # 2026-11-17: taking it over here would put MOD IN's -10 V park on the
        # piezo's X input at every shutdown. The laser is on the DG1022Z (/wfg).
        from .laserpanel import create_app as create_laser
        return create_laser(None, reason=(
            f"the laser's generator is the DG1022Z since 2026-11-03: its power is on "
            f"the dashboard's laser card and the Waveforms DG1022Z tab. The DG822 that "
            f"drove it ({TIPTILT_GEN_SERIAL}) now drives the tip-tilt mirror's X and Y "
            f"(Tip-tilt tab), so --laser {spec} does not open it.")), None, None
    try:
        from rigol_dg822.webapp import DG822Session, create_app as create_rigol

        from . import laser_link
        from .laserpanel import create_app as create_laser

        if spec == "sim":
            session = DG822Session(simulate=True)
        else:
            resource = spec
            if spec == "auto":
                resource = _visa_for_serial(laser_link.LASER_SERIAL)
            elif "::" not in spec:            # a bare serial
                resource = _visa_for_serial(spec)
            session = DG822Session(resource)
        link = laser_link.LaserLink(session)
        gen_app = create_rigol(session, manage_lifecycle=False)
        return (create_laser(link, generator_app=gen_app,
                             ai_gate=ai_gate, is_operator=is_operator),
                session, link)
    except Exception as exc:                  # never sink the panel
        from .laserpanel import create_app as create_laser
        return (create_laser(None, reason=f"{type(exc).__name__}: {exc}"),
                None, None)


def _visa_for_serial(serial: str) -> str:
    """The USB VISA resource string for a Rigol serial number.

    Built rather than discovered: the DG822's resource is
    ``USB0::0x1AB1::0x0643::<serial>::INSTR``, so naming the serial is enough
    and no bus scan is needed to tell two identical generators apart.
    """
    return f"USB0::0x1AB1::0x0643::{serial}::INSTR"


def _laser_connect(session, link) -> None:
    """Open the laser's generator and bring MOD IN up at its off level. Never raises.

    Order is the point: :meth:`LaserLink.prepare` writes DC -10 V with the
    output still off and only then switches the output on, so the laser's
    current input never sees the generator's power-on default (a 1 kHz sine
    about 0 V, which through 0.1 A/V is the pump current swinging around the
    front-panel setting).
    """
    if session is None:
        return
    from rigol_dg822.webapp import start as rigol_start
    rigol_start(session)                      # never raises; records ok/error
    if link is None or not getattr(session, "ok", False):
        return
    try:
        # target_v=0: take the channel over and change NOTHING. With the output
        # off MOD IN already reads 0 V, so switching on is not a step and the
        # laser stays exactly where the front-panel dial has it. Starting or
        # restarting the DAQ never disturbs a running laser; turning it off is
        # one unguarded click away on the page or the dashboard.
        link.prepare(target_v=0.0)
    except Exception as exc:
        print(f"[laser] could not bring up MOD IN: {exc}", flush=True)


def _laser_safe_stop(session, link) -> None:
    """Park the laser dark, then release the instrument. Never raises.

    SAFE HERE MEANS THE OPPOSITE OF ``_rigol_safe_stop``, and that asymmetry is
    the whole reason this is a separate function. On the nebulizer's generator
    an output left driving is the hazard, so its stop switches outputs off. On
    this one, MOD IN reads an output that has stopped as 0 V, which is the
    laser's front-panel current — switching the output off is how you turn the
    laser ON at half power.

    So: ramp to -10 V (bounded; a step down to dark beats leaving it lit with
    nobody left to lower it), then release the VISA session with CH1 still
    driving. The unused CH2 is switched off as usual. launch_daq.bat and the
    page both say that this generator's output stays live after shutdown, so it
    is never a surprise — and the laser's own OFF button remains the real one.
    """
    if session is None:
        return
    keep = ()
    if link is not None:
        try:
            link.safe_park(timeout_s=8.0)
            keep = (link.channel,)
        except Exception as exc:
            print(f"[laser] could not park MOD IN at -10 V: {exc}", flush=True)
            # Still keep the channel on: whatever level it is stuck at, an
            # output that stops is the front-panel current, which is worse than
            # any level inside the reserved envelope.
            keep = (getattr(link, "channel", 1),)
    from rigol_dg822.webapp import stop as rigol_stop
    rigol_stop(session, keep_on=keep)         # never raises


def _scope_app(spec: str):
    """The PicoScope 4824A app and its controller, or a stub explaining what is missing.

    ``spec`` is the --scope value: a unit serial, "sim", "auto" or "off".
    Returns ``(app, controller)``; the controller is None whenever there is
    nothing for the panel's lifecycle to open and close.

    Same never-sink-the-panel contract as _rigol_app: no ps4000a.dll on the
    machine (the SDK is a separate install) has to become a tab that says so.
    """
    if spec == "off":
        # Same reason as the Rigol: the rail lists the entry unconditionally,
        # so "off" still needs something at /scope or the pane shows a bare 404.
        return _unavailable_app("PicoScope 4824A", "disabled with --scope off"), None
    try:
        from picoscope_4824a.controller import ScopeController
        from picoscope_4824a.webapp import create_app as create_scope
        # Constructing the controller opens nothing — the unit is the
        # lifespan's business, exactly as with the DG822.
        ctrl = ScopeController(simulate=(spec == "sim"))
        return create_scope(ctrl, manage_lifecycle=False), ctrl
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("PicoScope 4824A", f"{type(exc).__name__}: {exc}"), None


def _slow_link(spec: str):
    """The one link to slow control, from the --slow value, or None.

    'auto' for the lab's xbox-pi, a URL, 'sim', or 'off'. Slow control stays a
    separate system; this is a client of its public web API, nothing more (see
    slowlink.py). One per panel, so everything that talks to slow control
    polls the Pi through one cache.
    """
    try:
        from . import slowlink
        return slowlink.make(spec)
    except Exception:                         # never sink the panel
        return None


def _experiment_app(sessions: dict, rig_session, link, runs_dir: str,
                    roles: str = "", key_file: str = None, chopper=None,
                    session_secret: str = None):
    """The experiment surface and its run executor, or a stub saying why not.

    ``link`` is the slow-control link (_slow_link) it reads conditions from
    and, for approved run lists only, writes a few setpoints to. ``chopper`` is
    the chopper_link.ChopperLink whose snapshot every record carries.

    Returns ``(app, start, stop)``. Same never-sink-the-panel contract as the
    instruments: a bad experiment.json becomes a tab that explains itself.
    """
    try:
        from . import experiment, rig as rigmod
        if link is None:
            raise RuntimeError("the slow-control link could not be built")
        rig = rigmod.Rig(sessions, rig_session, link, chopper=chopper)
        rig.override_roles(roles)
        app = experiment.create_app(rig, runs_dir, key_file=key_file,
                                    session_secret=session_secret)
        # The Experiment tab asks for the key once per browser (operator-only
        # actions: arming AI bursts, approving run lists, your own bursts).
        # Where it is and a fingerprint, never the key itself: an AI that
        # starts a panel reads this console.
        print(f"Experiment tab operator key: in {app.state.operator_key_file}"
              f" (fingerprint {app.state.operator_key_fingerprint})", flush=True)
        return app, app.state.start, app.state.stop
    except Exception as exc:                  # never sink the panel
        stub = _unavailable_app("Experiment / runs", f"{type(exc).__name__}: {exc}")
        return stub, (lambda: None), (lambda: None)


def _slow_app(link):
    """The dashboard's slow-control subset at /slow (slowpanel.py), or a stub.

    The dashboard reads it to draw the valve, turbo and temperature cards, and
    writes through it — only the states slowpanel.SETTABLE lists, with the
    Pi's own locks still in front of the valves and the pump.
    """
    try:
        from . import slowpanel
        if link is None:
            raise RuntimeError("the slow-control link could not be built")
        return slowpanel.create_app(link)
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Slow control", f"{type(exc).__name__}: {exc}")


def _scope_connect(ctrl, spec: str) -> None:
    """Open the scope. Never raises.

    A unit that is unplugged, or an SDK that is not installed, leaves the
    controller closed and the tab marked unavailable — what an unreachable
    camera does. None of it may reach the CLI as a traceback.
    """
    if ctrl is None:
        return
    try:
        # "auto" and "sim" both take the first unit found; any other spec names
        # the serial outright.
        ctrl.open(None if spec in ("auto", "sim") else spec)
    except Exception:
        pass                                  # controller carries its own error state


def _scope_safe_stop(ctrl) -> None:
    """Drop the AWG output, then bring the driver down and release the unit.

    ``ScopeController.shutdown`` is the load-bearing half, and it is not
    tidiness: a process that exits while ps4000a.dll is mid-transfer can leave a
    thread spinning inside the DLL that outlives even taskkill /F, holding the
    device until it is physically re-plugged. It stops the recorder (which
    finalizes the HDF5 file), stops the stream, then closes the unit.

    The siggen-off ahead of it mirrors _rigol_safe_stop's ordering for the same
    reason — an output left driving with no process left to clear it is the one
    failure here that touches hardware — and it must come first because
    ``siggen_off`` needs an open handle. It is belt-and-braces rather than
    strictly required (the 4824A is bus-powered, so its output does not outlive
    the handle the way a mains-powered benchtop generator's does), but it costs
    one call and removes any reliance on what close() happens to do to the AWG.
    """
    if ctrl is None:
        return
    try:
        ctrl.siggen_off()
    except Exception:
        pass                                  # not open, or no AWG in use
    try:
        ctrl.shutdown()
    except Exception:
        pass


def _chopper_app(spec: str, *, reference=None, external=None):
    """The MC2000B chopper app and its controller, or a stub saying why not.

    ``spec`` is the --chopper value: "auto" (the one chopper on the USB bus,
    found by its USB descriptor without opening any port), "sim", a COM port
    ("COM9"), or "off". ``reference`` is chopper_link.RigolReference, the
    page's handle on DG822 CH2; ``external`` feeds a simulated chopper what a
    simulated CH2 puts out. Same never-sink contract as _rigol_app, and
    constructing the controller opens nothing.
    """
    if spec == "off":
        # The rail lists the entry unconditionally, so "off" still needs a page.
        return _unavailable_app("Thorlabs MC2000B chopper", "disabled with --chopper off"), None
    try:
        from mc2000b import Chopper
        from mc2000b.webapp import create_app as create_chopper
        chopper = Chopper("sim" if spec == "sim" else spec,
                          external=external if spec == "sim" else None)
        return create_chopper(chopper, manage_lifecycle=False, reference=reference), chopper
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Thorlabs MC2000B chopper", f"{type(exc).__name__}: {exc}"), None


def _chopper_connect(chopper) -> None:
    """Open the chopper. Never raises.

    Unplugged, powered off, or COM9 held by another program (a second panel,
    Thorlabs' own software) leaves the controller unconnected with the reason
    in its state, as an unreachable camera does. "auto" never falls through to
    the simulator: a missing chopper must not quietly become a simulated one.
    """
    if chopper is None:
        return
    # A few tries a moment apart when the port is merely busy: on 11-02 COM9 was
    # held for a second at a time by something else on this PC (a device scanner,
    # it seems), and one unlucky start must not leave the tab unavailable.
    for attempt in range(4):
        try:
            if chopper.connect():
                return
        except Exception:
            return                            # the controller carries its own error
        if "in use" not in (chopper.error or ""):
            return
        time.sleep(0.75)


def _chopper_safe_stop(chopper) -> None:
    """Stop the blade, then release the serial port. Never raises, bounded.

    STOPPED IS THE SAFE STATE, by the same reasoning as the generator's outputs
    off (_rigol_safe_stop): the shutdown path finalizes recordings first, so no
    measurement is lost, and a spinning blade left with no process watching it
    is a hazard on a rig that is often unattended — the user guide warns of skin
    abrasion. It is also the only coherent state left: the generator's safe stop
    has just switched CH2 off, so a chopper locked to it has lost its reference.
    The settings (frequency, phase, reference mode) are the operator's and stay
    on the chopper, so a restart only needs the blade started again.

    Bounded by the driver's 1 s reply timeout: the "shut down" button must not
    hang on a chopper that has been unplugged.
    """
    if chopper is None:
        return
    try:
        if chopper.connected:
            chopper.stop()
    except Exception:
        pass                                  # unplugged, or already stopped
    try:
        chopper.close()
    except Exception:
        pass


def _kcube_app(spec: str, *, is_operator=None):
    """The KPA101 K-Cube app and its :class:`kpa101.Cubes`, or a stub saying why not.

    ``spec`` is the --kcube value: "auto" (every KPA101 on USB, found by its
    USB descriptor when the panel starts), "sim", serials separated by commas
    ("69254645,69254669"), or "off". ``is_operator`` is the Experiment tab's
    operator-key check: opening a cube's lock and every write need the key,
    as the laser card's enable does. Same never-sink contract as _chopper_app,
    and building the cubes opens nothing.
    """
    if spec == "off":
        return _unavailable_app("Thorlabs KPA101 K-Cubes", "disabled with --kcube off"), None
    try:
        from kpa101 import Cubes
        from kpa101.webapp import create_app as create_kcube
        cubes = Cubes(spec)
        return create_kcube(cubes, manage_lifecycle=False, is_operator=is_operator), cubes
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Thorlabs KPA101 K-Cubes", f"{type(exc).__name__}: {exc}"), None


def _kcube_connect(cubes) -> None:
    """Open every K-Cube. READS ONLY, never raises.

    Connecting reads each cube's identity, settings and a first reading and
    changes nothing on it: a KPA101 runs its alignment loop by itself, and a
    panel coming up is not an instruction to touch it. A cube held by Kinesis
    or unplugged shows on its card as not connected, with the reason.
    """
    if cubes is None:
        return
    try:
        cubes.connect_all()
    except Exception as exc:
        print(f"[kcube] connecting failed: {exc}", flush=True)


def _kcube_release(cubes) -> None:
    """Release every K-Cube's USB handle, and nothing else. Never raises.

    The opposite of the chopper's safe stop, on purpose: a KPA101 runs its loop
    standalone, so the safe state is the one it is in. Stopping or switching it
    to monitor would drop the beam alignment the experiment is using, for no
    better reason than the panel exiting.
    """
    if cubes is None:
        return
    try:
        cubes.close()
    except Exception:
        pass


def _mdt_port(spec: str) -> str:
    """The MDT693A's COM port for --tiptilt: a named port, or "auto" -> the port
    of its FTDI adapter (MDT_FTDI_SERIAL), found by USB descriptor without
    opening any port. "" when it is not plugged in."""
    if spec.upper().startswith(("COM", "ASRL")):
        return spec
    try:
        from mc2000b.ports import _windows_records
        for rec in _windows_records():
            ids = (rec.get("parent_id", "") + "|" + rec.get("instance_id", "")).upper()
            if MDT_FTDI_SERIAL in ids and rec.get("port"):
                return rec["port"]
    except Exception:
        pass
    return ""


def _tiptilt_app(spec: str, wfg_session=None, kcubes=None):
    """The /tiptilt app, its :class:`tiptilt.TipTilt` and the X/Y DG822's session.

    ``spec`` is the --tiptilt value: "auto" (the MDT693A by its USB adapter, and
    the DG822 TIPTILT_GEN_SERIAL), a COM port, "sim" (a simulated MDT693A and
    DG822), or "off". Z is the DG1022Z's CH2 (``wfg_session``) and the QPD is
    K-Cube 69254645 (``kcubes``); either may be absent, and the page says so.
    Building it opens nothing.
    """
    from . import tiptilt
    if spec == "off":
        return tiptilt.create_app(None, reason="disabled with --tiptilt off"), None, None
    try:
        from mdt693a import MDT693A
        from rigol_dg822.webapp import DG822Session
        if spec == "sim":
            mdt = MDT693A(simulate=True)
            # NB the DG822 simulator is ONE shared instrument: with --rigol sim
            # as well, these X/Y are the simulated nebulizer's CH1/CH2. Use
            # --rigol off beside --tiptilt sim (the real boxes are separate).
            xy = DG822Session(simulate=True)
        else:
            mdt = MDT693A(_mdt_port(spec))
            if not mdt.port:
                mdt.error = (f"the MDT693A's USB adapter ({MDT_FTDI_SERIAL}) is not plugged in; "
                             f"or name its port with --tiptilt COMx")
            xy = DG822Session(_visa_for_serial(TIPTILT_GEN_SERIAL))
        qpd = tiptilt.QPD_SERIAL
        if spec == "sim" and kcubes is not None and getattr(kcubes, "simulated", False) and kcubes.cubes:
            qpd = next(iter(kcubes.cubes.values())).serial   # the simulator's serials differ
        tt = tiptilt.TipTilt(mdt, xy, wfg_session, kcubes, qpd_serial=qpd)
        if mdt.sim is not None:
            mdt.sim.ext_fn = tiptilt.sim_inputs(tt)
        # The generator's own page is mounted separately at /rigol2 (Lucas,
        # 11-17: a bare front panel per instrument). Its power-on 5 Vpp 1 kHz
        # sine is replaced by DC 0 V on connect (_tiptilt_connect).
        return tiptilt.create_app(tt), tt, xy
    except Exception as exc:                  # never sink the panel
        return tiptilt.create_app(None, reason=f"{type(exc).__name__}: {exc}"), None, None


def _laserpower_app(spec: str, wfg_app=None, wfg_session=None):
    """The /laserpower app, its :class:`laserpower.LaserPower` and the waveplate's KDC101.

    ``spec`` is the --waveplate value: "auto" (KDC101 27006288 if USB shows it,
    else the only KDC101 there, else 27006288 anyway: connecting then says why
    it failed, and retries), a serial, "sim" or "off". The laser half is the
    DG1022Z's laser view (``wfg_app.state.laser``) and works without a cube.
    Building it opens nothing; connecting (_laserpower_connect) only reads.
    """
    from . import laserpower

    def laser_state():
        lv = getattr(getattr(wfg_app, "state", None), "laser", None)
        if lv is None:
            return {"available": False, "reason": "no DG1022Z laser view in this panel (--wfg off?)"}
        if wfg_session is not None and not getattr(wfg_session, "ok", False):
            return {"available": False,
                    "reason": getattr(wfg_session, "error", "") or "the DG1022Z is not connected"}
        return lv.state()

    cube, reason = None, ""
    if spec == "off":
        reason = "disabled with --waveplate off"
    else:
        try:
            from kdc101 import KDC101, SimKDC101, auto_serial
            if spec == "sim":
                cube = KDC101(sim=SimKDC101(serial="27000001", speed=3.0), settle_s=0)
            elif spec == "auto":
                cube = KDC101(auto_serial(prefer=laserpower.WAVEPLATE_SERIAL) or laserpower.WAVEPLATE_SERIAL)
            else:
                cube = KDC101(spec)
        except Exception as exc:              # never sink the panel
            reason = f"{type(exc).__name__}: {exc}"
    lp = laserpower.LaserPower(cube, laser_state, reason=reason)
    try:
        from kdc101.webapp import create_app as create_kdc
        wp_app = create_kdc(cube, reason=reason, title="KDC101 waveplate")
    except Exception as exc:                  # never sink the panel
        wp_app = _unavailable_app("KDC101 waveplate", f"{type(exc).__name__}: {exc}")
    return laserpower.create_app(lp, wp_app), lp, cube


def _laserpower_connect(cube) -> None:
    """Open the waveplate's K-Cube and start polling it. Reads only; never raises."""
    if cube is None:
        return
    try:
        cube.start()
        if cube.error:
            print(f"[waveplate] {cube.error}", flush=True)
    except Exception as exc:
        print(f"[waveplate] start failed: {exc}", flush=True)


def _laserpower_release(cube) -> None:
    """Let the K-Cube go. The waveplate is not stopped or moved: a turn in
    progress finishes on the cube, which runs its own profile."""
    if cube is None:
        return
    try:
        cube.stop()
    except Exception:
        pass


def _lens_app(spec: str):
    """The /lens app and its :class:`lens.Lens`.

    ``spec`` is the --lens value: "auto" (the only Arduino Mega 2560 on USB,
    found by its USB ID), a COM port, "sim" (the firmware simulated), or "off".
    Building it opens nothing; connecting (_lens_connect) opens the port
    WITHOUT resetting the board and moves nothing.
    """
    from . import lens
    if spec == "off":
        return lens.create_app(None, reason="disabled with --lens off"), None
    try:
        from a4988 import LensZ, SimBoard
        link = LensZ(sim=SimBoard()) if spec == "sim" else LensZ(spec)
        lz = lens.Lens(link)
        return lens.create_app(lz), lz
    except Exception as exc:                  # never sink the panel
        return lens.create_app(None, reason=f"{type(exc).__name__}: {exc}"), None


def _lens_connect(lz) -> None:
    """Open the Mega's port (DTR low: no reset, the homing is kept) and poll. Never raises."""
    if lz is None:
        return
    try:
        lz.start()
        if lz.error:
            print(f"[lens] {lz.error}", flush=True)
    except Exception as exc:
        print(f"[lens] start failed: {exc}", flush=True)


def _lens_release(lz) -> None:
    """Let the Mega's port go. The stage is not stopped: a move in progress
    finishes on the board, against its own limit switches."""
    if lz is None:
        return
    try:
        lz.stop()
    except Exception:
        pass


def _rga_app(spec: str, slow_link=None, person=None):
    """The /rga app and its :class:`srsrga.RGA`, or a stub saying why not.

    ``spec`` is the --rga value: "auto" (ask ID? on the USB serial ports that are
    not FTDI or Arduino: COM10 on the rig), "sim", a COM port, or "off". The
    pressure interlock (Lucas 2026-12-20) reads vac_ghs, PTR90 #1 on the RGA's
    manifold, through ``slow_link``, the panel's one link to slow control: with
    no link, or a stale or frozen one, the filament, a degas and the multiplier
    are refused. ``person(request)`` names the signed-in person behind a request,
    the only one who may override. Constructing opens nothing.
    """
    if spec == "off":
        return _unavailable_app("SRS RGA200", "disabled with --rga off"), None
    try:
        from srsrga.controller import RGA, pressure_from_slow_snapshot
        from srsrga.webapp import create_app as create_rga

        def vac_ghs():
            if slow_link is None:
                return pressure_from_slow_snapshot(
                    {"ok": False, "states": {}, "error": "this panel has no slow-control link"})
            return pressure_from_slow_snapshot(slow_link.snapshot())
        rga = RGA("sim" if spec == "sim" else spec, pressure=vac_ghs)
        return create_rga(rga, manage_lifecycle=False, person=person), rga
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("SRS RGA200", f"{type(exc).__name__}: {exc}"), None


def _rga_person(box: dict):
    """``person(request)`` for the RGA's interlock override: the signed-in person
    AccountMiddleware names in X-Xsphere-Person (it strips any the client sent),
    looked up in the accounts. None without accounts (--instrument off)."""
    def person(request):
        accounts = box.get("accounts")
        pid = request.headers.get("x-xsphere-person")
        if accounts is None or not pid:
            return None
        try:
            a = accounts.get(pid)
        except Exception:
            return None
        return {"id": a["id"], "name": a["name"]} if a else None
    return person


def _rga_connect(rga) -> None:
    """Open the RGA. READS ONLY (ID?, the parameters, STATUS and the error bytes
    it flags), never raises. RGASoft holding COM10 leaves it unconnected with the
    reason on its page, until Connect there."""
    if rga is None:
        return
    try:
        if not rga.connect():
            print(f"[rga] not connected: {rga.error}", flush=True)
    except Exception as exc:
        print(f"[rga] connect failed: {exc}", flush=True)


def _rga_safe_stop(rga) -> None:
    """Stop the RGA's activity (a scan in flight is aborted on the head), MR0,
    release the port. The filament and the multiplier are LEFT AS THEY ARE: an
    RGA is kept on for stability and its own filament protection guards it.
    Never raises."""
    if rga is None:
        return
    try:
        rga.close()
    except Exception:
        pass


def _piezo_app(tt, spec: str):
    """The MDT693A's bare front panel at /piezo (shares the tip-tilt's MDT693A)."""
    try:
        from mdt693a.webapp import create_app as create_mdt
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Piezo MDT693A", f"{type(exc).__name__}: {exc}")
    if tt is None:
        return create_mdt(None, reason=("disabled with --tiptilt off" if spec == "off"
                                        else "the tip-tilt could not be built; see its tab"))
    return create_mdt(tt.mdt)


def _rigol2_app(xy_session, spec: str):
    """The second DG822's own front panel at /rigol2 (X/Y of the tip-tilt).

    The same session the tip-tilt drives, so both see the same instrument.
    """
    if xy_session is None:
        return _unavailable_app("Rigol DG822 #2", "disabled with --tiptilt off" if spec == "off"
                                else "the tip-tilt could not be built; see its tab")
    try:
        from rigol_dg822.webapp import create_app as create_rigol
        return create_rigol(xy_session, manage_lifecycle=False)
    except Exception as exc:                  # never sink the panel
        return _unavailable_app("Rigol DG822 #2", f"{type(exc).__name__}: {exc}")


def _awgnoise_app(wfg_app, wfg_session, tt, xy_session, *, real: bool):
    """The /awgnoise app and its :class:`awgnoise.AwgNoise`. Never raises.

    It opens nothing: it borrows the DG1022Z session (/wfg) and the X/Y DG822's
    (/rigol2), so every write goes through the lock and checks those already
    hold, and the tip-tilt for the MDT693A's DC levels (the piezo windows).
    """
    from . import awgnoise
    try:
        laser_view = getattr(getattr(wfg_app, "state", None), "laser", None)
        awg = awgnoise.AwgNoise(wfg_session, xy_session, tt, laser_view,
                                record_dir=awgnoise.data_dir() if real else None)
        return awgnoise.create_app(awg), awg
    except Exception as exc:                  # never sink the panel
        return awgnoise.create_app(None, reason=f"{type(exc).__name__}: {exc}"), None


def _gasnet_app(rig_of, slow: str, runs_dir: str, slow_link=None, person=None):
    """The /gasnet app (xsphere_daq/gasnet/web.py). Never raises.

    It reads the register matrix through the experiment surface's rig
    (``rig_of()``, late-bound like the other subsystems' gates). What a person
    sets for the parts nobody reads (hand valves, needles, a sealed bottle's
    contents) is kept on the data drive for the real rig, and beside the runs
    for a sim or test panel, so a test never changes what the rig's page and
    the AI's forecasts believe. It writes to the rig, through ``slow_link``, only
    for a signed-in person (``person(request)``, the panel's accounts): the
    LN2 dewar scale's tare, and the actuators on the drawing (solenoids,
    pneumatics, turbos, heaters; Lucas 12-21), each checked on the gas model
    first. Not covered by the controls lock, and not a tool the AI has.
    """
    try:
        from .gasnet import web as gasweb

        def registers():
            rig = rig_of()
            if rig is None:
                raise RuntimeError("this panel has no experiment surface, so no registers")
            return rig.registers(None)

        if slow in ("off", "sim"):
            hand = os.path.join(runs_dir, "gasnet", "hand_states.json") if runs_dir else None
        else:
            hand = gasweb.default_hand_path()
        return gasweb.create_app(registers, hand, slow_link=slow_link, person=person)
    except Exception as exc:                  # never sink the panel
        from fastapi import FastAPI
        from fastapi.responses import JSONResponse
        broken = FastAPI(title="Gas handling (not running)")
        reason = f"the gas page could not start: {type(exc).__name__}: {exc}"

        @broken.get("/{path:path}")
        def _why(path: str):
            return JSONResponse({"detail": reason}, status_code=503)
        return broken


def _thermal_app(rig_of):
    """The /thermal app (xsphere_daq/thermal/web.py). Never raises.

    The cryostat's thermal model on its CAD: it reads the register matrix
    through the experiment surface's rig (``rig_of()``, late-bound like
    /gasnet) and keeps a model beside the rig, driven by the measured heater
    watts and tree. It writes nothing to the rig itself: the page's setpoint
    and XV3 controls post to /slow/api/set, which the Instrument gate keeps for
    signed-in people.
    """
    try:
        from .thermal import web as thermweb

        def registers():
            rig = rig_of()
            if rig is None:
                raise RuntimeError("this panel has no experiment surface, so no registers")
            return rig.registers(None)

        return thermweb.create_app(registers)
    except Exception as exc:                  # never sink the panel
        from fastapi import FastAPI
        from fastapi.responses import JSONResponse
        broken = FastAPI(title="Thermal (not running)")
        reason = f"the thermal page could not start: {type(exc).__name__}: {exc}"

        @broken.get("/{path:path}")
        def _why(path: str):
            return JSONResponse({"detail": reason}, status_code=503)
        return broken


def _trap_app():
    """The /trap app (xsphere_daq/trapmodel/web.py): the trap's dipole model. Never raises.

    Pure calculation, nothing read from or written to the rig. It builds its
    field map from the 1,940 dipoles on one thread in the background (2-3 s with
    numba, about a minute without), so the first question may wait for that.
    """
    try:
        from .trapmodel import web as trapweb
        return trapweb.create_app()
    except Exception as exc:                  # never sink the panel
        from fastapi import FastAPI
        from fastapi.responses import JSONResponse
        broken = FastAPI(title="Trap model (not running)")
        reason = f"the trap model could not start: {type(exc).__name__}: {exc}"

        @broken.get("/{path:path}")
        def _why(path: str):
            return JSONResponse({"detail": reason}, status_code=503)
        return broken


def _optics_app(wfg_app, lpower, tt, kcubes, chopper_ctrl, lens_ctl):
    """The /optics app (xsphere_daq/optics/web.py). Never raises.

    The laser table drawn from its netlist: what the laser, waveplate, mirror and
    QPDs read, against what the optics model expects, and a Demo of the model.
    It asks the instruments' own objects for the state their pages show, and has
    no way to move or set anything.
    """
    try:
        from .laserpower import data_dir
        from .optics import web as optweb

        def of(obj, what):
            def read():
                if obj is None:
                    return {"error": f"no {what} in this panel"}
                return obj.state()
            return read

        def laser():
            lp = getattr(getattr(wfg_app, "state", None), "laser", None)
            return lp.state() if lp is not None else {"error": "no laser control in this panel"}

        return optweb.create_app({
            "laser": laser, "waveplate": of(getattr(lpower, "cube", None), "waveplate"),
            "tiptilt": of(tt, "tip-tilt mirror"), "kcubes": of(kcubes, "K-Cubes"),
            "chopper": of(chopper_ctrl, "chopper"), "lens": of(lens_ctl, "lens stage")}, log_folder=data_dir)
    except Exception as exc:                  # never sink the panel
        from fastapi import FastAPI
        from fastapi.responses import JSONResponse
        broken = FastAPI(title="Optics (not running)")
        reason = f"the optics page could not start: {type(exc).__name__}: {exc}"

        @broken.get("/{path:path}")
        def _why(path: str):
            return JSONResponse({"detail": reason}, status_code=503)
        return broken


def _tiptilt_connect(tt, xy_session) -> None:
    """Open the X/Y generator and the MDT693A. Never raises.

    The piezo does not move: the MDT693A's DC levels stay as they are, and so
    does any generator output that is ON. A channel that is OFF is set to DC
    0 V (still off): its power-on setting is a 5 Vpp 1 kHz sine, 37.5 Vpp on
    the piezo the moment anyone switches it on from the DG822 #2 tab.
    """
    if xy_session is not None:
        from rigol_dg822.webapp import start as rigol_start
        rigol_start(xy_session)
        if getattr(xy_session, "ok", False):
            for n in (1, 2):
                try:
                    if not xy_session.read_channel(n).get("output"):
                        xy_session.apply(n, {"waveform": "dc", "offset": 0.0})
                except Exception as exc:
                    print(f"[tiptilt] could not set DG822 #2 CH{n} to DC 0 V: {exc}", flush=True)
    if tt is not None:
        try:
            tt.start()
        except Exception as exc:
            print(f"[tiptilt] start failed: {exc}", flush=True)


def _tiptilt_safe_stop(tt, xy_session) -> None:
    """Modulation off on every axis, then release. Never raises.

    Outputs off is the safe state here: each modulation input goes to 0 V and
    each piezo sits at the DC level the MDT693A keeps. Runs before the DG1022Z
    is released, because Z is that generator's CH2.
    """
    if tt is not None:
        try:
            tt.stop()
        except Exception:
            pass
    if xy_session is not None:
        from rigol_dg822.webapp import stop as rigol_stop
        rigol_stop(xy_session)                # outputs off, then release


def load_roster(path: str):
    """The camera tokens saved in ``path``, or None when there is no file yet.

    None and [] mean different things: no file means the panel has never
    changed its roster, so the command line seeds it; an empty list means the
    operator removed every camera, and a restart must not bring them back.
    """
    if not path or not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    tokens = doc.get("cameras") if isinstance(doc, dict) else None
    if not isinstance(tokens, list) or not all(isinstance(t, str) for t in tokens):
        raise ValueError(f'{path}: expected {{"cameras": ["zelux:32943", ...]}}')
    return tokens


def save_roster(path: str, tokens) -> None:
    """Write the roster atomically: a crash mid-write must not leave half a file,
    which the next start would have to reject or, worse, half-believe."""
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"cameras": list(tokens),
                   "saved": datetime.now().isoformat(timespec="seconds"),
                   "note": "written by the panel when a camera is added or removed "
                           "on the dashboard; delete this file to go back to the "
                           "cameras named in launch_daq.bat"},
                  f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def roster_tokens(camera_names, roster: str = "") -> list:
    """The cameras to bring up: the roster file's, else the command line's.

    The command line only seeds a roster file that does not exist yet. Never
    raises over the file — the panel's own bookkeeping must not keep the rig
    from starting — but says so loudly, since the cameras that come up may then
    include some the operator removed.
    """
    if not roster:
        return list(camera_names)
    try:
        saved = load_roster(roster)
    except Exception as exc:
        print(f"!! {roster} is unreadable ({exc}); using the command-line "
              f"cameras instead. The next add or remove rewrites it.", flush=True)
        return list(camera_names)
    if saved is None:
        return list(camera_names)
    print(f"cameras: {len(saved)} from {roster} (the panel's own list, kept as "
          f"the dashboard adds and removes them; delete it to use the command "
          f"line's again)", flush=True)
    return saved


def _camera_busy(exp_app, name: str):
    """Why ``name`` cannot be removed right now, or None.

    A burst, a watch and every step of a run list hold rig.action_lock while
    they drive the cameras that play their roles (bench.py, runs.py). Pulling
    one of those cameras out mid-capture loses that capture's data, so it waits
    until the capture is over. A camera no role points at is never in a
    capture, and a camera that plays a role can be removed between captures.
    """
    rig = getattr(getattr(exp_app, "state", None), "rig", None)
    if rig is None or not rig.action_lock.locked():
        return None
    for r in rig.roles:
        if r.get("camera") == name:
            return (f"'{name}' is the {r.get('role')} camera of a capture that is "
                    f"running now; remove it once that has finished")
    return None


def _camera_role(exp_app, name: str) -> str:
    """The experiment role a camera plays (closeup, wide, ...), or ''.

    For the archive's frames.csv and the timelapse-all folder names. Read live,
    so a --roles override counts.
    """
    rig = getattr(getattr(exp_app, "state", None), "rig", None)
    for r in (getattr(rig, "roles", None) or []):
        if r.get("camera") == name:
            return str(r.get("role") or "")
    return ""


def _archive_start(cam_app) -> None:
    """Start the dock's always-on camera archive. Never raises."""
    arch = getattr(cam_app.state, "archive", None)
    if arch is None:
        return
    try:
        arch.start()
        print(f"camera archive: {arch.root} (every camera at {arch.config['rate_hz']:g} Hz"
              f"{'' if arch.config['enabled'] else ', switched off'})", flush=True)
    except Exception as exc:
        print(f"!! camera archive did not start: {exc}", flush=True)


def _archive_stop(cam_app) -> None:
    arch = getattr(cam_app.state, "archive", None)
    if arch is None:
        return
    try:
        arch.stop()
    except Exception:
        pass


def _chopper_wiring() -> dict:
    """The chopper's cabling: experiment.json's "chopper" block, else the defaults.

    A block that cannot be right (the reference on the nebulizer's channel) is
    reported loudly and the defaults used: the panel must still start, and the
    defaults are the cabling as it actually is (chopper_link's docstring).
    """
    from . import chopper_link
    try:
        from .rig import load_config
        return chopper_link.wiring(load_config())
    except Exception as exc:
        print(f"!! chopper wiring in experiment.json ignored ({exc}); using CH2 -> EXT REF "
              f"IN and REF OUT -> scope E", flush=True)
        return chopper_link.wiring(None)


def _instrument_folder(spec: str, slow: str, runs_dir: str):
    """Where Instrument On/Off keeps its accounts and state, or None (off)."""
    spec = (spec or "off").strip()
    if spec == "off":
        return None
    if spec != "auto":
        return os.path.abspath(spec)
    if slow in ("sim", "off"):
        # A simulated or test panel never touches the rig's accounts.
        return os.path.join(runs_dir or os.path.join(_REPO, "runs-sim"), "instrument")
    from .instrument import default_folder
    return default_folder()


def _instrument(folder: str, slow: str, runs_dir: str, exp_app, controls, slow_link):
    """Build Instrument On/Off and its app, and hook it into the bench."""
    from . import accounts as accountsmod
    from . import instrument as instrumentmod
    real = slow not in ("sim", "off")
    accounts = accountsmod.Accounts(folder)
    log_dir = instrumentmod.data_dir() if real else os.path.join(folder, "log")
    inst = instrumentmod.Instrument(
        folder, accounts, log_dir=log_dir,
        slow_groups_source=instrumentmod.pi_groups if real else None,
        slow_view_source=instrumentmod.pi_view if real else None)
    st = getattr(exp_app, "state", None)
    bench = getattr(st, "bench", None)
    rig = getattr(st, "rig", None)
    if bench is not None:
        def gate():
            ok, why = inst.ai_may("nebulizer")
            by = (inst.state().get("by") or {}).get("name", "") if ok else ""
            return ok, why, by
        bench.instrument_gate = gate
    if rig is not None:
        inst.conditions = rig.conditions
    runner = getattr(st, "runner", None)
    if runner is not None:
        def handover_gate():
            if inst.on:
                return True, ""
            return False, "the instrument is OFF (a person approves the run list instead)"
        runner.handover_gate = handover_gate

    def extra() -> dict:
        out = {"controls": controls.state()}
        if bench is not None:
            a = bench.arming()
            out["nebulized"] = {"bursts": a.get("bursts"), "used_s": a.get("used_s"),
                                "budget_s": a.get("budget_s")}
        out["slow_ai"] = _slow_ai_summary(slow_link)
        last = getattr(inst, "last_ai", None)
        if last:
            out["last_ai"] = (time.strftime("%Y-%m-%d %H:%M", time.localtime(last["t"]))
                              + " " + last["path"])
        return out
    inst.report_extra = extra
    is_key = getattr(st, "is_key", None) or (lambda k: False)
    app = instrumentmod.create_app(inst, accounts, is_key)
    print(f"[instrument] accounts and state in {folder}; "
          f"{'ON' if inst.on else 'OFF'}, {accounts.count()} account(s)", flush=True)
    return inst, accounts, app


def _slow_ai_summary(link) -> str:
    """One line on the Pi's AI control service, from the slow-control snapshot."""
    if link is None:
        return "no slow-control link"
    try:
        snap = link.snapshot()
        raw = (snap.get("raw") or {}).get("xsphere/status/ai_control") or {}
        p = raw.get("payload") or {}
        if not p:
            return "no status from the AI control service"
        arms = p.get("arms") or {}
        armed = [g for g, a in arms.items() if (a or {}).get("armed")]
        line = "armed: " + (", ".join(armed) if armed else "nothing")
        inst = p.get("instrument")
        if isinstance(inst, dict):
            line += f"; sees the instrument {'ON' if inst.get('on') else 'OFF'}"
        la = p.get("last_action") or {}
        if la.get("utc"):
            line += f"; last action {la.get('utc')} {la.get('tool', '')}: {la.get('detail', '')}"
        return line[:400]
    except Exception as exc:
        return f"could not read it: {exc}"


def create_panel(sessions: dict, rigol: str = "auto", scope: str = "auto",
                 slow: str = "off", runs_dir: str = "", roles: str = "",
                 roster_file: str = "", chopper: str = "off",
                 laser: str = "off", wfg: str = "off", kcube: str = "off",
                 tiptilt: str = "off", waveplate: str = "off", lens: str = "off",
                 instrument: str = "off", rga: str = "off"):
    """Build the top-level FastAPI panel: shell at / + subsystems mounted under it.

    ``instrument``: Instrument On/Off with accounts (instrument.py): "auto"
    keeps the accounts and state in ~/.xsphere (a --slow sim panel beside its
    runs instead), a folder path keeps them there, "off" leaves it out, and
    the AI's access is then the older AI-access arm. Defaults to "off" here so
    a panel built in a test keeps the old rules; the command line says "auto".

    ``slow`` defaults to "off" here, unlike the instruments: "auto" reaches
    across the network to another system, so a panel built in a test or a
    script must ask for it. The command line (serve/main) defaults to "auto".

    ``chopper`` defaults to "off" for a different reason: a serial port has one
    owner, and "auto" would take the REAL MC2000B on COM9 — in a test whose
    lifespan runs, that means opening it and stopping its blade on teardown,
    under a live experiment. The command line defaults to "auto".

    ``kcube`` defaults to "off" for the same reason: "auto" would take the real
    KPA101s, whose USB handles are exclusive, from whoever holds them. So do
    ``tiptilt`` and ``waveplate`` (the real MDT693A, and KDC101 27006288), and
    ``lens`` (the real Mega on COM4).

    ``roster_file``: where to save the camera roster each time the dashboard
    adds or removes one (see load_roster). Empty: changes last until restart.
    """
    from contextlib import asynccontextmanager

    from fastapi import FastAPI, HTTPException
    from fastapi.responses import FileResponse, RedirectResponse

    # exp_app is built below; the guard looks it up when a removal is asked
    # for, by which time it exists.
    cam_app = webapp.create_app(
        sessions, manage_lifecycle=False,
        remove_guard=lambda name: _camera_busy(exp_app, name),
        on_roster_change=(lambda tokens: save_roster(roster_file, tokens))
                         if roster_file else None,
        role_of=lambda name: _camera_role(exp_app, name))
    ana_app = _analysis_app()
    rig_app, rig_session = _rigol_app(rigol)
    scope_app, scope_ctrl = _scope_app(scope)
    # The laser's AI gate is the SAME arm as the nebulizer's: the operator's one
    # "AI access" button on the dashboard. Both look it up through exp_app,
    # which is built further down, so both are late-bound — the same trick the
    # chopper's `busy` uses a few lines below.
    def _exp_state(name):
        return getattr(getattr(exp_app, "state", None), name, None)

    def _laser_is_operator(key: str) -> bool:
        check = _exp_state("is_operator")
        # No experiment surface means no key to check against, so nobody is the
        # operator and the laser is operator-only: refuse rather than open up.
        return bool(check and check(key))

    # Instrument On/Off (instrument.py) is built further down too; the laser's
    # gate reads it from this box once it exists.
    inst_box: dict = {}

    def _laser_ai_gate():
        inst = inst_box.get("instrument")
        if inst is not None:
            return inst.ai_may("laser")
        bench = _exp_state("bench")
        if bench is None:
            return False, ("this panel has no experiment surface, so there is no "
                           "AI access to arm; the laser is operator-only here")
        try:
            arming = bench.arming()
        except Exception as exc:
            return False, f"could not read AI access: {exc}"
        if not arming.get("armed"):
            return False, ("the laser is not available to the AI: AI access is "
                           "off. The operator's one AI access button on the "
                           "dashboard arms the nebulizer and the laser together.")
        return True, ""

    wfg_app, wfg_session = _wfg_app(wfg)
    laser_app, laser_session, laser = _laser_app(
        laser, ai_gate=_laser_ai_gate, is_operator=_laser_is_operator)

    # The chopper's cables (chopper_link): CH2 drives its EXT REF IN, so CH2 is
    # reserved to 0-5 V whenever the generator is here — with or without the
    # chopper subsystem, because the cable is there either way.
    from . import chopper_link
    wiring = _chopper_wiring()
    ref_ch = wiring["ext_ref_rigol_channel"]
    chopper_link.protect_ext_ref(rig_session, ref_ch)
    # exp_app is built below; the check looks it up when a write is asked for.
    busy = lambda: chopper_link.generator_busy(            # noqa: E731
        getattr(getattr(exp_app, "state", None), "rig", None), rig_session,
        wiring["nebulizer_channel"])
    reference = (chopper_link.RigolReference(rig_session, ref_ch, busy=busy)
                 if rig_session is not None else None)
    # Only simulators are cabled in software; real ones by the BNC.
    external = (chopper_link.sim_external(rig_session, ref_ch)
                if chopper == "sim" and rig_session is not None and rig_session.sim else None)
    chopper_app, chopper_ctrl = _chopper_app(chopper, reference=reference, external=external)
    clink = chopper_link.ChopperLink(chopper_ctrl, rig_session, wiring_=wiring, busy=busy)
    # The KPA101 K-Cubes: opening a cube's lock and writing to it take the
    # operator key, the laser card's rule (no AI path to re-tuning a loop).
    kcube_app, kcubes = _kcube_app(kcube, is_operator=_laser_is_operator)
    # The tip-tilt mirror: MDT693A DC levels, DG822 CH1/CH2 on X/Y, the DG1022Z's
    # CH2 on Z, and K-Cube 69254645 on its pickoff QPD.
    tiptilt_app, tt, tt_xy = _tiptilt_app(tiptilt, wfg_session, kcubes)
    # ...and the instruments under it, each with its own bare front panel.
    piezo_app = _piezo_app(tt, tiptilt)
    rigol2_app = _rigol2_app(tt_xy, tiptilt)
    # The laser's power, both knobs: the DG1022Z laser current (green + IR) and
    # the IR waveplate on KDC101 27006288 (IR only).
    laserpower_app, lpower, wp_cube = _laserpower_app(waveplate, wfg_app, wfg_session)
    # The lens Z stage: steppers on the Mega, mm from the MIN switch. Its card
    # is on the Tip-tilt tab; its API is /lens.
    lens_app, lens_ctl = _lens_app(lens)
    # Band-limited noise for both AWGs, through the sessions above (one owner
    # per instrument). Records go to the data drive only when a real generator
    # is in the panel, so a sim panel's uploads never land among the rig's.
    awgnoise_app, awg = _awgnoise_app(wfg_app, wfg_session, tt, tt_xy,
                                      real=(wfg not in ("sim", "off")
                                            or tiptilt not in ("sim", "off")))
    daq = getattr(scope_ctrl, "daq", None)
    if chopper_ctrl is not None and daq is not None and hasattr(daq, "extra_modules"):
        # Every DAQ file then carries the chopper's state as a "Chopper" module;
        # the snapshot is the link's, so the acquisition thread does no serial I/O.
        daq.extra_modules = clink.daq_modules

    slow_link = _slow_link(slow)
    slow_app = _slow_app(slow_link)
    inst_folder = _instrument_folder(instrument, slow, runs_dir)
    # A signed-in browser's stand-in for the operator key (AccountMiddleware):
    # random per process, never served, never written anywhere.
    import secrets as _secrets
    session_secret = _secrets.token_urlsafe(32) if inst_folder else None
    exp_app, exp_start, exp_stop = _experiment_app(
        sessions, rig_session, slow_link,
        # A simulated cryostat keeps its runs apart, so test runs never land in
        # the real run history the operator and the AI read from.
        runs_dir or os.path.join(_REPO, "runs-sim" if slow == "sim" else "runs"), roles,
        # ...and its own operator key, so a panel started for testing can never
        # load, create or reveal the one that unlocks the rig.
        key_file=os.path.join(_REPO, "runs-sim", "operator.key") if slow == "sim" else None,
        chopper=clink, session_secret=session_secret)

    # The gas handling on its P&ID: reads the registers through exp_app's rig.
    # The dewar scale's tare is a person's: the accounts are made further down, so
    # the lookup is late-bound through gas_box (as the RGA's override).
    gas_box: dict = {}
    gas_app = _gasnet_app(lambda: _exp_state("rig"), slow, runs_dir, slow_link=slow_link,
                          person=_rga_person(gas_box))
    # The cryostat's thermal model on its CAD: reads the same registers.
    thermal_app = _thermal_app(lambda: _exp_state("rig"))
    # The magnetic trap's dipole model: pure calculation, for people and the bench AI.
    trap_app = _trap_app()
    # The laser table: its netlist, what it reads and what the light should do.
    optics_app = _optics_app(wfg_app, lpower, tt, kcubes, chopper_ctrl, lens_ctl)

    # The controls lock (controls.py): one holder at a time, the AI or the
    # operator. The operator is whoever has the key (experiment.py) or the
    # cookie derived from it. A sim or test panel keeps its lock state beside
    # its runs, never in the rig's D:\xsphere-data\controls.
    from . import controls as controlsmod
    if slow not in ("off", "sim"):
        ctl_dir = controlsmod.data_dir()
    else:
        ctl_dir = os.path.join(runs_dir, "controls") if runs_dir else None
    controls = controlsmod.Controls(is_operator=_exp_state("is_operator"),
                                    token=_exp_state("controls_token") or "",
                                    log_dir=ctl_dir)
    if _exp_state("bench") is not None:
        _exp_state("bench").controls_gate = controls.ai_gate
    controls_app = controlsmod.create_app(controls)

    # Instrument On/Off: accounts, the AI's tick boxes, status emails, the
    # signed grant slow control reads (instrument.py, Lucas 2026-12-20).
    inst = accounts = inst_app = None
    if inst_folder:
        inst, accounts, inst_app = _instrument(inst_folder, slow, runs_dir, exp_app,
                                               controls, slow_link)
        inst_box["instrument"] = inst
        gas_box["accounts"] = accounts

    # The SRS RGA200 (srs-rga): its interlock reads vac_ghs through the slow link
    # above; an override names the signed-in person (accounts, when Instrument
    # On/Off is here). ``rga`` defaults to "off" like the other serial
    # instruments: "auto" would take the real head on COM10.
    rga_app, rga_ctl = _rga_app(rga, slow_link, _rga_person({"accounts": accounts}))

    # Record all: every camera and the scope into <day>\<base>\<N> (acquire.py).
    from . import acquire

    def _acq_conditions():
        rig = _exp_state("rig")
        return rig.conditions() if rig is not None else {"error": "no experiment surface"}

    def _acq_laser():
        lp = getattr(getattr(wfg_app, "state", None), "laser", None)
        return lp.state() if lp is not None else {"error": "no laser view"}

    acquirer = acquire.Acquirer(
        getattr(cam_app.state, "all_cameras", None), sessions,
        scope_ctrl if getattr(scope_ctrl, "daq", None) is not None else None,
        conditions=_acq_conditions, laser=_acq_laser,
        tiptilt=tt.snapshot if tt is not None else None,
        waveplate=lpower.snapshot,
        lens=lens_ctl.snapshot if lens_ctl is not None else None,
        awg=awg.snapshot if awg is not None else None)
    acq_app = acquire.create_app(acquirer)

    @asynccontextmanager
    async def lifespan(app):
        controls.start()                      # the controls lock's idle clock
        if inst is not None:
            inst.start()                      # the 12-hourly status emails
        webapp.start_all(sessions)            # bring the rig up
        # Every camera at 1 Hz onto D:, for as long as the panel runs.
        _archive_start(cam_app)
        _rigol_connect(rig_session)
        _wfg_connect(wfg_app, wfg_session)    # DG1022Z: CH1 taken over at 0 V
        _laser_connect(laser_session, laser)  # MOD IN up at -10 V before anything
        _scope_connect(scope_ctrl, scope)
        _chopper_connect(chopper_ctrl)
        clink.start()                         # chopper snapshot + CH2 watch
        _kcube_connect(kcubes)                # KPA101s: reads only
        _tiptilt_connect(tt, tt_xy)           # MDT693A + X/Y DG822: reads only
        _laserpower_connect(wp_cube)          # KDC101 waveplate: reads only
        _lens_connect(lens_ctl)               # the lens Mega: no reset, nothing moves
        _rga_connect(rga_ctl)                 # the RGA200: reads only
        exp_start()                           # conditions history + run executor
        # The dashboard cards' last-hour record of slow-control readings.
        getattr(slow_app.state, "start", lambda: None)()
        # The thermal model kept beside the rig (/thermal): one read every 5 s.
        getattr(thermal_app.state, "start", lambda: None)()
        try:
            yield
        finally:
            # A run list in progress is aborted before anything else goes: its
            # executor switches the nebulizer off as it stops, and must not be
            # left driving instruments that are being torn down under it.
            exp_stop()
            # A named acquisition still recording: its manifest says the panel
            # ended it (the camera files and the scope are finalized below).
            acquirer.close()
            getattr(slow_app.state, "stop", lambda: None)()
            getattr(thermal_app.state, "stop", lambda: None)()
            # Outputs off first: it is the only step here that clears a physical
            # hazard, so it must not queue behind another subsystem's teardown.
            _rigol_safe_stop(rig_session)
            # The laser is the other kind of hazard and gets the opposite
            # treatment: ramped dark, then released with its output still
            # driving, because a stopped output is the front-panel current.
            _laser_safe_stop(laser_session, laser)
            # The tip-tilt: modulation off on X, Y and Z (each piezo stays at
            # its DC level), BEFORE the DG1022Z goes, since Z is its CH2.
            _tiptilt_safe_stop(tt, tt_xy)
            # The DG1022Z the same way: its laser channel is parked dark with
            # the output still driving, the other channel switched off.
            _wfg_safe_stop(wfg_app, wfg_session)
            # Then the scope: releasing the ps4000a handle cleanly is what keeps
            # the next run from meeting a device held by a zombie thread.
            _scope_safe_stop(scope_ctrl)
            # Then the chopper, after the outputs: its stop is bounded but slow
            # (a serial exchange and the firmware's deaf window), and it must not
            # delay outputs-off. Its link thread first, so nothing reads the
            # chopper or CH2 while they are being let go.
            clink.stop(timeout=2.0)
            _chopper_safe_stop(chopper_ctrl)
            # The K-Cubes are only let go: each keeps running its loop as it is.
            _kcube_release(kcubes)
            # The waveplate's K-Cube too: never stopped or moved on the way out.
            _laserpower_release(wp_cube)
            # The lens Mega is only let go too: a move in progress finishes.
            _lens_release(lens_ctl)
            # The RGA: its activity stopped and MR0 sent, then the port let go;
            # the filament is left as it is (the head protects it).
            _rga_safe_stop(rga_ctl)
            # Starlette does not run a mounted sub-app's lifespan, so the
            # panel runs droplab's cleanup itself (releases open video files).
            for hook in getattr(ana_app.state, "shutdown_hooks", []):
                try:
                    hook()
                except Exception:
                    pass
            _archive_stop(cam_app)            # writes what is queued, before the cameras go
            webapp.stop_all(sessions)
            controls.stop()
            if inst is not None:
                inst.stop()

    app = FastAPI(lifespan=lifespan, title="xsphere-daq fast control")

    # Read from disk per request and edited constantly, so never let a browser
    # cache them: a stale shell.css/js silently reverts fixes and costs an hour
    # of debugging something that is already correct on disk. Matches the dock's
    # own policy (camera_dock/webapp.py `_page`).
    def _page(path: str):
        return FileResponse(path, headers={"Cache-Control": "no-cache"})

    @app.get("/")
    def shell():
        return _page(os.path.join(_STATIC, "shell.html"))

    # The dashboard (every camera and the generator on one screen) is a page in
    # static/, served by static_file below like the shell's own assets. That is
    # deliberate: it is read from disk per request, so it reaches a panel that
    # was started before it existed — and restarting this panel switches the
    # generator outputs off, which is not a price to pay for a new page. These
    # are just memorable aliases for it.
    @app.get("/dashboard")
    def dashboard():
        return RedirectResponse(url="static/dashboard.html")

    @app.get("/dashboard/")
    def dashboard_slash():
        return RedirectResponse(url="../static/dashboard.html")

    @app.get("/static/{fname}")
    def static_file(fname: str):
        path = os.path.join(_STATIC, os.path.basename(fname))
        if not os.path.isfile(path):
            raise HTTPException(404)
        return _page(path)

    @app.get("/streamports")
    def stream_ports():
        """The extra ports that serve this same app (see serve()), for camera
        streams viewed from another machine; [] when there are none."""
        return {"ports": list(getattr(app.state, "stream_ports", []))}

    @app.get("/favicon.ico")
    def favicon():
        path = os.path.join(_DOCK_STATIC, "xsphere.ico")
        if not os.path.isfile(path):
            raise HTTPException(404)
        return FileResponse(path)

    @app.post("/shutdown")
    def shutdown():
        """Bring the rig down gracefully: finalize recordings, then exit.

        Ctrl+C is deliberately an instant kill that discards a running recording
        (camera_dock.webapp._stop_locked), so this is the path that actually
        writes the files. It returns immediately and does the work on a
        background thread — encoding a long recording can take minutes, and the
        browser must not sit on an open request for it.

        NOTE: like every other mutating endpoint here, this is unauthenticated.
        With --host 0.0.0.0 anyone who can reach the port can stop the rig
        (and the stream ports, which serve this same app: see serve()).
        """
        server = getattr(app.state, "server", None)
        if server is None:                    # imported/mounted, not run by serve()
            raise HTTPException(501, "no server to shut down")
        if getattr(app.state, "shutting_down", False):
            return {"shutting_down": True, "finalizing": []}
        app.state.shutting_down = True
        recording = [n for n, s in list(sessions.items()) if s.rec_state == "recording"]

        def run():
            try:
                webapp.finalize_recordings(sessions)
            finally:
                server.should_exit = True     # uvicorn then runs lifespan shutdown
        threading.Thread(target=run, name="shutdown", daemon=True).start()
        return {"shutting_down": True, "finalizing": recording}

    app.mount("/cameras", cam_app)
    app.mount("/analysis", ana_app)
    app.mount("/rigol", rig_app)
    app.mount("/scope", scope_app)
    app.mount("/experiment", exp_app)
    app.mount("/slow", slow_app)
    app.mount("/chopper", chopper_app)
    # The laser app mounts the second generator's own DG822 page beneath itself
    # at /laser/generator, so one rail entry carries both pages.
    app.mount("/laser", laser_app)
    app.mount("/wfg", wfg_app)
    app.mount("/kcube", kcube_app)
    app.mount("/acquire", acq_app)
    app.mount("/tiptilt", tiptilt_app)
    app.mount("/piezo", piezo_app)
    app.mount("/rigol2", rigol2_app)
    app.mount("/laserpower", laserpower_app)
    app.mount("/lens", lens_app)
    app.mount("/awgnoise", awgnoise_app)
    app.mount("/controls", controls_app)
    app.mount("/gasnet", gas_app)
    app.mount("/thermal", thermal_app)
    app.mount("/trap", trap_app)
    app.mount("/optics", optics_app)
    app.mount("/rga", rga_app)
    # Every covered write passes the lock first; reads and streams go straight by.
    app.add_middleware(controlsmod.ControlsMiddleware, controls=controls)
    if inst is not None:
        from . import instrument as instrumentmod
        app.mount("/instrument", inst_app)
        # Added after the lock, so it runs before it: a signed-in browser is
        # made the operator first (AccountMiddleware, outermost), then an AI
        # write needs Instrument On and its tick box, then the controls lock.
        app.add_middleware(instrumentmod.InstrumentMiddleware, instrument=inst,
                           who=controls.who, controls_cookie=controlsmod.COOKIE)
        app.add_middleware(instrumentmod.AccountMiddleware, accounts=accounts,
                           secret=session_secret)
    app.state.instrument = inst
    app.state.controls = controls
    app.state.acquirer = acquirer
    app.state.laserpower = lpower
    app.state.tiptilt = tt
    app.state.lens = lens_ctl
    app.state.awgnoise = awg
    app.state.chopper_link = clink
    app.state.kcubes = kcubes
    app.state.rga = rga_ctl
    return app


STREAM_PORTS_AUTO = 8     # extra ports under 'auto': one per camera, with room


def _is_loopback(host: str) -> bool:
    import ipaddress
    if host.strip().lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host.strip("[]")).is_loopback
    except ValueError:
        return False


def stream_port_list(spec: str, host: str, port: int) -> list:
    """Which extra ports serve the panel for camera streams.

    A browser keeps at most six connections per host AND port, and every MJPEG
    camera stream holds one for as long as it runs: six cameras starve every
    poll and page load behind them (2026-11-18, "the web app is quite slow").
    On the rig PC the pages give each stream a <camera>.localhost name instead;
    from another machine they spread the streams over these ports.

    'auto' gives port+1 .. port+8 when the panel listens beyond this PC (a
    --host other than loopback; nobody else could reach them otherwise), 'off'
    none, and 'A-B' that range. Another panel's port is never in it: sim
    panels listen on 127.0.0.1, where 'auto' adds none.
    """
    spec = (spec or "auto").strip().lower()
    if spec in ("off", "none", "0", ""):
        return []
    if spec == "auto":
        if _is_loopback(host):
            return []
        return list(range(port + 1, port + 1 + STREAM_PORTS_AUTO))
    try:
        lo, dash, hi = spec.partition("-")
        lo = int(lo)
        hi = int(hi) if dash else lo
    except ValueError:
        raise SystemExit(f"--stream-ports: '{spec}' is not auto, off or a range "
                         "like 8001-8008") from None
    if not (0 < lo <= hi < 65536) or hi - lo > 63:
        raise SystemExit(f"--stream-ports: {spec} is not a usable range")
    return [p for p in range(lo, hi + 1) if p != port]


def _listen_socket(host: str, port: int):
    """A bound socket for uvicorn, as asyncio would bind it: no SO_REUSEADDR on
    Windows, where it would let a second panel quietly share the port."""
    import socket
    family, kind, proto, _, addr = socket.getaddrinfo(
        host, port, type=socket.SOCK_STREAM)[0]
    sock = socket.socket(family, kind, proto)
    try:
        if os.name != "nt":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(addr)
    except OSError:
        sock.close()
        raise
    return sock


def serve(camera_names, host: str = "127.0.0.1", port: int = 8000,
          rigol: str = "auto", scope: str = "auto", slow: str = "auto",
          roles: str = "", roster: str = "", chopper: str = "auto",
          laser: str = "off", wfg: str = "off", kcube: str = "auto",
          tiptilt: str = "auto", stream_ports: str = "auto", waveplate: str = "auto",
          lens: str = "auto", instrument: str = "auto", rga: str = "auto") -> None:
    import uvicorn
    extra_ports = stream_port_list(stream_ports, host, port)
    if roster:
        roster = os.path.abspath(roster)
    tokens = roster_tokens(camera_names, roster)
    sessions = {}
    for tok in tokens:
        key = webapp.token_key(tok)           # URL-safe /cameras/cam/{key}
        if key in sessions:
            raise SystemExit(f"duplicate camera '{tok}' — each must be distinct")
        sessions[key] = webapp.CameraSession(key, webapp.make_camera(tok), token=tok)
    # timeout_graceful_shutdown is load-bearing, not tuning: uvicorn drains open
    # connections BEFORE running lifespan shutdown, and an MJPEG stream only ends
    # when its camera goes away — which is what lifespan shutdown does. Without a
    # bound, Ctrl+C with a browser watching hangs forever and the only way out
    # (a second Ctrl+C) force-exits, skipping camera teardown entirely.
    #
    # Built as a Server rather than uvicorn.run() so POST /shutdown can ask it to
    # exit (server.should_exit) — os.kill(SIGINT) is not reliable on Windows.
    app = create_panel(sessions, rigol=rigol, scope=scope, slow=slow, roles=roles,
                       roster_file=roster, chopper=chopper, laser=laser,
                       wfg=wfg, kcube=kcube, tiptilt=tiptilt, waveplate=waveplate,
                       lens=lens, instrument=instrument, rga=rga)
    config = uvicorn.Config(app, host=host, port=port, timeout_graceful_shutdown=5)
    server = uvicorn.Server(config)
    app.state.server = server
    if not extra_ports:
        app.state.stream_ports = []
        server.run()
        return
    # One server, one app, one lifespan, several listening sockets: the extra
    # ports are the same panel, there only to give camera streams connection
    # pools of their own (stream_port_list). A busy extra port is skipped; a
    # busy main port is fatal, as before.
    try:
        sockets = [_listen_socket(host, port)]
    except OSError as exc:
        raise SystemExit(f"cannot listen on {host}:{port}: {exc}") from None
    bound = []
    for p in extra_ports:
        try:
            sockets.append(_listen_socket(host, p))
            bound.append(p)
        except OSError as exc:
            print(f"[panel] stream port {p} not used: {exc}", flush=True)
    app.state.stream_ports = bound
    print(f"[panel] listening on http://{host}:{port}"
          + (f"; camera streams also on ports {bound[0]}-{bound[-1]}" if bound else ""),
          flush=True)
    server.run(sockets=sockets)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Launch the xsphere-daq fast-control panel.")
    parser.add_argument("cameras", nargs="*",
                        help="cameras to bring up: a driver token, or "
                             "token:SERIAL for a specific unit (e.g. zelux, "
                             "zelux:12345, ids:4103060588, sim). Unknown or "
                             "paused tokens still "
                             "appear in the panel, marked unavailable. With "
                             "--roster, only the seed for a roster file that "
                             "does not exist yet.")
    parser.add_argument("--roster", default="", metavar="FILE",
                        help="keep the camera roster in FILE: cameras added or "
                             "removed on the dashboard are saved there, and a "
                             "restart brings up FILE's cameras instead of the "
                             "command line's. Without it, dashboard changes "
                             "last until the panel restarts.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--rigol", default="auto", metavar="SPEC",
                        help="which DG822 signal generator the /rigol page "
                             "opens with: a VISA resource string (e.g. "
                             "USB0::0x1AB1::0x0643::DG8A00::INSTR), 'sim' for "
                             "the simulated instrument, 'auto' to discover one "
                             "on startup (default), or 'off' to leave the "
                             "subsystem out. A generator that does not answer "
                             "still gets a tab, marked unavailable. NOTE: the "
                             "panel switches both outputs OFF when it shuts "
                             "down.")
    parser.add_argument("--scope", default="auto", metavar="SPEC",
                        help="which PicoScope 4824A the /scope page opens "
                             "with: a unit serial, 'sim' for the simulated "
                             "scope, 'auto' to open the first one found "
                             "(default), or 'off' to leave the subsystem out. "
                             "A scope that does not answer still gets a tab, "
                             "marked unavailable.")
    parser.add_argument("--chopper", default="auto", metavar="SPEC",
                        help="which Thorlabs MC2000B optical chopper the /chopper "
                             "page opens with: a COM port (e.g. COM9), 'sim' for "
                             "the simulated chopper (driven by the simulated "
                             "generator's CH2 when --rigol sim), 'auto' to take "
                             "the one chopper on the USB bus, found by its USB "
                             "descriptor (default), or 'off'. A chopper that "
                             "does not answer still gets a tab, marked "
                             "unavailable. Whatever this says, generator CH2 is "
                             "reserved to 0-5 V into High-Z: it is cabled to the "
                             "chopper's EXT REF IN. NOTE: the panel stops the "
                             "blade when it shuts down.")
    parser.add_argument("--laser", default="off", metavar="SPEC",
                        help="which DG822 drives the Mephisto laser's MOD IN "
                             "('Current Laser Diode', +/-10 V at 0.1 A/V): a "
                             "serial (default target DG8A253704064), a full "
                             "VISA resource, 'sim', 'auto' for that serial, or "
                             "'off' (default). Defaults to 'off' because this "
                             "generator commands pump-diode current and must "
                             "be asked for deliberately. CAUTION: with the "
                             "laser's front-panel dial at 1.000 A, MOD IN at "
                             "0 V is 1.0 A -- so an output that STOPS turns the "
                             "laser ON. The panel therefore parks this channel "
                             "at -10 V and leaves its output DRIVING at "
                             "shutdown, the opposite of --rigol. The laser's "
                             "own OFF button and interlock remain the real off.")
    parser.add_argument("--wfg", default="off", metavar="SPEC",
                        help="the Rigol DG1022Z at /wfg: arbitrary waveforms "
                             "(DC, sine, Dirac combs with Monte-Carlo phases, "
                             "band-limited noise) and the laser-power card's "
                             "amps. A serial (default DG1ZA262302976), a VISA "
                             "resource, 'sim', 'auto' for that serial, or "
                             "'off' (default). Its CH1 is the laser's current "
                             "modulation input when cabled -- the panel takes "
                             "that channel over at 0 V, which disturbs "
                             "nothing, and parks it at -10 V with the output "
                             "STILL DRIVING at shutdown, because an output "
                             "that stops is the front-panel current.")
    parser.add_argument("--kcube", default="auto", metavar="SPEC",
                        help="which Thorlabs KPA101 K-Cubes (beam position "
                             "aligners, one per quadrant diode) the /kcube page "
                             "shows: 'auto' for every KPA101 on USB, found by "
                             "its USB descriptor (default), 'sim' for two "
                             "simulated cubes, serials separated by commas "
                             "(e.g. 69254645,69254669), or 'off'. Connecting "
                             "only READS; shutting down only releases the "
                             "cubes, which keep running their loops. A cube "
                             "open in Kinesis shows as in use: its USB handle "
                             "is exclusive.")
    parser.add_argument("--tiptilt", default="auto", metavar="SPEC",
                        help="the tip-tilt mirror at /tiptilt: the MDT693A piezo "
                             "controller's DC levels over its serial port, DG822 "
                             f"{TIPTILT_GEN_SERIAL} CH1/CH2 on its X/Y modulation "
                             "inputs, the DG1022Z's CH2 on Z (needs --wfg), and "
                             "K-Cube 69254645 as the pickoff QPD. 'auto' finds "
                             "the MDT693A by its USB adapter (default), a COM "
                             "port names it, 'sim' simulates the MDT693A and "
                             "the DG822, 'off' leaves it out. Coming up only "
                             "READS; shutting down switches the X/Y/Z "
                             "modulation off, so each piezo stays at its DC level.")
    parser.add_argument("--waveplate", default="auto", metavar="SPEC",
                        help="the IR waveplate on the Laser power tab (/laserpower): "
                             "a PRM1-Z8 rotation mount on a KDC101 K-Cube. 'auto' "
                             "(default) takes KDC101 27006288 (or the only KDC101 on "
                             "USB), a serial names one, 'sim' simulates it, 'off' "
                             "leaves it out. Connecting only READS; nothing turns "
                             "the waveplate except a command (never on connect, "
                             "reconnect or shutdown). A cube open in Kinesis shows "
                             "as in use.")
    parser.add_argument("--lens", default="auto", metavar="SPEC",
                        help="the lens Z stage (steppers on an Arduino Mega running "
                             "lens_z; controls on the Tip-tilt tab, API at /lens). "
                             "'auto' (default) finds the Mega by its USB ID, a COM "
                             "port names it, 'sim' simulates the firmware, 'off' "
                             "leaves it out. Connecting never resets the board and "
                             "moves nothing; shutting down only releases the port.")
    parser.add_argument("--rga", default="auto", metavar="SPEC",
                        help="the SRS RGA200 residual gas analyzer at /rga: 'auto' "
                             "(default) asks ID? on the USB serial ports that are "
                             "not FTDI or Arduino (COM10 on the rig), a COM port "
                             "names it, 'sim' simulates the head, 'off' leaves it "
                             "out. Connecting only READS; the page's Release button "
                             "hands the port to RGASoft. The filament, degas and "
                             "multiplier are interlocked on vac_ghs (slow control). "
                             "Shutting down stops a scan and releases the port; the "
                             "filament is left as it is.")
    parser.add_argument("--slow", default="auto", metavar="SPEC",
                        help="the slow-control web app the Experiment tab reads "
                             "conditions from (pressure, cube temperatures, "
                             "gradients): 'auto' for http://xbox-pi:8088 "
                             "(default), a URL, 'sim' for a simulated "
                             "cryostat, or 'off'. An APPROVED run list may "
                             "set the setpoints listed in experiment.json, "
                             "within its limits; the dashboard's slow-control "
                             "cards (LN2 and pneumatic valves, chamber turbo, "
                             "zone setpoint / PV) write through it too, behind "
                             "the Pi's own locks.")
    parser.add_argument("--roles", default="", metavar="ROLE=CAM,...",
                        help="point experiment roles at other cameras than "
                             "experiment.json says, e.g. "
                             "'wide=sim,scatter=sim-2' for a simulated panel.")
    parser.add_argument("--stream-ports", default="auto", metavar="SPEC",
                        help="extra ports serving the same panel, so a browser "
                             "on another machine can give each camera stream "
                             "its own connections (a browser allows six per "
                             "host and port; six streams would block the rest "
                             "of the page). 'auto' (default): --port+1 to "
                             "--port+8 when --host is not loopback, none "
                             "otherwise; 'off'; or a range such as 8001-8008.")
    parser.add_argument("--instrument", default="auto", metavar="SPEC",
                        help="Instrument On/Off with accounts (the AI's tick boxes, "
                             "12-hourly status emails): 'auto' (default) keeps "
                             "accounts and state in ~/.xsphere (a --slow sim panel: "
                             "beside its runs), a folder keeps them there, 'off' "
                             "uses the older AI-access arm instead.")
    args = parser.parse_args()
    serve(args.cameras, host=args.host, port=args.port, rigol=args.rigol,
          scope=args.scope, slow=args.slow, roles=args.roles, roster=args.roster,
          chopper=args.chopper, laser=args.laser, wfg=args.wfg, kcube=args.kcube,
          tiptilt=args.tiptilt, stream_ports=args.stream_ports, waveplate=args.waveplate,
          lens=args.lens, instrument=args.instrument, rga=args.rga)


if __name__ == "__main__":
    main()
