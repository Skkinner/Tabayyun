"""Rule normalize_digits (WBS 3.2.1 · Member 3).

Arabic-Indic and Eastern Arabic-Indic digits → Western digits, incl. Arabic separators:
  "١٣٠٢"        → "1302"
  "۱۲۳"         → "123"        (Eastern Arabic-Indic, Persian/Urdu keyboards)
  "١٢٫٥"        → "12.5"       (Arabic decimal separator ٫)
  "١٬٢٤٠"       → "1,240"      (Arabic thousands separator ٬; removing the comma is type cleaning)
  "١٢3"         → "123"        (mixed digits in one value)
"""
from __future__ import annotations

import re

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


# --- Numbers stored as text (Day 2, from the real MOH files: "8,707") ------------------------------

_THOUSANDS = re.compile(r"^[+-]?\d{1,3}(,\d{3})+(\.\d+)?$")
_PLAIN = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)$")


def parse_number(value: object) -> int | float | None:
    """A number from a cell, or None. Handles Arabic digits and thousands separators.

    "8,707" → 8707    "١٬٢٤٠" → 1240    "12.5" → 12.5    3 → 3    "12 beds" → None    True → None
    """
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return None if pd.isna(value) else value
    t = to_western_digits(str(value)).strip()
    if _THOUSANDS.match(t):
        t = t.replace(",", "")
    if not _PLAIN.match(t):
        return None
    n = float(t)
    return int(n) if n.is_integer() and "." not in t else n


def normalize_numbers(df: pd.DataFrame, column: str) -> list[Change]:
    """normalize_digits plus thousands separators in cells that are only a number.

    "١٣٠٢" → "1302"    "1,243" → "1243"    "١٬٢٤٠" → "1240"    "٢٠٢٤-٠٦-١٥" → "2024-06-15" (not a number)
    Same rule id as normalize_digits. `df` is not modified.
    """
    changes: list[Change] = []
    for idx, value in df[column].items():
        if is_blank(value) or not isinstance(value, str):
            continue
        after = to_western_digits(value)
        if _THOUSANDS.match(after.strip()):
            after = after.strip().replace(",", "")
        if after != value:
            changes.append(Change(row=int(idx), column=column, before=value, after=after, rule_id=RULE_ID))
    return changes


_PERCENT = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)\s*[%٪]\s*$")


def parse_percent(value: object) -> float | None:
    """"98.37%" → 98.37, "٩٨٫٣٧٪" → 98.37. None for anything that is not a percentage."""
    if not isinstance(value, str):
        return None
    m = _PERCENT.match(to_western_digits(value))
    return float(m.group(1)) if m else None
