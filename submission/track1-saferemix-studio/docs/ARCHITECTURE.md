# Architecture

## Development Boundary

**CPU Placeholder Mode — AMD Radeon / ROCm validation pending.**

The architecture completes every stage around inference before GPU access while keeping the future inference replacement small and explicit.

```mermaid
flowchart LR
    UI["Gradio UI"] --> V["Validation and EXIF correction"]
    V --> D["OpenCV CPU face detection"]
    D --> M["Automatic and manual mask composition"]
    M --> B["ImageEditBackend interface"]
    B --> CPU["CPU Placeholder"]
    B --> DIFF["Lazy Diffusers Inpainting"]
    B --> ROCM["HIP-Enforced ROCm Image Edit"]
    CPU --> Q["Quality and privacy-risk gate"]
    DIFF --> Q
    ROCM --> Q
    Q --> R["Non-distorted reframing"]
    R --> E["Comparison, report, and ZIP export"]
```

## Responsibilities

- `validation.py` decodes supported formats, corrects EXIF orientation, enforces minimum dimensions, rejects excessive decode sizes, and bounds the working image.
- `detection.py` returns face boxes through a replaceable detector interface. It does not edit images.
- `masks.py` creates automatic masks, decodes manual masks, binarizes, merges, expands, feathers, and calculates coverage.
- `backends/base.py` defines the stable image-edit contract without device assumptions.
- `backends/cpu_placeholder.py` supplies deterministic OpenCV inpainting and artistic replacement.
- `device.py` distinguishes CPU, NVIDIA CUDA, and ROCm-through-HIP without tensor work.
- `model_config.py` validates JSON plus environment overrides and emits a redacted summary.
- `backends/diffusers_inpaint.py` lazily imports dependencies, loads an explicit model on first inference, normalizes Pillow inputs, and records run metadata.
- `backends/rocm_image_edit.py` requires `torch.version.hip`, a visible accelerator, and successful image inference before setting the AMD validation flag.
- `backends/rocm_stub.py` remains as a legacy honest-failure class but is not registered as the ROCm implementation.
- `prompts.py` supplies bounded offline templates; it makes no privacy guarantee.
- `evidence.py` rejects formal records that lack actual HIP-backed inference metadata.
- `quality.py` checks image validity, variance, masked changes, unmasked changes, and post-edit face detections. Its result is not legal certification.
- `postprocess.py` creates target ratios with a blurred cover background and an undistorted contained foreground.
- `export.py` creates the comparison, report, output files, ZIP, and cleanup handle.
- `pipeline.py` coordinates the UI-independent workflow.
- `ui.py` translates user controls and friendly errors into core calls without exposing tracebacks.

## Data and Privacy Flow

The uploaded original is decoded into a bounded in-memory RGB image. The core pipeline does not permanently save it. Derived outputs are written only when export is requested, into a system temporary directory or an explicit runtime directory. Temporary UI packages are registered for cleanup when the process exits; test and smoke directories can be deleted safely.

Logs contain dimensions, status, and exceptions, not raw image bytes, secrets, or personal metadata.

## Backend Replacement

All backends implement the same edit contract. Device discovery and framework initialization stay in dedicated runtime/backend modules, never in UI, mask, or general workflow logic. Heavy imports and model loading are lazy. CPU mode remains available for workflow diagnosis, while any explicit CPU fallback is labelled as CPU and cannot become AMD evidence.
