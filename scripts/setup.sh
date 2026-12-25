#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
"${PYTHON:-python3.12}" -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q -r scripts/requirements.txt
npm ci --no-audit --no-fund
node -e 'require("@napi-rs/canvas").createCanvas(4,4)'
.venv/bin/python scripts/assets.py
