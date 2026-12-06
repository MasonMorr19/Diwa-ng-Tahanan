@echo off
REM Diwa ng Tahanan: open the Streamlit app (installs Streamlit the first time).
cd /d "%~dp0"
set PY=python
where py >nul 2>&1 && set PY=py
%PY% -m streamlit --version >nul 2>&1 || %PY% -m pip install -r requirements.txt
%PY% -m streamlit run streamlit_app.py
pause
