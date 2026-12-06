"""WBS 3.2.1 · Hijri periods: "Q3 1445" → correct Gregorian start/end (Umm al-Qura)."""
from datetime import date

import pandas as pd
import pytest

from app.modules.data.rules.fiscal_periods import parse_hijri_period, period_bounds

Q3_1445 = (date(2024, 1, 13), date(2024, 4, 9))   # 1 Rajab 1445 – 30 Ramadan 1445


@pytest.mark.parametrize("label", ["Q3 1445", "q3-1445", "1445 Q3", "الربع الثالث 1445", "الربع ٣ ١٤٤٥", "Q3 1445هـ"])
def test_quarter_labels(label):
    assert parse_hijri_period(label) == Q3_1445


def test_fourth_quarter_ends_the_day_before_muharram():
    assert parse_hijri_period("Q4 1445") == (date(2024, 4, 10), date(2024, 7, 6))


@pytest.mark.parametrize("label", ["رمضان 1445", "Ramadan 1445", "شهر رمضان ١٤٤٥"])
def test_month_labels(label):
    assert parse_hijri_period(label) == (date(2024, 3, 11), date(2024, 4, 9))


def test_dhul_hijjah_starts_on_7_june_2024():
    assert parse_hijri_period("ذو الحجة 1445")[0] == date(2024, 6, 7)


def test_whole_year():
    assert parse_hijri_period("1445هـ") == (date(2023, 7, 19), date(2024, 7, 6))


@pytest.mark.parametrize("label", ["Q5 1445", "next quarter", "Q3 2024"])
def test_not_a_period(label):
    with pytest.raises(ValueError):
        parse_hijri_period(label)


def test_period_bounds_column():
    out = period_bounds(pd.Series(["Q3 1445", "abc"]))
    assert out.loc[0, "start"] == pd.Timestamp("2024-01-13") and pd.isna(out.loc[1, "start"])
