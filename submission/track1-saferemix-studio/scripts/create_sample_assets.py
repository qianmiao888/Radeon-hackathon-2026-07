"""Create license-safe synthetic assets without network access."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def create_assets(output_directory: Path) -> tuple[Path, Path]:
    output_directory.mkdir(parents=True, exist_ok=True)
    width, height = 640, 480
    image = Image.new("RGB", (width, height), (197, 220, 229))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        color = (197 - y // 8, 220 - y // 12, 229 - y // 16)
        draw.line((0, y, width, y), fill=color)
    draw.rectangle((0, 330, width, height), fill=(100, 137, 104))
    draw.ellipse((230, 105, 410, 285), fill=(210, 153, 121), outline=(80, 69, 65), width=4)
    draw.ellipse((275, 165, 292, 182), fill=(50, 50, 50))
    draw.ellipse((348, 165, 365, 182), fill=(50, 50, 50))
    draw.arc((290, 188, 350, 238), 15, 165, fill=(90, 55, 55), width=4)
    draw.polygon(((90, 335), (180, 230), (270, 335)), fill=(165, 185, 205))
    draw.polygon(((390, 335), (500, 210), (610, 335)), fill=(155, 176, 194))

    mask = Image.new("L", (width, height), 0)
    ImageDraw.Draw(mask).ellipse((215, 90, 425, 300), fill=255)

    image_path = output_directory / "synthetic_input.png"
    mask_path = output_directory / "synthetic_manual_mask.png"
    image.save(image_path)
    mask.save(mask_path)
    return image_path, mask_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "runtime" / "sample_assets",
    )
    args = parser.parse_args()
    image_path, mask_path = create_assets(args.output_dir)
    print(f"Created synthetic input: {image_path}")
    print(f"Created synthetic mask: {mask_path}")


if __name__ == "__main__":
    main()
