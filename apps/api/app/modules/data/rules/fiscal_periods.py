"""Hijri period labels → Gregorian start and end dates (WBS 3.2.1 · Member 3).

  "Q3 1445", "الربع الثالث 1445", "الربع ٣ ١٤٤٥", "1445 Q3"   → 13 Jan 2024 – 9 Apr 2024
  "رمضان 1445", "Ramadan 1445"                                 → 11 Mar 2024 – 9 Apr 2024
  "1445", "1445هـ"                                              → 19 Jul 2023 – 6 Jul 2024

A Hijri quarter is three Hijri months (Q1 = Muharram–Rabi al-Awwal). Month lengths come from the
Umm al-Qura calendar (hijridate), so the end date is the day before the next period starts.
This is a helper used by profiling and cleaning, not a cleaning rule of its own.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

import pandas as pd

from .arabic_normalization import normalize_arabic
from .hijri import HIJRI_YEARS, hijri_to_gregorian

_QUARTER_WORDS = {"1": 1, "2": 2, "3": 3, "4": 4, "الاول": 1, "الثاني": 2, "الثالث": 3, "الرابع": 4,
                  "first": 1, "second": 2, "third": 3, "fourth": 4}

MONTHS = {
    1: ["محرم", "muharram"],
    2: ["صفر", "safar"],
    3: ["ربيع الاول", "ربيع اول", "rabi al awwal", "rabi i", "rabi ul awwal"],
    4: ["ربيع الثاني", "ربيع الاخر", "ربيع ثاني", "rabi al thani", "rabi ii", "rabi al akhir"],
    5: ["جمادي الاولي", "جمادي الاول", "jumada al ula", "jumada i", "jumada al awwal"],
    6: ["جمادي الاخره", "جمادي الثانيه", "جمادي الاخر", "jumada al akhirah", "jumada ii", "jumada al thani"],
    7: ["رجب", "rajab"],
    8: ["شعبان", "shaban", "shaaban"],
    9: ["رمضان", "ramadan"],
    10: ["شوال", "shawwal"],
    11: ["ذو القعده", "ذي القعده", "dhu al qadah", "dhul qadah", "dhu al qidah"],
    12: ["ذو الحجه", "ذي الحجه", "dhu al hijjah", "dhul hijjah"],
}
_MONTH_KEYS = sorted(((normalize_arabic(n), m) for m, names in MONTHS.items() for n in names),
                     key=lambda x: -len(x[0]))

_YEAR = r"(1[34]\d\d)\s*(?:h|هـ|ه)?"
_QWORD = r"(?:q|الربع|ربع|quarter)"
_QVAL = r"([1-4]|الاول|الثاني|الثالث|الرابع|first|second|third|fourth)"
_Q_FIRST = re.compile(rf"^{_QWORD}\s*{_QVAL}\s*[-/ ,]*\s*{_YEAR}$")
_Q_LAST = re.compile(rf"^{_YEAR}\s*[-/ ,]*\s*{_QWORD}\s*{_QVAL}$")
_Q_ALT = re.compile(rf"^{_QVAL}\s*{_QWORD}\s*[-/ ,]*\s*{_YEAR}$")  # "first quarter 1445"
_YEAR_ONLY = re.compile(rf"^{_YEAR}$")


def _key(text: str) -> str:
    t = normalize_arabic(text)
    t = re.sub(r"[-_'’`.()]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def month_start(year: int, month: int) -> date:
    while month > 12:
        year, month = year + 1, month - 12
    return hijri_to_gregorian(year, month, 1)


def _span(year: int, first_month: int, months: int) -> tuple[date, date]:
    if year not in HIJRI_YEARS:
        raise ValueError(f"Hijri year out of range: {year}")
    start = month_start(year, first_month)
    end = month_start(year, first_month + months) - timedelta(days=1)
    return start, end


def parse_hijri_period(text: str) -> tuple[date, date]:
    """(start, end) Gregorian dates of a Hijri quarter, month or year label. ValueError if not a period."""
    k = _key(text)
    for rx, year_group, q_group in ((_Q_FIRST, 2, 1), (_Q_LAST, 1, 2), (_Q_ALT, 2, 1)):
        m = rx.match(k)
        if m:
            q = _QUARTER_WORDS[m.group(q_group)]
            return _span(int(m.group(year_group)), 3 * (q - 1) + 1, 3)
    for name, month in _MONTH_KEYS:
        m = re.match(rf"^(?:شهر\s+)?{re.escape(name)}\s*[-/ ,]*\s*{_YEAR}$", k)
        if m:
            return _span(int(m.group(1)), month, 1)
    m = _YEAR_ONLY.match(k)
    if m:
        return _span(int(m.group(1)), 1, 12)
    raise ValueError(f"not a Hijri period: {text!r}")


def period_bounds(series: pd.Series) -> pd.DataFrame:
    """start / end columns for a series of period labels (NaT where a label is not a period)."""
    rows = []
    for v in series:
        try:
            s, e = parse_hijri_period(str(v))
            rows.append((pd.Timestamp(s), pd.Timestamp(e)))
        except (ValueError, TypeError):
            rows.append((pd.NaT, pd.NaT))
    return pd.DataFrame(rows, columns=["start", "end"], index=series.index)
