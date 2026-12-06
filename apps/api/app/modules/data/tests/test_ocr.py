"""OCR of scanned pages (WBS 3.7.1 part 2): boxes → table, confidence flags, read_pdf statuses.

The OCR engine is injected (a function image → boxes), so these tests run without PaddleOCR.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from app.modules.data.services import ocr
from app.modules.data.services.ocr import OcrBox

SAMPLES = Path(__file__).resolve().parents[1] / "fixtures" / "samples"


def grid(rows: list[list[str]], conf: dict[tuple[int, int], float] | None = None, w: float = 100, h: float = 20,
         jitter: float = 3) -> list[OcrBox]:
    """Boxes for a table drawn left to right, row r at y = r*h*1.5 (+ a little noise like a real scan)."""
    out = []
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            dy = jitter if (r + c) % 2 else -jitter
            x0, y0 = c * w * 1.2, r * h * 1.5 + dy
            out.append(OcrBox(text, (conf or {}).get((r, c), 0.97), x0, y0, x0 + w * 0.8, y0 + h))
    return out


# ------------------------------------------------------------------ boxes → table

def test_latin_table_is_rebuilt_left_to_right():
    rows = [["Region", "2023", "2024"], ["Makkah", "1,204", "1,310"], ["Riyadh", "980", "1,002"]]
    t = ocr.boxes_to_table(grid(rows))
    assert t is not None and not t.rtl
    assert list(t.frame.columns) == ["Region", "2023", "2024"]
    assert t.frame.loc[1].tolist() == ["Makkah", "1,204", "1,310"]
    assert t.frame.loc[2, "2024"] == "1,002"


def test_arabic_table_is_read_right_to_left():
    # On the page the first Arabic column is on the right: boxes are given left → right as drawn.
    drawn = [["2024", "2023", "المنطقة"],
             ["1310", "1204", "مكة المكرمة"],
             ["1002", "980", "الرياض"]]
    t = ocr.boxes_to_table(grid(drawn))
    assert t is not None and t.rtl
    assert list(t.frame.columns) == ["المنطقة", "2023", "2024"]
    assert t.frame.loc[1, "المنطقة"] == "مكة المكرمة"


def test_low_confidence_cells_are_flagged():
    t = ocr.boxes_to_table(grid([["Region", "Visits"], ["Makkah", "12O4"], ["Madinah", "877"]],
                                conf={(1, 1): 0.41, (2, 0): 0.79}))
    assert [(c.row, c.column, c.text) for c in t.low_cells] == [(1, "Visits", "12O4"), (2, "Region", "Madinah")]
    assert 0.7 < t.confidence < 0.97


def test_two_boxes_in_one_cell_are_joined():
    boxes = grid([["Hospital", "Beds"], ["King", "430"]])
    king = next(b for b in boxes if b.text == "King")
    boxes.append(OcrBox("Fahd", 0.9, king.x1 + 2, king.y0, king.x1 + 20, king.y1))   # a word space away
    t = ocr.boxes_to_table(boxes)
    assert t.frame.loc[1, "Hospital"] == "King Fahd"


def test_missing_cell_stays_empty_and_header_gaps_get_names():
    boxes = [b for b in grid([["", "A", "B"], ["x", "1", "2"], ["y", "3", "4"]]) if b.text != "3"]
    t = ocr.boxes_to_table(boxes)
    assert list(t.frame.columns)[1:] == ["A", "B"]
    assert t.frame.loc[2].tolist() == ["y", "", "4"]


def test_no_table_when_one_line_or_one_column():
    assert ocr.boxes_to_table([]) is None
    assert ocr.boxes_to_table(grid([["only", "one", "line"]])) is None
    assert ocr.boxes_to_table(grid([["a"], ["b"], ["c"]])) is None


def test_paddle_outputs_of_both_versions_are_read():
    v2 = [[[[[0, 0], [10, 0], [10, 5], [0, 5]], ("مكة", 0.93)]]]
    v3 = [{"rec_texts": ["Makkah"], "rec_scores": [0.88], "rec_polys": [[[1, 2], [9, 2], [9, 6], [1, 6]]]}]
    assert ocr._paddle_boxes(v2) == [OcrBox("مكة", 0.93, 0, 0, 10, 5)]
    assert ocr._paddle_boxes(v3) == [OcrBox("Makkah", 0.88, 1, 2, 9, 6)]


# ------------------------------------------------------------------ PDFs

TABLE = [["المنطقة", "الزيارات"], ["مكة", "1204"], ["المدينة", "877"]]


def fake_engine(image: object) -> list[OcrBox]:
    return grid([row[::-1] for row in TABLE], conf={(2, 0): 0.6})


def unavailable(image: object) -> list[OcrBox]:
    raise ocr.OcrUnavailable("PaddleOCR is not installed")


@pytest.fixture()
def scanned() -> bytes:
    pytest.importorskip("pdfplumber")
    pytest.importorskip("pypdfium2")
    return (SAMPLES / "scanned_page.pdf").read_bytes()


def test_scanned_pdf_becomes_a_dataset_with_ocr_done(scanned):
    r = ocr.read_pdf(scanned, engine=fake_engine)
    assert r.ocr_status == "done"
    assert list(r.frame.columns) == ["المنطقة", "الزيارات"] and len(r.frame) == 2
    assert r.confidence is not None and [c.column for c in r.low_cells] == ["الزيارات"]


def test_without_an_ocr_engine_the_status_stays_pending(scanned):
    r = ocr.read_pdf(scanned, engine=unavailable)
    assert r.ocr_status == "pending" and r.frame is None and "PaddleOCR" in r.note


def test_ocr_that_finds_nothing_is_failed(scanned):
    r = ocr.read_pdf(scanned, engine=lambda image: [])
    assert r.ocr_status == "failed" and r.frame is None


def test_text_layer_pdf_needs_no_ocr():
    pytest.importorskip("pdfplumber")
    r = ocr.read_pdf((SAMPLES / "moh_style_table.pdf").read_bytes(), engine=unavailable)
    assert r.ocr_status == "not_required" and r.frame is not None and len(r.frame) == 21


def test_upload_sets_the_ocr_status_of_a_pdf(scanned):
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from app.modules.data.router import router

    app = fastapi.FastAPI()
    app.include_router(router, prefix="/api")
    client = TestClient(app)
    text_pdf = (SAMPLES / "moh_style_table.pdf").read_bytes()
    r = client.post("/api/projects/p1/datasets", files={"file": ("moh.pdf", text_pdf, "application/pdf")})
    assert r.json()["data"]["ocrStatus"] == "not_required"
    r = client.post("/api/projects/p1/datasets", files={"file": ("broken.pdf", b"%PDF-1.4 broken body", "application/pdf")})
    assert r.json()["data"]["ocrStatus"] == "failed"
