#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

use_venv=0
with_diffusers=0
for argument in "$@"; do
  case "$argument" in
    --venv) use_venv=1 ;;
    --with-diffusers) with_diffusers=1 ;;
    *) echo "Unknown argument: $argument" >&2; exit 2 ;;
  esac
done

mkdir -p runtime/cloud_evidence/install
log="runtime/cloud_evidence/install/install-$(date -u +%Y%m%dT%H%M%SZ).log"
exec > >(tee "$log") 2>&1

python_bin="${PYTHON:-python3}"
command -v "$python_bin" >/dev/null 2>&1 || { echo "Python is not available."; exit 1; }
if [[ "$use_venv" -eq 1 ]]; then
  "$python_bin" -m venv --system-site-packages .venv
  python_bin=".venv/bin/python"
fi

echo "Using: $($python_bin --version)"
"$python_bin" - <<'PY'
try:
    import torch
except ImportError:
    print("Existing PyTorch: not installed")
else:
    print("Existing PyTorch:", torch.__version__)
    print("Existing HIP runtime:", torch.version.hip)
    if torch.version.hip:
        print("Existing ROCm PyTorch will be preserved.")
PY

"$python_bin" -m pip install -r requirements-common.txt
"$python_bin" -m pip install --no-deps --editable .
"$python_bin" -m pip install pytest==8.3.3
if [[ "$with_diffusers" -eq 1 ]]; then
  "$python_bin" -m pip install -r requirements-diffusers.txt
fi

echo "Project installation complete. No torch wheel or model was installed automatically."
echo "Next: ./scripts/cloud_run_cpu_smoke.sh"
echo "Then: $python_bin scripts/cloud_verify_rocm.py"
echo "Install Diffusers only after the CPU gate, using --with-diffusers if appropriate."
