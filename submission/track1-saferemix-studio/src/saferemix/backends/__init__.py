"""Lazy backend registry for CPU, generic Diffusers, and enforced ROCm paths."""

from __future__ import annotations

from .base import BackendError, ImageEditBackend
from .cpu_placeholder import CpuPlaceholderBackend
from .diffusers_inpaint import DiffusersInpaintBackend
from .rocm_image_edit import RocmImageEditBackend
from .rocm_stub import RocmBackendStub
from ..model_config import ModelConfig


def _cpu_factory(config: ModelConfig) -> ImageEditBackend:
    del config
    return CpuPlaceholderBackend()


BACKEND_REGISTRY = {
    "cpu": _cpu_factory,
    "diffusers": DiffusersInpaintBackend,
    "rocm": RocmImageEditBackend,
}


def create_backend(config: ModelConfig | str) -> ImageEditBackend:
    if isinstance(config, str):
        normalized = "cpu" if config.strip().lower() == "cpu-placeholder" else config
        try:
            config = ModelConfig(backend=normalized).validate()
        except ValueError as exc:
            raise BackendError(str(exc)) from exc
    try:
        config = config.validate()
    except ValueError as exc:
        raise BackendError(str(exc)) from exc
    factory = BACKEND_REGISTRY.get(config.backend)
    if factory is None:
        raise BackendError(
            f"Unknown backend '{config.backend}'. Choose cpu, diffusers, or rocm."
        )
    return factory(config)


__all__ = [
    "BackendError",
    "CpuPlaceholderBackend",
    "DiffusersInpaintBackend",
    "ImageEditBackend",
    "RocmImageEditBackend",
    "RocmBackendStub",
    "create_backend",
]
