"""Print a read-only local dependency and device inventory; never download a model."""

from __future__ import annotations

import importlib.util
import json
import platform
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from saferemix.device import detect_device  # noqa: E402


def main() -> None:
    info = detect_device()
    device_names: list[str] = []
    device_count = 0
    if info.torch_available and info.accelerator_available:
        try:
            import torch

            device_count = int(torch.cuda.device_count())
            device_names = [torch.cuda.get_device_name(index) for index in range(device_count)]
        except (ImportError, OSError, RuntimeError, AttributeError):
            device_count = 0
            device_names = []
    payload = {
        "scope": "local development inventory; not AMD Radeon / ROCm competition evidence",
        "os": platform.system(),
        "os_release": platform.release(),
        "python": platform.python_version(),
        **info.to_dict(),
        "device_count": device_count,
        "device_names": device_names,
        "dependencies": {
            name: importlib.util.find_spec(name) is not None
            for name in ("torch", "diffusers", "transformers", "accelerate", "safetensors")
        },
        "diffusers_runnable": bool(
            info.torch_available and importlib.util.find_spec("diffusers") is not None
        ),
    }
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    print("This local inspection is not AMD Radeon / ROCm competition evidence.")


if __name__ == "__main__":
    main()
