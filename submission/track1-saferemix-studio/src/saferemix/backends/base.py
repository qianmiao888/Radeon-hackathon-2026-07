"""Stable edit boundary shared by CPU and future ROCm implementations."""

from __future__ import annotations

from typing import Any, Protocol

from PIL import Image


class BackendError(RuntimeError):
    """An actionable backend failure safe to surface to the application."""


class ImageEditBackend(Protocol):
    name: str

    @property
    def is_loaded(self) -> bool: ...

    @property
    def last_metadata(self) -> dict[str, object]: ...

    def edit(
        self,
        image: Image.Image,
        mask: Image.Image,
        mode: str,
        seed: int | None = None,
        *,
        num_inference_steps: int | None = None,
        guidance_scale: float | None = None,
        strength: float | None = None,
        additional_description: str | None = None,
        artistic_style: str = "paper-cut",
        **kwargs: Any,
    ) -> Image.Image: ...
