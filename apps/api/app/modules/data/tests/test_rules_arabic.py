"""WBS 3.2.1 · rule normalize_arabic: matching keys and display spellings."""
import pandas as pd
import pytest

from app.modules.data.rules.arabic_normalization import (
    RULE_ID,
    clean_display,
    normalize_arabic,
    normalize_column,
    same_text,
)


@pytest.mark.parametrize("a, b", [
    ("الإرهاق", "الارهاق"),                       # real portal titles (open.data.gov.sa)
    ("مستشفى الملك فهد", "مستشفي الملك فهد"),    # ى / ي
    ("مكة المكرمة", "مكه المكرمه"),              # ة / ه
    ("أبها", "ابها"),
    ("آمنة", "امنه"),
    ("مُستشفى", "مستشفى"),                        # diacritics
    ("مستشفــى", "مستشفى"),                       # tatweel
    ("مستشفى  النور ", "مستشفى النور"),          # spaces
    ("King Fahd", "king fahd"),
    ("مستشفى ٣", "مستشفى 3"),
])
def test_spelling_variants_share_a_key(a, b):
    assert same_text(a, b)


def test_different_words_keep_different_keys():
    assert not same_text("مستشفى الملك فهد", "مستشفى الملك فيصل")


def test_key_is_not_a_display_value():
    assert normalize_arabic("مكة") == "مكه"          # used for matching only
    assert clean_display("مكة ") == "مكة"           # display keeps ة


def test_column_variants_become_the_most_common_spelling():
    df = pd.DataFrame({"h": ["مستشفى الملك فهد"] * 3 + ["مستشفي الملك فهد", "مستشفى الملك فهد ", "مستشفى النور"]})
    changes = normalize_column(df, "h")
    assert [(c.row, c.after) for c in changes] == [(3, "مستشفى الملك فهد"), (4, "مستشفى الملك فهد")]
    assert all(c.rule_id == RULE_ID and c.column == "h" for c in changes)


def test_tie_prefers_the_marked_spelling():
    df = pd.DataFrame({"t": ["الارهاق", "الإرهاق"]})
    assert [(c.before, c.after) for c in normalize_column(df, "t")] == [("الارهاق", "الإرهاق")]


def test_input_is_not_modified_and_blanks_skipped():
    df = pd.DataFrame({"t": ["مستشفي", "مستشفى", "مستشفى", None, ""]})
    normalize_column(df, "t")
    assert df["t"].tolist()[:3] == ["مستشفي", "مستشفى", "مستشفى"]
