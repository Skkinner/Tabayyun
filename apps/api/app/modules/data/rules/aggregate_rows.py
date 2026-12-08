"""Rule drop_aggregate_row (WBS 3.2.1 · Member 3).

Total and subtotal rows inside the data ("المجموع", "الإجمالي", "Total", "Grand Total").
They double every sum, so they are removed, but as a logged Change (column "*"), never silently.

A row is a total when one of its text cells is ONLY a total word (an optional year may follow:
"Total 1445"). "Total Care Hospital" is a hospital, not a total, so it is not matched.
`verify_total` then checks the numbers: each numeric cell must equal the sum of the rows above it
(since the previous total); a percentage must equal their mean (plain, or weighted by a count column). All three real MOH files pass this check. A total whose sums do not
match is still removed, but it is also reported (it may be a partial or a wrong total).
"""
from __future__ import annotations

import re

import pandas as pd

from .arabic_normalization import normalize_arabic
from .digits import parse_number, parse_percent
from .duplicates import detect_duplicates
from .types import ROW, Change, Finding, RuleResult, is_blank

RULE_ID = "drop_aggregate_row"

TOTAL_WORDS = {
    "total", "totals", "grand total", "sub total", "subtotal", "sum", "overall total",
    "المجموع", "مجموع", "المجموع الكلي", "المجموع العام", "المجموع الفرعي",
    "الاجمالي", "اجمالي", "الاجمالي العام", "الاجمالي الكلي", "اجمالي عام", "اجمالي فرعي", "الكلي",
}
_TAIL = re.compile(r"(\s+[\d/\-]+\s*[a-zهـ]*)?$")
_TOTAL_KEYS = frozenset(normalize_arabic(w) for w in TOTAL_WORDS)


def is_total_label(value: object) -> bool:
    if is_blank(value) or not isinstance(value, str) or len(value) > 40:
        return False
    key = normalize_arabic(value).strip(" :-–.")
    key = _TAIL.sub("", key).strip()
    return key in _TOTAL_KEYS


def _label_columns(df: pd.DataFrame, column: str | None) -> list[str]:
    return [column] if column is not None else list(df.columns)


def detect_aggregate_rows(df: pd.DataFrame, column: str | None = None) -> list[int]:
    """Index labels of total rows. With `column`, only that column is read for the label."""
    cols = _label_columns(df, column)
    return [int(i) for i, row in df[cols].iterrows() if any(is_total_label(v) for v in row)]


def _rounding_tolerance(cells, n: int) -> float:
    """Rounded decimals may not add up exactly: 0.4741 + 0.1579 + 0.3505 + 0.0105 + 0.0071 = 1.0001.
    Allow half a unit of the last decimal per row. Whole numbers must add up exactly."""
    decimals = max((len(str(c).split(".")[1]) for c in cells if "." in str(c)), default=0)
    return 1e-6 if decimals == 0 else n * 0.5 * 10 ** -decimals


def verify_total(df: pd.DataFrame, row: int, previous_total: int | None = None) -> bool | None:
    """True when every numeric cell of `row` equals the sum of the rows above it.

    Rows counted: after `previous_total` (exclusive) up to `row` (exclusive), without exact
    duplicate rows (they are removed by drop_duplicate anyway). A column is only checked when
    every cell above is a number: with a missing value in the block the sum cannot be verified.
    None when nothing could be checked.
    """
    positions = list(df.index)
    end = positions.index(row)
    start = positions.index(previous_total) + 1 if previous_total is not None else 0
    block = df.iloc[start:end]
    repeated = {i for g in detect_duplicates(block) for i in g[1:]}
    block = block.drop(index=list(repeated))
    checked = False
    for col in df.columns:
        pct = parse_percent(df.at[row, col])
        if pct is not None:
            ok = _percent_total_ok(block, col, pct)
            if ok is False:
                return False
            checked = checked or ok is True
            continue
        total = parse_number(df.at[row, col])
        if total is None:
            continue
        values = [parse_number(v) for v in block[col]]
        if not values or any(v is None for v in values):
            continue
        checked = True
        if abs(sum(values) - total) > _rounding_tolerance(block[col], len(values)):
            return False
    return True if checked else None


def _percent_total_ok(block: pd.DataFrame, col: str, total: float, tolerance: float = 0.05) -> bool | None:
    """A percentage total is the plain mean of the rows, or their mean weighted by a count column."""
    values = [parse_percent(v) for v in block[col]]
    if not values or any(v is None for v in values):
        return None
    if abs(sum(values) / len(values) - total) <= tolerance:
        return True
    for other in block.columns:
        weights = [parse_number(v) for v in block[other]]
        if other != col and weights and all(w is not None and w > 0 for w in weights):
            weighted = sum(v * w for v, w in zip(values, weights)) / sum(weights)
            if abs(weighted - total) <= tolerance:
                return True
    return False


def check_aggregate_rows(df: pd.DataFrame, column: str | None = None) -> RuleResult:
    result = RuleResult()
    previous = None
    cols = _label_columns(df, column)
    for idx in detect_aggregate_rows(df, column):
        label = next(str(v) for v in df.loc[idx, cols] if is_total_label(v))
        result.changes.append(Change(idx, ROW, label, None, RULE_ID))
        if verify_total(df, idx, previous) is False:
            result.findings.append(Finding(idx, ROW, label, "total_does_not_match_sum"))
        previous = idx
    return result


def drop_aggregate_row(df: pd.DataFrame, column: str | None = None) -> list[Change]:
    """One row-level Change (column "*", after None) per total row. `df` is not modified."""
    return check_aggregate_rows(df, column).changes
