#!/bin/sh
cd "$(dirname "$0")"
python3 -m pip install --quiet edge-tts
python3 tools/make_audio.py "$@"
python3 build_data.py --quiet
