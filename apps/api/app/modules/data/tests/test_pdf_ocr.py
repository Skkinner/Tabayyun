"""WBS 3.7.1 · PDF tables (part 1: text layer with pdfplumber). OCR of scanned pages is part 2."""
from pathlib import Path

import pytest

pytest.importorskip("pdfplumber")

from app.modules.data.rules import aggregate_rows, regions  # noqa: E402
from app.modules.data.rules.digits import parse_number  # noqa: E402
from app.modules.data.services import pdf_tables  # noqa: E402
from app.modules.data.services.profiling import profile_frame  # noqa: E402

SAMPLES = Path(__file__).resolve().parents[1] / "fixtures" / "samples"
MOH = SAMPLES / "moh_style_table.pdf"
SCAN = SAMPLES / "scanned_page.pdf"


def test_text_layer_detected():
    scan = pdf_tables.scan_pdf(MOH)
    assert (scan.pages, scan.text_pages, scan.scanned_pages, scan.ocr_status) == (2, [1, 2], [], "not_required")


def test_table_over_two_pages_is_merged_and_header_not_repeated():
    tables = pdf_tables.extract_tables(MOH)
    assert len(tables) == 1
    df = tables[0]
    assert list(df.columns) == ["MoH branch", "2023 Hospitals", "2023 Beds", "2024 Hospitals", "2024 Beds"]
    assert df.shape == (21, 5)
    assert df.iloc[0].tolist() == ["Riyadh", "49", "9,107", "48", "8,457"]
    assert "MoH branch" not in df["MoH branch"].tolist()


def test_pdf_table_works_with_the_rules():
    df = pdf_tables.extract_tables(MOH.read_bytes())[0]          # bytes work too
    result = aggregate_rows.check_aggregate_rows(df)
    assert [c.before for c in result.changes] == ["Total"] and result.findings == []   # sums match
    assert parse_number(df.loc[1, "2023 Beds"]) == 9107
    assert regions.canonicalize_region("The Holy Capital")[0] == "Makkah"


def test_pdf_table_can_be_profiled():
    df, scan = pdf_tables.extract_largest_table(MOH.open("rb"))
    report = profile_frame(df, "ds_pdf")
    assert scan.ocr_status == "not_required"
    assert {i.type for i in report.issues} >= {"aggregate_row", "type_mismatch"}


def test_scanned_page_needs_ocr():
    df, scan = pdf_tables.extract_largest_table(SCAN)
    assert df is None and scan.scanned_pages == [1] and scan.ocr_status == "pending"


@pytest.mark.parametrize("raw, clean", [(None, ""), ("  Al\nAhsa ", "Al Ahsa"), ("ﻣﻜﺔ", "مكة"), ("١٢٣", "١٢٣")])
def test_clean_cell(raw, clean):
    assert pdf_tables.clean_cell(raw) == clean
