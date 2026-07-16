"""Deterministic CPU-only editing used before AMD Radeon access."""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image, ImageDraw
from typing import Any

from .base import BackendError


class CpuPlaceholderBackend:
    """Workflow placeholder, not a final generative editing model."""

    name = "cpu-placeholder"
    supported_modes = frozenset({"natural_remove", "artistic_replacement"})

    def __init__(self) -> None:
        self._last_metadata: dict[str, object] = {}

    @property
    def is_loaded(self) -> bool:
        return True

    @property
    def last_metadata(self) -> dict[str, object]:
        return dict(self._last_metadata)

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
    ) -> Image.Image:
        del num_inference_steps, guidance_scale, strength, additional_description
        del artistic_style, kwargs
        if image.size != mask.size:
            raise BackendError("The edit mask must match the input image size.")
        if mode not in self.supported_modes:
            raise BackendError(
                "Unsupported CPU mode. Choose Natural Remove or Artistic Replacement."
            )

        mask_values = np.asarray(mask.convert("L"))
        self._last_metadata = {
            "backend": self.name,
            "device": "cpu",
            "seed": seed,
            "amd_rocm_validated": False,
        }
        if not np.any(mask_values >= 16):
            return image.convert("RGB").copy()
        if mode == "natural_remove":
            return self._natural_remove(image, mask_values)
        return self._artistic_replacement(image, mask, seed)

    @staticmethod
    def _natural_remove(image: Image.Image, mask_values: np.ndarray) -> Image.Image:
        rgb = np.asarray(image.convert("RGB"))
        bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        binary = np.where(mask_values >= 16, 255, 0).astype(np.uint8)
        edited = cv2.inpaint(bgr, binary, inpaintRadius=5, flags=cv2.INPAINT_TELEA)
        return Image.fromarray(cv2.cvtColor(edited, cv2.COLOR_BGR2RGB))

    @staticmethod
    def _artistic_replacement(
        image: Image.Image, mask: Image.Image, seed: int | None
    ) -> Image.Image:
        source = np.asarray(image.convert("RGB"))
        mask_values = np.asarray(mask.convert("L"))
        outside = source[mask_values < 16]
        base_color = (
            tuple(int(value) for value in np.median(outside, axis=0))
            if outside.size
            else (128, 128, 128)
        )
        rng = np.random.default_rng(0 if seed is None else seed)

        height, width = source.shape[:2]
        y_grid, x_grid = np.mgrid[0:height, 0:width]
        wave = (
            np.sin(x_grid / max(12.0, width / 18.0))
            + np.cos(y_grid / max(12.0, height / 16.0))
        ) * 14.0
        paper = np.empty_like(source, dtype=np.float32)
        offsets = np.array((18.0, 2.0, -14.0), dtype=np.float32)
        for channel in range(3):
            paper[:, :, channel] = base_color[channel] + offsets[channel] + wave
        paper = np.clip(paper, 0, 255).astype(np.uint8)
        artwork = Image.fromarray(paper, mode="RGB")

        draw = ImageDraw.Draw(artwork, "RGBA")
        accent = tuple(
            int(np.clip(channel + rng.integers(-55, 56), 0, 255))
            for channel in base_color
        )
        spacing = max(20, min(width, height) // 12)
        for offset in range(-height, width + height, spacing):
            draw.line(
                (offset, 0, offset - height, height),
                fill=(*accent, 70),
                width=max(2, spacing // 7),
            )

        ys, xs = np.nonzero(mask_values >= 16)
        if xs.size:
            left, right = int(xs.min()), int(xs.max())
            top, bottom = int(ys.min()), int(ys.max())
            padding = max(2, (right - left + bottom - top) // 30)
            draw.ellipse(
                (left + padding, top + padding, right - padding, bottom - padding),
                outline=(*tuple(255 - value for value in accent), 150),
                width=max(2, min(width, height) // 180),
            )

        return Image.composite(artwork, image.convert("RGB"), mask.convert("L"))
