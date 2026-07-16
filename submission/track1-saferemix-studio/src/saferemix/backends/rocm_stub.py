"""Honest placeholder for an AMD Radeon / ROCm backend."""

from __future__ import annotations

from PIL import Image
from typing import Any

from .base import BackendError


class RocmBackendStub:
    name = "rocm-unvalidated-stub"

    @property
    def is_loaded(self) -> bool:
        return False

    @property
    def last_metadata(self) -> dict[str, object]:
        return {"backend": self.name, "amd_rocm_validated": False}

    def edit(
        self,
        image: Image.Image,
        mask: Image.Image,
        mode: str,
        seed: int | None = None,
        **kwargs: Any,
    ) -> Image.Image:
        del image, mask, mode, seed, kwargs
        raise BackendError(
            "AMD Radeon / ROCm validation has not been completed. "
            "Set SAFEREMIX_BACKEND=cpu for the pre-GPU workflow, or implement and "
            "validate the ROCm backend after the official resource becomes available."
        )
