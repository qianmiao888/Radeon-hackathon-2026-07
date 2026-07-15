# Demonstration Script Draft

Target duration: 3–5 minutes. AMD footage and measured claims must remain blank until actual validation.

## 0:00–0:25 — Problem

Show a synthetic or properly authorized real-life photograph. Explain that bystanders and sensitive regions can make public sharing risky. Mosaics harm the visual result, while uploading sensitive originals to online tools can create additional concerns.

## 0:25–0:50 — Product Concept

Introduce SafeRemix Studio and the local-first flow:

`Upload → Detect → Confirm Mask → Edit → Verify → Reframe → Export`

State that the goal is to reduce exposure risk, not guarantee anonymity.

## 0:50–2:20 — Full Workflow

1. Upload a supported image.
2. Show EXIF-safe validation and the original preview.
3. Show proposed face boxes and explain detector limitations.
4. Upload or confirm the white-on-black manual mask.
5. Adjust expansion and feathering.
6. Run Natural Remove, then Artistic Replacement.
7. Review the post-edit detection and quality report.
8. Download the result package.

During the CPU-stage rehearsal, keep the status banner visible: **CPU Placeholder Mode — AMD Radeon / ROCm validation pending.**

## 2:20–3:10 — Output Diversity

Show the original ratio, 1:1, 4:5, and 9:16 files. Explain that the image is contained without stretching and a blurred background fills the target frame. Compare the two placeholder modes and note that final GPU-backed quality remains pending.

## 3:10–3:50 — AMD Radeon / ROCm Evidence — Pending

Do not record this section before validation. It must eventually show:

- actual GPU and environment information;
- device visibility;
- a real masked edit running locally;
- measured latency and VRAM with the method shown;
- three consecutive stable runs;
- final outputs from multiple inputs.

## 3:50–4:30 — Value and Limitations

Explain the value of a local-first, reviewable workflow and directly usable exports. Close with the limitations: detection can miss faces, outputs can contain artifacts, user review is required, local execution does not eliminate privacy risk, and absolute anonymity is not guaranteed.
