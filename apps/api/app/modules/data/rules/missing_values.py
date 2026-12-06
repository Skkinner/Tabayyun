"""Rule text_to_null (WBS 3.2.1 · Member 3).

Text that means "no value" → empty (null):
  "-", "--", "—", "N/A", "NA", "null", "None", "لا يوجد", "غير متوفر", "غير متاح", "لا ينطبق", "؟"
The ambiguous zero is NEVER decided here. In a count column, 0 can be a real zero (no visits) or
a missing value written as 0 (the 1441H season in the real MOH files is all zeros: COVID year, or
not recorded?). `ambiguous_zeros` only lists the rows, and the cleaning step asks the user.
"""
from __future__ import annotations

import pandas as pd

from .arabic_normalization import normalize_arabic
from .digits import parse_number
from .types import Change, Finding, RuleResult, is_blank

RULE_ID = "text_to_null"

MISSING_TOKENS = {
    "-", "--", "---", "—", "–", "_", ".", "?", "؟", "n/a", "na", "n.a", "n.a.", "null", "none", "nil", "nan",
    "لا يوجد", "لايوجد", "غير متوفر", "غير متاح", "لا ينطبق", "غير معروف", "بدون", "لا شيء",
}
_KEYS = {normalize_arabic(t) for t in MISSING_TOKENS}


def is_missing_token(value: object) -> bool:
    """True for text that stands for a missing value. Real blanks are already missing: False."""
    if not isinstance(value, str) or value.strip() == "":
        return False
    return normalize_arabic(value) in _KEYS


def text_to_null(df: pd.DataFrame, column: str) -> list[Change]:
    """Changes (token → None) for every missing-value token. `df` is not modified."""
    return [Change(int(i), column, str(v), None, RULE_ID) for i, v in df[column].items() if is_missing_token(v)]


def ambiguous_zeros(df: pd.DataFrame, column: str) -> list[int]:
    """Rows where the value is 0 ("0", "٠", 0, 0.0). The user decides: zero or missing."""
    rows = []
    for i, v in df[column].items():
        if is_blank(v):
            continue
        n = parse_number(v)
        if n is not None and n == 0:
            rows.append(int(i))
    return rows


def check_missing(df: pd.DataFrame, column: str) -> RuleResult:
    result = RuleResult(changes=text_to_null(df, column))
    for i in ambiguous_zeros(df, column):
        result.findings.append(Finding(i, column, str(df.at[i, column]), "ambiguous_zero"))
    return result
