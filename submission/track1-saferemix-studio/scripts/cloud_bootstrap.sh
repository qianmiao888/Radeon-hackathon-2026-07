#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."

evidence_dir="runtime/cloud_evidence/environment"
mkdir -p "$evidence_dir"
stamp="$(date -u +%Y%m%dT%H%SZ)"
log="$evidence_dir/bootstrap-$stamp.log"

{
  echo "SafeRemix Radeon Cloud bootstrap (environment only; no model installation)"
  echo "UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Kernel: $(uname -a 2>&1 || echo 'not available')"
  command -v python3 >/dev/null 2>&1 && python3 --version || echo "python3: not available"
  command -v pip3 >/dev/null 2>&1 && pip3 --version || echo "pip3: not available"
  command -v rocminfo >/dev/null 2>&1 && rocminfo | head -n 80 || echo "rocminfo: not available"
  command -v rocm-smi >/dev/null 2>&1 && rocm-smi || echo "rocm-smi: not available"
  df -h . 2>&1 || echo "disk information: not available"
  for node in /dev/kfd /dev/dri; do
    [[ -e "$node" ]] && ls -ld "$node" || echo "$node: not available"
  done
} 2>&1 | tee "$log"

echo "Bootstrap log: $log"
echo "No packages or models were installed."
