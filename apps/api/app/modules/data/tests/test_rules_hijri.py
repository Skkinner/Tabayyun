"""WBS 3.2.1 · rule convert_hijri: Hijri / Gregorian detection and conversion, incl. invalid dates."""
import pandas as pd
import pytest

from app.modules.data.rules.hijri import (
    RULE_ID,
    calendar_of_year,
    convert_hijri,
    detect_calendar,
    find_invalid_dates,
    split_date,
    to_iso,
)


@pytest.mark.parametrize("year, expected", [(1445, "hijri"), (1300, "hijri"), (2024, "gregorian"), (1850, "unknown")])
def test_calendar_from_year(year, expected):
    assert calendar_of_year(year) == expected


@pytest.mark.parametrize("text, expected", [
    ("2024-06-15", (2024, 6, 15)),
    ("1445/12/09", (1445, 12, 9)),
    ("16/6/2024", (2024, 6, 16)),
    ("09.12.1445", (1445, 12, 9)),
    ("٢٠٢٤-٠٦-١٥", (2024, 6, 15)),
    ("١٤٤٥/١٢/٠٩", (1445, 12, 9)),
    ("abc", None),
    ("2024-06", None),
])
def test_split_date(text, expected):
    assert split_date(text) == expected


def test_arafah_1445():
    # 9 Dhu al-Hijjah 1445 (Day of Arafah) = 15 June 2024, Umm al-Qura
    assert to_iso("1445/12/09") == ("2024-06-15", "ok")


def test_first_dhul_hijjah_1441():
    assert to_iso("1441/12/01") == ("2020-07-22", "ok")


def test_hijri_day_first_and_arabic_digits():
    assert to_iso("09/12/1445") == ("2024-06-15", "ok")
    assert to_iso("١٤٤٥/١٢/٠٩") == ("2024-06-15", "ok")


def test_gregorian_day_first():
    assert to_iso("16/6/2024") == ("2024-06-16", "ok")


@pytest.mark.parametrize("text, reason", [
    ("31/2/2024", "invalid_date"),
    ("1445/13/01", "invalid_date"),
    ("1445/02/31", "invalid_date"),
    ("15/6/1850", "year_out_of_range"),
    ("next Sunday", "unrecognized_date"),
])
def test_values_that_are_not_converted(text, reason):
    assert to_iso(text) == (None, reason)


def test_detect_calendar_per_row():
    s = pd.Series(["2024-06-15", "1445/12/09", "", "abc"])
    out = detect_calendar(s).tolist()
    assert out[0] == "gregorian" and out[1] == "hijri" and pd.isna(out[2]) and out[3] == "unknown"


def test_mixed_column_changes_and_findings():
    df = pd.DataFrame({"visit_date": ["2024-06-15", "1445/12/09", "16/6/2024", "", "abc"]})
    changes = convert_hijri(df, "visit_date")
    assert [(c.row, c.before, c.after) for c in changes] == [(1, "1445/12/09", "2024-06-15"), (2, "16/6/2024", "2024-06-16")]
    assert all(c.rule_id == RULE_ID for c in changes)
    assert [(f.row, f.reason) for f in find_invalid_dates(df, "visit_date")] == [(4, "unrecognized_date")]


def test_iso_dates_are_not_changes():
    df = pd.DataFrame({"d": ["2024-06-15", "2024-06-16"]})
    assert convert_hijri(df, "d") == []


def test_input_is_not_modified():
    df = pd.DataFrame({"d": ["1445/12/09"]})
    convert_hijri(df, "d")
    assert df["d"].tolist() == ["1445/12/09"]


# ---- Day 2: year labels from the real MOH files ("1440H\n(2019G)") ----

from app.modules.data.rules.hijri import YearLabel, parse_year_label, year_label_consistent  # noqa: E402


@pytest.mark.parametrize("text, expected", [
    ("1440H\n(2019G)", YearLabel(1440, 2019)),
    ("1445هـ (2024م)", YearLabel(1445, 2024)),
    ("2020G", YearLabel(None, 2020)),
    ("١٤٤٥", YearLabel(1445, None)),
    ("Region", None),
    ("1440H patients", None),
])
def test_parse_year_label(text, expected):
    assert parse_year_label(text) == expected


def test_year_label_consistency():
    assert year_label_consistent(YearLabel(1440, 2019)) is True     # 1440 = Sep 2018 – Aug 2019
    assert year_label_consistent(YearLabel(1440, 2021)) is False
    assert year_label_consistent(YearLabel(1440, None)) is None


def test_year_only_is_reported_not_guessed():
    assert to_iso("1440H") == (None, "year_only")
