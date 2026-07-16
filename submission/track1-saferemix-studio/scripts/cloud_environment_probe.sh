#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."

evidence_dir="runtime/cloud_evidence/environment"
mkdir -p "$evidence_dir"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
report="$evidence_dir/probe-$stamp.log"

run_or_record() {
  local label="$1"
  shift
  echo "[$label]"
  if command -v "$1" >/dev/null 2>&1; then
    "$@" 2>&1 || echo "$label: command failed with status $?"
  else
    echo "$label: not available"
  fi
}

{
  echo "validated_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  run_or_record "uname" uname -a
  echo "[/etc/os-release]"
  [[ -r /etc/os-release ]] && sed -n '1,80p' /etc/os-release || echo "not available"
  run_or_record "rocminfo" rocminfo
  run_or_record "rocm-smi" rocm-smi
  run_or_record "python3" python3 --version
  run_or_record "pip3" pip3 --version
  echo "[PyTorch/HIP devices]"
  if command -v python3 >/dev/null 2>&1; then
    python3 - <<'PY' || echo "PyTorch probe failed"
try:
    import torch
except ImportError:
    print("torch: not available")
else:
    print("torch_version:", torch.__version__)
    print("torch_version_hip:", torch.version.hip)
    print("torch_version_cuda:", torch.version.cuda)
    print("accelerator_available:", torch.cuda.is_available())
    count = torch.cuda.device_count() if torch.cuda.is_available() else 0
    print("device_count:", count)
    for index in range(count):
        print(f"device_{index}_name:", torch.cuda.get_device_name(index))
        try:
            properties = torch.cuda.get_device_properties(index)
            print(f"device_{index}_total_memory:", properties.total_memory)
        except Exception as exc:
            print(f"device_{index}_memory: unavailable ({type(exc).__name__})")
PY
  else
    echo "python3: not available"
  fi
} 2>&1 | tee "$report"

echo "Environment report: $report"
echo "Missing commands are recorded as not available; no model was installed."
