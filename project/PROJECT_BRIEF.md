# Project Brief

## Competition Track

Track 1: Multimodal Content Creation Tool Development

## Current Status

SafeRemix Studio has been selected as the project direction.

**CPU Placeholder Mode — AMD Radeon / ROCm validation pending.**

The pre-GPU implementation provides a deterministic, end-to-end development workflow. AMD Radeon execution, ROCm compatibility, performance, and output quality remain unvalidated until the official development resource becomes available.

## 1. Target User

The primary users are people who want to publish real-life photographs while reducing the exposure of bystanders and sensitive visual information.

They may have limited editing time, limited image-editing skills, privacy concerns about uploading source photographs, or no budget for specialist retouching. Existing mosaic tools visibly damage the photograph, while online generative services require users to upload sensitive source material.

## 2. Core Problem

Users need a repeatable way to review potentially sensitive regions, apply a natural or artistic privacy-aware edit, verify the result, and export publication-ready aspect ratios.

The project is designed around one demonstrable workflow:

`Upload → Detect → Confirm Mask → Edit → Verify → Reframe → Export`

The project aims to reduce the risk of exposing identifiable or sensitive visual information. It does not promise legal anonymization or absolute anonymity.

## 3. Input

The user provides:

- one JPG, JPEG, PNG, or WEBP image;
- an optional black-and-white manual mask, where white means edit and black means preserve;
- a processing mode;
- mask expansion and feathering settings;
- requested output formats;
- an optional deterministic seed.

The application corrects EXIF orientation, validates content, rejects unsafe or invalid inputs, and safely resizes oversized images. Uploaded originals are not permanently stored by default.

## 4. Processing Workflow

The complete workflow is:

1. validate the image format, dimensions, pixel count, and decodability;
2. correct EXIF orientation and safely resize if required;
3. detect candidate faces with OpenCV Haar Cascade on CPU;
4. create an automatic mask and merge an optional user-provided mask;
5. expand and feather the combined mask;
6. edit through the backend interface;
7. run deterministic quality and privacy-risk checks;
8. reframe without stretching into required aspect ratios;
9. create a comparison sheet, structured report, and downloadable ZIP;
10. return friendly errors while retaining technical details in development logs.

The current backend uses deterministic CPU image processing. A future backend will replace the edit step with local masked image editing on an AMD Radeon GPU through ROCm.

## 5. Output

The user receives:

- an edited full-resolution image;
- original-ratio, 1:1, 4:5, and 9:16 PNG outputs;
- a comparison sheet showing input, mask preview, and edited result;
- a structured risk and quality report;
- a downloadable ZIP containing all required assets and limitations.

The outputs are development artifacts suitable for review and workflow testing, not proof of legal anonymization.

## 6. AMD Radeon GPU and ROCm Role

The planned key AMD inference stage is local masked image editing, inpainting, or image-to-image generation using an open-source model. The specific model and framework will be selected only after compatibility tests, with Diffusers and ComfyUI retained as candidates.

Local GPU execution matters because source photographs can remain under user control while a generative edit replaces sensitive areas with visually coherent content. Validation will record the actual GPU, operating system, ROCm version, framework version, device visibility, latency, memory use, stability, and output examples.

The demonstration will show visible environment evidence and actual local execution only after it has been measured. No AMD Radeon or ROCm execution is claimed in the current stage, and the core functionality will not use a closed online API.

## 7. Minimum Viable Product

The pre-GPU MVP includes:

- a single-image upload with clear validation;
- CPU face detection and automatic mask generation;
- a reliable uploaded manual-mask path;
- combined mask expansion and feathering;
- Natural Remove and Artistic Replacement CPU placeholder modes;
- a replaceable backend interface and an explicit ROCm stub;
- structured quality and privacy-risk checks;
- four non-distorted output ratios;
- a comparison sheet and downloadable ZIP;
- friendly error handling;
- automated tests and reproducible startup instructions.

The GPU-stage MVP will replace the edit backend with one validated local AMD Radeon / ROCm inference path while preserving the surrounding workflow.

## 8. Stretch Features

Optional features that must not block the MVP include:

- a compatible in-browser mask drawing editor;
- stronger local detection after the core ROCm path is stable;
- batch processing with explicit resource limits;
- additional deterministic artistic treatments;
- richer comparison and evidence views.

## 9. Explicit Non-Goals

The project will not build:

- account, payment, community, or cloud-storage systems;
- model training or LoRA training;
- autonomous agents;
- digital humans or text-to-video features;
- a closed-online-API dependency for core functionality;
- claims of guaranteed detection, legal anonymization, or absolute privacy;
- unrelated content modalities or features that cannot be demonstrated reliably.

## 10. Direction Selection Criteria

The selected direction was evaluated using the existing decision framework:

| Criterion | Weight | SafeRemix rationale |
|---|---:|---|
| Complete input-processing-output workflow | 25 | A visible seven-stage workflow ends in usable assets and a report. |
| Practical user value | 20 | It addresses a recurring privacy-aware publishing task. |
| Innovation and memorability | 15 | It replaces visible censorship with reviewed natural or artistic recreation. |
| Visual demonstration quality | 15 | Input, mask, edit, comparison, and reframed outputs are directly visible. |
| AMD Radeon and ROCm feasibility | 15 | The edit boundary is isolated for a future local masked-generation backend. |
| Completion probability within the hackathon | 10 | Deterministic CPU components de-risk the workflow before GPU access. |

The direction was selected for fit with the competition workflow and constraints, not because of a previous project or personal interest.

## 11. Open Decisions

The following decisions remain open until AMD Radeon cloud access is available:

- the final open-source masked-editing model;
- Diffusers or ComfyUI as the validated inference framework;
- the actual Radeon GPU model and available VRAM;
- the ROCm, operating system, and framework versions;
- acceptable measured latency and memory limits;
- whether a stronger detector is feasible without destabilizing the MVP;
- the final GPU-backed output examples and evidence capture.

The kill criterion is to switch the generative editing design if a stable ROCm-compatible masked image editing workflow cannot be demonstrated within the first 24 hours after Radeon Cloud access becomes available.
