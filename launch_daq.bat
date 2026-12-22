@echo off
REM ===================================================================
REM  Launch xsphere-daq — the fast-control system for the experiment.
REM  Double-click this (or the "xSphere DAQ" desktop shortcut) to start.
REM
REM  This starts the DAQ panel, which contains every fast-control
REM  subsystem in one window: the camera dock (live streams, exposure,
REM  recording, timelapse, presets, calibration), droplet analysis,
REM  the Rigol DG822 signal generator (per-channel waveform, frequency,
REM  amplitude, arbitrary waveforms, output on/off), and the PicoScope
REM  4824A oscilloscope (channel ranges, live min/max trace, streaming
REM  capture to disk).
REM  The left rail lists: Home, one entry per camera as it connects,
REM  Analysis, Rigol DG822 and PicoScope 4824A. Any pane can be popped
REM  out into its own window.
REM
REM  The RIGOL line below picks which generator the panel opens with:
REM    auto   discover one on the USB bus at startup (what we use)
REM    sim    the simulated instrument -- no hardware, for practice
REM    off    leave the generator out entirely
REM    or paste a VISA resource string to pin one exact instrument.
REM  If no generator answers, the tab still appears and says so; nothing
REM  else in the panel is affected.
REM
REM  The SCOPE line picks which oscilloscope the panel opens with:
REM    auto   open the first 4824A found at startup (what we use)
REM    sim    the simulated scope -- no hardware, for practice
REM    off    leave the scope out entirely
REM    or put a unit serial to pin one exact scope.
REM  Same contract as the generator: no scope, or no PicoSDK installed,
REM  leaves a tab that explains itself and nothing else is affected.
REM
REM  IMPORTANT: shutting the panel down switches the NEBULIZER generator's
REM  outputs OFF. That is deliberate -- an output left driving the
REM  experiment with no software watching it is a hazard, and nothing
REM  would be left running to turn it off. Frequency, amplitude and
REM  waveform are kept, so a restart only needs the output switched back
REM  on. Do not close the panel while a measurement is driving.
REM
REM  THE LASER GENERATOR IS THE EXCEPTION, AND IT MATTERS. The second
REM  DG822 (LASER below) drives the Mephisto's MOD IN at 0.1 A/V, which
REM  ADDS to the laser's front-panel dial. With the dial at 1.000 A,
REM  0 V on MOD IN is 1.0 A -- so an output that STOPS turns the laser
REM  ON at half power. Shutdown therefore ramps that channel to -10 V
REM  (laser dark) and LEAVES ITS OUTPUT DRIVING. Expect that generator
REM  to be still outputting after the panel exits: that is the laser
REM  being held off, not something left running by mistake.
REM  The laser's own OFF button and its interlock remain the real off.
REM  LASER below is "auto" (that generator's own serial). Set it to
REM  "off" to leave the laser subsystem out entirely.
REM
REM  Edit the CAMERAS line below to change which cameras come up: a
REM  driver token per camera (zelux, ids, sim, or token:SERIAL; "ids" is
REM  the IDS uEye / Thorlabs DCx driver). Unknown or paused tokens still
REM  appear in the panel, marked unavailable.
REM  With several identical cameras attached, ALWAYS name the serial --
REM  a bare "zelux" token is refused rather than binding an arbitrary
REM  one. Serials on this rig: Zelux 32943, 29559, 35969, 39311; DCx
REM  4103060588, 4103060615. The two DCx are USB 2: on one shared hub they starve each
REM  other at full frame, so give each its own port on the PC.
REM  (This list becomes a first-run seed once cameras can be added from
REM  the panel itself; you won't need to edit this file after that.)
REM
REM  A browser opens on http://localhost:8000/ once the panel is up.
REM
REM  TO STOP: use the "shut down" button in the panel. That finishes any
REM  recording (encodes the file) before releasing the cameras.
REM  Ctrl+C in this window is an INSTANT kill: it always comes down
REM  promptly, but a recording in progress is DISCARDED, not saved.
REM  Use the button for the scope's sake too: the shutdown path releases
REM  the PicoScope driver cleanly, and a process killed mid-transfer can
REM  leave the device held until it is physically unplugged.
REM ===================================================================
title xsphere-daq fast control
cd /d "%~dp0"

set "CAMERAS=zelux:32943 zelux:29559 zelux:35969 zelux:39311 ids:4103060588 ids:4103060615"
set "RIGOL=auto"
set "SCOPE=auto"
set "LASER=auto"
set "WFG=auto"
set "PORT=8000"

REM --- find a Python with the project's dependencies ---
REM  conda base first: it is the one with the camera SDKs installed, and a
REM  bare "python" on PATH is usually a different, dependency-free install.
set "PY="
if exist "%USERPROFILE%\anaconda3\python.exe" set "PY=%USERPROFILE%\anaconda3\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\anaconda3\python.exe" set "PY=%LOCALAPPDATA%\anaconda3\python.exe"
if not defined PY where python >nul 2>&1 && set "PY=python"
if not defined PY (
  echo.
  echo   Could not find Python. Install/activate the environment ^(conda base^) first.
  echo.
  pause
  exit /b 1
)

REM --- refuse to start a second copy: the cameras are single-owner ---
REM  A Zelux is a per-process SDK singleton, so a second panel would show
REM  the camera as unavailable and the operator would blame the hardware.
powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue) { exit 1 } else { exit 0 }"
if errorlevel 1 (
  echo.
  echo   Port %PORT% is already in use — xsphere-daq looks like it is already running.
  echo   Opening the existing panel instead. Close the other window first if you
  echo   really meant to restart it.
  echo.
  start "" "http://localhost:%PORT%/"
  pause
  exit /b 1
)

echo Launching xsphere-daq fast control
echo   cameras : %CAMERAS%
echo   rigol   : %RIGOL%
echo   scope   : %SCOPE%
echo   laser   : %LASER%
echo   wfg     : %WFG%  ^(DG1022Z: waveforms and the laser card^)
echo   panel   : http://localhost:%PORT%/
echo.
echo   Stop it with the panel's "shut down" button ^(finishes any recording^).
echo   Ctrl+C here is an instant kill and DISCARDS a recording in progress.
echo   Either way the generator outputs are switched OFF on the way out.
echo.

REM --- open the dashboard once the panel actually answers (not a fixed sleep) ---
start "" powershell -NoProfile -WindowStyle Hidden -Command "for ($i=0; $i -lt 90; $i++) { try { if ((Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost:%PORT%/' -TimeoutSec 2).StatusCode -eq 200) { Start-Process 'http://localhost:%PORT%/'; break } } catch { Start-Sleep -Milliseconds 500 } }"

REM --- run the panel in the foreground (this window shows its log) ---
"%PY%" -m xsphere_daq.panel %CAMERAS% --host 0.0.0.0 --port %PORT% --rigol %RIGOL% --scope %SCOPE% --laser %LASER% --wfg %WFG%

echo.
echo xsphere-daq stopped. Press any key to close this window.
pause >nul
