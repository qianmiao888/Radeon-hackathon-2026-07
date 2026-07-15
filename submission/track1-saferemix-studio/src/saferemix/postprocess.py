"""Aspect-ratio output generation without stretching the edited image."""

from __future__ import annotations

from PIL import Image, ImageFilter, ImageOps

from .config import OUTPUT_SPECS


def reframe_image(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    source = image.convert("RGB")
    background = ImageOps.fit(source, size, method=Image.Resampling.LANCZOS)
    background = background.filter(ImageFilter.GaussianBlur(radius=max(size) / 45))
    foreground = ImageOps.contain(source, size, method=Image.Resampling.LANCZOS)
    x = (size[0] - foreground.width) // 2
    y = (size[1] - foreground.height) // 2
    background.paste(foreground, (x, y))
    return background


def create_output_variants(image: Image.Image) -> dict[str, Image.Image]:
    variants: dict[str, Image.Image] = {}
    for spec in OUTPUT_SPECS:
        variants[spec.key] = (
            image.convert("RGB").copy()
            if spec.size is None
            else reframe_image(image, spec.size)
        )
    return variants
