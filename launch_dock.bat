@echo off
REM ===================================================================
REM  Launch the xsphere-daq camera dock (fast-control web app).
REM  Double-click this (or the "Camera Dock" desktop shortcut) to start.
REM  Edit the CAMERAS line below to change which cameras the dock opens.
REM  Open http://localhost:8000/ in a browser. Press Ctrl+C to stop.
REM ===================================================================
title xsphere-daq camera dock
cd /d "%~dp0"

set "CAMERAS=basler zelux hayear"
set "PORT=8000"

REM --- find a Python with the project's dependencies (conda base) ---
set "PY="
where python >nul 2>&1 && set "PY=python"
if not defined PY if exist "%USERPROFILE%\anaconda3\python.exe" set "PY=%USERPROFILE%\anaconda3\python.exe"
if not defined PY if exist "%LOCALAPPDATA%\anaconda3\python.exe" set "PY=%LOCALAPPDATA%\anaconda3\python.exe"
if not defined PY (
  echo Could not find Python. Install/activate the environment ^(conda base^) first.
  pause
  exit /b 1
)

echo Launching camera dock: %CAMERAS%
echo Open http://localhost:%PORT%/    ^(Ctrl+C in this window to stop^)
echo.

REM --- open the dashboard in the default browser once the server is up ---
start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep 6; Start-Process 'http://localhost:%PORT%/'"

REM --- run the panel in the foreground (this window shows its log) ---
"%PY%" -m xsphere_daq.panel %CAMERAS% --host 0.0.0.0 --port %PORT%

echo.
echo Camera dock stopped. Press any key to close this window.
pause >nul
