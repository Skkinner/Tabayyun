"""Compare the Excel produced by a generated script with the expected Excel (WBS 4.6.1).

Owner: Member 4 (feature/watch-me-work).

Demo B target: at least 9 of 10 invoice rows match. Cells are normalised before
comparison so formatting differences do not count as mismatches:

* Arabic-Indic / Persian digits → Western digits;
* numbers: thousands separators, currency words (SAR, ر.س, ريال) and whitespace removed,
  compared at 2 decimals;
* dates: datetime objects, ISO, day-first "16/6/2024" and Hijri "1445/12/09" all become
  Gregorian ISO dates (Hijri via hijridate, Umm al-Qura);
* text: trimmed, case-folded, inner whitespace collapsed.
"""

# Result dataclasses mirror the camelCase wire format (like the contracts), hence N815.
# ruff: noqa: N815

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

import pandas as pd

try:  # Hijri support is optional at import time; the API image installs hijridate.
    from hijridate import Hijri
except ImportError:  # pragma: no cover
    Hijri = None  # type: ignore[assignment]

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_CURRENCY = re.compile(r"(?i)\b(sar|sr)\b|ر\.?\s?س\.?|ريال|﷼")
_NUMBER = re.compile(r"^[+-]?\d+(\.\d+)?$")
_YMD = re.compile(r"^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$")
_DMY = re.compile(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$")
HIJRI_YEAR_MAX = 1500  # years below this in Y/M/D form are treated as Hijri


@dataclass
class RowMismatch:
    key: str
    column: str
    expected: str | None
    actual: str | None


@dataclass
class CompareResult:
    rowsCompared: int
    mismatches: int
    matchedRows: int
    missingRows: list[str] = field(default_factory=list)
    extraRows: list[str] = field(default_factory=list)
    details: list[RowMismatch] = field(default_factory=list)

    @property
    def match_ratio(self) -> float:
        return self.matchedRows / self.rowsCompared if self.rowsCompared else 0.0


def _to_date(value: str) -> str | None:
    m = _YMD.match(value)
    if m:
        y, mo, d = map(int, m.groups())
        if y < HIJRI_YEAR_MAX:
            if Hijri is None:
                return None
            try:
                return Hijri(y, mo, d).to_gregorian().isoformat()
            except (ValueError, OverflowError):
                return None
        try:
            return date(y, mo, d).isoformat()
        except ValueError:
            return None
    m = _DMY.match(value)
    if m:
        d, mo, y = map(int, m.groups())
        try:
            return date(y, mo, d).isoformat()
        except ValueError:
            return None
    return None


def normalize_cell(value: object) -> str | None:
    """Return a canonical string for comparison, or None for empty cells."""
    if value is None:
        return None
    if isinstance(value, float) and pd.isna(value):
        return None
    if isinstance(value, (datetime, pd.Timestamp)):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (int, float)):
        return f"{float(value):.2f}"

    text = " ".join(str(value).translate(_DIGITS).split())
    if not text or text in {"-", "—", "N/A", "n/a"}:
        return None
    as_date = _to_date(text)
    if as_date:
        return as_date
    numeric = _CURRENCY.sub("", text).replace(",", "").replace("٬", "").replace(" ", "")
    numeric = numeric.replace("٫", ".")
    if _NUMBER.match(numeric):
        return f"{float(numeric):.2f}"
    return text.casefold()


def _read(path: str | Path) -> pd.DataFrame:
    df = pd.read_excel(path, dtype=object, engine="openpyxl")
    df.columns = [str(c).strip().casefold() for c in df.columns]
    return df.dropna(how="all")


def compare_excel(actual: str | Path, expected: str | Path, key: str | None = None) -> CompareResult:
    """Compare two workbooks (first sheet).

    With ``key`` (e.g. "invoice_number") rows are paired by that column, so row order does
    not matter; otherwise rows are paired by position. Only columns present in the
    expected file are compared. ``mismatches`` counts expected rows that are missing or
    differ in any compared column.
    """
    exp = _read(expected)
    act = _read(actual)
    columns = list(exp.columns)
    key_col = key.strip().casefold() if key else None

    if key_col and key_col not in columns:
        raise ValueError(f"Key column {key!r} not in expected file")

    def rows(df: pd.DataFrame) -> dict[str, dict[str, str | None]]:
        out: dict[str, dict[str, str | None]] = {}
        for i, (_, r) in enumerate(df.iterrows()):
            k = normalize_cell(r.get(key_col)) if key_col else str(i)
            k = k if k is not None else f"<blank:{i}>"
            out[k] = {c: normalize_cell(r.get(c)) for c in columns}
        return out

    exp_rows, act_rows = rows(exp), rows(act)
    result = CompareResult(rowsCompared=len(exp_rows), mismatches=0, matchedRows=0)

    for k, exp_row in exp_rows.items():
        act_row = act_rows.get(k)
        if act_row is None:
            result.missingRows.append(k)
            result.mismatches += 1
            continue
        diffs = [
            RowMismatch(k, c, exp_row[c], act_row.get(c)) for c in columns if exp_row[c] != act_row.get(c)
        ]
        if diffs:
            result.details.extend(diffs)
            result.mismatches += 1
        else:
            result.matchedRows += 1

    result.extraRows = [k for k in act_rows if k not in exp_rows]
    return result
