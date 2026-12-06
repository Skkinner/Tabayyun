"""WBS 3.2.1 · every rule checked against Demo A's answer key (er_visits_errors.csv / er_visits_clean.csv)."""
from functools import lru_cache
from pathlib import Path

import pandas as pd

from app.modules.data.rules import aggregate_rows, duplicates, hospitals, missing_values, pii, regions, registry
from app.modules.data.rules.types import apply_changes

DEMO = Path(__file__).resolve().parents[4] / "data" / "demo_a"


def load(name):
    return pd.read_csv(DEMO / name, dtype=str, keep_default_na=False, encoding="utf-8-sig")


@lru_cache(maxsize=1)
def raw():
    df = load("er_visits_raw.csv")
    df.index = range(1, len(df) + 1)   # index = row_id of the answer key
    return df


@lru_cache(maxsize=1)
def errors():
    return load("er_visits_errors.csv")


def expected(error_type):
    e = errors()[errors()["error_type"] == error_type]
    return {int(r): v for r, v in zip(e["row_id"], e["clean_value"])}


def test_total_rows_found_exactly_and_sums_verified():
    result = aggregate_rows.check_aggregate_rows(raw())
    assert sorted(c.row for c in result.changes) == sorted(expected("aggregate_row"))
    assert result.findings == []   # all 10 totals equal the sum of their block


def test_duplicates_found_exactly():
    df = raw().drop(index=list(expected("aggregate_row")))
    dropped = [c.row for c in duplicates.drop_duplicate(df)]
    assert sorted(dropped) == sorted(expected("duplicate"))


def test_every_region_change_is_correct():
    want = expected("region_name_variant")
    changes = {c.row: c.after for c in regions.map_regions(raw(), "region")}
    assert all(changes[r] == v for r, v in want.items())


def test_hospital_changes_are_never_wrong_and_codes_are_asked():
    want = {**expected("hospital_name_variant"), **expected("arabic_normalization")}
    result = hospitals.check_hospitals(raw(), "hospital")
    assert all(want.get(c.row, c.after) == c.after for c in result.changes)
    suggested = [f for f in result.findings if f.row in want]
    assert suggested and all(f.suggestion == want[f.row] for f in suggested)
    assert all(f.value.split(" - ")[0].isupper() for f in result.findings)   # only codes are asked


def test_missing_tokens_and_zero_question():
    e = errors()[errors()["error_type"] == "missing_as_text"]
    tokens = {int(r) for r, v in zip(e["row_id"], e["raw_value"]) if v != "0"}
    zeros = {int(r) for r, v in zip(e["row_id"], e["raw_value"]) if v == "0"}
    nulls = {c.row for col in ("admitted", "staff_on_shift") for c in missing_values.text_to_null(raw(), col)}
    assert tokens <= nulls
    assert zeros <= set(missing_values.ambiguous_zeros(raw(), "staff_on_shift"))   # asked, never changed


def test_pii_columns_and_masking():
    assert pii.pii_columns(raw()) == {"supervisor_name": "name", "supervisor_mobile": "phone"}
    masked = {(c.row, c.column) for c in pii.mask_pii(raw())}
    assert all((r, col) in masked for r, col in zip(errors()["row_id"].astype(int), errors()["column"])
               if col in ("supervisor_name", "supervisor_mobile"))


def test_full_pipeline_gives_3360_rows():
    df = raw()
    # (rule, columns) as the cleaning engine (WBS 3.4.1) will get them from profiling; None = all columns
    plan = [("drop_aggregate_row", None), ("mask_pii", None), ("normalize_digits", None),
            ("convert_hijri", ["visit_date"]), ("text_to_null", ["admitted", "staff_on_shift"]),
            ("map_region", ["region"]), ("map_hospital", ["hospital"]), ("drop_duplicate", None)]
    for rule_id, columns in plan:
        df = apply_changes(df, registry.run_rule(registry.get_rule(rule_id), df, columns))
    assert len(df) == 3360
    clean = load("er_visits_model_ready.csv")
    assert sorted(df["visit_date"].unique()) == sorted(clean["visit_date"].unique())
    assert set(df["region"]) == {"Makkah", "Madinah"}
