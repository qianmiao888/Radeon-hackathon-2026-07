"""Exercise the complete deterministic CPU pre-GPU workflow."""

from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from saferemix.backends import CpuPlaceholderBackend  # noqa: E402
from saferemix.pipeline import PipelineOptions, SafeRemixPipeline  # noqa: E402
from scripts.create_sample_assets import create_assets  # noqa: E402

REQUIRED_FILES = {
    "original_ratio.png",
    "square_1x1.png",
    "portrait_4x5.png",
    "vertical_9x16.png",
    "comparison.png",
    "processing_report.json",
    "README.txt",
}


def main() -> None:
    output_directory = PROJECT_ROOT / "runtime" / "smoke_test"
    if output_directory.exists():
        shutil.rmtree(output_directory)
    image_path, mask_path = create_assets(output_directory)

    pipeline = SafeRemixPipeline(CpuPlaceholderBackend())
    result = pipeline.process(
        image_path,
        manual_mask_source=mask_path,
        options=PipelineOptions(
            mode="natural_remove",
            mask_expansion=8,
            mask_feather=6,
            seed=0,
        ),
        output_directory=output_directory,
    )
    report = result.quality_report.to_dict()
    if report["backend"] != "cpu-placeholder":
        raise RuntimeError("Smoke test did not use the CPU placeholder backend.")
    if report["amd_rocm_validated"] is not False:
        raise RuntimeError("The pre-GPU report must not claim AMD ROCm validation.")
    with zipfile.ZipFile(result.export_bundle.zip_path) as archive:
        if not REQUIRED_FILES.issubset(archive.namelist()):
            raise RuntimeError("The output ZIP is missing required files.")
        packaged_report = json.loads(archive.read("processing_report.json"))
        if packaged_report["amd_rocm_validated"] is not False:
            raise RuntimeError("The packaged report contains an invalid AMD claim.")

    print("SafeRemix CPU pre-GPU smoke test passed.")
    print("AMD Radeon / ROCm validation is still pending.")


if __name__ == "__main__":
    main()
