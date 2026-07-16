"""Lazy, configuration-driven adapter for standard Diffusers inpainting pipelines."""

from __future__ import annotations

import importlib
from collections.abc import Callable
from typing import Any

from PIL import Image

from ..device import DeviceInfo, detect_device
from ..model_config import ModelConfig
from ..prompts import build_prompt
from .base import BackendError

PipelineFactory = Callable[[str, dict[str, object]], Any]


class DiffusersInpaintBackend:
    """Standard masked-image editing with no import or model load at construction."""

    name = "diffusers-inpaint"

    def __init__(
        self,
        config: ModelConfig,
        *,
        pipeline_factory: PipelineFactory | None = None,
        torch_module: Any | None = None,
    ) -> None:
        self.config = config.validate()
        if self.config.backend not in {"diffusers", "rocm"}:
            raise BackendError("DiffusersInpaintBackend requires a diffusers or rocm config.")
        self._pipeline_factory = pipeline_factory
        self._torch_module = torch_module
        self._pipeline: Any | None = None
        self._actual_device: str | None = None
        self._device_info: DeviceInfo | None = None
        self._last_metadata: dict[str, object] = {}

    @property
    def is_loaded(self) -> bool:
        return self._pipeline is not None

    @property
    def last_metadata(self) -> dict[str, object]:
        return dict(self._last_metadata)

    def _import_torch(self) -> Any:
        if self._torch_module is not None:
            return self._torch_module
        try:
            self._torch_module = importlib.import_module("torch")
        except (ImportError, ModuleNotFoundError, OSError) as exc:
            raise BackendError(
                "The Diffusers backend requires PyTorch. Install a device-compatible "
                "PyTorch build, then verify the backend configuration again."
            ) from exc
        return self._torch_module

    def _resolve_device(self, torch_module: Any) -> tuple[str, DeviceInfo]:
        info = detect_device(torch_module)
        requested = self.config.device
        if requested == "auto":
            if info.accelerator_available and info.device_index is not None:
                resolved = f"cuda:{info.device_index}"
            elif self.config.allow_cpu_fallback:
                resolved = "cpu"
            else:
                raise BackendError(
                    "Automatic device selection found no accelerator. Set device='cpu' for "
                    "an intentional CPU model test, or set SAFEREMIX_ALLOW_CPU_FALLBACK=1 "
                    "for an explicitly labelled fallback."
                )
        elif requested == "cuda":
            resolved = (
                f"cuda:{info.device_index}"
                if info.device_index is not None
                else "cuda"
            )
        else:
            resolved = requested

        if resolved.startswith("cuda") and not info.accelerator_available:
            if self.config.allow_cpu_fallback:
                resolved = "cpu"
            else:
                raise BackendError(
                    f"Device '{requested}' was requested, but PyTorch reports no available "
                    "accelerator. Set SAFEREMIX_ALLOW_CPU_FALLBACK=1 only if an explicitly "
                    "labelled CPU result is acceptable."
                )
        return resolved, info

    def _load_pipeline(self) -> Any:
        if self._pipeline is not None:
            return self._pipeline
        torch_module = self._import_torch()
        device, info = self._resolve_device(torch_module)
        source = self.config.model_path or self.config.model_id
        if not source:
            raise BackendError(
                "No model was configured. Set SAFEREMIX_MODEL_PATH or SAFEREMIX_MODEL_ID."
            )

        dtype = getattr(torch_module, self.config.dtype, None)
        if dtype is None:
            raise BackendError(
                f"The installed PyTorch build does not expose dtype {self.config.dtype}."
            )
        load_kwargs: dict[str, object] = {
            "torch_dtype": dtype,
            "local_files_only": self.config.local_files_only,
        }
        if self.config.revision:
            load_kwargs["revision"] = self.config.revision
        if self.config.variant:
            load_kwargs["variant"] = self.config.variant
        if not self.config.safety_checker_enabled:
            load_kwargs.update(safety_checker=None, requires_safety_checker=False)

        try:
            if self._pipeline_factory is not None:
                pipeline = self._pipeline_factory(source, load_kwargs)
            else:
                try:
                    diffusers = importlib.import_module("diffusers")
                except (ImportError, ModuleNotFoundError) as exc:
                    raise BackendError(
                        "The Diffusers backend is selected, but diffusers is not installed. "
                        "Install requirements-diffusers.txt; CPU mode remains available."
                    ) from exc
                pipeline_class = getattr(diffusers, "AutoPipelineForInpainting", None)
                if pipeline_class is None:
                    pipeline_class = getattr(diffusers, "StableDiffusionInpaintPipeline", None)
                if pipeline_class is None:
                    raise BackendError(
                        "The installed diffusers package has no supported inpainting pipeline."
                    )
                pipeline = pipeline_class.from_pretrained(source, **load_kwargs)

            if self.config.enable_attention_slicing and hasattr(
                pipeline, "enable_attention_slicing"
            ):
                pipeline.enable_attention_slicing()
            if self.config.enable_vae_slicing and hasattr(pipeline, "enable_vae_slicing"):
                pipeline.enable_vae_slicing()
            if self.config.enable_cpu_offload:
                if not hasattr(pipeline, "enable_model_cpu_offload"):
                    raise BackendError("This pipeline does not support model CPU offload.")
                pipeline.enable_model_cpu_offload()
            elif hasattr(pipeline, "to"):
                pipeline.to(device)
        except BackendError:
            raise
        except Exception as exc:
            raise BackendError(
                "Model loading failed. Check the model path or ID, access permissions, "
                "local_files_only setting, dtype, available memory, and installed versions. "
                f"Technical type: {type(exc).__name__}."
            ) from exc

        self._pipeline = pipeline
        self._actual_device = device
        self._device_info = info
        return pipeline

    def edit(
        self,
        image: Image.Image,
        mask: Image.Image,
        mode: str,
        seed: int | None = None,
        *,
        num_inference_steps: int | None = None,
        guidance_scale: float | None = None,
        strength: float | None = None,
        additional_description: str | None = None,
        artistic_style: str = "paper-cut",
        **kwargs: Any,
    ) -> Image.Image:
        del kwargs
        image_rgb = image.convert("RGB")
        mask_l = mask.convert("L")
        if mask_l.size != image_rgb.size:
            mask_l = mask_l.resize(image_rgb.size, Image.Resampling.NEAREST)
        prompt = build_prompt(
            mode,
            additional_description=additional_description,
            artistic_style=artistic_style,
        )
        steps = int(num_inference_steps or self.config.default_steps)
        guidance = float(
            self.config.default_guidance_scale
            if guidance_scale is None
            else guidance_scale
        )
        edit_strength = float(
            self.config.default_strength if strength is None else strength
        )
        if not 1 <= steps <= 200 or not 0 <= guidance <= 30 or not 0 <= edit_strength <= 1:
            raise BackendError("Inference settings are outside the validated configuration range.")

        pipeline = self._load_pipeline()
        torch_module = self._import_torch()
        generator = None
        if seed is not None and hasattr(torch_module, "Generator"):
            try:
                generator = torch_module.Generator(device=self._actual_device).manual_seed(
                    int(seed)
                )
            except (RuntimeError, TypeError):
                generator = torch_module.Generator().manual_seed(int(seed))

        call_kwargs: dict[str, object] = {
            "prompt": prompt.prompt,
            "negative_prompt": prompt.negative_prompt,
            "image": image_rgb,
            "mask_image": mask_l,
            "num_inference_steps": steps,
            "guidance_scale": guidance,
            "strength": edit_strength,
        }
        if generator is not None:
            call_kwargs["generator"] = generator
        try:
            response = pipeline(**call_kwargs)
            images = response.images if hasattr(response, "images") else response["images"]
            output = images[0]
            if not isinstance(output, Image.Image):
                raise TypeError("Pipeline output is not a Pillow image")
            output = output.convert("RGB")
            if output.size != image_rgb.size:
                output = output.resize(image_rgb.size, Image.Resampling.LANCZOS)
        except Exception as exc:
            message = str(exc).lower()
            if "out of memory" in message or "cannot allocate memory" in message:
                raise BackendError(
                    "Inference ran out of memory. Lower the input resolution or inference "
                    "steps, use a smaller model, or enable attention/VAE slicing or CPU offload."
                ) from exc
            raise BackendError(
                "Diffusers inference failed without fallback. Review the local development log "
                f"for {type(exc).__name__} and verify model/pipeline compatibility."
            ) from exc

        info = self._device_info or detect_device(torch_module)
        cpu_fallback = self._actual_device == "cpu" and self.config.device != "cpu"
        self._last_metadata = {
            "backend": self.name,
            "device": self._actual_device or "unavailable",
            "device_name": info.device_name,
            "is_rocm": info.is_rocm and self._actual_device != "cpu",
            "hip_version": info.hip_version,
            "cuda_version": info.cuda_version,
            "model": self.config.model_id or _path_name(self.config.model_path),
            "dtype": self.config.dtype,
            "num_inference_steps": steps,
            "guidance_scale": guidance,
            "strength": edit_strength,
            "seed": seed,
            "cpu_fallback": cpu_fallback,
            "amd_rocm_validated": False,
        }
        return output


def _path_name(path: str | None) -> str | None:
    """Return only a local model directory name for logs and evidence summaries."""

    if not path:
        return None
    normalized = path.rstrip("/\\")
    return normalized.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
