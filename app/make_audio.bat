@echo off
REM Record every word, sentence and syllable in a real Filipino voice (Microsoft neural, free).
REM Needs the internet while it runs; afterwards the app speaks offline.  Male voice: make_audio.bat --voice angelo
cd /d "%~dp0"
set PY=python
where py >nul 2>&1 && set PY=py
%PY% -m pip install --quiet edge-tts
%PY% tools\make_audio.py %*
%PY% build_data.py --quiet
echo.
echo Finished. Open run_browser.bat and press any speaker button.
pause
