"""Automatic and user-provided privacy mask composition."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, UnidentifiedImageError

from .validation import ImageSource, ImageValidationError


def create_face_mask(
    size: tuple[int, int],
    boxes: tuple[tuple[int, int, int, int], ...],
    *,
    shape: str = "ellipse",
) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    for x, y, width, height in boxes:
        bounds = (x, y, x + width, y + height)
        if shape == "rectangle":
            draw.rectangle(bounds, fill=255)
        else:
            draw.ellipse(bounds, fill=255)
    return mask


def load_manual_mask(source: ImageSource | None, size: tuple[int, int]) -> Image.Image:
    if source is None:
        return Image.new("L", size, 0)
    try:
        if isinstance(source, Image.Image):
            mask = source.copy()
        elif isinstance(source, bytes):
            import io

            with Image.open(io.BytesIO(source)) as opened:
                opened.load()
                mask = opened.copy()
        else:
            with Image.open(Path(source)) as opened:
                opened.load()
                mask = opened.copy()
    except (UnidentifiedImageError, OSError, ValueError, TypeError) as exc:
        raise ImageValidationError(
            "The manual mask could not be decoded. Upload a black-and-white image."
        ) from exc

    resized = mask.convert("L").resize(size, Image.Resampling.NEAREST)
    values = np.asarray(resized)
    binary = np.where(values >= 128, 255, 0).astype(np.uint8)
    return Image.fromarray(binary, mode="L")


def combine_masks(*masks: Image.Image) -> Image.Image:
    if not masks:
        raise ValueError("At least one mask is required.")
    target_size = masks[0].size
    combined = np.zeros((target_size[1], target_size[0]), dtype=np.uint8)
    for mask in masks:
        if mask.size != target_size:
            raise ValueError("All masks must have the same size.")
        combined = np.maximum(combined, np.asarray(mask.convert("L")))
    return Image.fromarray(combined, mode="L")


def expand_mask(mask: Image.Image, pixels: int) -> Image.Image:
    if pixels < 0:
        raise ValueError("Mask expansion cannot be negative.")
    values = np.asarray(mask.convert("L"))
    if pixels == 0 or not np.any(values):
        return mask.convert("L").copy()
    kernel_size = pixels * 2 + 1
    kernel = cv2.getStructuringElement(
        cv2.MORPH_ELLIPSE, (kernel_size, kernel_size)
    )
    expanded = cv2.dilate(values, kernel, iterations=1)
    return Image.fromarray(expanded, mode="L")


def feather_mask(mask: Image.Image, radius: int) -> Image.Image:
    if radius < 0:
        raise ValueError("Mask feathering cannot be negative.")
    if radius == 0:
        return mask.convert("L").copy()
    kernel_size = radius * 2 + 1
    softened = cv2.GaussianBlur(
        np.asarray(mask.convert("L")), (kernel_size, kernel_size), sigmaX=0
    )
    return Image.fromarray(softened, mode="L")


def prepare_combined_mask(
    automatic: Image.Image,
    manual: Image.Image,
    *,
    expansion: int,
    feather: int,
) -> Image.Image:
    return feather_mask(expand_mask(combine_masks(automatic, manual), expansion), feather)


def mask_coverage_ratio(mask: Image.Image) -> float:
    values = np.asarray(mask.convert("L"))
    return float(np.count_nonzero(values >= 16) / values.size)


def mask_preview(image: Image.Image, mask: Image.Image) -> Image.Image:
    base = image.convert("RGBA")
    overlay = Image.new("RGBA", image.size, (255, 70, 70, 0))
    overlay.putalpha(mask.convert("L").point(lambda value: round(value * 0.55)))
    return Image.alpha_composite(base, overlay).convert("RGB")
