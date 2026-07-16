"""Central configuration for deterministic pre-GPU development."""

from __future__ import annotations

import os
from dataclasses import dataclass

DEVELOPMENT_STATUS = "CPU Placeholder Mode — AMD Radeon / ROCm validation pending"
CLOUD_READY_STATUS = (
    "Cloud-Ready Backend Integration Prepared — Actual ROCm inference pending"
)
SUPPORTED_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})
SUPPORTED_SUFFIXES = frozenset({".jpg", ".jpeg", ".png", ".webp"})
MIN_IMAGE_SIDE = 64
MAX_WORKING_PIXELS = 12_000_000
MAX_DECODE_PIXELS = 60_000_000
MAX_IMAGE_SIDE = 4_096
DEFAULT_BACKEND = "cpu"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 7_860


@dataclass(frozen=True)
class OutputSpec:
    key: str
    filename: str
    size: tuple[int, int] | None


OUTPUT_SPECS = (
    OutputSpec("original_ratio", "original_ratio.png", None),
    OutputSpec("square_1x1", "square_1x1.png", (1_024, 1_024)),
    OutputSpec("portrait_4x5", "portrait_4x5.png", (1_024, 1_280)),
    OutputSpec("vertical_9x16", "vertical_9x16.png", (720, 1_280)),
)


def selected_backend_name() -> str:
    """Return the configured backend without making device assumptions."""

    return os.getenv("SAFEREMIX_BACKEND", DEFAULT_BACKEND).strip().lower()
