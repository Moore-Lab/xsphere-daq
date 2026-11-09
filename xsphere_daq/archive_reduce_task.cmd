@echo off
rem Scheduled task "xsphere archive reduce" (every 14 days at 03:30): thin the always-on camera archive
rem to one frame per 100 s for days older than 14 days. See xsphere_daq\archive_reduce.py (2026-11-08).
rem Runs from the repo so "-m xsphere_daq..." imports; output goes to <root>\camera\archive\reduce_task.log.
setlocal
set "ROOT=D:\xsphere-data"
set "ARCH=%ROOT%\camera\archive"
set "LOG=%ARCH%\reduce_task.log"
set "PY=C:\Users\xbox\anaconda3\python.exe"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0.." || exit /b 3
if not exist "%ARCH%\" mkdir "%ARCH%" || exit /b 3
>>"%LOG%" echo ==== %DATE% %TIME% archive_reduce start (%CD%)
"%PY%" -m xsphere_daq.archive_reduce --root "%ROOT%" >>"%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
>>"%LOG%" echo ==== %DATE% %TIME% archive_reduce exit %RC%
exit /b %RC%
