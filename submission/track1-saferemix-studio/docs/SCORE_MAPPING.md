# Official Score Mapping

## Scope

This document maps SafeRemix Studio to the official 100-point structure without adding or changing scoring categories. CPU evidence is separated from AMD Radeon evidence that remains pending.

## Complete Input-Processing-Output Workflow — 40 Points

Pre-GPU evidence completed:

- supported upload, validation, EXIF correction, and safe resizing;
- visible detection, mask confirmation, edit, verification, reframing, and export;
- local CPU face detection and deterministic edit execution;
- friendly handling for invalid images, empty masks, and unavailable ROCm backend;
- usable image files, report, comparison, and ZIP download;
- README, scripts, unit tests, and smoke test for reproducibility.

AMD evidence pending:

- replace the key edit with actual local AMD Radeon / ROCm inference;
- reproduce the final end-to-end workflow in the official environment.

## Innovation and Fun of the Creative Scenario — 20 Points

Pre-GPU evidence completed:

- privacy-aware recreation is a guided workflow, not a generic generation interface;
- users explicitly review the proposed edit mask;
- Natural Remove and Artistic Replacement provide visibly different choices;
- comparison and platform ratios make the concept quickly understandable.

Pending evidence:

- multiple coherent GPU-backed examples;
- final short demonstration showing meaningful creative variation.

## Practical Application and Social Value — 20 Points

Pre-GPU evidence completed:

- the user is someone publishing real-life photographs;
- the recurring task is reducing exposure of bystanders or sensitive regions;
- local-first processing avoids a closed online API for the core workflow;
- exports are directly usable outside the interface;
- warnings prevent claims of guaranteed privacy or legal anonymization.

Pending evidence:

- feedback on real authorized use cases;
- measured hardware, time, and usability constraints for the final backend.

## Clear, Stable, and Diverse Outputs on AMD Radeon GPU — 20 Points

Pre-GPU preparation completed:

- backend boundary and honest ROCm stub;
- deterministic test inputs, output formats, quality checks, and evidence fields;
- migration checklist for repeated tests and environment recording.

AMD evidence pending in full:

- actual AMD Radeon GPU and ROCm execution;
- recorded GPU, OS, ROCm, PyTorch or framework, and dependency versions;
- three consecutive stable inference runs;
- measured latency and VRAM;
- multiple clear inputs and meaningfully diverse outputs;
- visible execution proof in the demonstration video.

The CPU placeholder does not claim evidence or points for the Radeon-output category.
