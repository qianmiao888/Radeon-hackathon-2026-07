"""Replaceable CPU face detection isolated from the UI and edit backend."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

import cv2
import numpy as np
from PIL import Image, ImageDraw


@dataclass(frozen=True)
class DetectionResult:
    boxes: tuple[tuple[int, int, int, int], ...]
    detector_name: str
    warnings: tuple[str, ...] = ()


class FaceDetector(Protocol):
    name: str

    def detect(self, image: Image.Image) -> DetectionResult: ...


class HaarFaceDetector:
    """Small, bundled OpenCV detector suitable for the CPU placeholder stage."""

    name = "opencv-haar-cascade"

    def __init__(self) -> None:
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        self._cascade = cv2.CascadeClassifier(cascade_path)
        if self._cascade.empty():
            raise RuntimeError("OpenCV's bundled Haar Cascade could not be loaded.")

    def detect(self, image: Image.Image) -> DetectionResult:
        rgb = np.asarray(image.convert("RGB"))
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        minimum = max(24, min(image.size) // 20)
        found = self._cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(minimum, minimum),
        )
        boxes = tuple(tuple(int(value) for value in box) for box in found)
        warnings: tuple[str, ...] = ()
        if not boxes:
            warnings = (
                "No face was detected. Review the image and upload a manual mask if needed.",
            )
        return DetectionResult(boxes=boxes, detector_name=self.name, warnings=warnings)


def draw_face_boxes(
    image: Image.Image, boxes: tuple[tuple[int, int, int, int], ...]
) -> Image.Image:
    preview = image.convert("RGB").copy()
    draw = ImageDraw.Draw(preview)
    line_width = max(2, min(preview.size) // 300)
    for x, y, width, height in boxes:
        draw.rectangle(
            (x, y, x + width, y + height),
            outline=(255, 82, 82),
            width=line_width,
        )
    return preview
