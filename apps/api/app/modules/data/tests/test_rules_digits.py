"""WBS 3.2.1 · rule normalize_digits: Arabic-Indic digits and separators."""
import pandas as pd
import pytest

from app.modules.data.rules.digits import RULE_ID, detect_arabic_digits, normalize_digits, to_western_digits


@pytest.mark.parametrize("text, expected", [
    ("١٣٠٢", "1302"),
    ("۱۲۳", "123"),                       # Eastern Arabic-Indic
    ("٢٠٢٤-٠٦-١٥", "2024-06-15"),
    ("١٢٫٥", "12.5"),                     # Arabic decimal separator
    ("١٬٢٤٠", "1,240"),                   # Arabic thousands separator
    ("١٢3", "123"),                       # mixed digits in one value
    ("مستشفى ٣", "مستشفى 3"),             # Arabic text is kept
    ("King Fahd 12", "King Fahd 12"),
])
def test_to_western_digits(text, expected):
    assert to_western_digits(text) == expected


def test_changes_have_row_column_before_after_rule():
    df = pd.DataFrame({"er_visits": ["1240", "١٣٠٢", "", None, "٢٥"]})
    changes = normalize_digits(df, "er_visits")
    assert [(c.row, c.before, c.after) for c in changes] == [(1, "١٣٠٢", "1302"), (4, "٢٥", "25")]
    assert all(c.column == "er_visits" and c.rule_id == RULE_ID for c in changes)


def test_input_is_not_modified():
    df = pd.DataFrame({"er_visits": ["١٣٠٢"]})
    normalize_digits(df, "er_visits")
    assert df["er_visits"].tolist() == ["١٣٠٢"]


def test_non_string_cells_are_ignored():
    df = pd.DataFrame({"er_visits": [1240, 3.5, None]})
    assert normalize_digits(df, "er_visits") == []


def test_detect_returns_rows_and_column():
    df = pd.DataFrame({"x": ["12", "١٢", "abc"]}, index=[10, 11, 12])
    found = detect_arabic_digits(df, "x")
    assert [(f.row, f.column, f.value) for f in found] == [(11, "x", "١٢")]
