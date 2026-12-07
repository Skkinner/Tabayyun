"""WBS 3.2.2 · Profiling on Demo A: all 8 Saudi issue types (+2 generic) with the answer key's counts."""
from collections import Counter
from functools import lru_cache

import pandas as pd
import pytest

from app.modules.data.services import profiling
from app.modules.data.services.profiling import SAUDI_ISSUE_TYPES, profile_frame

ERRORS = profiling.DATA / "demo_a" / "er_visits_errors.csv"


@lru_cache(maxsize=1)
def demo_report():
    return profiling.profile("ds_er_visits")


def answer_key() -> dict[str, int]:
    e = pd.read_csv(ERRORS, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    return e.groupby("error_type")["row_id"].nunique().to_dict()


def test_all_eight_saudi_issue_types_found():
    found = {i.type for i in demo_report().issues}
    assert set(SAUDI_ISSUE_TYPES) <= found
    assert found == set(SAUDI_ISSUE_TYPES) | {"duplicate", "type_mismatch"}


@pytest.mark.parametrize("issue_type", sorted(set(SAUDI_ISSUE_TYPES) | {"duplicate", "type_mismatch"}))
def test_affected_rows_equal_the_answer_key(issue_type):
    counts = {i.type: i.affected_rows for i in demo_report().issues}
    assert counts[issue_type] == answer_key()[issue_type]


def test_report_totals():
    r = demo_report()
    assert (r.rows, r.columns, r.duplicate_rows, r.missing_cells, r.invalid_values) == (3412, 9, 42, 361, 1687)
    assert r.origin == "computed" and r.dataset_id == "ds_er_visits"


def test_score_is_the_documented_weighted_sum():
    r = demo_report()
    assert sum(r.weights.values()) == pytest.approx(1.0)
    assert r.score == round(sum(r.dimension_scores[d] * w for d, w in r.weights.items()), 1)
    assert 0 < r.score < 100


def test_issue_columns_and_examples():
    by_type = {i.type: i for i in demo_report().issues}
    assert by_type["mixed_calendar"].column == "visit_date"
    assert by_type["region_name_variant"].column == "region"
    assert by_type["aggregate_row"].column is None
    assert by_type["pii"].examples == ["•••"]          # personal data never shown as an example
    assert all(1 <= len(i.examples) <= 3 for i in demo_report().issues)


def test_column_types():
    df = profiling.read_table(profiling.DATASET_FILES["ds_er_visits"])
    types = profiling.column_types(df)
    assert types["visit_date"] == "mixed_date" and types["er_visits"] == "number"
    assert types["region"] == "category" and types["supervisor_mobile"] == "string"


def test_small_arabic_table():
    df = pd.DataFrame({
        "التاريخ": ["1445/12/09", "2024-06-16", "٢٠٢٤-٠٦-١٧", "2024-06-18"],
        "المنطقة": ["مكه المكرمه", "مكة المكرمة", "Makkah", "Makkah"],
        "الزيارات": ["1,302", "٤٠", "-", "50"],
    }, index=range(1, 5))
    r = profile_frame(df, "ds_small")
    counts = {i.type: i.affected_rows for i in r.issues}
    assert counts == {"mixed_calendar": 1, "arabic_indic_digits": 2, "region_name_variant": 2,
                      "missing_as_text": 1, "type_mismatch": 1}
    assert profiling.profile_warnings(df) == ["INSUFFICIENT_DATA"]


def test_empty_dataset_has_no_score():
    with pytest.raises(ValueError, match="EMPTY_DATASET"):
        profile_frame(pd.DataFrame(), "ds_empty")


def test_eda_numbers():
    df = profiling.read_table(profiling.DATASET_FILES["ds_er_visits"])
    stats = profiling.eda(df)
    assert stats["missing_by_column"]["staff_on_shift"] > 0
    assert stats["numbers"]["er_visits"]["count"] > 3000
    assert Counter(stats["categories"]["shift"]).most_common(1)


def test_html_report_is_optional(tmp_path):
    out = profiling.html_report(pd.DataFrame({"a": [1, 2]}), tmp_path / "r.html")
    assert out is None or out.exists()
