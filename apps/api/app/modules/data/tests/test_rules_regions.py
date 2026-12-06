"""WBS 3.2.1 · rules map_region and map_hospital: region and hospital canonicalization."""
import pandas as pd
import pytest

from app.modules.data.rules import hospitals, regions


@pytest.mark.parametrize("value, expected", [
    ("Makkah", "Makkah"), ("Makka", "Makkah"), ("Mecca", "Makkah"), ("مكة", "Makkah"),
    ("مكه المكرمه", "Makkah"), ("The Holy Capital", "Makkah"),          # real MOH file
    ("Al-Madinah", "Madinah"), ("Medina", "Madinah"), ("المدينه المنوره", "Madinah"),
    ("Eastern", "Eastern Province"), ("Northern Borders", "Northern Borders"), ("عسير", "Asir"),
])
def test_region_aliases_are_changed(value, expected):
    name, score = regions.canonicalize_region(value)
    assert name == expected and score == 100


def test_thirteen_official_regions():
    assert len(regions.load_regions()) == 13


@pytest.mark.parametrize("value, parent", [
    ("Jeddah", "Makkah"), ("Mena", "Makkah"), ("Arafat and Mozdalifah", "Makkah"),
    ("Al Ahsa", "Eastern Province"), ("Bishah", "Asir"), ("Qurayyat", "Al Jouf"),
])
def test_places_are_asked_not_changed(value, parent):
    df = pd.DataFrame({"r": [value]})
    result = regions.check_regions(df, "r")
    assert result.changes == []
    assert [(f.reason, f.suggestion) for f in result.findings] == [("place_in_region", parent)]


def test_close_spelling_is_matched():
    name, score = regions.canonicalize_region("Makah")
    assert name == "Makkah" and score >= regions.ASK


def test_unknown_region_is_reported():
    df = pd.DataFrame({"r": ["Atlantis", "Makkah", ""]})
    result = regions.check_regions(df, "r")
    assert result.changes == []
    assert [(f.row, f.reason) for f in result.findings] == [(0, "unknown_region")]


def test_region_changes_and_input_untouched():
    df = pd.DataFrame({"r": ["مكة المكرمة", "Makkah", "Medina"]})
    changes = regions.map_regions(df, "r")
    assert [(c.row, c.before, c.after, c.rule_id) for c in changes] == [
        (0, "مكة المكرمة", "Makkah", "map_region"), (2, "Medina", "Madinah", "map_region")]
    assert df["r"].tolist() == ["مكة المكرمة", "Makkah", "Medina"]


# ---- hospitals (directory = Demo A hospital_directory.csv) ----

@pytest.mark.parametrize("value, hid", [
    ("مستشفى الملك عبدالعزيز", "H-0117"),
    ("مستشفي الملك عبدالعزيز", "H-0117"),          # ى / ي
    ("مستشفى الملك عبدالعزيز ", "H-0117"),         # trailing space
    ("King Abdulaziz Hospital", "H-0117"),
    ("مستشفى الولاده والأطفال بمكه", "H-0202"),    # ة / ه
])
def test_hospital_exact_matches(value, hid):
    m = hospitals.match_hospital(value)
    assert (m.hospital_id, m.score, m.method) == (hid, 100.0, "exact")


@pytest.mark.parametrize("value, hid", [
    ("KAH - Makkah", "H-0117"), ("NSH - Makkah", "H-0151"), ("MQT - Madinah", "H-0440"), ("OHD - Madinah", "H-0406"),
])
def test_hospital_codes_are_asked_with_a_suggestion(value, hid):
    df = pd.DataFrame({"h": [value]})
    result = hospitals.check_hospitals(df, "h")
    assert result.changes == []
    assert [(f.reason, f.suggestion) for f in result.findings] == [("ambiguous_hospital", hid)]


def test_city_in_code_disambiguates_king_fahd_and_king_faisal():
    assert hospitals.match_hospital("KFH - Makkah").hospital_id == "H-0134"     # King Faisal, Makkah
    assert hospitals.match_hospital("KFHM - Madinah").hospital_id == "H-0389"   # King Fahd, Madinah


def test_hospital_changes_go_to_hospital_id():
    df = pd.DataFrame({"h": ["مستشفى أحد", "H-0406", "Unknown Clinic"]})
    result = hospitals.check_hospitals(df, "h")
    assert [(c.row, c.after) for c in result.changes] == [(0, "H-0406")]
    assert [(f.row, f.reason) for f in result.findings] == [(2, "unknown_hospital")]
