"""UI element detection with OmniParser's YOLO detector (WBS 4.4.4). Owner: Member 4.

Finds buttons, fields and icons on a screenshot or video keyframe. The boxes are drawn on the
image as numbered marks and listed in the vision prompt's user turn ("#3 at x=…"), so the vision
model names each element and its action precisely ("clicked #3, the Save button"). This is the
set-of-marks pattern: the vision model reads the labels, so OmniParser's own icon captioner
(Florence-2, 1 GB, needs remote code) is not used.

* Weights: OmniParser v2 ``icon_detect/model.pt`` (Microsoft, pre-trained, **AGPL-3.0**: fine for
  the bootcamp demo; flag before any commercial use). Folder from ``WMW_OMNIPARSER_DIR``
  (default ``~/.cache/talia/omniparser-v2``); never committed.
* Runtime: ``ultralytics`` (not yet in pyproject: integration request to M1). CPU is enough.
* Fallback (plan): detector unavailable → vision prompt without boxes. ``WMW_UI_DETECTOR=off``
  forces that (tests, CI).
* Runs locally: no image leaves the server for detection.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

CONFIDENCE = 0.05  # OmniParser defaults: low threshold, aggressive overlap removal
IOU = 0.1
MAX_BOXES = 40  # keep the prompt and the marked image readable


@dataclass(frozen=True)
class Box:
    """One detected element, pixels of the original image. ``label`` is "#n" until named."""

    id: int
    x: int
    y: int
    w: int
    h: int
    score: float
    label: str = ""

    @property
    def xyxy(self) -> tuple[int, int, int, int]:
        return self.x, self.y, self.x + self.w, self.y + self.h

    def describe(self) -> str:
        return f"#{self.id} at x={self.x} y={self.y} w={self.w} h={self.h}"


def weights_path() -> Path:
    root = os.environ.get("WMW_OMNIPARSER_DIR") or str(Path.home() / ".cache" / "talia" / "omniparser-v2")
    return Path(root) / "icon_detect" / "model.pt"


def available() -> bool:
    if os.environ.get("WMW_UI_DETECTOR", "auto").lower() == "off":
        return False
    try:
        import ultralytics  # noqa: F401
    except ImportError:
        return False
    return weights_path().is_file()


@lru_cache(maxsize=1)
def _model(path: str):
    from ultralytics import YOLO

    return YOLO(path)


def _decode(image: bytes):
    import cv2
    import numpy as np

    return cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR) if image else None


def detect_ui(image: bytes, *, confidence: float = CONFIDENCE, max_boxes: int = MAX_BOXES) -> list[Box]:
    """Boxes of buttons, fields and icons, numbered top-to-bottom then left-to-right.

    Returns [] when the image cannot be decoded or the detector is unavailable (the plan's
    fallback), so callers never fail because of the detector.
    """
    frame = _decode(image)
    if frame is None or not available():
        return []
    result = _model(str(weights_path())).predict(frame, conf=confidence, iou=IOU, verbose=False)[0]
    found = sorted(
        zip(result.boxes.xyxy.tolist(), result.boxes.conf.tolist(), strict=False),
        key=lambda b: -b[1],
    )[:max_boxes]
    # Reading order: rows of ~20 px, then left to right (start edge; RTL screens read the
    # numbers the same way, the vision model gets the coordinates anyway).
    found.sort(key=lambda b: (round(b[0][1] / 20), b[0][0]))
    boxes = []
    for i, ((x0, y0, x1, y1), score) in enumerate(found, start=1):
        boxes.append(Box(i, round(x0), round(y0), round(x1 - x0), round(y1 - y0), round(score, 3), f"#{i}"))
    return boxes


def draw_marks(image: bytes, boxes: list[Box]) -> bytes:
    """PNG of ``image`` with each box outlined and its number in a filled tag."""
    import cv2

    frame = _decode(image)
    if frame is None or not boxes:
        return image
    scale = max(frame.shape[:2]) / 1000
    thick = max(1, round(2 * scale))
    for b in boxes:
        x0, y0, x1, y1 = b.xyxy
        cv2.rectangle(frame, (x0, y0), (x1, y1), (0, 0, 230), thick)
        tag = str(b.id)
        (tw, th), _ = cv2.getTextSize(tag, cv2.FONT_HERSHEY_SIMPLEX, 0.5 * scale, thick)
        ty = max(y0, th + 4)
        cv2.rectangle(frame, (x0, ty - th - 4), (x0 + tw + 4, ty), (0, 0, 230), -1)
        cv2.putText(
            frame, tag, (x0 + 2, ty - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.5 * scale, (255, 255, 255), thick
        )
    ok, png = cv2.imencode(".png", frame)
    return png.tobytes() if ok else image


def prompt_lines(boxes: list[Box]) -> str:
    """The "Detector boxes" line of the vision user turn."""
    if not boxes:
        return "none (detector not available)" if not available() else "none found"
    return "numbered boxes drawn on the image: " + "; ".join(b.describe() for b in boxes)
