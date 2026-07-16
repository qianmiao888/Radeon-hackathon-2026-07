"""Explicitly gated local real-model smoke test; never competition ROCm evidence."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from saferemix.backends import create_backend  # noqa: E402
from saferemix.model_config import load_model_config  # noqa: E402
from scripts.create_sample_assets import create_assets  # noqa: E402
from PIL import Image  # noqa: E402


def main() -> None:
    if os.getenv("SAFEREMIX_RUN_REAL_MODEL_TEST") != "1":
        raise SystemExit(
            "Skipped. Set SAFEREMIX_RUN_REAL_MODEL_TEST=1 and provide --config explicitly."
        )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    config = load_model_config(args.config)
    if config.backend == "cpu":
        raise SystemExit("Choose an explicit diffusers or rocm configuration.")
    output_dir = PROJECT_ROOT / "runtime" / "local_model_smoke"
    image_path, mask_path = create_assets(output_dir)
    backend = create_backend(config)
    output = backend.edit(Image.open(image_path), Image.open(mask_path), "natural_remove", 0)
    output.save(output_dir / "output.png")
    print("Local model smoke test completed.")
    print("This local test is not AMD Radeon / ROCm competition evidence.")


if __name__ == "__main__":
    main()
