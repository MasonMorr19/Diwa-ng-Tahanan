@echo off
REM Pronunciation coach: Whisper listens to you in Tinig, on this computer only (nothing is sent away).
REM Leave this window open while you practise. More accurate but slower: coach.bat --model medium
cd /d "%~dp0"
set PY=python
where py >nul 2>&1 && set PY=py
%PY% -m pip install --quiet faster-whisper
%PY% tools\coach.py %*
pause
