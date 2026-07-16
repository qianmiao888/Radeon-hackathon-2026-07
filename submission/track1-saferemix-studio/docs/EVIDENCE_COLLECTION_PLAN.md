# Evidence Collection Plan

## Separation of Evidence

- Local CPU tests prove the current deterministic workflow.
- Local CUDA tests, if any, are development checks and never AMD evidence.
- `cloud_verify_rocm.py` proves only HIP device visibility and a minimal tensor operation.
- A model load without successful editing is not model validation.
- Formal ROCm inference evidence requires successful masked editing metadata from `RocmImageEditBackend`.

## Runtime Records

Files are written under ignored `runtime/cloud_evidence/`:

- environment logs with date, OS, ROCm tools, Python, PyTorch, HIP, device names, and memory availability;
- `rocm_device.json` after a successful tensor gate;
- synthetic model output, redacted config summary, inference metadata, and output SHA-256;
- `benchmark.json` and `benchmark.md` with warmups, synchronized measured runs, fixed seed and dimensions, latency statistics, success/failure counts, and observed or unavailable peak memory;
- `rocm_evidence_summary.json` after strict cross-checks.

No record contains source image bytes, an access token, a private model URL, or a full local model path. Use synthetic or properly authorized images.

## Required Formal Fields

Record GPU model, OS, ROCm version, PyTorch version, HIP version, model ID or local directory name, exact inference parameters, input/output dimensions, latency method and observations, peak memory status, consecutive results, output SHA-256, and UTC timestamp.

## Submission Review

Do not automatically add runtime files to Git. Manually select screenshots and summaries only after checking credentials, personal paths, user images, model license, hardware claims, and consistency with the recorded command output. Prompt templates and post-edit face detection are risk controls, not privacy guarantees.
