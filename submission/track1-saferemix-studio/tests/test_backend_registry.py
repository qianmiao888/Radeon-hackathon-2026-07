from __future__ import annotations

from types import SimpleNamespace

import pytest

from saferemix.backends import (
    BackendError,
    CpuPlaceholderBackend,
    DiffusersInpaintBackend,
    RocmImageEditBackend,
    create_backend,
)
from saferemix.model_config import ModelConfig


class FakeCuda:
    def is_available(self):
        return True

    def device_count(self):
        return 1

    def get_device_name(self, index):
        return "fake AMD device"


def test_cpu_backend_registry_needs_no_torch() -> None:
    assert isinstance(create_backend(ModelConfig()), CpuPlaceholderBackend)


def test_diffusers_registry_does_not_load_model() -> None:
    backend = create_backend(
        ModelConfig(backend="diffusers", model_id="owner/model").validate()
    )
    assert isinstance(backend, DiffusersInpaintBackend)
    assert backend.is_loaded is False


def test_unknown_backend_fails_immediately() -> None:
    with pytest.raises(BackendError, match="Unsupported backend"):
        create_backend("unknown")


def test_rocm_backend_accepts_injected_hip_runtime() -> None:
    torch_module = SimpleNamespace(
        __version__="test",
        version=SimpleNamespace(hip="6.test", cuda=None),
        cuda=FakeCuda(),
    )
    backend = RocmImageEditBackend(
        ModelConfig(backend="rocm", model_id="owner/model").validate(),
        torch_module=torch_module,
        pipeline_factory=lambda source, options: object(),
    )
    assert backend.is_loaded is False
