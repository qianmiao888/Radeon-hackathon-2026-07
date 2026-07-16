"""Comparison, aspect-ratio, report, and ZIP export."""

from __future__ import annotations

import atexit
import json
import shutil
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from .config import OUTPUT_SPECS
from .masks import mask_preview
from .postprocess import create_output_variants
from .quality import QualityReport

def _output_readme(report: QualityReport) -> str:
    validation = (
        "This individual run recorded successful ROCm inference metadata."
        if report.amd_rocm_validated
        else "AMD Radeon / ROCm validation remains pending for this output."
    )
    return f"""SafeRemix Studio development output package

Backend: {report.backend}
{validation}
These outputs are for project development and review.
Face detection may miss faces, user review is required, and absolute anonymity is not guaranteed.
"""

_TEMP_DIRECTORIES: set[Path] = set()


@dataclass(frozen=True)
class ExportBundle:
    zip_path: Path
    workspace: Path
    variants: dict[str, Image.Image]
    comparison: Image.Image


def _cleanup_registered_directories() -> None:
    for directory in tuple(_TEMP_DIRECTORIES):
        shutil.rmtree(directory, ignore_errors=True)


atexit.register(_cleanup_registered_directories)


def cleanup_bundle(bundle: ExportBundle) -> None:
    shutil.rmtree(bundle.workspace, ignore_errors=True)
    _TEMP_DIRECTORIES.discard(bundle.workspace)


def _panel(image: Image.Image, label: str, size: tuple[int, int]) -> Image.Image:
    panel = Image.new("RGB", (size[0], size[1] + 40), "white")
    fitted = ImageOps.contain(image.convert("RGB"), size, Image.Resampling.LANCZOS)
    x = (size[0] - fitted.width) // 2
    y = (size[1] - fitted.height) // 2 + 40
    panel.paste(fitted, (x, y))
    ImageDraw.Draw(panel).text((12, 12), label, fill="black")
    return panel


def create_comparison(
    original: Image.Image, mask: Image.Image, edited: Image.Image
) -> Image.Image:
    panel_size = (480, 480)
    panels = (
        _panel(original, "Input", panel_size),
        _panel(mask_preview(original, mask), "Mask preview", panel_size),
        _panel(edited, "Edited result", panel_size),
    )
    sheet = Image.new("RGB", (sum(panel.width for panel in panels), 520), "white")
    x = 0
    for panel in panels:
        sheet.paste(panel, (x, 0))
        x += panel.width
    return sheet


def export_package(
    original: Image.Image,
    mask: Image.Image,
    edited: Image.Image,
    report: QualityReport,
    *,
    output_directory: Path | None = None,
) -> ExportBundle:
    if output_directory is None:
        workspace = Path(tempfile.mkdtemp(prefix="saferemix_"))
        _TEMP_DIRECTORIES.add(workspace)
    else:
        workspace = Path(output_directory)
        workspace.mkdir(parents=True, exist_ok=True)

    variants = create_output_variants(edited)
    for spec in OUTPUT_SPECS:
        variants[spec.key].save(workspace / spec.filename, format="PNG")

    comparison = create_comparison(original, mask, edited)
    comparison.save(workspace / "comparison.png", format="PNG")
    (workspace / "processing_report.json").write_text(
        json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (workspace / "README.txt").write_text(_output_readme(report), encoding="utf-8")

    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    zip_path = workspace / f"saferemix_output_{timestamp}.zip"
    included_names = [spec.filename for spec in OUTPUT_SPECS] + [
        "comparison.png",
        "processing_report.json",
        "README.txt",
    ]
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in included_names:
            archive.write(workspace / name, arcname=name)

    return ExportBundle(
        zip_path=zip_path,
        workspace=workspace,
        variants=variants,
        comparison=comparison,
    )
