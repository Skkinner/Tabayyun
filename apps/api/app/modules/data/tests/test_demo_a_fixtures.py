"""WBS 3.1.1 · fixture checks: Demo A raw and clean versions align row by row."""
from pathlib import Path

import pandas as pd

DEMO = Path(__file__).resolve().parents[4] / "data" / "demo_a"


def load(name):
    return pd.read_csv(DEMO / name, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def test_raw_shape():
    assert load("er_visits_raw.csv").shape == (3412, 9)


def test_raw_and_clean_align_row_by_row():
    raw, clean = load("er_visits_raw.csv"), load("er_visits_clean.csv")
    assert len(raw) == len(clean)
    assert clean["row_id"].astype(int).tolist() == list(range(1, len(raw) + 1))


def test_expected_actions():
    counts = load("er_visits_clean.csv")["expected_action"].value_counts().to_dict()
    assert counts == {"keep": 3360, "drop_duplicate": 42, "drop_aggregate": 10}


def test_all_issue_types_are_injected():
    expected = {"mixed_calendar", "arabic_indic_digits", "region_name_variant", "arabic_normalization",
                "aggregate_row", "missing_as_text", "hospital_name_variant", "pii", "duplicate", "type_mismatch"}
    assert expected <= set(load("er_visits_errors.csv")["error_type"])


def test_error_log_matches_raw_cells():
    raw, errors = load("er_visits_raw.csv"), load("er_visits_errors.csv")
    for _, e in errors[errors["column"] != "*"].sample(200, random_state=0).iterrows():
        assert raw.iloc[int(e.row_id) - 1][e.column] == e.raw_value


def test_duplicates_match_their_original():
    raw, clean = load("er_visits_raw.csv"), load("er_visits_clean.csv")
    for i in clean.index[clean["expected_action"] == "drop_duplicate"]:
        assert raw.iloc[i].tolist() == raw.iloc[i - 1].tolist()


def test_model_ready_file_for_member_2():
    ready = load("er_visits_model_ready.csv")
    assert len(ready) == 3360 and (ready["supervisor_mobile"] == "[MASKED]").all()
    assert pd.to_datetime(ready["visit_date"], format="%Y-%m-%d").notna().all()


def test_reference_files():
    assert len(load("hospital_directory.csv")) == 46
    assert load("hajj_stats.csv")["hijri_year"].tolist() == ["1441", "1442", "1443", "1444", "1445"]
