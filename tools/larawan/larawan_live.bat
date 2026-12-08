@echo off
REM Larawan live: open the picture gallery and make any missing picture on the spot (about a minute each).
REM Keep this window open while you use it; close it to stop.
cd /d "%~dp0\..\.."
set PY=python
where py >nul 2>&1 && set PY=py
%PY% tools\larawan\serve.py %*
pause
