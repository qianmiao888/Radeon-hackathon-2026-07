from __future__ import annotations

from types import SimpleNamespace

from saferemix.device import detect_device


class FakeCuda:
    def __init__(self, available: bool, name: str = "test accelerator") -> None:
        self.available = available
        self.name = name

    def is_available(self) -> bool:
        return self.available

    def device_count(self) -> int:
        return 1 if self.available else 0

    def get_device_name(self, index: int) -> str:
        assert index == 0
        return self.name


def fake_torch(*, hip=None, cuda=None, available=False):
    return SimpleNamespace(
        __version__="test-torch",
        version=SimpleNamespace(hip=hip, cuda=cuda),
        cuda=FakeCuda(available),
    )


def test_no_torch_is_cpu_and_serializable() -> None:
    info = detect_device(None)
    assert info.backend == "cpu"
    assert info.torch_available is False
    assert info.to_dict()["is_rocm"] is False


def test_cpu_torch_is_detected() -> None:
    info = detect_device(fake_torch())
    assert info.torch_available is True
    assert info.accelerator_available is False
    assert info.device_type == "cpu"


def test_cuda_is_not_rocm() -> None:
    info = detect_device(fake_torch(cuda="12.test", available=True))
    assert info.is_cuda is True
    assert info.is_rocm is False
    assert "not ROCm evidence" in info.summary()


def test_hip_runtime_drives_rocm_detection() -> None:
    info = detect_device(
        fake_torch(hip="6.test", cuda=None, available=True)
    )
    assert info.is_rocm is True
    assert info.backend == "rocm"
    assert info.device_name == "test accelerator"
