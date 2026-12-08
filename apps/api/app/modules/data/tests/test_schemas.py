"""WBS 3.1.2 · the JSON fixtures validate against the data Pydantic models."""
import json
from pathlib import Path

from app.modules.data.schemas import CleaningResult, Dataset, IntegrationResult, QualityReport

FIX = Path(__file__).resolve().parents[1] / "fixtures"


def load(name):
    return json.loads((FIX / f"{name}.json").read_text(encoding="utf-8"))


def test_datasets_fixture():
    items = [Dataset.model_validate(d) for d in load("datasets.demo_a")]
    assert len(items) == 5 and [d.upload_status for d in items].count("failed") == 1


def test_quality_fixture_covers_all_issue_types():
    q = QualityReport.model_validate(load("quality.demo_a"))
    assert {i.type for i in q.issues} >= {"mixed_calendar", "arabic_indic_digits", "region_name_variant",
                                          "hospital_name_variant", "arabic_normalization", "aggregate_row",
                                          "missing_as_text", "pii"}


def test_cleaning_fixture_has_the_engine_operations_2_ambiguous():
    c = CleaningResult.model_validate(load("cleaning.demo_a"))
    assert len(c.operations) == 10 and sum(op.kind == "ambiguous" for op in c.operations) == 2
    assert all(op.decision == "pending" for op in c.operations)
    assert all(op.question for op in c.operations if op.kind == "ambiguous")


def test_integration_fixture_is_the_matching_service_output():
    r = IntegrationResult.model_validate(load("integration.demo_a"))
    assert len(r.matches) == 86 and sum(m.status == "needs_review" for m in r.matches) == 16
    assert all(row["supervisor_name"] == "[MASKED]" for row in r.merged_preview)


def test_camel_case_on_the_wire():
    d = Dataset.model_validate(load("datasets.demo_a")[0]).model_dump(by_alias=True)
    assert "projectId" in d and "rowCount" in d and "schema" in d
