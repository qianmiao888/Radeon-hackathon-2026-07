from __future__ import annotations

from PIL import Image

from saferemix.backends import CpuPlaceholderBackend
from saferemix.quality import assess_quality


def test_black_output_fails_quality_gate(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    report = assess_quality(
        synthetic_image,
        Image.new("RGB", synthetic_image.size, "black"),
        synthetic_mask,
        backend="test",
        mode="test",
        faces_before=0,
    )
    assert report.output_valid is False
    assert report.quality_gate_passed is False


def test_empty_output_is_reported(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    report = assess_quality(
        synthetic_image,
        None,
        synthetic_mask,
        backend="test",
        mode="test",
        faces_before=0,
    )
    assert report.output_size is None
    assert report.output_variance == 0.0


def test_quality_report_contains_required_fields(
    synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> None:
    output = CpuPlaceholderBackend().edit(
        synthetic_image, synthetic_mask, "artistic_replacement", seed=3
    )
    data = assess_quality(
        synthetic_image,
        output,
        synthetic_mask,
        backend="cpu-placeholder",
        mode="artistic_replacement",
        faces_before=1,
    ).to_dict()
    required = {
        "backend",
        "mode",
        "input_size",
        "mask_coverage_ratio",
        "detected_faces_before",
        "detected_faces_after",
        "output_variance",
        "masked_region_changed",
        "quality_gate_passed",
        "warnings",
        "amd_rocm_validated",
    }
    assert required.issubset(data)
    assert data["masked_region_changed"] is True
    assert data["amd_rocm_validated"] is False
