"""Fahad's review item 6: an uploaded PDF's table goes to quality, cleaning and integration.

Text-layer PDF → its table is kept next to the stored file (`.table.csv`) and used like a CSV.
Scanned PDF without an OCR engine → `pending`, no table yet (404 until OCR runs).
"""
import shutil
from pathlib import Path

import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from app.modules.data import router as data_router  # noqa: E402
from app.modules.data.services import cleaning, profiling  # noqa: E402

SAMPLES = Path(__file__).resolve().parents[1] / "fixtures" / "samples"

app = fastapi.FastAPI()
app.include_router(data_router.router, prefix="/api")
client = TestClient(app)


def _upload(name: str, content: bytes) -> dict:
    r = client.post("/api/projects/p1/datasets", files={"file": (name, content, "application/pdf")})
    assert r.status_code == 200, r.text
    return r.json()["data"]


def test_text_pdf_table_reaches_quality_and_cleaning():
    data = _upload("moh.pdf", (SAMPLES / "moh_style_table.pdf").read_bytes())
    assert data["ocrStatus"] == "not_required" and data["rowCount"] == 21 and data["columnCount"] == 5
    quality = client.get(f"/api/datasets/{data['id']}/quality?projectId=p1").json()
    assert quality["ok"] and quality["origin"] == "computed" and quality["data"]["rows"] == 21
    clean = client.get(f"/api/datasets/{data['id']}/cleaning?projectId=p1").json()
    assert clean["ok"] and clean["origin"] == "computed"
    export = client.get(f"/api/datasets/{data['id']}/cleaning/export?projectId=p1")
    assert export.status_code == 200 and export.headers["content-type"].startswith("text/csv")
    cleaning.reset(data["id"])


def test_scanned_pdf_without_ocr_waits():
    data = _upload("scan.pdf", (SAMPLES / "scanned_page.pdf").read_bytes())
    assert data["ocrStatus"] in ("pending", "done")   # done only where PaddleOCR is installed
    if data["ocrStatus"] == "pending":
        assert data["rowCount"] == 0
        assert client.get(f"/api/datasets/{data['id']}/quality").status_code == 404


def test_kept_table_is_found_again(tmp_path):
    pdf = tmp_path / "moh.pdf"
    shutil.copy(SAMPLES / "moh_style_table.pdf", pdf)
    table, status = data_router._pdf_table(pdf, "p1")
    assert table == data_router.pdf_table_path(pdf) and table.exists() and status == "not_required"
    assert data_router._pdf_table(pdf, "p1") == (table, "not_required")   # read once, then kept
    assert len(profiling.read_table(table)) == 21
