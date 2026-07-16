# Model Selection Matrix

No model is selected or claimed compatible before real Radeon Cloud testing. Fill observed values and exact revisions during Gate 3.

| Criterion | Meaning |
| --- | --- |
| Open-source license | Commercial/demo use clarity |
| Inpainting support | Native mask-based editing |
| ROCm compatibility | Standard PyTorch/Diffusers path |
| VRAM requirement | Expected single-GPU feasibility |
| Model size | Download and startup cost |
| Output quality | Background completion and artistic replacement |
| Dependency risk | Custom CUDA ops or special plugins |
| Inference speed | Suitability for a 3–5 minute demo |
| Offline operation | No closed API |
| Reproducibility | Revision pinning and startup documentation |

## Candidate Classes

| Class | Expected benefit | Main validation questions | Status |
| --- | --- | --- | --- |
| SD 1.5 inpainting class | Mature native mask workflow and comparatively bounded size | License/revision, output quality, current Diffusers compatibility | Pending |
| SDXL inpainting class | Potentially stronger composition and detail | Actual VRAM, latency, dtype, stability on the assigned instance | Pending |
| Lightweight/distilled inpainting class | Lower startup and demo-time cost | Native mask support, license clarity, quality trade-off, custom-op risk | Pending |
| Image-to-image fallback | Wider model availability | Mask fidelity, preservation outside the region, pipeline-specific arguments | Pending |
| Deterministic CPU fallback | Reproducible diagnostic workflow with no model | Not generative and not AMD evidence | Completed locally |

## Selection Method

1. Confirm HIP PyTorch and the tensor gate.
2. Verify license and official model documentation before download.
3. Prefer a standard `AutoPipelineForInpainting` or compatible Diffusers pipeline.
4. Start with bounded synthetic input and `local_files_only=true` after download/cache preparation.
5. Record exact model ID or safe local directory name, revision, dtype, dependencies, input size, and parameters.
6. Require three successful runs without silent CPU fallback before UI integration.

Exclude models that require custom CUDA operators, a closed API, video generation for first validation, an unclear license, or more memory than the actual instance can provide.
