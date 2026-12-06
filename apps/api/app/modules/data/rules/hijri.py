"""Rule convert_hijri (WBS 3.2.1 · Member 3).

Mixed Hijri / Gregorian dates → one ISO Gregorian date (YYYY-MM-DD), Umm al-Qura via hijridate.

Calendar detection is per value, from the year (idea file: "detect the calendar from the year range"):
  year 1300-1500 → hijri    ·    year 1900-2100 → gregorian    ·    anything else → unknown
The two ranges do not overlap, so no year is plausible in both calendars.

Accepted shapes (separators / - .), Arabic-Indic digits allowed:
  YYYY-MM-DD   2024-06-15   1445/12/09
  DD-MM-YYYY   16/6/2024    09/12/1445    (day first, the Saudi convention)

  "1445/12/09" → "2024-06-15"     "16/6/2024" → "2024-06-16"     "2024-06-15" → no change
  Invalid dates ("31/2/2024", "1445/13/01") and unrecognised text are NOT changed: they come
  back as Findings so the user decides (never guessed).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Literal

import pandas as pd

from .digits import to_western_digits
from .types import Change, Finding, RuleResult, is_blank

RULE_ID = "convert_hijri"
Calendar = Literal["hijri", "gregorian", "unknown"]

_YMD = re.compile(r"^\s*(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})\s*$")
_DMY = re.compile(r"^\s*(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})\s*$")
HIJRI_YEARS = range(1300, 1501)
GREGORIAN_YEARS = range(1900, 2101)


def split_date(text: str) -> tuple[int, int, int] | None:
    """(year, month, day) from a date string, or None when the shape is not recognised."""
    t = to_western_digits(text)
    if m := _YMD.match(t):
        return int(m[1]), int(m[2]), int(m[3])
    if m := _DMY.match(t):
        return int(m[3]), int(m[2]), int(m[1])
    return None


def calendar_of_year(year: int) -> Calendar:
    if year in HIJRI_YEARS:
        return "hijri"
    if year in GREGORIAN_YEARS:
        return "gregorian"
    return "unknown"


def detect_calendar(series: pd.Series) -> pd.Series:
    """Per-row calendar: "hijri", "gregorian", "unknown", or None for blank cells."""
    def one(v: object) -> Calendar | None:
        if is_blank(v):
            return None
        parts = split_date(str(v))
        return calendar_of_year(parts[0]) if parts else "unknown"
    return series.map(one)


def hijri_to_gregorian(year: int, month: int, day: int) -> date:
    """Umm al-Qura conversion. Raises ValueError for an invalid Hijri date."""
    from hijridate import Hijri

    try:
        g = Hijri(year, month, day).to_gregorian()
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"invalid Hijri date {year}/{month}/{day}") from exc
    return date(g.year, g.month, g.day)


def to_iso(text: str) -> tuple[str | None, str]:
    """Convert one value. Returns (iso, "ok") or (None, reason)."""
    parts = split_date(text)
    if parts is None:
        return None, ("year_only" if parse_year_label(text) else "unrecognized_date")
    y, mo, d = parts
    cal = calendar_of_year(y)
    if cal == "unknown":
        return None, "year_out_of_range"
    try:
        result = hijri_to_gregorian(y, mo, d) if cal == "hijri" else date(y, mo, d)
    except ValueError:
        return None, "invalid_date"
    return result.isoformat(), "ok"


@dataclass(frozen=True)
class YearLabel:
    """A year-only label such as a Hajj season column header."""

    hijri: int | None
    gregorian: int | None


_YEAR_TOKEN = re.compile(r"(\d{4})\s*(h|هـ|ه|g|م)?(?![\w\u0600-\u06FF])", re.IGNORECASE)
_YEAR_ONLY = re.compile(r"^[\s()\[\]\-/,]*$")


def parse_year_label(text: str) -> YearLabel | None:
    """Year labels from the real MOH files, or None when the text is not only years.

    "1440H" → (1440, None)    "2020G" → (None, 2020)    "1440H\n(2019G)" → (1440, 2019)
    "1445هـ (2024م)" → (1445, 2024)    "1445" → (1445, None)    "2024" → (None, 2024)
    """
    t = to_western_digits(str(text))
    hijri = gregorian = None
    for m in _YEAR_TOKEN.finditer(t):
        year, suffix = int(m[1]), (m[2] or "").lower()
        cal = "hijri" if suffix in ("h", "هـ", "ه") else "gregorian" if suffix in ("g", "م") else calendar_of_year(year)
        if cal == "hijri" and hijri is None and year in HIJRI_YEARS:
            hijri = year
        elif cal == "gregorian" and gregorian is None and year in GREGORIAN_YEARS:
            gregorian = year
        else:
            return None
    if hijri is None and gregorian is None:
        return None
    if not _YEAR_ONLY.match(_YEAR_TOKEN.sub("", t)):
        return None
    return YearLabel(hijri, gregorian)


def hijri_year_span(year: int) -> tuple[date, date]:
    """First and last Gregorian day of a Hijri year (Umm al-Qura)."""
    start = hijri_to_gregorian(year, 1, 1)
    end = hijri_to_gregorian(year + 1, 1, 1)
    return start, date.fromordinal(end.toordinal() - 1)


def year_label_consistent(label: YearLabel) -> bool | None:
    """True when the Gregorian year overlaps the Hijri year. None when one of them is missing.

    1440H (2019G): 1440 runs 11 Sep 2018 – 30 Aug 2019, so 2019 is consistent; 2021 is not.
    """
    if label.hijri is None or label.gregorian is None:
        return None
    start, end = hijri_year_span(label.hijri)
    return start.year <= label.gregorian <= end.year


def check_dates(df: pd.DataFrame, column: str) -> RuleResult:
    """Changes for convertible dates plus Findings for values left alone."""
    result = RuleResult()
    for idx, value in df[column].items():
        if is_blank(value):
            continue
        text = str(value)
        iso, status = to_iso(text)
        if iso is None:
            result.findings.append(Finding(row=int(idx), column=column, value=text, reason=status))
        elif iso != text:
            result.changes.append(Change(row=int(idx), column=column, before=text, after=iso, rule_id=RULE_ID))
    return result


def convert_hijri(df: pd.DataFrame, column: str) -> list[Change]:
    """Change records for every date that must be converted. `df` is not modified."""
    return check_dates(df, column).changes


def find_invalid_dates(df: pd.DataFrame, column: str) -> list[Finding]:
    """Dates the rule could not convert safely (invalid, out of range or unrecognised)."""
    return check_dates(df, column).findings
