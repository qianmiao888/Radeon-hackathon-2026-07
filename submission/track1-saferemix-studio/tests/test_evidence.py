from __future__ import annotations

import json
from pathlib import Path

import pytest

from saferemix.device import DeviceInfo
from saferemix.evidence import EvidenceError, build_rocm_evidence, write_redacted_summary


def rocm_device() -> DeviceInfo:
    return DeviceInfo(
        backend="rocm",
        torch_available=True,
        accelerator_available=True,
        device_type="cuda",
        device_index=0,
        device_name="test AMD device",
        torch_version="test",
        hip_version="6.test",
        cuda_version=None,
        is_rocm=True,
        is_cuda=False,
    )


def test_evidence_json_contains_hash_and_real_validation(tmp_path: Path) -> None:
    output = tmp_path / "output.png"
    output.write_bytes(b"synthetic output")
    evidence = build_rocm_evidence(
        device=rocm_device(),
        inference_metadata={
            "is_rocm": True,
            "device": "cuda:0",
            "amd_rocm_validated": True,
            "seed": 1,
        },
        model="owner/model",
        input_size=(64, 64),
        output_size=(64, 64),
        latency_seconds=1.2,
        peak_memory_bytes=None,
        consecutive_runs=[True, True, True],
        output_path=output,
    )
    target = write_redacted_summary(evidence, tmp_path / "evidence.json")
    payload = json.loads(target.read_text(encoding="utf-8"))
    assert len(payload["output_sha256"]) == 64
    assert payload["amd_rocm_validated"] is True


def test_config_like_flag_cannot_fake_rocm_evidence(tmp_path: Path) -> None:
    output = tmp_path / "output.png"
    output.write_bytes(b"synthetic output")
    cpu = DeviceInfo(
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
    with pytest.raises(EvidenceError, match="actual successful HIP"):
        build_rocm_evidence(
            device=cpu,
            inference_metadata={"is_rocm": True, "amd_rocm_validated": True},
            model="owner/model",
            input_size=(64, 64),
            output_size=(64, 64),
            latency_seconds=1.0,
            peak_memory_bytes=None,
            consecutive_runs=[True, True, True],
            output_path=output,
        )
