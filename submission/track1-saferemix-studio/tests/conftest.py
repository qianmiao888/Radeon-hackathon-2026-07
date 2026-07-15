from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageDraw


@pytest.fixture
def synthetic_image() -> Image.Image:
    image = Image.new("RGB", (160, 120), (80, 130, 170))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 80, 160, 120), fill=(75, 110, 70))
    draw.ellipse((55, 25, 105, 75), fill=(215, 165, 130))
    return image


@pytest.fixture
def synthetic_mask() -> Image.Image:
    mask = Image.new("L", (160, 120), 0)
    ImageDraw.Draw(mask).ellipse((48, 18, 112, 82), fill=255)
    return mask


@pytest.fixture
def saved_assets(
    tmp_path: Path, synthetic_image: Image.Image, synthetic_mask: Image.Image
) -> tuple[Path, Path]:
    image_path = tmp_path / "input.png"
    mask_path = tmp_path / "mask.png"
    synthetic_image.save(image_path)
    synthetic_mask.save(mask_path)
    return image_path, mask_path
