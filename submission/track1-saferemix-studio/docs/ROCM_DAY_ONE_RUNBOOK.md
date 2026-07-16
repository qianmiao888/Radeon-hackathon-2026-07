# ROCm Day One Runbook

Each gate must pass in order. Do not convert local CUDA or CPU results into AMD evidence.

## Gate 1 — Environment

```bash
chmod +x scripts/*.sh
./scripts/cloud_bootstrap.sh
./scripts/cloud_environment_probe.sh
python3 scripts/cloud_verify_rocm.py
```

Pass only when `torch.version.hip` is non-empty, at least one device is visible, and the synchronized tensor result is correct.

## Gate 2 — Code Migration

```bash
./scripts/cloud_install_project.sh
./scripts/cloud_run_cpu_smoke.sh
```

Pass only when all existing and new tests, the CPU smoke workflow, and package/export checks pass. This gate does not prove GPU inference.

## Gate 3 — Minimum Model

Review `MODEL_SELECTION_MATRIX.md`, preserve the image's ROCm PyTorch build, install `requirements-diffusers.txt`, obtain one explicitly selected open model, and create a private runtime config from the example.

```bash
./scripts/cloud_install_project.sh --with-diffusers
python3 scripts/verify_backend_config.py --config <reviewed-rocm-config.json>
python3 scripts/cloud_model_smoke_test.py --config <reviewed-rocm-config.json>
```

Pass only when model loading and synthetic masked editing succeed, the output is non-empty, and metadata records a real HIP device. Loading alone is not validation.

## Gate 4 — Three Consecutive Inferences

```bash
python3 scripts/cloud_benchmark.py --config <reviewed-rocm-config.json> --warmup 1 --runs 3
```

Pass only with three consecutive readable outputs, no process crash, no silent CPU fallback, and synchronized timing. Treat the observations as specific to the recorded configuration.

## Gate 5 — Web UI

```bash
SAFEREMIX_BACKEND=rocm python3 app.py --host 127.0.0.1 --port 7860
```

Provide the reviewed config path in Advanced settings. Pass only when the UI shows real ROCm state and upload, mask, inference, quality, multi-size output, and ZIP export all work. `amd_rocm_validated=true` may appear only after that run succeeds.

## Gate 6 — Competition Evidence

```bash
python3 scripts/collect_rocm_evidence.py
```

Capture and manually review terminal environment output, GPU information, UI inference, multiple outputs, benchmark context, screenshots, recording, and the sanitized log summary. Keep runtime evidence ignored until selected materials are reviewed for submission.
