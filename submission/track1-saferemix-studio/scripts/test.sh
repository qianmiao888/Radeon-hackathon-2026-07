#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -x .venv/bin/python ]]; then
  echo "The project virtual environment is missing. Run ./scripts/setup.sh first." >&2
  exit 1
fi
export SAFEREMIX_BACKEND=cpu
.venv/bin/python -m pytest
.venv/bin/python scripts/smoke_test.py
