"""Scanned PDF pages → a table, with OCR (WBS 3.7.1 · Member 3, part 2 of 2).

Part 1 (pdf_tables.py) reads PDFs that have a text layer. A scanned page has none, so here:
  1. render the scanned pages to images (pypdfium2, already installed with pdfplumber)
  2. read the text boxes with an OCR engine: PaddleOCR (Arabic + Latin digits) when installed
     (`uv sync --extra ml`); any callable image → list[OcrBox] can be passed instead (tests)
  3. rebuild the table from the boxes: rows by vertical position, columns by horizontal position;
     right-to-left when most of the text is Arabic
  4. keep the confidence of every cell; cells under LOW_CONFIDENCE are flagged for review

read_pdf() is the entry point for an uploaded PDF: the text-layer table when there is one, else OCR.
Its ocr_status follows Dataset.ocrStatus: not_required · pending (no OCR engine here) · done · failed.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from statistics import median

import pandas as pd

from .. import stubs
from .pdf_tables import PdfScan, PdfSource, clean_cell, extract_largest_table

LOW_CONFIDENCE = 0.80
RENDER_SCALE = 2.0          # 144 dpi: enough for table digits, small enough to stay fast
_ARABIC = re.compile(r"[؀-ۿ]")


@dataclass(frozen=True)
class OcrBox:
    text: str
    confidence: float       # 0–1
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2


@dataclass
class LowCell:
    row: int                # 1-based data row (header = 0)
    column: str
    text: str
    confidence: float


@dataclass
class OcrTable:
    frame: pd.DataFrame
    confidence: float                      # mean of the cells, 0–1
    low_cells: list[LowCell] = field(default_factory=list)
    rtl: bool = False


OcrEngine = Callable[[object], list[OcrBox]]


class OcrUnavailable(RuntimeError):
    """No OCR engine is installed on this machine."""


# ------------------------------------------------------------------ boxes → table

def _rows(boxes: list[OcrBox]) -> list[list[OcrBox]]:
    """Group boxes into lines: a new line starts when the centre drops by more than half a line height."""
    height = median(b.y1 - b.y0 for b in boxes) or 1.0
    rows: list[list[OcrBox]] = []
    for b in sorted(boxes, key=lambda b: b.cy):
        if rows and abs(b.cy - median(x.cy for x in rows[-1])) <= height / 2:
            rows[-1].append(b)
        else:
            rows.append([b])
    return rows


def _columns(boxes: list[OcrBox]) -> list[tuple[float, float]]:
    """Column bands: the horizontal extents of all boxes, merged where they overlap or almost touch.

    Cells of one column overlap horizontally even when their text is left, right or centre
    aligned; two words of one cell ("King" "Fahd") almost touch; a real gap separates columns.
    """
    gap = median(b.y1 - b.y0 for b in boxes) / 2
    bands: list[list[float]] = []
    for b in sorted(boxes, key=lambda b: b.x0):
        if bands and b.x0 <= bands[-1][1] + gap:
            bands[-1][1] = max(bands[-1][1], b.x1)
        else:
            bands.append([b.x0, b.x1])
    return [(a, z) for a, z in bands]


def _band_of(bands: list[tuple[float, float]], b: OcrBox) -> int:
    for i, (a, z) in enumerate(bands):
        if a <= b.cx <= z:
            return i
    return min(range(len(bands)), key=lambda i: min(abs(bands[i][0] - b.cx), abs(bands[i][1] - b.cx)))


def _is_rtl(boxes: list[OcrBox]) -> bool:
    """Right to left when most boxes that contain letters are Arabic (numbers do not count)."""
    words = [b.text for b in boxes if re.search(r"[^\W\d_]", b.text)]
    return bool(words) and sum(bool(_ARABIC.search(w)) for w in words) > len(words) / 2


def boxes_to_table(boxes: Sequence[OcrBox], low: float = LOW_CONFIDENCE) -> OcrTable | None:
    """A table from OCR boxes. The first line is the header. None when fewer than 2 lines or 2 columns."""
    boxes = [b for b in boxes if clean_cell(b.text)]
    if not boxes:
        return None
    rows = _rows(boxes)
    bands = _columns(boxes)
    if len(rows) < 2 or len(bands) < 2:
        return None
    rtl = _is_rtl(boxes)
    order = list(range(len(bands)))[::-1] if rtl else list(range(len(bands)))

    grid: list[list[tuple[str, float]]] = []
    for line in rows:
        cells: list[list[OcrBox]] = [[] for _ in bands]
        for b in sorted(line, key=lambda b: b.cx):
            cells[_band_of(bands, b)].append(b)
        grid.append([(" ".join(clean_cell(x.text) for x in (c[::-1] if rtl else c)),
                      min((x.confidence for x in c), default=1.0)) for c in (cells[i] for i in order)])

    header = [text or f"column_{i + 1}" for i, (text, _) in enumerate(grid[0])]
    seen: dict[str, int] = {}
    columns = []
    for h in header:
        seen[h] = seen.get(h, -1) + 1
        columns.append(h if seen[h] == 0 else f"{h}.{seen[h]}")
    body = grid[1:]
    frame = pd.DataFrame([[t for t, _ in r] for r in body], columns=columns, dtype=str)
    frame.index = range(1, len(frame) + 1)
    scores = [c for r in body for t, c in r if t]
    flagged = [LowCell(i, columns[j], t, round(c, 2)) for i, r in enumerate(body, start=1)
               for j, (t, c) in enumerate(r) if t and c < low]
    return OcrTable(frame, round(sum(scores) / len(scores), 3) if scores else 0.0, flagged, rtl)


# ------------------------------------------------------------------ engines

def _paddle_boxes(result: object) -> list[OcrBox]:
    """PaddleOCR output → boxes. Handles 2.x ([[pts, (text, score)], ...]) and 3.x (dicts)."""
    out: list[OcrBox] = []
    pages = result if isinstance(result, list) else [result]
    for page in pages:
        if page is None:
            continue
        if isinstance(page, dict) or hasattr(page, "keys"):           # 3.x predict()
            for text, score, poly in zip(page["rec_texts"], page["rec_scores"], page["rec_polys"]):
                xs, ys = [p[0] for p in poly], [p[1] for p in poly]
                out.append(OcrBox(str(text), float(score), min(xs), min(ys), max(xs), max(ys)))
            continue
        for item in page:                                               # 2.x ocr()
            pts, (text, score) = item[0], item[1]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            out.append(OcrBox(str(text), float(score), min(xs), min(ys), max(xs), max(ys)))
    return out


def paddle_engine(lang: str = "ar") -> OcrEngine:  # pragma: no cover - needs the ml extra
    """PaddleOCR with the Arabic model (it also reads Western digits). OcrUnavailable when missing."""
    try:
        from paddleocr import PaddleOCR
    except ImportError as exc:
        raise OcrUnavailable("PaddleOCR is not installed (uv sync --extra ml)") from exc
    import numpy as np

    reader = PaddleOCR(lang=lang)

    def run(image: object) -> list[OcrBox]:
        array = np.asarray(image)
        if hasattr(reader, "predict"):
            return _paddle_boxes(reader.predict(array))
        return _paddle_boxes(reader.ocr(array, cls=True))

    return run


def render_pages(file: PdfSource, pages: Sequence[int], scale: float = RENDER_SCALE) -> list[object]:
    """PIL images of the given 1-based pages."""
    import pypdfium2 as pdfium

    if hasattr(file, "read"):
        file = file.read()
    pdf = pdfium.PdfDocument(file if isinstance(file, (bytes, bytearray)) else str(file))
    try:
        return [pdf[n - 1].render(scale=scale).to_pil() for n in pages]
    finally:
        pdf.close()


# ------------------------------------------------------------------ entry points

def ocr_pages(file: PdfSource, pages: Sequence[int], engine: OcrEngine | None = None) -> OcrTable | None:
    """OCR the pages and rebuild one table (pages stacked; a repeated header is dropped)."""
    engine = engine or paddle_engine()
    tables = [t for t in (boxes_to_table(engine(img)) for img in render_pages(file, pages)) if t is not None]
    if not tables:
        return None
    first = tables[0]
    frames = [first.frame] + [t.frame.set_axis(first.frame.columns, axis=1) for t in tables[1:]
                              if len(t.frame.columns) == len(first.frame.columns)]
    frame = pd.concat(frames, ignore_index=True)
    frame.index = range(1, len(frame) + 1)
    low, offset = [], 0
    for t, f in zip(tables, frames):
        low += [LowCell(c.row + offset, c.column, c.text, c.confidence) for c in t.low_cells]
        offset += len(f)
    conf = round(sum(t.confidence * len(t.frame) for t in tables) / max(1, sum(len(t.frame) for t in tables)), 3)
    return OcrTable(frame, conf, low, first.rtl)


@dataclass
class PdfRead:
    frame: pd.DataFrame | None
    ocr_status: str            # Dataset.ocrStatus
    scan: PdfScan
    confidence: float | None = None
    low_cells: list[LowCell] = field(default_factory=list)
    note: str = ""


def read_pdf(file: PdfSource, project_id: str = "local", engine: OcrEngine | None = None) -> PdfRead:
    """An uploaded PDF as a table: the text-layer table, else OCR of the scanned pages."""
    if hasattr(file, "read"):
        file = file.read()
    frame, scan = extract_largest_table(file, project_id)
    if frame is not None:
        return PdfRead(frame, "not_required", scan)
    if not scan.scanned_pages:
        return PdfRead(None, "not_required", scan, note="No table was found in the text layer.")
    try:
        table = ocr_pages(file, scan.scanned_pages, engine)
    except OcrUnavailable as exc:
        stubs.emit(project_id, "profiling", "ocr skipped", status="warning", ocr_status="pending", reason=str(exc))
        return PdfRead(None, "pending", scan, note=str(exc))
    if table is None:
        stubs.emit(project_id, "profiling", "ocr found no table", status="failed", pages=len(scan.scanned_pages))
        return PdfRead(None, "failed", scan, note="No table was found on the scanned pages.")
    stubs.emit(project_id, "profiling", "ocr done", rows=len(table.frame), confidence=table.confidence,
               low_cells=len(table.low_cells))
    return PdfRead(table.frame, "done", scan, table.confidence, table.low_cells)

