@echo off
REM Diwa ng Tahanan: rebuild the data from the vault, then open the browser app.
cd /d "%~dp0"
set PY=python
where py >nul 2>&1 && set PY=py
%PY% build_data.py
if errorlevel 1 (echo. & echo Could not run Python. Install it from python.org, then try again. & pause & exit /b 1)
start "" "web\index.html"
