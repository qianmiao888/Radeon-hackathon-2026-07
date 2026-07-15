from __future__ import annotations

import zipfile
from pathlib import Path

from saferemix.backends import CpuPlaceholderBackend
from saferemix.pipeline import PipelineOptions, SafeRemixPipeline


def test_complete_cpu_pipeline(
    tmp_path: Path, saved_assets: tuple[Path, Path]
) -> None:
    image_path, mask_path = saved_assets
    pipeline = SafeRemixPipeline(CpuPlaceholderBackend())
    result = pipeline.process(
        image_path,
        manual_mask_source=mask_path,
        options=PipelineOptions(mode="natural_remove", seed=0),
        output_directory=tmp_path / "output",
    )
    report = result.quality_report.to_dict()
    assert result.edited.size == (160, 120)
    assert report["backend"] == "cpu-placeholder"
    assert report["amd_rocm_validated"] is False
    assert result.export_bundle.zip_path.exists()
    with zipfile.ZipFile(result.export_bundle.zip_path) as archive:
        assert "processing_report.json" in archive.namelist()
