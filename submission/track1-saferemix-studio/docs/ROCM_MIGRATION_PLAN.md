# ROCm Migration Plan

## Current State

**CPU Placeholder Mode — AMD Radeon / ROCm validation pending.**

The cloud-ready backend and evidence structure is implemented locally, but actual ROCm inference is pending. Do not add version or performance claims until observed in the official environment. Use [ROCM_DAY_ONE_RUNBOOK.md](ROCM_DAY_ONE_RUNBOOK.md) as the authoritative gate sequence and [CLOUD_UPLOAD_GUIDE.md](CLOUD_UPLOAD_GUIDE.md) for transfer steps.

## First Day After Radeon Cloud Access

1. Record GPU, OS, ROCm and PyTorch versions.
2. Verify device visibility.
3. Run minimal local generation.
4. Test masked image editing.
5. Validate the prepared `RocmImageEditBackend` with that model.
6. Run three consecutive inference tests.
7. Record latency and VRAM.
8. Connect the backend to the Web UI.
9. Validate outputs.
10. Capture evidence for the demo video.

## First Command and Environment Record

Start with the official environment and hardware checks, not dependency installation:

```bash
rocminfo
```

Then record only commands available in the official image, such as operating-system information and framework device visibility. Save the exact command output in a dated development note after reviewing it for secrets and absolute personal paths.

## Compatibility Gate

Before choosing the final model:

1. confirm that the framework can see the AMD device;
2. confirm one minimal tensor operation on the device;
3. record the compatible framework and ROCm versions;
4. test one small open-source generation pipeline without application integration;
5. test mask and image preprocessing independently;
6. run one masked edit with bounded dimensions;
7. repeat the edit three times without restarting the environment;
8. check output files, latency, and peak memory with real measurements;
9. compare failure handling with CPU mode;
10. only then pin dependencies in `requirements-rocm.txt`.

## Backend Integration

The implemented backend must:

- satisfy `ImageEditBackend.edit`;
- own device discovery and runtime initialization;
- accept RGB Pillow images and grayscale masks;
- return an RGB Pillow image of the same working size;
- support deterministic seeds where the model permits;
- translate out-of-memory and compatibility failures into actionable `BackendError` messages;
- avoid fixed device numbers, `.cuda()` calls, and GPU model assumptions in business code;
- keep CPU mode available for workflow diagnosis.

## Required Evidence

- actual GPU model and visible device output;
- OS, ROCm, Python, framework, and model revisions;
- command lines and dependency lock information;
- three consecutive successful runs for more than one input;
- measured latency and VRAM, including the measurement method;
- output comparison and meaningful mode variation;
- failure behavior and known limits;
- screen capture proving local AMD Radeon / ROCm execution.

## Do Not Do First

- Do not install a large collection of plugins.
- Do not train a LoRA.
- Do not begin video generation.
- Do not optimize the interface before inference is stable.
- Do not fabricate or estimate performance results.
- Do not download multiple large models before one minimal compatibility path works.

## Kill Criterion

Switch the generative editing design if a stable ROCm-compatible masked image editing workflow cannot be demonstrated within the first 24 hours after Radeon Cloud access becomes available. Preserve the validated CPU workflow and evaluate the backup direction without rewriting unrelated modules.
