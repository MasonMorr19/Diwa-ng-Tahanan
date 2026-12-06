#!/bin/sh
# Diwa ng Tahanan: rebuild the data from the vault, then open the browser app.
cd "$(dirname "$0")" && python3 build_data.py || exit 1
if command -v open >/dev/null; then open web/index.html; else xdg-open web/index.html; fi
