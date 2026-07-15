# Development Status

## Completed Before GPU Access

- project direction, target user, workflow, limitations, and kill criterion;
- self-contained source layout and CPU dependency definition;
- validation, EXIF correction, safe resizing, and friendly input errors;
- CPU Haar detection and face boxes;
- automatic, uploaded manual, merged, expanded, and feathered masks;
- Natural Remove and Artistic Replacement CPU placeholder modes;
- backend abstraction and explicit ROCm stub;
- deterministic quality and privacy-risk checks;
- original-ratio, 1:1, 4:5, and 9:16 exports;
- comparison sheet, JSON report, README, and ZIP packaging;
- Gradio interface and Windows/Linux helper scripts;
- synthetic assets, automated tests, and end-to-end smoke test source;
- architecture, scoring, privacy, migration, and demo documentation.

## Pending GPU Access

- record the actual GPU, operating system, ROCm, Python, and framework versions;
- verify AMD device visibility and a minimal tensor operation;
- select a compatible open-source masked-editing model;
- implement and validate `RocmImageEditBackend`;
- test multiple inputs and meaningful output variation;
- measure latency and VRAM with a documented method;
- capture AMD execution evidence and final output examples.

## Blocked by GPU Access

- any claim of AMD Radeon execution;
- any claim of ROCm compatibility;
- GPU stability, latency, VRAM, and output-quality results;
- the AMD evidence section of the demonstration video;
- final dependency pins in `requirements-rocm.txt`.

## Optional Stretch Goals

- an in-browser drawing editor after compatibility is confirmed;
- stronger local detection without destabilizing the core workflow;
- bounded batch processing;
- additional deterministic or GPU-backed artistic modes;
- richer comparison and evidence displays.

## Non-Claims

The current implementation does not claim AMD Radeon execution, ROCm validation, legal anonymization, absolute anonymity, or final generative-model quality.

## Local Verification Record

The Windows CPU environment used Python 3.12.9 with the direct dependencies pinned in `requirements-cpu.txt`. The completed local checks were:

- 24 pytest tests passed;
- the end-to-end CPU smoke test passed;
- Gradio 5.23.3 built successfully and returned HTTP 200 on `127.0.0.1` before controlled shutdown;
- `pip check`, Python compilation, and Ruff completed without errors.

These results apply only to the local CPU placeholder environment. Linux, AMD Radeon, and ROCm remain pending.
