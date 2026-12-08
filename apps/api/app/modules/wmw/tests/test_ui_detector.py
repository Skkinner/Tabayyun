"""WBS 4.4.4 — OmniParser UI detector: boxes, set-of-marks image, prompt lines, agent wiring.

The real detector runs only where ultralytics and the OmniParser weights are installed
(``WMW_OMNIPARSER_DIR``, never committed); elsewhere those tests skip and the plan's fallback
(no boxes) is what is tested.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")

from app.modules.wmw.schemas import VisionAnalysis, WorkflowInput  # noqa: E402
from app.modules.wmw.vision import ui_detector  # noqa: E402

SHOTS = Path(__file__).resolve().parents[4] / "data" / "demo_b" / "screenshots"


def png(w: int = 400, h: int = 240) -> bytes:
    img = np.full((h, w, 3), 240, np.uint8)
    cv2.rectangle(img, (20, 20), (120, 60), (200, 120, 40), -1)
    return cv2.imencode(".png", img)[1].tobytes()


BOXES = [ui_detector.Box(1, 20, 20, 100, 40, 0.9, "#1"), ui_detector.Box(2, 200, 150, 80, 30, 0.6, "#2")]


@pytest.fixture
def detector_on(monkeypatch):
    monkeypatch.setenv("WMW_UI_DETECTOR", "auto")
    if not ui_detector.available():
        pytest.skip("ultralytics or OmniParser weights not installed")


# ------------------------------------------------------------------ fallback and helpers


def test_off_means_no_boxes():
    assert ui_detector.available() is False  # conftest sets WMW_UI_DETECTOR=off
    assert ui_detector.detect_ui(png()) == []
    assert ui_detector.prompt_lines([]) == "none (detector not available)"


def test_draw_marks_outlines_and_numbers():
    src = png()
    out = ui_detector.draw_marks(src, BOXES)
    assert out.startswith(b"\x89PNG") and out != src
    img = cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR)
    assert tuple(int(v) for v in img[150, 240]) == (0, 0, 230)  # top edge of box 2 is red
    assert ui_detector.draw_marks(src, []) == src
    assert ui_detector.draw_marks(b"not an image", BOXES) == b"not an image"


def test_prompt_lines_list_every_box():
    line = ui_detector.prompt_lines(BOXES)
    assert line.startswith("numbered boxes drawn on the image")
    assert "#1 at x=20 y=20 w=100 h=40" in line and "#2 at x=200 y=150 w=80 h=30" in line


# ------------------------------------------------------------------ real detector


def test_detects_elements_on_demo_b_outlook(detector_on):
    image = (SHOTS / "01_outlook.png").read_bytes()
    boxes = ui_detector.detect_ui(image)
    assert len(boxes) >= 5, boxes  # the message list rows and the open message
    assert [b.id for b in boxes] == list(range(1, len(boxes) + 1))
    h, w = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR).shape[:2]
    assert all(0 <= b.x and 0 <= b.y and b.x + b.w <= w + 1 and b.y + b.h <= h + 1 for b in boxes)
    # Numbered in reading order: top rows first.
    assert boxes[0].y <= boxes[-1].y


def test_unreadable_image_gives_no_boxes(detector_on):
    assert ui_detector.detect_ui(b"garbage") == []


# ------------------------------------------------------------------ agent wiring


def test_screens_node_sends_marked_image_and_boxes():
    pytest.importorskip("langgraph")
    from app.modules.wmw.agents import analysis

    seen: list[tuple[bytes, str]] = []

    def llm(schema, prompt, images=(), *, user=None, **kw):
        seen.append((images[0], user))
        ref = user.split("Image ref: ")[1].split("\n")[0]
        return SimpleNamespace(
            output=VisionAnalysis(ref=ref, application="Outlook", likely_action=f"Open {ref}", confidence=0.9)
        )

    src = png()
    inp = WorkflowInput.model_validate(
        {
            "workflowId": "wf1",
            "modes": ["screenshots"],
            "privacyAcknowledged": True,
            "overallDescription": "Opening invoices",
            "screenshots": [
                {"id": "s1", "fileName": "a.png", "mimeType": "image/png", "sizeBytes": 1, "order": 1},
                {"id": "s2", "fileName": "b.png", "mimeType": "image/png", "sizeBytes": 1, "order": 2},
            ],
        }
    )
    analysis.analyze("wf1", inp, llm=llm, load_image=lambda _id: src, detect=lambda _img: BOXES, mode="live")
    assert len(seen) == 2
    image, user = seen[0]
    assert image != src and image.startswith(b"\x89PNG")  # marks drawn
    assert "Detector boxes (OmniParser): numbered boxes drawn on the image: #1 at x=20" in user

    seen.clear()
    analysis.analyze("wf1", inp, llm=llm, load_image=lambda _id: src, detect=None, mode="live")
    assert seen[0][0] == src and "Detector boxes (OmniParser): none (detector not available)" in seen[0][1]
