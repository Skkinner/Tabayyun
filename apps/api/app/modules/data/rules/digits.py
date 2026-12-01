"""Rule normalize_digits (WBS 3.2.1 · Member 3).

Arabic-Indic and Eastern Arabic-Indic digits → Western digits, incl. Arabic separators:
  "١٣٠٢"        → "1302"
  "۱۲۳"         → "123"        (Eastern Arabic-Indic, Persian/Urdu keyboards)
  "١٢٫٥"        → "12.5"       (Arabic decimal separator ٫)
  "١٬٢٤٠"       → "1,240"      (Arabic thousands separator ٬; removing the comma is type cleaning)
  "١٢3"         → "123"        (mixed digits in one value)
"""
from __future__ import annotations

import pandas as pd

from .types import Change, Finding, is_blank

RULE_ID = "normalize_digits"

_ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
_EASTERN_ARABIC_INDIC = "۰۱۲۳۴۵۶۷۸۹"
_TABLE = str.maketrans(_ARABIC_INDIC + _EASTERN_ARABIC_INDIC + "٫٬", "0123456789" * 2 + ".,")


def has_arabic_digits(text: str) -> bool:
    return any(ch in _ARABIC_INDIC or ch in _EASTERN_ARABIC_INDIC for ch in text)


def to_western_digits(text: str) -> str:
    """Convert one string. Characters that are not digits or separators are kept."""
    return text.translate(_TABLE)


def detect_arabic_digits(df: pd.DataFrame, column: str) -> list[Finding]:
    """Cells in `column` that contain Arabic-Indic digits."""
    return [
        Finding(row=int(idx), column=column, value=v, reason="arabic_indic_digits")
        for idx, v in df[column].items()
        if isinstance(v, str) and has_arabic_digits(v)
    ]


def normalize_digits(df: pd.DataFrame, column: str) -> list[Change]:
    """Change records for every cell whose digits need converting. `df` is not modified."""
    changes: list[Change] = []
    for idx, value in df[column].items():
        if is_blank(value) or not isinstance(value, str) or not has_arabic_digits(value):
            continue
        changes.append(Change(row=int(idx), column=column, before=value,
                              after=to_western_digits(value), rule_id=RULE_ID))
    return changes
