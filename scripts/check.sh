#!/usr/bin/env bash
set -euo pipefail
python3 -m shorts doctor
python3 -m unittest discover -s tests -v
python3 -m shorts lint examples/renderer.json
python3 -m shorts demo
python3 tests/full_render.py
python3 tests/v4_media.py
if [[ ${1:-} == --with-flite ]]; then
    python3 tests/v4_render.py
fi
