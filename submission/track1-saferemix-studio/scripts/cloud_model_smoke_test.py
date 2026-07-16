"""Run one user-configured synthetic masked edit on a verified ROCm backend."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PIL import Image  # noqa: E402
from saferemix.backends import create_backend  # noqa: E402
from saferemix.device import detect_device  # noqa: E402
from saferemix.evidence import sha256_file, write_json  # noqa: E402
from saferemix.model_config import load_model_config  # noqa: E402
from scripts.create_sample_assets import create_assets  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    config = load_model_config(args.config)
    if config.backend != "rocm":
        raise SystemExit("The cloud model smoke test requires backend='rocm'.")
    device = detect_device()
    if not device.is_rocm:
        raise SystemExit(
            "A real HIP runtime and visible accelerator are required; no model was loaded."
        )

    output_dir = PROJECT_ROOT / "runtime" / "cloud_evidence" / "model_smoke"
    output_dir.mkdir(parents=True, exist_ok=True)
    image_path, mask_path = create_assets(output_dir)
    backend = create_backend(config)
    with Image.open(image_path) as opened_image, Image.open(mask_path) as opened_mask:
        image = opened_image.convert("RGB")
        mask = opened_mask.convert("L")
    import torch

    torch.cuda.synchronize()
    started = time.perf_counter()
    output = backend.edit(image, mask, "natural_remove", seed=0)
    torch.cuda.synchronize()
    latency = time.perf_counter() - started
    output_path = output_dir / "synthetic_output.png"
    output.save(output_path)
    if output_path.stat().st_size <= 0:
        raise SystemExit("Model output is empty; no success metadata was written.")
    metadata = backend.last_metadata
    if metadata.get("amd_rocm_validated") is not True:
        raise SystemExit("Backend did not produce verified ROCm inference metadata.")
    metadata.update(
        device=device.to_dict(),
        input_size=list(image.size),
        output_size=list(output.size),
        latency_seconds=round(latency, 6),
        output_sha256=sha256_file(output_path),
        evidence_scope="synthetic smoke output pending human review; not a final competition sample",
    )
    write_json(output_dir / "config_summary.json", config.redacted_summary())
    write_json(output_dir / "inference_metadata.json", metadata)
    print("ROCm model smoke test passed:", output_path)
    print("The synthetic output is not a formal competition sample until human review.")


if __name__ == "__main__":
    main()
