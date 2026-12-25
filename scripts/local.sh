#!/usr/bin/env bash
set -eu
root="$(cd "$(dirname "$0")/.." && pwd -P)"
exec "$root/.venv/bin/python" "$root/scripts/run.py" "$@"
