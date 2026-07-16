"""ROCm-enforced Diffusers image editing backend."""

from __future__ import annotations

from typing import Any

from PIL import Image

from ..device import detect_device
from ..model_config import ModelConfig
from .base import BackendError
from .diffusers_inpaint import DiffusersInpaintBackend, PipelineFactory

NO_HIP_ERROR = (
    "ROCm backend requested, but the current PyTorch build does not expose a HIP runtime."
)


class RocmImageEditBackend(DiffusersInpaintBackend):
    name = "rocm-image-edit"

    def __init__(
        self,
        config: ModelConfig,
        *,
        pipeline_factory: PipelineFactory | None = None,
        torch_module: Any | None = None,
    ) -> None:
        if config.backend != "rocm":
            raise BackendError("RocmImageEditBackend requires backend='rocm'.")
        info = detect_device(torch_module) if torch_module is not None else detect_device()
        if not info.hip_version:
            raise BackendError(NO_HIP_ERROR)
        if not info.accelerator_available or info.device_index is None:
            raise BackendError(
                "ROCm PyTorch exposes a HIP runtime, but no usable accelerator is visible."
            )
        super().__init__(
            config,
            pipeline_factory=pipeline_factory,
            torch_module=torch_module,
        )

    def edit(self, *args: Any, **kwargs: Any) -> Image.Image:
        output = super().edit(*args, **kwargs)
        metadata = self.last_metadata
        if not metadata.get("is_rocm") or metadata.get("device") == "cpu":
            raise BackendError("ROCm inference did not execute on a verified HIP device.")
        metadata.update(
            backend=self.name,
            amd_rocm_validated=True,
        )
        self._last_metadata = metadata
        return output
