# Project Brief

## Competition Track

Track 1: Multimodal Content Creation Tool Development

## Current Status

The final project direction has not yet been selected.

This document defines the decision framework and the minimum information that must be completed before implementation begins.

## 1. Target User

Describe one clearly defined primary user group.

Avoid vague descriptions such as “all creators” or “everyone.”

Questions to answer:

- Who performs the creative task?
- In what situation do they perform it?
- What skills, time, hardware, or budget limitations do they have?
- Why are current tools insufficient?

## 2. Core Problem

Describe one concrete content-creation problem.

The problem should:

- occur repeatedly;
- produce a visible output;
- be understandable within a short demonstration;
- benefit from local GPU inference;
- be feasible within the hackathon period.

## 3. Input

Define exactly what the user provides.

Possible input types include:

- text;
- image;
- multiple images;
- short video;
- mask;
- style reference;
- configuration parameters.

Do not include unnecessary inputs.

## 4. Processing Workflow

Describe the complete input-processing-output workflow.

The workflow should include:

1. input validation;
2. preprocessing;
3. local AI inference;
4. deterministic post-processing;
5. quality checking;
6. result export;
7. error handling.

At least one key inference process must run locally on an AMD Radeon GPU using ROCm.

## 5. Output

Define what the user receives after completing the workflow.

The result should be directly usable rather than only a model preview.

Possible outputs include:

- generated images;
- edited images;
- enhanced images;
- short video clips;
- batch content packages;
- platform-specific assets;
- comparison sheets;
- downloadable result archives.

## 6. AMD Radeon GPU and ROCm Role

Specify:

- which model or inference stage runs on the AMD Radeon GPU;
- which framework is used;
- why local GPU execution matters;
- how ROCm compatibility will be validated;
- what evidence will be shown in the demonstration video.

The final implementation must not rely on a closed online API for its core functionality.

## 7. Minimum Viable Product

Define the smallest complete version that can be demonstrated from beginning to end.

The MVP must include:

- a clear input;
- a visible processing workflow;
- at least one local GPU inference step;
- a stable output;
- error handling;
- downloadable results;
- reproducible startup instructions.

## 8. Stretch Features

List optional features that may improve the score but are not required for the first complete version.

Stretch features must not block the MVP.

## 9. Explicit Non-Goals

List features that will deliberately not be built.

Examples:

- account systems;
- payment systems;
- social communities;
- model training from scratch;
- unnecessary agents;
- unrelated content modalities;
- features that cannot be demonstrated reliably.

## 10. Direction Selection Criteria

Every candidate project direction must be evaluated using the following criteria:

| Criterion | Weight |
|---|---:|
| Complete input-processing-output workflow | 25 |
| Practical user value | 20 |
| Innovation and memorability | 15 |
| Visual demonstration quality | 15 |
| AMD Radeon and ROCm feasibility | 15 |
| Completion probability within the hackathon | 10 |

A direction should not be selected only because it is related to a previous project or existing personal interest.

## 11. Open Decisions

Record unresolved decisions here.

Initial unresolved decisions:

- final project direction;
- primary user;
- core creation task;
- local inference model;
- ComfyUI or Diffusers backend;
- expected Radeon GPU model and VRAM;
- ROCm environment availability;
- team composition;
- final project name.
