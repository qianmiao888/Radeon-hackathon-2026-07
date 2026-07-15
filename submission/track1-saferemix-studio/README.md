# SafeRemix Studio

**Local Privacy-Aware Content Recreation**

> **CPU Placeholder Mode — AMD Radeon / ROCm validation pending**

SafeRemix Studio is a local-first Track 1 workflow for people who want to publish real-life photographs while reducing the risk of exposing bystanders or sensitive visual information. It guides the user through:

`Upload → Detect → Confirm Mask → Edit → Verify → Reframe → Export`

**AMD Radeon and ROCm execution has not yet been validated because the official development resource is still pending.** No GPU model, performance, memory use, ROCm version, or output quality is claimed by this pre-GPU implementation.

## Competition Track

2026 AMD AI DevMaster Hackathon — Track 1: Multimodal Content Creation Tool Development.

## Current Development Status

The application currently runs a complete deterministic CPU workflow. OpenCV Haar Cascade proposes face regions, the user confirms or supplements the mask, and a CPU placeholder backend creates a natural or artistic edit. The application then performs risk-oriented checks and exports usable aspect ratios.

The CPU editor validates the workflow and is not the final generative model. The future key inference stage is local masked image editing with an open-source model on AMD Radeon through ROCm.

## CPU Placeholder Capabilities

- JPG, JPEG, PNG, and WEBP input
- EXIF orientation correction and bounded image resizing
- OpenCV Haar Cascade face-box proposals
- automatic elliptical masks
- uploaded black-and-white manual masks
- combined-mask expansion and feathering
- deterministic Natural Remove using OpenCV Telea inpainting
- deterministic Artistic Replacement using paper-like color, texture, and silhouette design
- post-edit face re-detection and structured quality checks
- original-ratio, 1:1, 4:5, and 9:16 outputs without stretching
- comparison sheet, JSON report, and downloadable ZIP
- friendly UI errors with technical details retained in local development logs

## Architecture

```text
Gradio UI
  → Validation
  → CPU Detection
  → Mask Composition
  → ImageEditBackend
      → CpuPlaceholderBackend (current)
      → RocmBackendStub (honest failure until implemented)
  → Quality and Risk Gate
  → Multi-format Export
```

Core processing is independent of Gradio. Detection and editing are separate interfaces, so the future ROCm implementation can replace the edit backend without rewriting validation, masks, quality checks, or export.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the detailed design.

## Windows Installation

Python 3.10 or newer is required.

```powershell
cd submission\track1-saferemix-studio
.\scripts\setup.ps1
```

The script creates `.venv` and installs only CPU dependencies. It does not install ROCm, PyTorch, plugins, or model weights.

## Linux Installation

The Linux scripts prepare migration, but have not yet been validated in the official Linux ROCm environment.

```bash
cd submission/track1-saferemix-studio
chmod +x scripts/*.sh
./scripts/setup.sh
```

## Run

Windows:

```powershell
.\scripts\run.ps1
```

Linux:

```bash
./scripts/run.sh
```

Direct invocation and optional host/port settings are also supported:

```powershell
.\.venv\Scripts\python.exe app.py --host 127.0.0.1 --port 7860
```

Environment variables are `SAFEREMIX_HOST`, `SAFEREMIX_PORT`, and `SAFEREMIX_BACKEND`. The backend defaults to `cpu`. Setting it to `rocm` currently produces an actionable error rather than simulated inference. The application never enables a public Gradio share link.

## Test

Windows:

```powershell
.\scripts\test.ps1
```

Linux:

```bash
./scripts/test.sh
```

Individual validation commands:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\create_sample_assets.py
.\.venv\Scripts\python.exe scripts\smoke_test.py
.\.venv\Scripts\python.exe -m compileall app.py src tests scripts
```

All tests use programmatically generated images. They require no network images, personal photographs, model downloads, or GUI interaction.

## Input and Output Example

Run `python scripts/create_sample_assets.py` to create a synthetic landscape-style input and a matching white-on-black manual mask under the ignored `runtime/` directory. The example contains no personal information.

The output ZIP contains:

```text
original_ratio.png
square_1x1.png
portrait_4x5.png
vertical_9x16.png
comparison.png
processing_report.json
README.txt
```

White mask pixels identify regions to edit; black pixels are preserved. Uploaded masks are resized and binarized automatically. The report is a development risk check, not privacy certification.

## Repository Structure

```text
app.py                    Gradio entry point
src/saferemix/            UI-independent application modules
src/saferemix/backends/   CPU implementation and ROCm stub
tests/                    synthetic, non-GUI pytest coverage
scripts/                  setup, run, test, sample, and smoke scripts
docs/                     architecture, scoring, migration, and limitations
assets/                   tracked placeholders only
runtime/                  ignored generated development artifacts
```

## Backend Abstraction

`ImageEditBackend.edit(image, mask, mode, seed)` is the stable boundary. Business code does not call `.cuda()`, assume a device number, or name a specific GPU. `CpuPlaceholderBackend` supports the complete workflow now. `RocmBackendStub` imports no model and fails clearly if selected.

## Future AMD Radeon / ROCm Integration

After official access is available, follow [docs/ROCM_MIGRATION_PLAN.md](docs/ROCM_MIGRATION_PLAN.md). The first tasks are to record the real environment, verify device visibility, run minimal local generation, and test masked editing before choosing or pinning a model stack. Only measured results will be documented.

## Known Limitations

- Haar Cascade can miss faces and produce false detections.
- A face not detected after editing is not proof of anonymity.
- Uploaded manual masks require user judgment.
- CPU inpainting works best on simple backgrounds and is not a generative model.
- Artistic Replacement is a deterministic visual placeholder.
- Generated outputs can contain artifacts.
- Large images are resized to a bounded working resolution.
- Linux and AMD Radeon / ROCm execution remain unvalidated.

## Privacy Disclaimer

SafeRemix Studio aims to reduce the risk of exposing identifiable or sensitive visual information. It does not guarantee absolute anonymity or legal anonymization. Review every mask and output, use only properly authorized images, and follow applicable consent and privacy requirements. Local execution reduces upload exposure but does not eliminate all privacy, device, or operational risks.

Uploaded source images are decoded in memory and are not permanently stored by default. Export workspaces use a project runtime directory or system temporary directory and provide cleanup behavior.

## No Closed Online API

The core workflow uses local open-source libraries and does not call a closed online API. No database, cloud storage, model training, or model-weight download is part of the CPU stage.

## License

Released under the MIT License. See [LICENSE](LICENSE).
