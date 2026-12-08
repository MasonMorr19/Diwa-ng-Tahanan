@echo off
REM Ear contest: the same 12 Tagalog lines in every voice, shuffled with no names. Pick the best by ear.
REM First run downloads the voices (Piper ~60 MB, MMS + torch ~1 GB). Add --whisper for the robot listen-back check.
cd /d "%~dp0"
set PY=python
where py >nul 2>&1 && set PY=py
%PY% tools\voice_test.py %*
start "" "voice_test\voices.html"
pause
