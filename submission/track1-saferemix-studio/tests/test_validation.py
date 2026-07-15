from __future__ import annotations

import io

import pytest
from PIL import Image

from saferemix.config import MAX_IMAGE_SIDE, MAX_WORKING_PIXELS
from saferemix.validation import ImageValidationError, load_and_validate_image


@pytest.mark.parametrize("image_format", ["JPEG", "PNG", "WEBP"])
def test_supported_formats_are_loaded(image_format: str) -> None:
    stream = io.BytesIO()
    Image.new("RGB", (96, 80), "teal").save(stream, format=image_format)
    result = load_and_validate_image(stream.getvalue())
    assert result.source_format == image_format
    assert result.image.mode == "RGB"


def test_corrupted_file_is_rejected() -> None:
    with pytest.raises(ImageValidationError, match="could not be decoded"):
        load_and_validate_image(b"not an image")


def test_small_image_is_rejected() -> None:
    with pytest.raises(ImageValidationError, match="too small"):
        load_and_validate_image(Image.new("RGB", (63, 100)))


def test_large_image_is_safely_resized() -> None:
    result = load_and_validate_image(Image.new("RGB", (4_100, 3_000), "blue"))
    assert result.resized is True
    assert result.image.width <= MAX_IMAGE_SIDE
    assert result.image.width * result.image.height <= MAX_WORKING_PIXELS


def test_exif_orientation_is_applied() -> None:
    stream = io.BytesIO()
    image = Image.new("RGB", (80, 120), "purple")
    exif = Image.Exif()
    exif[274] = 6
    image.save(stream, format="JPEG", exif=exif)
    result = load_and_validate_image(stream.getvalue())
    assert result.image.size == (120, 80)
