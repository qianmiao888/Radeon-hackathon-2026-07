# Development Status

## Completed Locally

- project direction, target user, workflow, limitations, and kill criterion;
- self-contained source layout and CPU dependency definition;
- validation, EXIF correction, safe resizing, and friendly input errors;
- CPU Haar detection and face boxes;
- automatic, uploaded manual, merged, expanded, and feathered masks;
- Natural Remove and Artistic Replacement CPU placeholder modes;
- backend registry, device detection, validated model configuration, and prompt templates;
- lazy generic Diffusers inpainting adapter with fake-pipeline tests;
- HIP-enforced ROCm adapter that cannot be enabled by configuration alone;
- deterministic quality and privacy-risk checks;
- original-ratio, 1:1, 4:5, and 9:16 exports;
- comparison sheet, JSON report, README, and ZIP packaging;
- Gradio interface and Windows/Linux helper scripts;
- synthetic assets, automated tests, and end-to-end smoke test source;
- cloud package manifest, SHA-256, size limits, exclusions, and credential scan;
- Windows upload helper and Linux environment/install/CPU/ROCm/model/benchmark scripts;
- evidence record validation and redacted summary generation;
- architecture, scoring, privacy, migration, upload, runbook, and evidence documentation.

## Prepared Locally but Unverified

- Radeon Cloud environment probing and installation workflow;
- generic model loading through standard Diffusers inpainting APIs;
- ROCm tensor, model smoke, synchronized benchmark, and evidence scripts;
- UI controls for backend, config, device state, model state, and inference parameters;
- model candidate criteria and day-one gate sequence.

## Blocked by GPU Access

- any claim of AMD Radeon execution;
- any claim of ROCm compatibility;
- GPU stability, latency, VRAM, and output-quality results;
- the AMD evidence section of the demonstration video;
- final dependency pins in `requirements-rocm.txt`;
- real ROCm model loading and masked image inference;
- real Radeon latency, peak memory, stability, and quality observations;
- final AMD screenshots, recording, and evidence selection.

## Optional Stretch Goals

- an in-browser drawing editor after compatibility is confirmed;
- stronger local detection without destabilizing the core workflow;
- bounded batch processing;
- additional deterministic or GPU-backed artistic modes;
- richer comparison and evidence displays.

## Non-Claims

The current implementation does not claim AMD Radeon execution, ROCm validation, legal anonymization, absolute anonymity, or final generative-model quality.

## Local Verification Record

Windows local verification used Python 3.12.9 without PyTorch, Diffusers, CUDA, HIP, or another visible accelerator. The original 24-test CPU record remains preserved and 30 cloud-preparation tests were added.

- all 54 pytest tests passed with two third-party deprecation warnings;
- the end-to-end CPU smoke test passed;
- Gradio 5.23.3 returned HTTP 200 on `127.0.0.1` before controlled shutdown, with public sharing and analytics disabled;
- `pip check`, Python compilation, Ruff, PowerShell syntax, Git Bash shell syntax, package creation, and PackageOnly upload preparation completed without errors.

These results apply only to the local CPU placeholder environment. Linux, AMD Radeon, and ROCm remain pending.
