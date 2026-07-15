"""Input decoding, orientation correction, and resource limits."""

from __future__ import annotations

import io
import math
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, TypeAlias

from PIL import Image, ImageOps, UnidentifiedImageError

from .config import (
    MAX_DECODE_PIXELS,
    MAX_IMAGE_SIDE,
    MAX_WORKING_PIXELS,
    MIN_IMAGE_SIDE,
    SUPPORTED_FORMATS,
    SUPPORTED_SUFFIXES,
)

ImageSource: TypeAlias = str | Path | bytes | BinaryIO | Image.Image


class ImageValidationError(ValueError):
    """An input problem that can be shown safely to the user."""


@dataclass(frozen=True)
class ValidatedImage:
    image: Image.Image
    source_format: str
    original_size: tuple[int, int]
    resized: bool
    messages: tuple[str, ...]


def _open_image(source: ImageSource) -> tuple[Image.Image, str]:
    if isinstance(source, Image.Image):
        return source.copy(), (source.format or "IN_MEMORY").upper()

    candidate: str | Path | io.BytesIO | BinaryIO
    if isinstance(source, bytes):
        candidate = io.BytesIO(source)
    elif isinstance(source, (str, Path)):
        path = Path(source)
        if path.suffix.lower() not in SUPPORTED_SUFFIXES:
            raise ImageValidationError(
                "Unsupported file extension. Upload a JPG, JPEG, PNG, or WEBP image."
            )
        candidate = path
    else:
        candidate = source

    try:
        with Image.open(candidate) as opened:
            source_format = (opened.format or "").upper()
            if source_format not in SUPPORTED_FORMATS:
                raise ImageValidationError(
                    "Unsupported image format. Upload a JPG, JPEG, PNG, or WEBP image."
                )
            width, height = opened.size
            if width * height > MAX_DECODE_PIXELS:
                raise ImageValidationError(
                    "The image is too large to decode safely. Use an image below 60 megapixels."
                )
            opened.load()
            return opened.copy(), source_format
    except ImageValidationError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageValidationError(
            "The image could not be decoded. It may be damaged or incomplete."
        ) from exc


def _safe_working_size(width: int, height: int) -> tuple[int, int]:
    pixel_scale = math.sqrt(MAX_WORKING_PIXELS / (width * height))
    side_scale = MAX_IMAGE_SIDE / max(width, height)
    scale = min(1.0, pixel_scale, side_scale)
    # Flooring keeps the hard pixel ceiling intact; rounding can exceed it by a row.
    return max(1, math.floor(width * scale)), max(1, math.floor(height * scale))


def load_and_validate_image(source: ImageSource) -> ValidatedImage:
    """Load one supported image and return a bounded RGB working copy."""

    if source is None:
        raise ImageValidationError("Upload an input image before continuing.")

    image, source_format = _open_image(source)
    image = ImageOps.exif_transpose(image)
    original_size = image.size
    width, height = original_size
    if min(width, height) < MIN_IMAGE_SIDE:
        raise ImageValidationError(
            f"The image is too small. Both dimensions must be at least {MIN_IMAGE_SIDE} pixels."
        )

    target_size = _safe_working_size(width, height)
    resized = target_size != original_size
    messages: list[str] = []
    if resized:
        image = image.resize(target_size, Image.Resampling.LANCZOS)
        messages.append(
            f"The image was safely resized from {width}×{height} to "
            f"{target_size[0]}×{target_size[1]}."
        )

    if source_format == "IN_MEMORY":
        source_format = "RGB_IMAGE"
    return ValidatedImage(
        image=image.convert("RGB"),
        source_format=source_format,
        original_size=original_size,
        resized=resized,
        messages=tuple(messages),
    )
