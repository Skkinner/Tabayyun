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
