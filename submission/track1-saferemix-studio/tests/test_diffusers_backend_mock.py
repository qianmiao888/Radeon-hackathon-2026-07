from __future__ import annotations

from types import SimpleNamespace

import pytest
from PIL import Image

import saferemix.backends.diffusers_inpaint as diffusers_module
from saferemix.backends import BackendError, DiffusersInpaintBackend, RocmImageEditBackend
from saferemix.model_config import ModelConfig


class FakeCuda:
    def __init__(self, available: bool = False) -> None:
        self.available = available

    def is_available(self):
        return self.available

    def device_count(self):
        return 1 if self.available else 0

    def get_device_name(self, index):
        return "fake accelerator"


class FakeGenerator:
    def __init__(self, device=None):
        self.device = device
        self.seed = None

    def manual_seed(self, seed):
        self.seed = seed
        return self


def fake_torch(*, hip=None, available=False):
    return SimpleNamespace(
        __version__="test",
        version=SimpleNamespace(hip=hip, cuda=None),
        cuda=FakeCuda(available),
        float32="float32",
        float16="float16",
        bfloat16="bfloat16",
        Generator=FakeGenerator,
    )


class FakePipeline:
    def __init__(self):
        self.calls = []
        self.moved_to = None

    def to(self, device):
        self.moved_to = device
        return self

    def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(images=[kwargs["image"].copy()])


def config(**updates) -> ModelConfig:
    values = {
        "backend": "diffusers",
        "model_id": "owner/model",
        "device": "cpu",
    }
    values.update(updates)
    return ModelConfig(**values).validate()


def test_missing_diffusers_dependency_has_actionable_error(monkeypatch) -> None:
    original = diffusers_module.importlib.import_module

    def missing(name):
        if name == "diffusers":
            raise ModuleNotFoundError(name)
        return original(name)

    monkeypatch.setattr(diffusers_module.importlib, "import_module", missing)
    backend = DiffusersInpaintBackend(config(), torch_module=fake_torch())
    with pytest.raises(BackendError, match="not installed"):
        backend.edit(Image.new("RGB", (16, 16)), Image.new("L", (16, 16), 255), "natural_remove")


def test_fake_pipeline_is_lazy_and_receives_seed_and_normalized_mask() -> None:
    pipeline = FakePipeline()
    loads = []

    def factory(source, options):
        loads.append((source, options))
        return pipeline

    backend = DiffusersInpaintBackend(
        config(), pipeline_factory=factory, torch_module=fake_torch()
    )
    assert backend.is_loaded is False
    output = backend.edit(
        Image.new("RGB", (32, 24), "blue"),
        Image.new("L", (8, 6), 255),
        "natural_remove",
        seed=42,
    )
    assert output.size == (32, 24)
    assert len(loads) == 1
    assert backend.is_loaded is True
    assert pipeline.calls[0]["mask_image"].size == (32, 24)
    assert pipeline.calls[0]["generator"].seed == 42
    assert backend.last_metadata["amd_rocm_validated"] is False


def test_auto_device_does_not_silently_fall_back_to_cpu() -> None:
    backend = DiffusersInpaintBackend(
        config(device="auto"),
        pipeline_factory=lambda source, options: FakePipeline(),
        torch_module=fake_torch(),
    )
    with pytest.raises(BackendError, match="found no accelerator"):
        backend.edit(
            Image.new("RGB", (16, 16)),
            Image.new("L", (16, 16), 255),
            "natural_remove",
        )


def test_explicit_cpu_fallback_is_labelled_as_cpu() -> None:
    backend = DiffusersInpaintBackend(
        config(device="auto", allow_cpu_fallback=True),
        pipeline_factory=lambda source, options: FakePipeline(),
        torch_module=fake_torch(),
    )
    backend.edit(
        Image.new("RGB", (16, 16)),
        Image.new("L", (16, 16), 255),
        "natural_remove",
    )
    assert backend.last_metadata["device"] == "cpu"
    assert backend.last_metadata["cpu_fallback"] is True
    assert backend.last_metadata["amd_rocm_validated"] is False


def test_rocm_backend_rejects_non_hip_runtime() -> None:
    with pytest.raises(BackendError, match="does not expose a HIP runtime"):
        RocmImageEditBackend(
            ModelConfig(backend="rocm", model_id="owner/model").validate(),
            torch_module=fake_torch(),
        )


def test_successful_fake_hip_inference_marks_rocm_only_after_edit() -> None:
    pipeline = FakePipeline()
    backend = RocmImageEditBackend(
        ModelConfig(backend="rocm", model_id="owner/model").validate(),
        pipeline_factory=lambda source, options: pipeline,
        torch_module=fake_torch(hip="6.test", available=True),
    )
    assert backend.last_metadata == {}
    backend.edit(
        Image.new("RGB", (16, 16)),
        Image.new("L", (16, 16), 255),
        "natural_remove",
    )
    assert backend.last_metadata["amd_rocm_validated"] is True
    assert backend.last_metadata["is_rocm"] is True
