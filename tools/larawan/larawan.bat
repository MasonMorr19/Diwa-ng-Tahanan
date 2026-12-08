@echo off
REM Larawan: make the memory pictures once (no graphics card needed; about 30-90 s each on a laptop).
REM First run downloads the picture model (~2.5 GB) and torch. Try "larawan.bat --limit 3" first.
cd /d "%~dp0\..\.."
set PY=python
where py >nul 2>&1 && set PY=py
%PY% tools\larawan\generate.py %*
start "" "Larawan\index.html"
pause
