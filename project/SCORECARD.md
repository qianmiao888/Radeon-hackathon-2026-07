# Competition Scorecard

## Official Scoring Structure

Total: 100 points

### 1. Functional Completeness and Application Value — 80 Points

#### Complete Input-Processing-Output Workflow — 40 Points

Official evidence required:

- the user can provide a valid input;
- the system performs a visible sequence of processing steps;
- at least one key inference process runs locally;
- the system produces a usable output;
- invalid input and inference failures are handled;
- the output can be viewed and downloaded;
- the workflow can be reproduced from the README.

SafeRemix pre-GPU evidence:

- complete `Upload → Detect → Confirm Mask → Edit → Verify → Reframe → Export` CPU workflow;
- input validation, EXIF correction, safe resizing, and friendly errors;
- local OpenCV face detection and deterministic CPU editing;
- uploaded manual-mask fallback and combined-mask preview;
- two visibly different placeholder edit modes;
- structured quality report, comparison sheet, four output ratios, and ZIP export;
- automated tests, smoke test, and reproducible scripts.

Pending AMD evidence:

- a key generative edit running locally on AMD Radeon through ROCm;
- measured reproducibility of the final GPU-backed workflow.

#### Innovation and Fun of the Creative Scenario — 20 Points

Official evidence required:

- a clearly defined creation mechanism;
- a meaningful difference from a generic text-to-image or image-to-image interface;
- visually memorable results;
- multiple examples showing the concept;
- a demonstration that can be understood within one minute.

SafeRemix pre-GPU evidence:

- a privacy-aware recreation workflow rather than a generic prompt box;
- explicit mask confirmation before editing;
- natural removal and artistic replacement as distinct visual choices;
- comparison and aspect-ratio outputs designed for a short visual demonstration.

Pending evidence:

- final GPU-generated examples across multiple inputs;
- evidence that the selected local model improves coherence over CPU placeholders;
- final one-minute demonstration segment.

#### Practical Application and Social Value — 20 Points

Official evidence required:

- a specific target user;
- a recurring real-world task;
- a credible explanation of time, cost, privacy, accessibility, or skill benefits;
- at least one realistic usage example;
- outputs that can be used outside the demo.

SafeRemix pre-GPU evidence:

- a defined user who publishes real-life photographs;
- a recurring need to reduce exposure of bystanders and sensitive regions;
- local-first architecture that avoids a closed online API for core functionality;
- downloadable, platform-ready aspect ratios and a review report;
- explicit limitations and a mandatory user-review message.

Pending evidence:

- user feedback on the final GPU-backed results;
- measured local processing performance and practical hardware limits.

### 2. Performance on AMD Radeon GPU — 20 Points

#### Clear, Stable, and Diverse Outputs — 20 Points

Official evidence required:

- the key inference process runs on an AMD Radeon GPU;
- ROCm is used;
- the GPU model, ROCm version, PyTorch version, and environment are recorded;
- multiple inputs are tested;
- multiple outputs are produced;
- outputs are clear;
- repeated execution is stable;
- diversity is demonstrated through meaningful variation rather than only random seeds.

Pre-GPU engineering completed:

- backend abstraction isolates the future ROCm implementation;
- the ROCm stub fails clearly and never simulates inference;
- deterministic sample assets, quality gates, export formats, and test cases are ready;
- the migration checklist defines environment recording and repeated-run evidence.

AMD evidence pending in full:

- actual Radeon device visibility and ROCm execution;
- recorded GPU, OS, ROCm, framework, and dependency versions;
- latency and VRAM measurements;
- three consecutive stable inference runs;
- diverse, clear outputs from multiple inputs;
- visible GPU execution evidence in the demonstration video.

No points in this category are claimed from CPU placeholder execution.

## Project Evaluation Record

The original candidate comparison framework is retained below. It is a planning aid and does not change the official scoring weights.

| Candidate Direction | Workflow /40 | Innovation /20 | Value /20 | Radeon Output /20 | Completion Risk | Total |
|---|---:|---:|---:|---:|---|---:|
| SafeRemix Studio | Evidence tracked above | Evidence tracked above | Evidence tracked above | Pending GPU access | Managed by CPU-first workflow | Not self-scored |
| Product-preserving marketing asset generation | Not implemented | Not implemented | Not implemented | Not tested | Backup only | Not scored |

## Minimum Submission Evidence

Before final submission, confirm that the repository contains:

- project introduction PDF;
- complete source code;
- README with environment setup, dependencies, and startup instructions;
- 3–5 minute demonstration video;
- proof of actual execution on an AMD Radeon GPU;
- ROCm adaptation explanation;
- PPT or poster;
- clear, stable, and diverse output examples;
- final Pull Request following the official naming requirement.

The pre-GPU repository does not claim that final submission evidence is complete.

## Current Gate

Full GPU-backed implementation must not be represented as complete until:

1. the real AMD Radeon environment is recorded;
2. the key local inference process runs through ROCm;
3. likely compatibility risks are tested rather than assumed;
4. three consecutive inference runs complete successfully;
5. final demonstration outputs and execution evidence are captured.
