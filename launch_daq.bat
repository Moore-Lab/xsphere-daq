@echo off
REM ===================================================================
REM  Launch xsphere-daq — the fast-control system for the experiment.
REM  Double-click this (or the "xSphere DAQ" desktop shortcut) to start.
REM
REM  This starts the DAQ panel, which contains every fast-control
REM  subsystem in one window: the camera dock (live streams, exposure,
REM  recording, timelapse, presets, calibration) and droplet analysis.
REM  Tabs across the top: Home, one tab per camera as it connects, and
REM  Analysis. Any tab can be popped out into its own window.
REM
REM  Edit the CAMERAS line below to change which cameras come up: a
REM  driver token per camera (zelux, sim, or token:SERIAL). Unknown or
REM  paused tokens still appear in the panel, marked unavailable.
REM  With several identical cameras attached, ALWAYS name the serial --
REM  a bare "zelux" token is refused rather than binding an arbitrary
REM  one. Serials on this rig: 32943, 29559, 35969.
REM  (This list becomes a first-run seed once cameras can be added from
REM  the panel itself; you won't need to edit this file after that.)
REM
REM  A browser opens on http://localhost:8000/ once the panel is up.
REM
REM  TO STOP: use the "shut down" button in the panel. That finishes any
REM  recording (encodes the file) before releasing the cameras.
REM  Ctrl+C in this window is an INSTANT kill: it always comes down
REM  promptly, but a recording in progress is DISCARDED, not saved.
REM ===================================================================
title xsphere-daq fast control
cd /d "%~dp0"

set "CAMERAS=zelux:32943 zelux:29559 zelux:35969"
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
echo   panel   : http://localhost:%PORT%/
echo.
echo   Stop it with the panel's "shut down" button ^(finishes any recording^).
echo   Ctrl+C here is an instant kill and DISCARDS a recording in progress.
echo.

REM --- open the dashboard once the panel actually answers (not a fixed sleep) ---
start "" powershell -NoProfile -WindowStyle Hidden -Command "for ($i=0; $i -lt 90; $i++) { try { if ((Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost:%PORT%/' -TimeoutSec 2).StatusCode -eq 200) { Start-Process 'http://localhost:%PORT%/'; break } } catch { Start-Sleep -Milliseconds 500 } }"

REM --- run the panel in the foreground (this window shows its log) ---
"%PY%" -m xsphere_daq.panel %CAMERAS% --host 0.0.0.0 --port %PORT%

echo.
echo xsphere-daq stopped. Press any key to close this window.
pause >nul
