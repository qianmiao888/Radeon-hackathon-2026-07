"""Deterministic quality gates and privacy-risk review signals."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from PIL import Image

from .detection import DetectionResult, FaceDetector
from .masks import mask_coverage_ratio

LIMITATION = (
    "This is a development risk check, not legal anonymization certification. "
    "Face detection can miss faces, and user review is required."
)


@dataclass(frozen=True)
class QualityReport:
    backend: str
    mode: str
    input_size: tuple[int, int]
    output_size: tuple[int, int] | None
    mask_coverage_ratio: float
    detected_faces_before: int
    detected_faces_after: int
    output_variance: float
    masked_region_changed: bool
    unmasked_change_ratio: float
    output_valid: bool
    quality_gate_passed: bool
    warnings: tuple[str, ...]
    limitation: str
    amd_rocm_validated: bool = False
    inference_metadata: dict[str, object] | None = None

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["input_size"] = list(self.input_size)
        data["output_size"] = (
            list(self.output_size) if self.output_size is not None else None
        )
        data["warnings"] = list(self.warnings)
        return data


def _face_mask_overlap(
    mask_values: np.ndarray, box: tuple[int, int, int, int]
) -> float:
    x, y, width, height = box
    height_limit, width_limit = mask_values.shape
    x1, y1 = max(0, x), max(0, y)
    x2, y2 = min(width_limit, x + width), min(height_limit, y + height)
    if x1 >= x2 or y1 >= y2:
        return 0.0
    region = mask_values[y1:y2, x1:x2]
    return float(np.count_nonzero(region >= 16) / region.size)


def assess_quality(
    original: Image.Image,
    output: Image.Image | None,
    mask: Image.Image,
    *,
    backend: str,
    mode: str,
    faces_before: int,
    detector: FaceDetector | None = None,
    amd_rocm_validated: bool = False,
    inference_metadata: dict[str, object] | None = None,
) -> QualityReport:
    warnings: list[str] = []
    coverage = mask_coverage_ratio(mask)
    if output is None or output.width <= 0 or output.height <= 0:
        warnings.append("The backend returned an empty or invalid output.")
        return QualityReport(
            backend=backend,
            mode=mode,
            input_size=original.size,
            output_size=None,
            mask_coverage_ratio=coverage,
            detected_faces_before=faces_before,
            detected_faces_after=0,
            output_variance=0.0,
            masked_region_changed=False,
            unmasked_change_ratio=1.0,
            output_valid=False,
            quality_gate_passed=False,
            warnings=tuple(warnings),
            limitation=LIMITATION,
            amd_rocm_validated=False,
            inference_metadata=inference_metadata,
        )

    output_rgb = output.convert("RGB")
    output_values = np.asarray(output_rgb, dtype=np.float32)
    variance = float(np.var(output_values))
    output_valid = output.size == original.size and variance >= 2.0
    mean_value = float(np.mean(output_values))
    if output.size != original.size:
        warnings.append("The backend output size does not match the working input.")
    if variance < 2.0 or mean_value <= 1.0 or mean_value >= 254.0:
        warnings.append("The output is nearly uniform, all black, or all white.")

    original_values = np.asarray(original.convert("RGB"), dtype=np.float32)
    mask_values = np.asarray(mask.convert("L"))
    active = mask_values >= 16
    difference = np.mean(np.abs(output_values - original_values), axis=2)
    masked_changed = bool(active.any() and float(np.mean(difference[active])) >= 1.0)
    if not active.any():
        warnings.append("The combined mask is empty; upload or create a review mask.")
    elif not masked_changed:
        warnings.append("The masked region did not change enough to pass the quality gate.")

    inactive = ~active
    unmasked_ratio = (
        float(np.count_nonzero(difference[inactive] > 5.0) / inactive.sum())
        if inactive.any()
        else 0.0
    )
    if unmasked_ratio > 0.05:
        warnings.append("A large portion of the unmasked region changed unexpectedly.")

    after_result = (
        detector.detect(output_rgb)
        if detector is not None
        else DetectionResult(boxes=(), detector_name="not-run")
    )
    overlapping = [
        box
        for box in after_result.boxes
        if _face_mask_overlap(mask_values, box) >= 0.25
    ]
    if overlapping:
        warnings.append(
            "A face-like region was detected after editing and overlaps the review mask."
        )
    warnings.extend(after_result.warnings if detector is not None else ())

    passed = output_valid and masked_changed and unmasked_ratio <= 0.05
    return QualityReport(
        backend=backend,
        mode=mode,
        input_size=original.size,
        output_size=output.size,
        mask_coverage_ratio=coverage,
        detected_faces_before=faces_before,
        detected_faces_after=len(after_result.boxes),
        output_variance=round(variance, 4),
        masked_region_changed=masked_changed,
        unmasked_change_ratio=round(unmasked_ratio, 6),
        output_valid=output_valid,
        quality_gate_passed=passed,
        warnings=tuple(dict.fromkeys(warnings)),
        limitation=LIMITATION,
        amd_rocm_validated=bool(amd_rocm_validated),
        inference_metadata=inference_metadata,
    )
