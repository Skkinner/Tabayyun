import json
from pathlib import Path

import pytest

from app.modules.discovery.agents import report as report_agent
from app.modules.discovery.services import grounding

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
PAIRS = [
    ("report.en.json", "report_evidence.demo_a.en.json"),
    ("report.ar.json", "report_evidence.demo_a.ar.json"),
    ("report.demo_c.en.json", "report_evidence.demo_c.en.json"),
    ("report.demo_c.ar.json", "report_evidence.demo_c.ar.json"),
]


def load(name):
    with open(FIXTURES / name, encoding="utf-8") as file:
        return json.load(file)


def item(item_id, value, label="Label", source="Source"):
    return {"id": item_id, "kind": "data", "label": label, "value": value, "source": source}


def section(body, refs, key="executive_summary"):
    return {"key": key, "title": "T", "body": body, "evidenceRefs": refs}


def test_numbers_are_read_in_every_common_form():
    assert grounding.numbers_in("10,579 rows") == ["10579"]
    assert grounding.numbers_in("MAE 21.15 and 21.150") == ["21.15", "21.15"]
    assert grounding.numbers_in("قبل ١٤ يومًا و٢٢٫٥٪") == ["14", "22.5"]
    assert grounding.numbers_in("2024-01-09") == ["2024", "1", "9"]
    assert grounding.numbers_in("-5.93 and 0.0%") == ["5.93", "0"]
    assert grounding.numbers_in("no numbers here") == []


@pytest.mark.parametrize("report_name,evidence_name", PAIRS)
def test_recorded_reports_are_fully_grounded(report_name, evidence_name):
    report = load(report_name)
    evidence = load(evidence_name)
    result = report_agent.check_grounding(report, evidence)
    assert result["passed"] is True
    assert result["numbersChecked"] > 20
    assert result["groundedCount"] == result["numbersChecked"]
    assert [part["key"] for part in report["sections"]] == report_agent.SECTION_KEYS


def test_both_languages_are_recorded_for_both_demos():
    assert load("report.en.json")["locale"] == "en"
    assert load("report.ar.json")["locale"] == "ar"
    assert load("report.demo_c.en.json")["locale"] == "en"
    assert load("report.demo_c.ar.json")["locale"] == "ar"
    arabic = load("report.ar.json")["sections"][0]
    assert arabic["title"] == "الملخص التنفيذي"


def test_an_injected_number_is_caught():
    report = load("report.en.json")
    evidence = load("report_evidence.demo_a.en.json")
    report["sections"][0]["body"] += "\nThe model will cut overcrowded shifts by 37%."
    result = report_agent.check_grounding(report, evidence)
    assert result["passed"] is False
    assert result["ungrounded"] == ["37"]


def test_an_injected_arabic_number_is_caught():
    report = load("report.ar.json")
    evidence = load("report_evidence.demo_a.ar.json")
    report["sections"][7]["body"] += "\nسيخفض النموذج الازدحام بنسبة ٤٣٪."
    result = report_agent.check_grounding(report, evidence)
    assert result["passed"] is False
    assert result["ungrounded"] == ["43"]


def test_a_rounded_number_is_not_accepted():
    items = [item("model.xgboost.mae", "MAE 21.37")]
    result = grounding.check_grounding([section("MAE about 21.4", ["model.xgboost.mae"])], items)
    assert result["ungrounded"] == ["21.4"]


def test_evidence_ids_inside_the_text_are_not_counted_as_numbers():
    items = [item("limitation.3", "No staffing rules yet.")]
    result = grounding.check_grounding([section("- limitation.3: Limitation", ["limitation.3"])], items)
    assert result["passed"] is True
    assert result["numbersChecked"] == 0


def test_unknown_evidence_ids_fail_the_check():
    items = [item("data.rows", "10,579")]
    result = grounding.check_grounding([section("10,579 rows", ["data.rows", "data.invented"])], items)
    assert result["passed"] is False
    assert result["unknownRefs"] == ["data.invented"]


def test_a_section_without_evidence_fails_the_check():
    items = [item("data.rows", "10,579")]
    result = grounding.check_grounding([section("Plain words only.", [], key="risks")], items)
    assert result["passed"] is False
    assert result["sectionsWithoutEvidence"] == ["risks"]


def test_numbers_from_sources_and_labels_are_allowed():
    items = [item("governance.1", "Personal data must stay in the Kingdom.", source="NDMO.pdf, page 12")]
    body = "NDMO.pdf, page 12: personal data must stay in the Kingdom."
    result = grounding.check_grounding([section(body, ["governance.1"], key="context")], items)
    assert result["passed"] is True
