from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

from PIL import Image

from saferemix.backends import CpuPlaceholderBackend
from saferemix.export import cleanup_bundle, export_package
from saferemix.postprocess import create_output_variants
from saferemix.quality import assess_quality


def _report(image: Image.Image, mask: Image.Image, output: Image.Image):
    return assess_quality(
        image,
        output,
        mask,
        backend="cpu-placeholder",
        mode="artistic_replacement",
        faces_before=0,
    )


def test_required_output_ratios_are_generated(synthetic_image: Image.Image) -> None:
    variants = create_output_variants(synthetic_image)
    assert variants["original_ratio"].size == synthetic_image.size
    assert variants["square_1x1"].size == (1024, 1024)
    assert variants["portrait_4x5"].size == (1024, 1280)
    assert variants["vertical_9x16"].size == (720, 1280)


def test_zip_contains_required_files_and_readable_json(
    tmp_path: Path, synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    output = CpuPlaceholderBackend().edit(
        synthetic_image, synthetic_mask, "artistic_replacement", seed=2
    )
    bundle = export_package(
        synthetic_image,
        synthetic_mask,
        output,
        _report(synthetic_image, synthetic_mask, output),
        output_directory=tmp_path,
    )
    assert re.fullmatch(r"saferemix_output_\d{8}T\d{12}Z\.zip", bundle.zip_path.name)
    with zipfile.ZipFile(bundle.zip_path) as archive:
        expected = {
            "original_ratio.png",
            "square_1x1.png",
            "portrait_4x5.png",
            "vertical_9x16.png",
            "comparison.png",
            "processing_report.json",
            "README.txt",
        }
        assert expected.issubset(archive.namelist())
        report = json.loads(archive.read("processing_report.json"))
        assert report["amd_rocm_validated"] is False


def test_temporary_bundle_can_be_cleaned(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    output = CpuPlaceholderBackend().edit(
        synthetic_image, synthetic_mask, "artistic_replacement"
    )
    bundle = export_package(
        synthetic_image,
        synthetic_mask,
        output,
        _report(synthetic_image, synthetic_mask, output),
    )
    workspace = bundle.workspace
    assert workspace.exists()
    cleanup_bundle(bundle)
    assert not workspace.exists()
