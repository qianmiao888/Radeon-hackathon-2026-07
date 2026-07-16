# Pre-GPU Checklist

## Repository and Scope

- [x] Keep development on `track1-development`.
- [x] Preserve official repository files.
- [x] Keep the project self-contained under `submission/track1-saferemix-studio/`.
- [x] Use no closed online API, database, model training, or model-weight download.
- [x] Label the current stage as CPU placeholder mode.

## Workflow

- [x] Validate JPG, JPEG, PNG, and WEBP inputs.
- [x] Correct EXIF orientation and bound oversized images.
- [x] Detect face candidates with OpenCV Haar Cascade.
- [x] Generate an automatic mask.
- [x] Accept, resize, binarize, and merge an uploaded manual mask.
- [x] Support mask expansion and feathering.
- [x] Implement Natural Remove Placeholder.
- [x] Implement Artistic Replacement Placeholder.
- [x] Provide an explicit backend interface and ROCm stub.
- [x] Add a configuration-driven lazy Diffusers inpainting adapter.
- [x] Add a ROCm adapter that requires a real HIP PyTorch runtime.
- [x] Add backend registry, device detection, model configuration, and prompt templates.
- [x] Run quality and post-edit detection checks.
- [x] Generate original, 1:1, 4:5, and 9:16 outputs without stretching.
- [x] Export a comparison, report, README, and ZIP.

## Interface and Operations

- [x] Build the Gradio UI with no public share link.
- [x] Keep UI, detection, backend, and workflow logic separate.
- [x] Provide Windows and Linux setup, run, and test scripts.
- [x] Generate synthetic sample assets without a network dependency.
- [x] Provide an end-to-end smoke test.
- [x] Record the final local pytest count and result after dependency installation.
- [x] Record the Gradio launch check after dependency installation.
- [x] Build a secret-scanned cloud ZIP with a SHA-256 manifest.
- [x] Add Windows upload and Linux cloud bootstrap/install/CPU gate scripts.
- [x] Add source for ROCm tensor, model smoke, benchmark, and evidence gates.
- [x] Verify with mocks that UI construction does not load or download a model.

Local Windows verification on Python 3.12.9 completed with all 54 pytest tests passing (the original 24 plus 30 new tests), the CPU smoke test passing, and a local Gradio HTTP 200 response before controlled shutdown. Public sharing and Gradio analytics were disabled. This is CPU-only evidence and is not AMD Radeon or Linux ROCm validation.

## GPU-Gated Items

- [ ] Record the actual AMD Radeon, OS, ROCm, and framework environment.
- [ ] Validate device visibility.
- [ ] Select and pin a compatible open-source masked-edit model.
- [ ] Load the selected model through `RocmImageEditBackend` on real ROCm.
- [ ] Measure latency and VRAM honestly.
- [ ] Produce three consecutive stable runs and final demo evidence.
- [ ] Capture real AMD Radeon inference and GPU demo evidence.
