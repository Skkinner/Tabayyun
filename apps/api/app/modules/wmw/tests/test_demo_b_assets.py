"""WBS 4.1.1 acceptance — Demo B expected Excel matches the PDFs; no personal data."""

import json
import re
from pathlib import Path

import pytest

DEMO_B = Path(__file__).resolve().parents[4] / "data" / "demo_b"
pdfplumber = pytest.importorskip("pdfplumber")
pytest.importorskip("openpyxl")
pytest.importorskip("pandas")
from app.modules.wmw.services.compare import compare_excel  # noqa: E402


def extract(pdf_path: Path) -> dict:
    with pdfplumber.open(pdf_path) as doc:
        text = "\n".join(p.extract_text() or "" for p in doc.pages)
    return {
        "invoice_number": re.search(r"Invoice Number:\s*(\S+)", text).group(1),
        "invoice_date": re.search(r"Invoice Date:\s*([0-9/]+)", text).group(1),  # Hijri
        "total": float(
            re.search(r"^(?:Total|Amount Due) \(SAR\)\s*([0-9,.]+)", text, re.M).group(1).replace(",", "")
        ),
    }


def test_assets_present():
    assert len(list((DEMO_B / "invoices").glob("*.pdf"))) == 10
    assert len(list((DEMO_B / "screenshots").glob("*.png"))) == 5
    assert (DEMO_B / "expected.xlsx").exists()
    assert "120 invoices per day" in (DEMO_B / "task.txt").read_text(encoding="utf-8")


def test_expected_excel_matches_pdfs(tmp_path):
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(["invoice_number", "invoice_date", "total"])
    for pdf in sorted((DEMO_B / "invoices").glob("*.pdf")):
        r = extract(pdf)
        ws.append([r["invoice_number"], r["invoice_date"], r["total"]])
    wb.save(tmp_path / "from_pdfs.xlsx")
    # Hijri dates in the PDFs must equal the Gregorian dates in expected.xlsx after conversion.
    result = compare_excel(tmp_path / "from_pdfs.xlsx", DEMO_B / "expected.xlsx", key="invoice_number")
    assert (result.rowsCompared, result.mismatches) == (10, 0), result.details


def test_ground_truth_consistent():
    gt = json.loads((DEMO_B / "ground_truth.json").read_text(encoding="utf-8"))
    assert len(gt["invoices"]) == 10 and len(gt["steps"]) == 6
    assert round(gt["secondsPerRun"] * gt["frequencyPerDay"] * gt["workingDaysPerWeek"] / 3600, 2) == 4.17


def test_no_personal_data_patterns():
    text = (DEMO_B / "task.txt").read_text(encoding="utf-8") + (DEMO_B / "ground_truth.json").read_text(
        encoding="utf-8"
    )
    assert not re.search(r"\b[12]\d{9}\b", text), "looks like a national ID / Iqama"
    assert not re.search(r"(\+?966|0)5\d{8}", text), "looks like a Saudi mobile"
    assert "@" not in text
