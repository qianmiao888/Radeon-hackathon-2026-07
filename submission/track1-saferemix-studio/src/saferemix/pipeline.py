"""UI-independent orchestration of the complete SafeRemix workflow."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from .backends import ImageEditBackend
from .detection import FaceDetector, HaarFaceDetector, draw_face_boxes
from .export import ExportBundle, export_package
from .masks import (
    create_face_mask,
    load_manual_mask,
    mask_coverage_ratio,
    mask_preview,
    prepare_combined_mask,
)
from .quality import QualityReport, assess_quality
from .validation import ImageSource, ValidatedImage, load_and_validate_image


class PipelineError(RuntimeError):
    """A workflow failure with a user-safe message."""


@dataclass(frozen=True)
class PipelineOptions:
    mode: str = "natural_remove"
    mask_expansion: int = 12
    mask_feather: int = 8
    output_formats: tuple[str, ...] = (
        "original_ratio",
        "square_1x1",
        "portrait_4x5",
        "vertical_9x16",
    )
    seed: int | None = 0
    num_inference_steps: int | None = None
    guidance_scale: float | None = None
    strength: float | None = None
    additional_description: str | None = None
    artistic_style: str = "paper-cut"


@dataclass(frozen=True)
class PipelineResult:
    validated: ValidatedImage
    detection_preview: Image.Image
    combined_mask: Image.Image
    mask_preview: Image.Image
    edited: Image.Image
    quality_report: QualityReport
    export_bundle: ExportBundle
    messages: tuple[str, ...]


class SafeRemixPipeline:
    def __init__(
        self,
        backend: ImageEditBackend,
        detector: FaceDetector | None = None,
    ) -> None:
        self.backend = backend
        self.detector = detector or HaarFaceDetector()

    def process(
        self,
        image_source: ImageSource,
        *,
        manual_mask_source: ImageSource | None = None,
        options: PipelineOptions | None = None,
        output_directory: Path | None = None,
    ) -> PipelineResult:
        selected = options or PipelineOptions()
        validated = load_and_validate_image(image_source)
        detected = self.detector.detect(validated.image)
        automatic = create_face_mask(validated.image.size, detected.boxes)
        manual = load_manual_mask(manual_mask_source, validated.image.size)
        combined = prepare_combined_mask(
            automatic,
            manual,
            expansion=max(0, int(selected.mask_expansion)),
            feather=max(0, int(selected.mask_feather)),
        )
        if not np.any(np.asarray(combined) >= 16):
            raise PipelineError(
                "No editable region is available. Review the image and upload a manual "
                "mask with white pixels over the area to process."
            )

        edited = self.backend.edit(
            validated.image,
            combined,
            selected.mode,
            selected.seed,
            num_inference_steps=selected.num_inference_steps,
            guidance_scale=selected.guidance_scale,
            strength=selected.strength,
            additional_description=selected.additional_description,
            artistic_style=selected.artistic_style,
        )
        inference_metadata = dict(getattr(self.backend, "last_metadata", {}))
        amd_rocm_validated = bool(
            self.backend.name == "rocm-image-edit"
            and inference_metadata.get("amd_rocm_validated") is True
            and inference_metadata.get("is_rocm") is True
            and inference_metadata.get("device") != "cpu"
        )
        report = assess_quality(
            validated.image,
            edited,
            combined,
            backend=self.backend.name,
            mode=selected.mode,
            faces_before=len(detected.boxes),
            detector=self.detector,
            amd_rocm_validated=amd_rocm_validated,
            inference_metadata=inference_metadata,
        )
        bundle = export_package(
            validated.image,
            combined,
            edited,
            report,
            output_directory=output_directory,
        )
        messages = (*validated.messages, *detected.warnings)
        return PipelineResult(
            validated=validated,
            detection_preview=draw_face_boxes(validated.image, detected.boxes),
            combined_mask=combined,
            mask_preview=mask_preview(validated.image, combined),
            edited=edited,
            quality_report=report,
            export_bundle=bundle,
            messages=messages,
        )


def coverage_percent(result: PipelineResult) -> str:
    return f"{mask_coverage_ratio(result.combined_mask) * 100:.2f}%"
