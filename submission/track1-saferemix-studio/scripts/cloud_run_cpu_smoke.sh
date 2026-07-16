#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python_bin="${PYTHON:-python3}"
[[ -x .venv/bin/python ]] && python_bin=".venv/bin/python"
mkdir -p runtime/cloud_evidence/cpu_smoke
log="runtime/cloud_evidence/cpu_smoke/run-$(date -u +%Y%m%dT%H%M%SZ).log"
exec > >(tee "$log") 2>&1

export SAFEREMIX_BACKEND=cpu
"$python_bin" -m pytest
"$python_bin" scripts/create_sample_assets.py
"$python_bin" scripts/smoke_test.py
"$python_bin" scripts/package_for_cloud.py
echo "Cloud CPU migration smoke gate passed. This is not ROCm inference evidence."
