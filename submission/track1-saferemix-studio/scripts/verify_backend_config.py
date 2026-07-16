"""Validate backend configuration and installed modules without loading a model."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from saferemix.device import detect_device  # noqa: E402
from saferemix.model_config import ModelConfigError, load_model_config  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--backend", choices=["cpu", "diffusers", "rocm"])
    args = parser.parse_args()
    try:
        config = load_model_config(args.config, backend=args.backend)
    except ModelConfigError as exc:
        raise SystemExit(f"Configuration error: {exc}") from exc

    dependencies = {
        name: importlib.util.find_spec(name) is not None
        for name in ("torch", "diffusers", "transformers", "accelerate", "safetensors")
    }
    device = detect_device()
    warnings: list[str] = []
    if config.backend in {"diffusers", "rocm"}:
        missing = [name for name in ("torch", "diffusers") if not dependencies[name]]
        if missing:
            warnings.append(f"Missing selected-backend dependencies: {', '.join(missing)}")
    if config.backend == "rocm" and not device.is_rocm:
        warnings.append("ROCm backend is configured, but a HIP runtime is not currently visible.")
    if config.model_path and not Path(config.model_path).exists():
        warnings.append("Configured local model path does not currently exist.")
    print(
        json.dumps(
            {
                "config": config.redacted_summary(),
                "device": device.to_dict(),
                "dependencies": dependencies,
                "warnings": warnings,
                "model_loaded": False,
                "network_access_performed": False,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    print("Configuration validation completed without model loading or download.")


if __name__ == "__main__":
    main()
