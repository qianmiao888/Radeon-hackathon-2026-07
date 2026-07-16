# Local Development

> **CPU Placeholder Mode — AMD Radeon / ROCm validation pending**

Local development validates the application structure and deterministic CPU workflow. It does not establish AMD Radeon compatibility or competition evidence.

## Setup and Test

Windows:

```powershell
.\scripts\setup.ps1
.\scripts\test.ps1
```

Linux:

```bash
./scripts/setup.sh
./scripts/test.sh
```

The default environment installs `requirements-cpu.txt`, which includes `requirements-common.txt`. It does not install PyTorch, Diffusers, model weights, or a GPU-specific package.

## Backend Configuration

The UI defaults to `cpu`. Example files under `configs/` are templates, not validated model selections. A non-CPU backend requires either `model_id` or `model_path`.

```powershell
python scripts\verify_backend_config.py --config configs\backend.diffusers.example.json
```

Environment variables override JSON fields:

```text
SAFEREMIX_BACKEND
SAFEREMIX_MODEL_ID
SAFEREMIX_MODEL_PATH
SAFEREMIX_MODEL_DTYPE
SAFEREMIX_LOCAL_FILES_ONLY
SAFEREMIX_DEVICE
SAFEREMIX_NUM_INFERENCE_STEPS
SAFEREMIX_GUIDANCE_SCALE
SAFEREMIX_STRENGTH
SAFEREMIX_ALLOW_CPU_FALLBACK
```

Do not put an access token in JSON, the UI, shell history, logs, or the repository. `local_files_only` defaults to `true`; model loading happens only on the first explicit inference.

## Optional Local Model Test

This is deliberately excluded from normal tests:

```powershell
$env:SAFEREMIX_RUN_REAL_MODEL_TEST = "1"
python scripts\local_model_smoke_test.py --config <reviewed-config.json>
```

The script states: `This local test is not AMD Radeon / ROCm competition evidence.` CUDA success is useful development information but is not equivalent to HIP/ROCm validation.
