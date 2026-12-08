"""Quality score formula (WBS 3.2.2 · Member 3). PROTOTYPE — not NDMO certification.

One place for the formula, used by profiling (quality before) and cleaning (quality after).
Each dimension is 0–100; the score is their weighted sum. Weights are returned with the score
and shown on /quality, so anyone can recompute it.

  R = rows, C = columns
  V = value columns (types date / hijri_date / mixed_date / number), at least 1
  K = category columns (type category), at least 1

  completeness = 100 × (1 − missing cells / (R × C))
                 missing = empty cells + "no value" text ("-", "لا يوجد") + zeros asked about
  validity     = 100 × (1 − invalid cells / (R × V))
                 invalid = mixed calendars + Arabic-Indic digits + numbers as text + total rows
  consistency  = 100 × (1 − variant cells / (R × K))
                 variants = region spellings + hospital name variants + Arabic spelling variants
  uniqueness   = 100 × (1 − duplicate rows / R)
  timeliness   = 100 (no freshness requirement is known for the prototype; documented, not measured)

  score = 0.25 completeness + 0.25 validity + 0.20 consistency + 0.15 uniqueness + 0.15 timeliness
"""
from __future__ import annotations

from collections.abc import Iterable
from typing import Protocol

WEIGHTS: dict[str, float] = {"completeness": 0.25, "validity": 0.25, "consistency": 0.20,
                             "uniqueness": 0.15, "timeliness": 0.15}

COMPLETENESS = {"missing_as_text"}
VALIDITY = {"mixed_calendar", "arabic_indic_digits", "type_mismatch", "aggregate_row"}
CONSISTENCY = {"region_name_variant", "hospital_name_variant", "arabic_normalization"}
UNIQUENESS = {"duplicate"}

VALUE_TYPES = {"date", "hijri_date", "mixed_date", "number"}
CATEGORY_TYPES = {"category"}


class IssueCount(Protocol):
    type: str
    cells: int


def _pct(bad: int, total: int) -> float:
    if total <= 0:
        return 100.0
    return round(max(0.0, 100.0 * (1 - bad / total)), 1)


def score(rows: int, columns: int, issues: Iterable[IssueCount], column_types: dict[str, str],
          empty_cells: int = 0) -> tuple[float | None, dict[str, float], dict[str, float]]:
    """(score, dimension scores, weights). The score is None for an empty dataset (undefined, not 100)."""
    if rows == 0 or columns == 0:
        return None, {}, dict(WEIGHTS)
    cells = {"completeness": empty_cells, "validity": 0, "consistency": 0, "uniqueness": 0}
    for issue in issues:
        if issue.type in COMPLETENESS:
            cells["completeness"] += issue.cells
        elif issue.type in VALIDITY:
            cells["validity"] += issue.cells
        elif issue.type in CONSISTENCY:
            cells["consistency"] += issue.cells
        elif issue.type in UNIQUENESS:
            cells["uniqueness"] += issue.cells
    v = max(1, sum(t in VALUE_TYPES for t in column_types.values()))
    k = max(1, sum(t in CATEGORY_TYPES for t in column_types.values()))
    dims = {
        "completeness": _pct(cells["completeness"], rows * columns),
        "validity": _pct(cells["validity"], rows * v),
        "consistency": _pct(cells["consistency"], rows * k),
        "uniqueness": _pct(cells["uniqueness"], rows),
        "timeliness": 100.0,
    }
    total = round(sum(dims[d] * w for d, w in WEIGHTS.items()), 1)
    return total, dims, dict(WEIGHTS)
