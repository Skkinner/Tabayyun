"""WBS 4.6.1 — generated Excel compared with the expected Excel (target ≥ 9/10 rows)."""

from datetime import datetime

import pytest

pd = pytest.importorskip("pandas")  # "modules" extra
pytest.importorskip("openpyxl")

from app.modules.wmw.services.compare import compare_excel, normalize_cell  # noqa: E402

EXPECTED = [
    {"invoice_number": f"INV-{1000 + i}", "invoice_date": datetime(2024, 6, 1 + i), "total": 1000 + i * 12.5}
    for i in range(10)
]


def write(path, rows):
    pd.DataFrame(rows).to_excel(path, index=False)
    return path


@pytest.mark.parametrize(
    "raw,norm",
    [
        ("١٣٠٢", "1302.00"),
        ("1,388", "1388.00"),
        ("SAR 1,240.50", "1240.50"),
        ("1240.5 ر.س", "1240.50"),
        (1240.5, "1240.50"),
        ("2024-06-15", "2024-06-15"),
        ("16/6/2024", "2024-06-16"),
        ("1445/12/09", "2024-06-15"),  # Hijri → Gregorian (Umm al-Qura)
        (datetime(2024, 6, 15, 10, 30), "2024-06-15"),
        ("  King  Abdulaziz ", "king abdulaziz"),
        ("-", None),
        (None, None),
    ],
)
def test_normalize_cell(raw, norm):
    assert normalize_cell(raw) == norm


def test_identical_files(tmp_path):
    exp = write(tmp_path / "e.xlsx", EXPECTED)
    act = write(tmp_path / "a.xlsx", EXPECTED)
    r = compare_excel(act, exp, key="invoice_number")
    assert (r.rowsCompared, r.mismatches, r.matchedRows) == (10, 0, 10)


def test_formatting_differences_are_not_mismatches(tmp_path):
    exp = write(tmp_path / "e.xlsx", EXPECTED)
    actual = [
        {
            "Invoice_Number": r["invoice_number"],
            "invoice_date": r["invoice_date"].strftime("%d/%m/%Y"),
            "total": f"SAR {r['total']:,.2f}",
        }
        for r in reversed(EXPECTED)  # different order, keyed comparison
    ]
    act = write(tmp_path / "a.xlsx", actual)
    r = compare_excel(act, exp, key="invoice_number")
    assert r.mismatches == 0, r.details


def test_one_wrong_one_missing(tmp_path):
    exp = write(tmp_path / "e.xlsx", EXPECTED)
    actual = [dict(r) for r in EXPECTED[:9]]
    actual[2]["total"] = 9999
    act = write(tmp_path / "a.xlsx", actual + [{"invoice_number": "INV-X", "invoice_date": None, "total": 1}])
    r = compare_excel(act, exp, key="invoice_number")
    assert r.rowsCompared == 10
    assert r.mismatches == 2
    assert r.matchedRows == 8
    assert r.missingRows == ["inv-1009"]
    assert r.extraRows == ["inv-x"]
    assert r.details[0].column == "total"


def test_positional_when_no_key(tmp_path):
    exp = write(tmp_path / "e.xlsx", EXPECTED)
    act = write(tmp_path / "a.xlsx", EXPECTED)
    assert compare_excel(act, exp).matchedRows == 10


def test_unknown_key(tmp_path):
    exp = write(tmp_path / "e.xlsx", EXPECTED)
    with pytest.raises(ValueError):
        compare_excel(exp, exp, key="nope")
