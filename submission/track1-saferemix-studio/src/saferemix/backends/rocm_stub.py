"""Honest placeholder for an AMD Radeon / ROCm backend."""

from __future__ import annotations

from PIL import Image

from .base import BackendError


class RocmBackendStub:
    name = "rocm-unvalidated-stub"

    def edit(
        self,
        image: Image.Image,
        mask: Image.Image,
        mode: str,
        seed: int | None = None,
    ) -> Image.Image:
        del image, mask, mode, seed
        raise BackendError(
            "AMD Radeon / ROCm validation has not been completed. "
            "Set SAFEREMIX_BACKEND=cpu for the pre-GPU workflow, or implement and "
            "validate the ROCm backend after the official resource becomes available."
        )
