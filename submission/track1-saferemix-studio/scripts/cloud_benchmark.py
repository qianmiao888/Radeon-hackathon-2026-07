"""Run a bounded, synchronized ROCm model benchmark with explicit context."""

from __future__ import annotations

import argparse
import statistics
import sys
import time
from datetime import UTC, datetime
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
from saferemix.evidence import write_json  # noqa: E402
from saferemix.model_config import load_model_config  # noqa: E402
from scripts.create_sample_assets import create_assets  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    if args.warmup < 0 or args.runs < 3:
        raise SystemExit("Use zero or more warmups and at least three measured runs.")
    config = load_model_config(args.config)
    device = detect_device()
    if config.backend != "rocm" or not device.is_rocm:
        raise SystemExit("Formal benchmark requires a real ROCm backend and HIP device.")

    import torch

    evidence_dir = PROJECT_ROOT / "runtime" / "cloud_evidence"
    assets_dir = evidence_dir / "benchmark_assets"
    image_path, mask_path = create_assets(assets_dir)
    with Image.open(image_path) as source, Image.open(mask_path) as source_mask:
        image = source.convert("RGB")
        mask = source_mask.convert("L")
    backend = create_backend(config)
    for _ in range(args.warmup):
        backend.edit(image, mask, "natural_remove", seed=args.seed)
        torch.cuda.synchronize()

    peak_memory: int | None = None
    if hasattr(torch.cuda, "reset_peak_memory_stats"):
        try:
            torch.cuda.reset_peak_memory_stats()
        except RuntimeError:
            pass
    latencies: list[float] = []
    failures: list[str] = []
    run_results: list[bool] = []
    for _ in range(args.runs):
        try:
            torch.cuda.synchronize()
            started = time.perf_counter()
            output = backend.edit(image, mask, "natural_remove", seed=args.seed)
            torch.cuda.synchronize()
            elapsed = time.perf_counter() - started
            if output.size != image.size:
                raise RuntimeError("output size mismatch")
            latencies.append(elapsed)
            run_results.append(True)
        except Exception as exc:
            failures.append(type(exc).__name__)
            run_results.append(False)

    if hasattr(torch.cuda, "max_memory_allocated"):
        try:
            peak_memory = int(torch.cuda.max_memory_allocated())
        except RuntimeError:
            peak_memory = None
    stats = {
        "average": round(statistics.fmean(latencies), 6) if latencies else None,
        "minimum": round(min(latencies), 6) if latencies else None,
        "median": round(statistics.median(latencies), 6) if latencies else None,
        "maximum": round(max(latencies), 6) if latencies else None,
    }
    payload = {
        "validated_at": datetime.now(UTC).isoformat(),
        "scope": "bounded observed benchmark; not a universal performance claim",
        "hardware": device.to_dict(),
        "model_config": config.redacted_summary(),
        "input_size": list(image.size),
        "parameters": {
            "mode": "natural_remove",
            "seed": args.seed,
            "steps": config.default_steps,
            "guidance_scale": config.default_guidance_scale,
            "strength": config.default_strength,
            "warmup_runs": args.warmup,
            "measured_runs": args.runs,
        },
        "latency_seconds": [round(value, 6) for value in latencies],
        "statistics_seconds": stats,
        "peak_memory_bytes": peak_memory,
        "peak_memory_status": "observed" if peak_memory is not None else "unavailable",
        "success_count": sum(run_results),
        "failure_count": len(failures),
        "consecutive_results": run_results,
        "failure_types": failures,
        "amd_rocm_validated": bool(
            backend.last_metadata.get("amd_rocm_validated") is True and latencies
        ),
    }
    json_path = write_json(evidence_dir / "benchmark.json", payload)
    markdown = (
        "# SafeRemix Observed ROCm Benchmark\n\n"
        "> This report describes only the recorded hardware, software, model, input, and parameters.\n\n"
        f"- Device: {device.device_name}\n"
        f"- HIP: {device.hip_version}\n"
        f"- PyTorch: {device.torch_version}\n"
        f"- Model: {config.redacted_summary().get('model_id') or config.redacted_summary().get('model_path')}\n"
        f"- Input: {image.width}x{image.height}\n"
        f"- Successful/failed runs: {sum(run_results)}/{len(failures)}\n"
        f"- Average/minimum/median/maximum seconds: {stats['average']} / {stats['minimum']} / {stats['median']} / {stats['maximum']}\n"
        f"- Peak memory bytes: {peak_memory if peak_memory is not None else 'unavailable'}\n"
    )
    md_path = evidence_dir / "benchmark.md"
    md_path.write_text(markdown, encoding="utf-8")
    print("Benchmark JSON:", json_path)
    print("Benchmark Markdown:", md_path)
    if failures:
        raise SystemExit("Benchmark completed with failures; inspect the recorded report.")


if __name__ == "__main__":
    main()
