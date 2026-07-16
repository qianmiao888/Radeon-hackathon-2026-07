"""Generate a sanitized formal summary from actual model and benchmark evidence."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from saferemix.device import detect_device  # noqa: E402
from saferemix.evidence import build_rocm_evidence, write_redacted_summary  # noqa: E402


def load_json(path: Path) -> dict[str, object]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Evidence input is not readable JSON: {path}") from exc
    if not isinstance(value, dict):
        raise SystemExit(f"Evidence input must contain a JSON object: {path}")
    return value


def main() -> None:
    evidence_dir = PROJECT_ROOT / "runtime" / "cloud_evidence"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--metadata",
        type=Path,
        default=evidence_dir / "model_smoke" / "inference_metadata.json",
    )
    parser.add_argument(
        "--output-image",
        type=Path,
        default=evidence_dir / "model_smoke" / "synthetic_output.png",
    )
    parser.add_argument("--benchmark", type=Path, default=evidence_dir / "benchmark.json")
    args = parser.parse_args()
    metadata = load_json(args.metadata)
    benchmark = load_json(args.benchmark)
    stats = benchmark.get("statistics_seconds")
    if not isinstance(stats, dict) or stats.get("average") is None:
        raise SystemExit("Benchmark has no usable average latency.")
    input_size = metadata.get("input_size")
    output_size = metadata.get("output_size")
    if not (
        isinstance(input_size, list)
        and len(input_size) == 2
        and isinstance(output_size, list)
        and len(output_size) == 2
    ):
        raise SystemExit("Model metadata has invalid input/output dimensions.")
    evidence = build_rocm_evidence(
        device=detect_device(),
        inference_metadata=metadata,
        model=str(metadata.get("model") or "unavailable"),
        input_size=(int(input_size[0]), int(input_size[1])),
        output_size=(int(output_size[0]), int(output_size[1])),
        latency_seconds=float(stats["average"]),
        peak_memory_bytes=(
            int(benchmark["peak_memory_bytes"])
            if benchmark.get("peak_memory_bytes") is not None
            else None
        ),
        consecutive_runs=benchmark.get("consecutive_results", []),
        output_path=args.output_image,
    )
    target = write_redacted_summary(evidence, evidence_dir / "rocm_evidence_summary.json")
    print("Sanitized ROCm evidence summary:", target)
    print("Review the summary and selected screenshots manually before submission.")


if __name__ == "__main__":
    main()
