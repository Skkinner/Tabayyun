"""WBS 3.2.2 · quality score formula on small tables (prototype, not NDMO certification)."""
from dataclasses import dataclass

import pytest

from app.modules.data.services.quality_score import WEIGHTS, score


@dataclass
class Issue:
    type: str
    cells: int


TYPES = {"date": "mixed_date", "region": "category", "visits": "number"}


def test_clean_table_scores_100():
    total, dims, weights = score(100, 3, [], TYPES)
    assert total == 100.0 and set(dims.values()) == {100.0} and weights == WEIGHTS


def test_each_dimension():
    issues = [Issue("missing_as_text", 30), Issue("mixed_calendar", 20), Issue("aggregate_row", 0),
              Issue("region_name_variant", 50), Issue("duplicate", 10)]
    total, dims, _ = score(100, 3, issues, TYPES)
    assert dims == {"completeness": 90.0,      # 1 − 30 / 300
                    "validity": 90.0,          # 1 − 20 / (100 × 2 value columns)
                    "consistency": 50.0,       # 1 − 50 / (100 × 1 category column)
                    "uniqueness": 90.0,        # 1 − 10 / 100
                    "timeliness": 100.0}
    assert total == pytest.approx(0.25 * 90 + 0.25 * 90 + 0.20 * 50 + 0.15 * 90 + 0.15 * 100)


def test_empty_cells_count_as_missing():
    _, dims, _ = score(10, 2, [], {"a": "number", "b": "category"}, empty_cells=5)
    assert dims["completeness"] == 75.0


def test_scores_never_go_below_zero():
    _, dims, _ = score(1, 1, [Issue("duplicate", 5)], {"a": "number"})
    assert dims["uniqueness"] == 0.0


def test_empty_dataset_score_is_undefined_not_100():
    total, dims, weights = score(0, 0, [], {})
    assert total is None and dims == {} and sum(weights.values()) == pytest.approx(1.0)


def test_pii_does_not_lower_the_score():
    assert score(10, 1, [Issue("pii", 10)], {"a": "string"})[0] == 100.0
