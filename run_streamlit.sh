#!/bin/sh
# Diwa ng Tahanan: open the Streamlit app (installs Streamlit the first time).
cd "$(dirname "$0")"
python3 -m streamlit --version >/dev/null 2>&1 || python3 -m pip install -r requirements.txt
python3 -m streamlit run streamlit_app.py
