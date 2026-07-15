"""Backend selection for CPU development and future ROCm integration."""

from __future__ import annotations

from .base import BackendError, ImageEditBackend
from .cpu_placeholder import CpuPlaceholderBackend
from .rocm_stub import RocmBackendStub


def create_backend(name: str) -> ImageEditBackend:
    normalized = name.strip().lower()
    if normalized in {"cpu", "cpu-placeholder"}:
        return CpuPlaceholderBackend()
    if normalized in {"rocm", "amd-rocm"}:
        return RocmBackendStub()
    raise BackendError(
        f"Unknown backend '{name}'. Set SAFEREMIX_BACKEND to 'cpu' or 'rocm'."
    )


__all__ = [
    "BackendError",
    "CpuPlaceholderBackend",
    "ImageEditBackend",
    "RocmBackendStub",
    "create_backend",
]
