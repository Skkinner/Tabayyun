"""Schema checks and the HTML report (WBS 3.2.2)."""
from __future__ import annotations

import pandas as pd
import pytest

from app.modules.data.services import cleaning, profiling, report_html, validation

RAW = profiling.DATASET_FILES["ds_er_visits"]


@pytest.fixture(scope="module")
def raw():
    return profiling.read_table(RAW)


@pytest.fixture(scope="module")
def schema(raw):
    return validation.infer_schema(raw)


def checks_of(schema, column):
    return [c.name for c in next(s for s in schema if s.column == column).checks]


# ------------------------------------------------------------------ schema

def test_schema_follows_column_types(schema):
    assert "is_iso_date" in checks_of(schema, "visit_date")
    assert "is_official_region" in checks_of(schema, "region")
    assert "is_hospital_id" in checks_of(schema, "hospital")
    assert {"is_number", "not_negative"} <= set(checks_of(schema, "er_visits"))
    assert "is_masked" in checks_of(schema, "supervisor_name")
    assert "is_masked" in checks_of(schema, "supervisor_mobile")
    assert all("no_missing_token" in s for s in ([c.name for c in x.checks] for x in schema))


def test_raw_file_fails_where_the_answer_key_says(raw, schema):
    report = validation.validate(raw, schema, engine="pandas")
    failed = {(r.column, r.check) for r in report.results}
    assert ("visit_date", "is_iso_date") in failed
    assert ("region", "is_official_region") in failed
    assert ("hospital", "is_hospital_id") in failed
    assert ("er_visits", "is_number") in failed            # '1,243' and Arabic-Indic digits
    assert ("staff_on_shift", "no_missing_token") in failed
    assert not report.passed


def test_cleaned_file_passes_every_check(planned_all_approved, schema):
    report = validation.validate(cleaning.cleaned_frame(planned_all_approved), schema, engine="pandas")
    assert report.passed, [(r.column, r.check, r.examples) for r in report.results]


def test_personal_data_never_appears_in_examples(raw, schema):
    report = validation.validate(raw, schema, engine="pandas")
    for r in report.results:
        if r.check == "is_masked":
            assert r.examples == ["•••"]


def test_small_table_checks():
    df = pd.DataFrame({"visits": ["10", "-3", "1,200", "", "-"], "day": ["2024-06-15", "2024-02-31", "", "x", ""]})
    schema = [validation.ColumnSchema("visits", "number",
                                      [validation.NO_MISSING_TOKEN, validation.IS_NUMBER, validation.NOT_NEGATIVE]),
              validation.ColumnSchema("day", "date", [validation.IS_ISO_DATE])]
    got = {(r.column, r.check): r.failures for r in validation.validate(df, schema, engine="pandas").results}
    assert got == {("visits", "no_missing_token"): 1, ("visits", "is_number"): 2,
                   ("visits", "not_negative"): 1, ("day", "is_iso_date"): 2}


def test_unique_ignores_blanks():
    s = pd.Series(["a", "b", "a", "", ""])
    assert list(validation.UNIQUE.fn(s)) == [False, True, False, True, True]


def test_validate_does_not_modify_input(raw, schema):
    before = raw.copy()
    validation.validate(raw, schema)
    pd.testing.assert_frame_equal(raw, before)


def test_pandera_gives_the_same_failures(raw, schema):
    pytest.importorskip("pandera")
    a = validation.validate(raw, schema, engine="pandas")
    b = validation.validate(raw, schema, engine="pandera")
    assert b.engine == "pandera"
    assert [(r.column, r.check, r.failures) for r in a.results] == [(r.column, r.check, r.failures) for r in b.results]


def test_to_dict_shape(raw, schema):
    d = validation.validate(raw, schema).to_dict()
    assert set(d) == {"engine", "passed", "failedCells", "columns", "results"}
    assert d["failedCells"] == sum(r["failures"] for r in d["results"])


# ------------------------------------------------------------------ HTML report

def test_html_report_is_one_self_contained_file(raw):
    text = report_html.build_html(raw, "ds_er_visits", "er_visits_raw.csv")
    assert text.startswith("<!DOCTYPE html>") and 'dir="rtl"' in text
    assert "<script" not in text and "http" not in text.split("<body>")[0]
    for needle in ("91.0", "mixed_calendar", "is_iso_date", "الأبعاد", "Missing values"):
        assert needle in text


def test_html_report_hides_personal_data(raw):
    text = report_html.build_html(raw, "ds_er_visits")
    names = [v for v in raw["supervisor_name"] if v and v.strip()][:20]
    assert not any(n in text for n in names)


def test_dataset_report_falls_back_without_ydata():
    text, engine = report_html.dataset_report("ds_er_visits", engine="ydata")
    assert engine in ("ydata", "talia") and text.lstrip().lower().startswith("<!doctype html>")


# ------------------------------------------------------------------ shared fixture

@pytest.fixture(scope="module")
def planned_all_approved(raw):
    session = cleaning.plan_frame(raw, "ds_er_visits")
    for step in session.steps:
        step.decision = "approved"
    return session


# ------------------------------------------------------------------ endpoints (3.2.2 + 3.3.2)

@pytest.fixture(scope="module")
def client():
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from app.modules.data.router import router

    app = fastapi.FastAPI()
    app.include_router(router, prefix="/api")
    return TestClient(app)


def test_eda_endpoint(client):
    body = client.get("/api/datasets/ds_er_visits/quality/eda").json()
    assert body["ok"] and body["origin"] == "computed"
    assert set(body["data"]) == {"missingByColumn", "numbers", "categories"}
    assert "supervisor_name" not in body["data"]["categories"]


def test_schema_endpoint(client):
    body = client.get("/api/datasets/ds_er_visits/quality/schema").json()
    assert body["ok"] and body["data"]["passed"] is False


def test_report_endpoint_downloads_html(client):
    r = client.get("/api/datasets/ds_er_visits/quality/report")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    assert "attachment" in r.headers["content-disposition"]


def test_unknown_dataset_is_404(client):
    for path in ("eda", "schema", "report"):
        r = client.get(f"/api/datasets/nope/quality/{path}")
        assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
