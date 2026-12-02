"""WBS 3.1.3 + 3.2.1 · the rules on the real MOH files in apps/api/data/real (open.data.gov.sa)."""
from pathlib import Path

import pandas as pd
import pytest

from app.modules.data.rules import aggregate_rows, missing_values, regions
from app.modules.data.rules.digits import parse_number
from app.modules.data.rules.hijri import parse_year_label, year_label_consistent

REAL = Path(__file__).resolve().parents[4] / "data" / "real"


def load(name, header=0):
    path = REAL / name
    if not path.exists():
        pytest.skip(f"{name} not downloaded")
    return pd.read_csv(path, dtype=str, keep_default_na=False, header=header, encoding="utf-8-sig")


HAJJ = ["hajj_admissions_by_region.csv", "hajj_heat_exhaustion_by_region.csv"]


@pytest.mark.parametrize("name, header", [("moh_hospitals_beds_by_branch.csv", 1)] + [(n, 0) for n in HAJJ])
def test_total_row_found_and_sums_match(name, header):
    df = load(name, header)
    result = aggregate_rows.check_aggregate_rows(df)
    assert [(c.row, c.before) for c in result.changes] == [(len(df) - 1, "Total")]
    assert result.findings == []


@pytest.mark.parametrize("name", HAJJ)
def test_season_headers_are_hijri_with_matching_gregorian(name):
    df = load(name)
    labels = [parse_year_label(c) for c in df.columns[:-1]]
    assert all(lbl and lbl.hijri and year_label_consistent(lbl) for lbl in labels)


def test_holy_sites_are_asked_and_the_holy_capital_is_makkah():
    hajj = load("hajj_admissions_by_region.csv")
    result = regions.check_regions(hajj, "Region")
    assert {(f.value, f.reason, f.suggestion) for f in result.findings if f.value != "Total"} == {
        ("Mena", "place_in_region", "Makkah"), ("Arafat and Mozdalifah", "place_in_region", "Makkah")}
    moh = load("moh_hospitals_beds_by_branch.csv", header=1)
    changes = {c.before: c.after for c in regions.map_regions(moh, "MoH branches/ Offices")}
    assert changes["The Holy Capital"] == "Makkah" and changes["Eastern"] == "Eastern Province"


def test_thousands_separators_parse():
    moh = load("moh_hospitals_beds_by_branch.csv", header=1)
    assert parse_number(moh.loc[0, "Beds"]) == 8707


def test_covid_season_zeros_are_a_question():
    hajj = load("hajj_admissions_by_region.csv")
    col = next(c for c in hajj.columns if c.startswith("1441H"))
    assert missing_values.ambiguous_zeros(hajj, col) == [0, 1, 2, 3, 4]


def test_srca_file_in_arabic():
    """Saudi Red Crescent: title row above the header, Arabic region names, total row in the 'م' column."""
    df = load("srca_ambulance_points_by_region.csv", header=1)
    assert list(df.columns) == ["م", "المنطقة", "2021", "2022", "2023", "2024", "2025"]
    result = aggregate_rows.check_aggregate_rows(df)
    assert [c.before for c in result.changes] == ["الإجمالي "] and result.findings == []   # 505 … 520 add up
    changes = {c.before: c.after for c in regions.map_regions(df, "المنطقة")}
    assert len(changes) == 13 and changes["عسير "] == "Asir" and changes["مكة المكرمة"] == "Makkah"


def test_srca_profile_flags_only_real_problems():
    from app.modules.data.services.profiling import profile_frame

    df = load("srca_ambulance_points_by_region.csv", header=1)
    counts = {i.type: i.affected_rows for i in profile_frame(df, "ds_srca").issues}
    assert counts == {"aggregate_row": 1, "region_name_variant": 1}   # "عسير " with a trailing space


def test_srca_evacuation_percent_total_does_not_add_up():
    """Calls add up (4,156,210), but the 'accuracy' total 98.59% is neither the mean (96.99%)
    nor the call-weighted mean (97.26%). The total row is still dropped, and the mismatch is reported."""
    df = load("srca_medical_evacuation_centers_2025.csv", header=1)
    result = aggregate_rows.check_aggregate_rows(df)
    assert [c.before for c in result.changes] == ["الإجمالي"]
    assert [f.reason for f in result.findings] == ["total_does_not_match_sum"]


def test_srca_sectors_are_not_regions():
    df = load("srca_medical_evacuation_centers_2025.csv", header=1)
    result = regions.check_regions(df, "المنطقة ")
    assert result.changes == []                      # "الشرقية" here is a sector, not Eastern Province
    assert {f.reason for f in result.findings} == {"sector_not_region"}


def test_mewa_governorate_spellings_unified():
    """MEWA dams file: the same governorates are written differently in 2025 and 2026."""
    from app.modules.data.rules.arabic_normalization import normalize_column

    df = load("mewa_dams_by_governorate_2025_2026.csv")
    fixes = {(c.before, c.after) for c in normalize_column(df, "المحافظة")}
    assert {("احد رفيده", "أحد رفيدة"), ("رجال المع", "رجال ألمع"), ("خميس  مشيط", "خميس مشيط"),
            ("حوطه بنى تميم", "حوطة بني تميم"), ("الزلفى", "الزلفي"), (" يدمة", "يدمة")} <= fixes
    assert ("ضرما", "ضرماء") not in fixes   # a missing letter is not a spelling variant: left for a person


def test_mewa_governorates_in_the_region_column():
    df = load("mewa_dams_by_governorate_2025_2026.csv")
    found = {(f.value, f.reason) for f in regions.check_regions(df, "المنطقة").findings}
    assert {("الطائف", "place_in_region"), ("جدة", "place_in_region"), ("الأفلاج", "unknown_region")} == found


def test_mewa_hafr_al_batin_filed_under_riyadh():
    df = load("mewa_dams_by_governorate_2025_2026.csv")
    conflicts = regions.region_conflicts(df, "المنطقة", "المحافظة")
    assert [(df.at[f.row, "المحافظة"], f.value, f.suggestion) for f in conflicts] == [
        ("حفر الباطن", "الرياض", "Eastern Province")]


def test_tiny_file_gets_insufficient_data_warning():
    from app.modules.data.services.profiling import profile_warnings

    df = load("trainees_q3_2025_tiny.csv")
    assert len(df) == 1 and profile_warnings(df) == ["INSUFFICIENT_DATA"]
