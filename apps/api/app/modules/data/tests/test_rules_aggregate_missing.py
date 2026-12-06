"""WBS 3.2.1 · aggregate rows, text-as-missing, ambiguous zeros, duplicates."""
import pandas as pd
import pytest

from app.modules.data.rules import aggregate_rows as ag
from app.modules.data.rules import duplicates as du
from app.modules.data.rules import missing_values as mv
from app.modules.data.rules.types import ROW, apply_changes


@pytest.mark.parametrize("label, expected", [
    ("Total", True), ("المجموع", True), ("الإجمالي", True), ("الاجمالي العام", True), ("Grand Total", True),
    ("Total 1445", True), ("المجموع:", True),
    ("Total Care Hospital", False), ("مجموعة النهدي", False), ("Makkah", False), (None, False),
])
def test_total_labels(label, expected):
    assert ag.is_total_label(label) is expected


def table():
    return pd.DataFrame({"region": ["Makkah", "Madinah", "الإجمالي", "Riyadh", "Total"],
                         "visits": ["1,200", "٣٠٠", "1,500", "50", "60"]})


def test_total_rows_become_row_changes():
    changes = ag.drop_aggregate_row(table())
    assert [(c.row, c.column, c.before, c.after, c.rule_id) for c in changes] == [
        (2, ROW, "الإجمالي", None, "drop_aggregate_row"), (4, ROW, "Total", None, "drop_aggregate_row")]


def test_sums_are_checked_per_block():
    df = table()
    assert ag.verify_total(df, 2) is True            # 1200 + 300 = 1500
    assert ag.verify_total(df, 4, previous_total=2) is False   # 50 ≠ 60
    assert [f.row for f in ag.check_aggregate_rows(df).findings] == [4]


def test_apply_drops_the_rows_and_keeps_the_input():
    df = table()
    out = apply_changes(df, ag.drop_aggregate_row(df))
    assert out["region"].tolist() == ["Makkah", "Madinah", "Riyadh"]
    assert len(df) == 5


def test_missing_tokens_become_null():
    df = pd.DataFrame({"admitted": ["3", "-", "لا يوجد", "N/A", "غير متوفر", "", "0", "—"]})
    changes = mv.text_to_null(df, "admitted")
    assert [(c.row, c.before, c.after) for c in changes] == [
        (1, "-", None), (2, "لا يوجد", None), (3, "N/A", None), (4, "غير متوفر", None), (7, "—", None)]
    assert all(c.rule_id == "text_to_null" for c in changes)


def test_zeros_are_never_changed_only_listed():
    df = pd.DataFrame({"staff": ["4", "0", "٠", 0, "10", "-"]})
    assert mv.ambiguous_zeros(df, "staff") == [1, 2, 3]
    result = mv.check_missing(df, "staff")
    assert [c.row for c in result.changes] == [5]
    assert {f.reason for f in result.findings} == {"ambiguous_zero"}


def test_exact_and_normalized_duplicates():
    df = pd.DataFrame({
        "date": ["1445/12/09", "2024-06-15", "2024-06-16", "2024-06-15"],
        "region": ["مكه المكرمه", "مكة المكرمة", "مكة المكرمة", "مكة المكرمة"],
        "visits": ["١٣٠٢", "1,302", "1302", "1302"],
    })
    assert du.detect_duplicates(df) == [[0, 1, 3]]
    changes = du.drop_duplicate(df)
    assert [(c.row, c.column, c.before) for c in changes] == [(1, ROW, "duplicate of row 0"), (3, ROW, "duplicate of row 0")]


def test_possible_duplicates_are_reported_not_dropped():
    df = pd.DataFrame({"hospital": ["H-0117", "H-0117", "H-0134"], "date": ["2024-06-15"] * 3,
                       "visits": ["1240", "1302", "900"]})
    assert du.drop_duplicate(df) == []
    assert du.possible_duplicates(df, ["hospital", "date"]) == [[0, 1]]


def test_key_columns_keep_two_shifts_apart():
    df = pd.DataFrame({"hospital": ["H-0117"] * 2, "shift": ["morning", "evening"], "visits": ["40", "40"]})
    assert du.detect_duplicates(df) == []
    assert du.detect_duplicates(df, ["hospital", "visits"]) == [[0, 1]]


def test_percentage_totals_are_means():
    df = pd.DataFrame({"sector": ["A", "B", "Total"], "calls": ["100", "300", "400"], "rate": ["90%", "50%", "60%"]})
    assert ag.verify_total(df, 2) is True            # weighted by calls: (90×100 + 50×300) / 400 = 60
    df.loc[2, "rate"] = "95%"
    assert ag.verify_total(df, 2) is False
