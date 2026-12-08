@echo off
REM Larawan: make the memory pictures once (no graphics card needed; about 30-90 s each on a laptop).
REM Makes the pictures in chunks of 5 with a short rest; closing the window between chunks loses nothing.
REM First run downloads the picture model (~5 GB). "larawan.bat --limit 5" makes just the next 5.
cd /d "%~dp0\..\.."
set PY=python
where py >nul 2>&1 && set PY=py
%PY% tools\larawan\generate.py %*
start "" "Larawan\index.html"
pause
