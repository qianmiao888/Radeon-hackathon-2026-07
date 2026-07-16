"""Cheap, serializable PyTorch device discovery without hardware assumptions."""

from __future__ import annotations

import importlib
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class DeviceInfo:
    backend: str
    torch_available: bool
    accelerator_available: bool
    device_type: str
    device_index: int | None
    device_name: str | None
    torch_version: str | None
    hip_version: str | None
    cuda_version: str | None
    is_rocm: bool
    is_cuda: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)

    def summary(self) -> str:
        if not self.torch_available:
            return "CPU — PyTorch is not installed"
        if self.is_rocm:
            return (
                f"ROCm/HIP accelerator — {self.device_name or 'unnamed device'} "
                f"(HIP {self.hip_version})"
            )
        if self.is_cuda:
            return (
                f"NVIDIA CUDA accelerator — {self.device_name or 'unnamed device'} "
                f"(CUDA {self.cuda_version}) — not ROCm evidence"
            )
        return f"CPU — PyTorch {self.torch_version or 'version unavailable'}"


_AUTO_IMPORT = object()


def detect_device(torch_module: Any = _AUTO_IMPORT) -> DeviceInfo:
    """Inspect PyTorch runtime metadata without allocating tensors or running inference."""

    if torch_module is _AUTO_IMPORT:
        try:
            torch_module = importlib.import_module("torch")
        except (ImportError, ModuleNotFoundError, OSError):
            torch_module = None

    if torch_module is None:
        return DeviceInfo(
            backend="cpu",
            torch_available=False,
            accelerator_available=False,
            device_type="cpu",
            device_index=None,
            device_name=None,
            torch_version=None,
            hip_version=None,
            cuda_version=None,
            is_rocm=False,
            is_cuda=False,
        )

    version = getattr(torch_module, "version", None)
    hip_version = _clean_version(getattr(version, "hip", None))
    cuda_version = _clean_version(getattr(version, "cuda", None))
    torch_version = _clean_version(getattr(torch_module, "__version__", None))
    cuda_api = getattr(torch_module, "cuda", None)
    try:
        accelerator_available = bool(cuda_api and cuda_api.is_available())
        device_count = int(cuda_api.device_count()) if accelerator_available else 0
    except (AttributeError, RuntimeError):
        accelerator_available = False
        device_count = 0

    device_index = 0 if device_count > 0 else None
    device_name: str | None = None
    if device_index is not None:
        try:
            device_name = str(cuda_api.get_device_name(device_index))
        except (AttributeError, RuntimeError):
            device_name = None

    is_rocm = bool(accelerator_available and hip_version)
    is_cuda = bool(accelerator_available and cuda_version and not is_rocm)
    backend = "rocm" if is_rocm else "cuda" if is_cuda else "cpu"
    return DeviceInfo(
        backend=backend,
        torch_available=True,
        accelerator_available=accelerator_available,
        device_type="cuda" if accelerator_available else "cpu",
        device_index=device_index,
        device_name=device_name,
        torch_version=torch_version,
        hip_version=hip_version,
        cuda_version=cuda_version,
        is_rocm=is_rocm,
        is_cuda=is_cuda,
    )


def _clean_version(value: object) -> str | None:
    if value is None:
        return None
    cleaned = str(value).strip()
    return cleaned or None


def device_summary(info: DeviceInfo | None = None) -> str:
    return (info or detect_device()).summary()
