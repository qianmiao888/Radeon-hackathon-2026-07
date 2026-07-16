"""Gradio presentation layer for the SafeRemix core workflow."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import gradio as gr

from .backends import BackendError, create_backend
from .config import CLOUD_READY_STATUS, DEVELOPMENT_STATUS, OUTPUT_SPECS
from .device import detect_device, device_summary
from .detection import HaarFaceDetector, draw_face_boxes
from .logging_utils import get_logger
from .masks import (
    create_face_mask,
    load_manual_mask,
    mask_coverage_ratio,
    mask_preview,
    prepare_combined_mask,
)
from .pipeline import PipelineError, PipelineOptions, SafeRemixPipeline
from .model_config import ModelConfigError, load_model_config
from .validation import ImageValidationError, load_and_validate_image

LOGGER = get_logger(__name__)

MODE_LABELS = {
    "Natural Remove": "natural_remove",
    "Artistic Replacement": "artistic_replacement",
}
FORMAT_LABELS = {spec.key: spec.filename for spec in OUTPUT_SPECS}


@dataclass(frozen=True)
class PreviewData:
    original: Any
    detected: Any
    mask: Any
    coverage: str
    messages: str


def _preview_inputs(
    image_path: str | None,
    manual_mask_path: str | None,
    expansion: int,
    feather: int,
) -> PreviewData:
    validated = load_and_validate_image(image_path)
    detector = HaarFaceDetector()
    detection = detector.detect(validated.image)
    automatic = create_face_mask(validated.image.size, detection.boxes)
    manual = load_manual_mask(manual_mask_path, validated.image.size)
    combined = prepare_combined_mask(
        automatic,
        manual,
        expansion=max(0, int(expansion)),
        feather=max(0, int(feather)),
    )
    messages = (*validated.messages, *detection.warnings)
    return PreviewData(
        original=validated.image,
        detected=draw_face_boxes(validated.image, detection.boxes),
        mask=mask_preview(validated.image, combined),
        coverage=f"{mask_coverage_ratio(combined) * 100:.2f}%",
        messages="\n".join(f"- {message}" for message in messages)
        or "- Input and mask preview created successfully.",
    )


def analyze_for_ui(
    image_path: str | None,
    manual_mask_path: str | None,
    expansion: int,
    feather: int,
) -> tuple[Any, Any, Any, str, str, str]:
    try:
        preview = _preview_inputs(image_path, manual_mask_path, expansion, feather)
        return (
            preview.original,
            preview.detected,
            preview.mask,
            preview.coverage,
            preview.messages,
            "Mask preview ready. User review is required before processing.",
        )
    except (ImageValidationError, ValueError) as exc:
        return None, None, None, "0.00%", f"- {exc}", f"Input error: {exc}"
    except Exception:
        LOGGER.exception("Unexpected preview failure")
        return (
            None,
            None,
            None,
            "0.00%",
            "- Preview failed. Check the development log for details.",
            "Preview failed safely; no source image was retained by the application.",
        )


def process_for_ui(
    image_path: str | None,
    manual_mask_path: str | None,
    mode_label: str,
    expansion: int,
    feather: int,
    output_formats: list[str],
    seed: int | float | None,
    backend_name: str = "cpu",
    config_path: str | None = None,
    steps: int | float = 20,
    guidance_scale: int | float = 7.5,
    strength: int | float = 0.95,
    artistic_style: str = "paper-cut",
    additional_description: str | None = None,
) -> tuple[
    Any,
    Any,
    Any,
    str,
    str,
    Any,
    list[tuple[Any, str]],
    Any,
    dict,
    str | None,
    str,
    str,
]:
    try:
        config = load_model_config(config_path or None, backend=backend_name)
        backend = create_backend(config)
        pipeline = SafeRemixPipeline(backend)
        selected_formats = tuple(output_formats or FORMAT_LABELS.keys())
        options = PipelineOptions(
            mode=MODE_LABELS.get(mode_label, "natural_remove"),
            mask_expansion=max(0, int(expansion)),
            mask_feather=max(0, int(feather)),
            output_formats=selected_formats,
            seed=None if seed is None else int(seed),
            num_inference_steps=int(steps),
            guidance_scale=float(guidance_scale),
            strength=float(strength),
            artistic_style=artistic_style,
            additional_description=additional_description,
        )
        result = pipeline.process(
            image_path,
            manual_mask_source=manual_mask_path,
            options=options,
        )
        gallery = [
            (result.export_bundle.variants[key], FORMAT_LABELS[key])
            for key in selected_formats
            if key in result.export_bundle.variants
        ]
        report = result.quality_report.to_dict()
        status = (
            f"Completed with `{backend.name}`. Quality gate: "
            f"{'PASS' if report['quality_gate_passed'] else 'REVIEW REQUIRED'}. "
            "This result does not guarantee anonymity."
        )
        messages = "\n".join(f"- {message}" for message in result.messages)
        if not messages:
            messages = "- Processing completed. Review the mask and output manually."
        return (
            result.validated.image,
            result.detection_preview,
            result.mask_preview,
            f"{report['mask_coverage_ratio'] * 100:.2f}%",
            messages,
            result.edited,
            gallery,
            result.export_bundle.comparison,
            report,
            str(result.export_bundle.zip_path),
            status,
            (
                f"Backend: `{backend.name}` · Model loaded: "
                f"`{'yes' if backend.is_loaded else 'no'}` · "
                f"Device: `{report.get('inference_metadata', {}).get('device', 'cpu')}`"
            ),
        )
    except (
        ImageValidationError,
        PipelineError,
        BackendError,
        ModelConfigError,
        ValueError,
    ) as exc:
        LOGGER.warning("User-correctable processing failure: %s", exc)
        return (
            None,
            None,
            None,
            "0.00%",
            f"- {exc}",
            None,
            [],
            None,
            {},
            None,
            f"Processing stopped: {exc}",
            f"Backend `{backend_name}` is not ready: {exc}",
        )
    except Exception:
        LOGGER.exception("Unexpected processing failure")
        return (
            None,
            None,
            None,
            "0.00%",
            "- Processing failed. Check the development log for technical details.",
            None,
            [],
            None,
            {},
            None,
            "Processing failed safely. No Python traceback is exposed here.",
            f"Backend `{backend_name}` failed safely. See the local development log.",
        )


def backend_selection_status(backend_name: str, config_path: str | None) -> str:
    """Describe a selection without constructing a backend or loading a model."""

    config_hint = config_path.strip() if config_path else "environment variables / defaults"
    return (
        f"Selected backend: `{backend_name}` · Configuration source: `{config_hint}` · "
        "Model loaded: `no` (loading occurs only on first inference)."
    )


def build_app() -> gr.Blocks:
    detected_device = detect_device()
    with gr.Blocks(title="SafeRemix Studio", analytics_enabled=False) as app:
        gr.Markdown(
            "# SafeRemix Studio\n"
            "## Local Privacy-Aware Content Recreation\n"
            f"> **{DEVELOPMENT_STATUS}**\n\n"
            f"> **{CLOUD_READY_STATUS}**\n\n"
            "Reduce the risk of exposing identifiable or sensitive visual information."
        )

        with gr.Row():
            backend_status = gr.Markdown(backend_selection_status("cpu", None))
            gr.Markdown(
                f"Device probe: **{device_summary(detected_device)}**  \n"
                "Actual AMD Radeon / ROCm execution evidence is pending."
            )

        with gr.Row():
            with gr.Column():
                gr.Markdown("### Input")
                input_image = gr.Image(
                    label="Input image (JPG, JPEG, PNG, or WEBP)",
                    type="filepath",
                    sources=["upload"],
                )
                manual_mask = gr.Image(
                    label="Optional black-and-white manual mask (white = edit)",
                    type="filepath",
                    sources=["upload"],
                )
                mode = gr.Radio(
                    choices=list(MODE_LABELS),
                    value="Natural Remove",
                    label="Processing mode",
                )
                expansion = gr.Slider(0, 64, value=12, step=1, label="Mask expansion (pixels)")
                feather = gr.Slider(0, 32, value=8, step=1, label="Mask feathering (pixels)")
                output_formats = gr.CheckboxGroup(
                    choices=list(FORMAT_LABELS),
                    value=list(FORMAT_LABELS),
                    label="Output formats",
                )
                with gr.Accordion("Advanced settings", open=False):
                    backend_choice = gr.Dropdown(
                        choices=["cpu", "diffusers", "rocm"],
                        value="cpu",
                        label="Backend",
                    )
                    model_config_path = gr.Textbox(
                        label="Model config JSON path (optional)",
                        placeholder=(
                            "Otherwise use SAFEREMIX_MODEL_* environment variables. "
                            "Do not paste access tokens here."
                        ),
                    )
                    steps = gr.Slider(1, 100, value=20, step=1, label="Inference steps")
                    guidance_scale = gr.Slider(
                        0, 20, value=7.5, step=0.1, label="Guidance scale"
                    )
                    strength = gr.Slider(0, 1, value=0.95, step=0.01, label="Strength")
                    seed = gr.Number(value=0, precision=0, label="Optional deterministic seed")
                    artistic_style = gr.Dropdown(
                        choices=["silhouette", "paper-cut", "geometric illustration"],
                        value="paper-cut",
                        label="Artistic replacement style",
                    )
                    additional_description = gr.Textbox(
                        label="Optional bounded prompt addition",
                        max_lines=2,
                        placeholder="Up to 240 characters; no online LLM is used.",
                    )
                with gr.Row():
                    analyze_button = gr.Button("Analyze and Preview Mask")
                    process_button = gr.Button("Process and Export", variant="primary")

            with gr.Column():
                gr.Markdown("### Preview")
                original_preview = gr.Image(label="Original image", interactive=False)
                detected_preview = gr.Image(label="Detected face boxes", interactive=False)
                mask_preview_output = gr.Image(label="Combined mask preview", interactive=False)
                coverage = gr.Textbox(label="Mask coverage", interactive=False)
                validation_messages = gr.Markdown("- Upload an image to begin.")

        gr.Markdown("### Processing")
        status = gr.Markdown(f"Ready. **{DEVELOPMENT_STATUS}**")

        gr.Markdown("### Output")
        with gr.Row():
            edited = gr.Image(label="Edited image", interactive=False)
            comparison = gr.Image(label="Input / mask / output comparison", interactive=False)
        gallery = gr.Gallery(label="Selected output formats", columns=2, object_fit="contain")
        report = gr.JSON(label="Risk and quality report")
        download = gr.File(label="Download result package")

        preview_inputs = [input_image, manual_mask, expansion, feather]
        preview_outputs = [
            original_preview,
            detected_preview,
            mask_preview_output,
            coverage,
            validation_messages,
            status,
        ]
        analyze_button.click(analyze_for_ui, preview_inputs, preview_outputs)

        process_button.click(
            process_for_ui,
            [
                input_image,
                manual_mask,
                mode,
                expansion,
                feather,
                output_formats,
                seed,
                backend_choice,
                model_config_path,
                steps,
                guidance_scale,
                strength,
                artistic_style,
                additional_description,
            ],
            [
                original_preview,
                detected_preview,
                mask_preview_output,
                coverage,
                validation_messages,
                edited,
                gallery,
                comparison,
                report,
                download,
                status,
                backend_status,
            ],
        )

        backend_choice.change(
            backend_selection_status,
            [backend_choice, model_config_path],
            backend_status,
        )
        model_config_path.change(
            backend_selection_status,
            [backend_choice, model_config_path],
            backend_status,
        )

        gr.Markdown(
            "---\n"
            "### Limitations\n"
            "- The current editor is a deterministic CPU placeholder, not the final AI model.\n"
            "- Face detection may miss faces or sensitive regions.\n"
            "- User review of the mask and result is required.\n"
            "- The application does not guarantee absolute anonymity or legal anonymization.\n"
            "- Local execution reduces some upload risks but does not eliminate privacy risk.\n"
            "- AMD Radeon and ROCm validation is pending."
            "\n- Actual AMD Radeon / ROCm execution evidence is pending."
            "\n- Prompt templates reduce variability but do not guarantee privacy protection."
        )
    return app
