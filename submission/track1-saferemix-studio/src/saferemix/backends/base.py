"""Stable edit boundary shared by CPU and future ROCm implementations."""

from __future__ import annotations

from typing import Protocol

from PIL import Image


class BackendError(RuntimeError):
    """An actionable backend failure safe to surface to the application."""


class ImageEditBackend(Protocol):
    name: str

    def edit(
        self,
        image: Image.Image,
        mask: Image.Image,
        mode: str,
        seed: int | None = None,
    ) -> Image.Image: ...
