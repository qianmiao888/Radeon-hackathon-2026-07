"""Evidence records that separate local preparation from verified ROCm execution."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import tempfile
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable

from .device import DeviceInfo


class EvidenceError(ValueError):
    """Raised when a record would make an unsupported hardware claim."""


@dataclass(frozen=True)
class RocmEvidence:
    validated_at: str
    gpu_model: str
    os: str
    rocm_version: str | None
    torch_version: str
    hip_version: str
    model: str
    inference_parameters: dict[str, object]
    input_size: tuple[int, int]
    output_size: tuple[int, int]
    latency_seconds: float
    peak_memory_bytes: int | None
    consecutive_runs: tuple[bool, ...]
    output_sha256: str
    amd_rocm_validated: bool

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["input_size"] = list(self.input_size)
        data["output_size"] = list(self.output_size)
        data["consecutive_runs"] = list(self.consecutive_runs)
        return data


def utc_timestamp() -> str:
    return datetime.now(UTC).isoformat()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_rocm_evidence(
    *,
    device: DeviceInfo,
    inference_metadata: dict[str, object],
    model: str,
    input_size: tuple[int, int],
    output_size: tuple[int, int],
    latency_seconds: float,
    peak_memory_bytes: int | None,
    consecutive_runs: Iterable[bool],
    output_path: str | Path,
    rocm_version: str | None = None,
) -> RocmEvidence:
    """Create formal evidence only from a successful HIP inference metadata record."""

    runs = tuple(bool(item) for item in consecutive_runs)
    if not (
        device.is_rocm
        and device.accelerator_available
        and device.hip_version
        and inference_metadata.get("amd_rocm_validated") is True
        and inference_metadata.get("is_rocm") is True
        and inference_metadata.get("device") != "cpu"
    ):
        raise EvidenceError(
            "Formal AMD ROCm evidence requires an actual successful HIP-backed inference."
        )
    if not runs or not all(runs):
        raise EvidenceError("Formal evidence requires every recorded consecutive run to pass.")
    output = Path(output_path)
    if not output.is_file() or output.stat().st_size <= 0:
        raise EvidenceError("The evidence output file is missing or empty.")
    return RocmEvidence(
        validated_at=utc_timestamp(),
        gpu_model=device.device_name or "unavailable",
        os=platform.platform(),
        rocm_version=rocm_version,
        torch_version=device.torch_version or "unavailable",
        hip_version=device.hip_version,
        model=Path(model).name if os.path.isabs(model) else model,
        inference_parameters={
            key: value
            for key, value in inference_metadata.items()
            if key
            in {
                "dtype",
                "num_inference_steps",
                "guidance_scale",
                "strength",
                "seed",
                "device",
            }
        },
        input_size=input_size,
        output_size=output_size,
        latency_seconds=round(float(latency_seconds), 6),
        peak_memory_bytes=peak_memory_bytes,
        consecutive_runs=runs,
        output_sha256=sha256_file(output),
        amd_rocm_validated=True,
    )


def write_json(path: str | Path, payload: dict[str, Any]) -> Path:
    """Atomically write one UTF-8 JSON record."""

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{target.name}.", suffix=".tmp", dir=target.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return target


def write_redacted_summary(evidence: RocmEvidence, path: str | Path) -> Path:
    return write_json(path, evidence.to_dict())
