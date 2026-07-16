"""Verify a real HIP PyTorch device with a minimal tensor operation."""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT_ROOT / "runtime" / "cloud_evidence" / "rocm_device.json"


def main() -> None:
    OUTPUT.unlink(missing_ok=True)
    try:
        import torch
    except ImportError as exc:
        raise SystemExit("PyTorch is not installed; no ROCm evidence was written.") from exc

    print("torch.__version__:", torch.__version__)
    print("torch.version.hip:", torch.version.hip)
    print("torch.cuda.is_available():", torch.cuda.is_available())
    print("torch.cuda.device_count():", torch.cuda.device_count())
    if not torch.version.hip:
        raise SystemExit("This PyTorch build does not expose HIP; no success file was written.")
    if not torch.cuda.is_available() or torch.cuda.device_count() < 1:
        raise SystemExit("No ROCm accelerator is visible; no success file was written.")

    device_index = torch.cuda.current_device()
    name = torch.cuda.get_device_name(device_index)
    properties = torch.cuda.get_device_properties(device_index)
    print("torch.cuda.get_device_name:", name)
    print("torch.cuda.get_device_properties:", properties)
    device = torch.device("cuda", device_index)
    left = torch.arange(16, dtype=torch.float32, device=device).reshape(4, 4)
    right = torch.eye(4, dtype=torch.float32, device=device)
    torch.cuda.synchronize(device)
    started = time.perf_counter()
    result = left @ right
    torch.cuda.synchronize(device)
    elapsed = time.perf_counter() - started
    if not torch.equal(result.cpu(), left.cpu()):
        raise SystemExit("Tensor result validation failed; no success file was written.")

    payload = {
        "validated_at": datetime.now(UTC).isoformat(),
        "torch_version": str(torch.__version__),
        "hip_version": str(torch.version.hip),
        "device_name": name,
        "device_count": torch.cuda.device_count(),
        "tensor_smoke_test_passed": True,
        "tensor_smoke_seconds": round(elapsed, 8),
        "timing_scope": "minimal tensor smoke test; not project inference performance",
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print("ROCm tensor verification passed:", OUTPUT)


if __name__ == "__main__":
    main()
