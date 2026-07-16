# Radeon Cloud Upload Guide

> **Cloud-Ready Backend Integration Prepared — Actual ROCm inference pending**

## Create a Reviewed Package

```powershell
.\scripts\sync_to_cloud.ps1 -PackageOnly
```

The package contains source, requirements, scripts, docs, example configs, README, LICENSE, and `MANIFEST.json`. It excludes Git data, virtual environments, caches, runtime outputs, user assets, archives, logs, and common model-weight formats. Every included file has a size and SHA-256 entry. Suspected credentials and unexpected large files stop packaging.

## JupyterLab Workflow

1. Open Radeon Cloud and go to **Profile**.
2. Add a template and select a development-oriented ROCm/PyTorch image compatible with this image-editing workload.
3. Launch the instance and open its notebook/JupyterLab interface.
4. Open a terminal.
5. Upload the reviewed ZIP and extract it.
6. Enter `track1-saferemix-studio` and run `chmod +x scripts/*.sh`.
7. Run `./scripts/cloud_bootstrap.sh` and `./scripts/cloud_environment_probe.sh`.
8. Install the lightweight project and run `./scripts/cloud_run_cpu_smoke.sh`.
9. Run `python3 scripts/cloud_verify_rocm.py` before installing or loading a model.
10. Select a compatible open model, install only required Diffusers dependencies, and follow `ROCM_DAY_ONE_RUNBOOK.md`.
11. Download reviewed evidence needed for the submission.
12. **Destroy the instance when finished.** Closing the browser does not stop billing or quota consumption.

Do not choose a vLLM Model API template for this image-editing project. Do not substitute a free Qwen, DeepSeek, or other hosted text API for the core image inference.

## SSH Workflow

Create an ed25519 key locally and add only its public key to the cloud template. Never upload or commit the private key.

```powershell
ssh-keygen -t ed25519 -C "<local-label>"
.\scripts\sync_to_cloud.ps1 `
  -HostName "<cloud-host>" `
  -Port <ssh-port> `
  -UserName "<cloud-user>" `
  -RemoteDirectory "~/saferemix-upload"
```

Then connect with the host, port, and username supplied by the active instance, extract the uploaded ZIP, and follow the same gates. The helper stores no password or private key and never destroys an instance.

Running instances continuously consume allocation. Stop work, retrieve reviewed evidence, and use **Destroy Instance** when the session is complete.
