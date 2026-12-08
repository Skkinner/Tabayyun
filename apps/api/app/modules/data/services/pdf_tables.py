"""PDF tables with a text layer → DataFrames (WBS 3.7.1 · Member 3, part 1 of 2).

Text-layer PDFs (MOH statistical yearbook tables, exported reports) are read with pdfplumber:
  1. check the text layer, page by page (a page without one is a scan → OCR, part 2 with PaddleOCR)
  2. extract the ruled tables on each page
  3. merge a table that continues on the next page: same number of columns, and the next page
     either repeats the header (dropped) or starts straight with data rows
  4. clean cells: None → "", line breaks inside a cell → one space, Arabic presentation forms → normal letters

Interface from the plan: extract_tables(file) -> list[DataFrame]. All cells are text, the same as
read_csv(dtype=str), so the rules library and profiling work on the result unchanged.
pdfplumber is imported when needed (`uv sync --extra modules`, or `pip install pdfplumber`).
"""
from __future__ import annotations

import io
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import pandas as pd

from .. import stubs

PdfSource = str | Path | bytes | BinaryIO
MIN_CHARS = 20  # fewer characters than this on a page = no usable text layer


@dataclass
class PdfScan:
    pages: int
    text_pages: list[int]      # 1-based page numbers with a text layer
    scanned_pages: list[int]   # 1-based page numbers that need OCR

    @property
    def ocr_status(self) -> str:
        """Dataset.ocrStatus before OCR runs: not_required, or pending when any page is a scan."""
        return "pending" if self.scanned_pages else "not_required"


def _open(file: PdfSource):
    import pdfplumber  # heavy import, only when a PDF is read

    if isinstance(file, (bytes, bytearray)):
        file = io.BytesIO(file)
    return pdfplumber.open(file)


def clean_cell(value: object) -> str:
    """One table cell as tidy text."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFKC", str(value))   # ﻣﻜﺔ (presentation forms) → مكة
    return re.sub(r"\s+", " ", text).strip()


def scan_pdf(file: PdfSource) -> PdfScan:
    with _open(file) as pdf:
        text, scanned = [], []
        for n, page in enumerate(pdf.pages, start=1):
            (text if len(page.chars) >= MIN_CHARS else scanned).append(n)
        return PdfScan(len(pdf.pages), text, scanned)


def _page_tables(file: PdfSource) -> list[tuple[int, list[list[str]]]]:
    out = []
    with _open(file) as pdf:
        for n, page in enumerate(pdf.pages, start=1):
            if len(page.chars) < MIN_CHARS:
                continue
            for table in page.extract_tables():
                rows = [[clean_cell(c) for c in row] for row in table]
                rows = [r for r in rows if any(r)]
                if rows:
                    out.append((n, rows))
    return out


def _merge(parts: list[tuple[int, list[list[str]]]]) -> list[list[list[str]]]:
    """Join tables that continue on the next page."""
    merged: list[list[list[str]]] = []
    last_page = None
    for page, rows in parts:
        if merged and last_page is not None and page == last_page + 1 and len(rows[0]) == len(merged[-1][0]):
            header = merged[-1][0]
            merged[-1].extend(rows[1:] if rows[0] == header else rows)
        else:
            merged.append(rows)
        last_page = page
    return merged


def _frame(rows: list[list[str]]) -> pd.DataFrame:
    header = [h or f"column_{i + 1}" for i, h in enumerate(rows[0])]
    seen: dict[str, int] = {}
    unique = []
    for h in header:   # duplicate headers get a suffix, like pandas.read_csv
        seen[h] = seen.get(h, -1) + 1
        unique.append(h if seen[h] == 0 else f"{h}.{seen[h]}")
    df = pd.DataFrame(rows[1:], columns=unique, dtype=str)
    df.index = range(1, len(df) + 1)
    return df


def extract_tables(file: PdfSource) -> list[pd.DataFrame]:
    """Every table in a text-layer PDF, multi-page tables merged. Scanned pages are skipped."""
    return [_frame(rows) for rows in _merge(_page_tables(file)) if len(rows) > 1]


def extract_largest_table(file: PdfSource, project_id: str = "local") -> tuple[pd.DataFrame | None, PdfScan]:
    """The biggest table (the one to profile) and the page scan. None when no table is found."""
    if hasattr(file, "read"):
        file = file.read()   # read twice below: keep the bytes, not the stream
    scan = scan_pdf(file)
    tables = extract_tables(file) if scan.text_pages else []
    stubs.emit(project_id, "profiling", "pdf read", pages=scan.pages, tables=len(tables),
               scanned_pages=len(scan.scanned_pages))
    if not tables:
        return None, scan
    return max(tables, key=lambda t: t.size), scan
