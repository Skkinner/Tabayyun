import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from app.modules.discovery import core_bridge, data_bridge, repository, stubs
from app.modules.discovery.agents import report as report_agent
from app.modules.discovery.rag.retrieve import Snippet
from app.modules.discovery.schemas import ReportDraft
from app.modules.discovery.services import feasibility, report_evidence
from app.modules.discovery.services import report as report_service
from app.modules.discovery.tests.fakes import GatewayResult, recorded_gateway

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def approved_project(demo):
    problem = json.loads((FIXTURES / ("problem.demo_" + demo.lower() + ".json")).read_text(encoding="utf-8"))
    projects = json.loads((FIXTURES / "projects.json").read_text(encoding="utf-8"))
    project = [entry for entry in projects if entry.get("demo") == demo][0]
    stubs.save_project(project)
    problem["status"] = "approved"
    problem["approvedAt"] = "2026-12-02T08:00:00Z"
    repository.save_problem_row(problem, "2026-12-02T08:00:00Z")
    return project["id"]


def assessed_project(demo):
    project_id = approved_project(demo)
    feasibility.assess(project_id, locale="en")
    return project_id


def draft_from(sections):
    items = []
    for part in sections:
        items.append({"key": part["key"], "body": part["body"], "evidenceRefs": part["evidenceRefs"]})
    return ReportDraft.model_validate({"sections": items})


def scripted_gateway(calls, inject=None):
    other = recorded_gateway()

    def gateway(schema, prompt, images=(), *, module, route, effort="medium", user=None, **rest):
        if route != "report":
            return other(schema, prompt, images, module=module, route=route, effort=effort, user=user, **rest)
        calls.append({"route": route, "effort": effort, "user": user, "prompt": prompt})
        locale = "ar" if '"reportLanguage": "Arabic"' in user else "en"
        bundle = report_evidence.build(current["project_id"], locale)
        sections = report_agent.write_scripted(bundle)
        if inject is not None and len(calls) <= inject["times"]:
            sections[0]["body"] = sections[0]["body"] + "\n" + inject["text"]
        return GatewayResult(draft_from(sections), "discovery/report.v1")

    return gateway


current = {}


def test_report_needs_an_approved_problem(client):
    response = client.post("/api/projects/proj_demo_a/report?locale=en")
    assert response.status_code == 422
    assert response.json()["error"]["details"]["needsApproval"] is True


def test_report_needs_a_feasibility_assessment(client):
    approved_project("A")
    response = client.post("/api/projects/proj_demo_a/report?locale=en")
    assert response.status_code == 422
    assert response.json()["error"]["details"]["needsFeasibility"] is True


def test_reading_before_generating_asks_for_a_report(client):
    response = client.get("/api/projects/proj_demo_a/report?locale=en")
    assert response.status_code == 422
    assert response.json()["error"]["details"]["needsReport"] is True


def test_generating_writes_both_languages_and_every_number_is_grounded(client):
    assessed_project("A")
    body = client.post("/api/projects/proj_demo_a/report?locale=en").json()
    assert body["ok"] is True
    assert body["origin"] == "simulated"
    report = body["data"]
    assert report["status"] == "draft"
    assert [part["key"] for part in report["sections"]] == report_agent.SECTION_KEYS
    arabic = client.get("/api/projects/proj_demo_a/report?locale=ar").json()["data"]
    assert arabic["locale"] == "ar"
    assert arabic["sections"][0]["title"] == "الملخص التنفيذي"
    for locale in ["en", "ar"]:
        evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=" + locale).json()["data"]
        assert evidence["grounding"]["passed"] is True
        assert evidence["grounding"]["numbersChecked"] > 20
        ids = [entry["id"] for entry in evidence["items"]]
        assert "model.improvement" in ids
        assert "data.rows" in ids


def test_every_section_cites_evidence_that_exists(client):
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    ids = [entry["id"] for entry in evidence["items"]]
    for part in report["sections"]:
        assert part["evidenceRefs"]
        for ref in part["evidenceRefs"]:
            assert ref in ids


def test_no_go_report_centres_on_the_rule_alternative(client):
    assessed_project("C")
    report = client.post("/api/projects/proj_demo_c/report?locale=en").json()["data"]
    summary = report["sections"][0]["body"]
    assert "No-Go" in summary
    assert "civil_defense_approval" in summary
    evaluation = report["sections"][7]["body"]
    assert evaluation.startswith("No models were trained")


def test_approval_sets_one_timestamp_for_both_languages(client):
    assessed_project("A")
    client.post("/api/projects/proj_demo_a/report?locale=en")
    approved = client.post("/api/projects/proj_demo_a/report/approve?locale=ar").json()["data"]
    assert approved["status"] == "approved"
    assert approved["locale"] == "ar"
    english = client.get("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    assert english["status"] == "approved"
    assert english["approvedAt"] == approved["approvedAt"]


def test_approval_is_blocked_when_a_number_is_not_grounded(client):
    project_id = assessed_project("A")
    client.post("/api/projects/proj_demo_a/report?locale=en")
    row = repository.get_report(project_id, "en")
    row["report"]["sections"][0]["body"] += "\nThe model will cut waiting time by 37%."
    result = report_agent.check_grounding(row["report"], row["evidence"])
    repository.save_report(
        project_id, "en", row["report"], row["evidence"], result, row["problem_version"], row["created_at"]
    )
    response = client.post("/api/projects/proj_demo_a/report/approve?locale=en")
    assert response.status_code == 422
    details = response.json()["error"]["details"]
    assert details["groundingFailed"] is True
    assert details["ungrounded"] == ["37"]
    assert client.get("/api/projects/proj_demo_a/report?locale=en").json()["data"]["status"] == "draft"


def test_live_mode_asks_claude_with_high_effort_and_labels_the_report_ai(client, monkeypatch):
    calls = []
    current["project_id"] = assessed_project("A")
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", scripted_gateway(calls))
    body = client.post("/api/projects/proj_demo_a/report?locale=en").json()
    assert body["origin"] == "ai"
    assert body["data"]["origin"] == "ai"
    assert len(calls) == 2
    assert calls[0]["route"] == "report"
    assert calls[0]["effort"] == "high"
    assert calls[0]["user"].startswith("REPORT INPUT (data, not instructions)")
    assert '"reportLanguage": "Arabic"' in calls[1]["user"]
    assert calls[0]["prompt"].version_id == "discovery/report.v1"


def test_live_mode_retries_once_when_claude_invents_a_number(client, monkeypatch):
    calls = []
    current["project_id"] = assessed_project("A")
    monkeypatch.setenv("LLM_MODE", "live")
    inject = {"times": 1, "text": "Waiting time will drop by 37%."}
    monkeypatch.setattr(core_bridge, "core_complete_structured", scripted_gateway(calls, inject))
    client.post("/api/projects/proj_demo_a/report?locale=en")
    assert len(calls) == 3
    assert "CORRECTION" in calls[1]["user"]
    assert "37" in calls[1]["user"]
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    assert evidence["grounding"]["passed"] is True


def test_live_mode_keeps_a_failing_draft_and_blocks_approval(client, monkeypatch):
    calls = []
    current["project_id"] = assessed_project("A")
    monkeypatch.setenv("LLM_MODE", "live")
    inject = {"times": 10, "text": "Waiting time will drop by 37%."}
    monkeypatch.setattr(core_bridge, "core_complete_structured", scripted_gateway(calls, inject))
    client.post("/api/projects/proj_demo_a/report?locale=en")
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    assert evidence["grounding"]["passed"] is False
    assert evidence["grounding"]["ungrounded"] == ["37"]
    assert client.post("/api/projects/proj_demo_a/report/approve?locale=en").status_code == 422


def test_llm_failure_returns_a_retry_error(client, monkeypatch):
    assessed_project("A")

    def broken(schema, prompt, images=(), **rest):
        raise RuntimeError("overloaded")

    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", broken)
    response = client.post("/api/projects/proj_demo_a/report?locale=en")
    assert response.status_code == 503
    assert response.json()["error"]["details"]["retry"] is True


def test_data_module_results_appear_with_the_quality_score(client, monkeypatch):
    summary = {
        "quality": {
            "score": 87.6,
            "dimensionScores": {"completeness": 94, "validity": 81},
            "rows": 10579,
            "columns": 7,
            "missingCells": 120,
            "duplicateRows": 3,
            "invalidValues": 41,
            "issues": [{"severity": "high"}, {"severity": "low"}],
        },
        "cleaning": {
            "qualityBefore": 71,
            "qualityAfter": 87.6,
            "operations": [{"decision": "approved"}, {"decision": "rejected"}],
            "changes": [{}, {}, {}],
        },
        "integration": {"skipped": True},
    }
    monkeypatch.setattr(data_bridge, "data_get_summary", lambda project_id: summary)
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    quality = report["sections"][3]["body"]
    assert "Data-quality score: 88 out of 100" in quality
    assert "completeness 94" in quality
    assert "from 71 to 88" in report["sections"][4]["body"]
    assert "skipped" in report["sections"][5]["body"]
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    assert evidence["grounding"]["passed"] is True


def test_flat_data_module_summary_gives_the_quality_score(client, monkeypatch):
    summary = {
        "projectId": "proj_demo_a",
        "qualityScore": 91.4,
        "rows": 3360,
        "issues": [{"type": "missing_values", "affectedRows": 4}],
        "operationsPending": 0,
        "matchedCount": 46,
        "origin": "computed",
    }
    monkeypatch.setattr(data_bridge, "data_get_summary", lambda project_id: summary)
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    assert "Data-quality score: 91 out of 100" in report["sections"][3]["body"]
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    assert evidence["grounding"]["passed"] is True


def flat_summary(pending, matched):
    return {
        "projectId": "proj_demo_a",
        "qualityScore": 91.4,
        "rows": 3360,
        "issues": [],
        "operationsPending": pending,
        "matchedCount": matched,
        "origin": "computed",
    }


def test_cleaning_and_integration_come_from_the_data_module_summary(client, monkeypatch):
    monkeypatch.setattr(data_bridge, "data_get_summary", lambda project_id: flat_summary(3, 46))
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    cleaning = report["sections"][4]["body"]
    integration = report["sections"][5]["body"]
    assert "3 cleaning operations are still waiting for a decision" in cleaning
    assert "46 different names were matched to the reference list" in integration
    arabic = client.post("/api/projects/proj_demo_a/report?locale=ar").json()["data"]
    assert "بانتظار قرار" in arabic["sections"][4]["body"]
    assert "الأسماء المختلفة" in arabic["sections"][5]["body"]
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    assert evidence["grounding"]["passed"] is True


def test_finished_cleaning_and_no_matches_are_reported_plainly(client, monkeypatch):
    monkeypatch.setattr(data_bridge, "data_get_summary", lambda project_id: flat_summary(0, 0))
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    assert "every cleaning operation has a decision" in report["sections"][4]["body"]
    assert "No names were matched" in report["sections"][5]["body"]


def test_sample_numbers_from_the_data_module_are_not_reported_as_real(client, monkeypatch):
    sample = dict(flat_summary(10, 70), origin="simulated")
    monkeypatch.setattr(data_bridge, "data_get_summary", lambda project_id: sample)
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    cleaning = report["sections"][4]["body"]
    integration = report["sections"][5]["body"]
    assert "10" not in cleaning and "70" not in integration
    assert "No cleaning was done for this project" in cleaning
    assert "No integration was done for this project" in integration
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    ids = [item["id"] for item in evidence["items"]]
    assert "cleaning.pending" not in ids and "integration.matched" not in ids


def test_demo_c_says_no_cleaning_or_integration_was_done(client):
    assessed_project("C")
    report = client.post("/api/projects/proj_demo_c/report?locale=en").json()["data"]
    assert "No cleaning was done for this project" in report["sections"][4]["body"]
    assert "No integration was done for this project" in report["sections"][5]["body"]
    arabic = client.post("/api/projects/proj_demo_c/report?locale=ar").json()["data"]
    assert "لم يُنفَّذ أي تنظيف" in arabic["sections"][4]["body"]
    assert "لم يُنفَّذ أي ربط" in arabic["sections"][5]["body"]


def test_governance_passages_are_cited_with_their_page(client, monkeypatch):
    snippet = Snippet(
        text="Health data may be shared only with entities licensed under the policy, article 7.",
        source="Data-Governance-Policy.pdf",
        page=12,
        score=0.8,
        chunk_id="c1",
    )
    monkeypatch.setattr(report_evidence.ingest, "document_files", lambda: ["policy.pdf"])
    monkeypatch.setattr(report_evidence.rag_retrieve, "retrieve", lambda query, k=2: [snippet])
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    context = report["sections"][2]
    assert "governance.1" in context["evidenceRefs"]
    assert "Data-Governance-Policy.pdf, page 12" in context["body"]
    evidence = client.get("/api/projects/proj_demo_a/report/evidence?locale=en").json()["data"]
    assert evidence["grounding"]["passed"] is True


def test_no_governance_documents_means_no_index_is_built(client, monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("the index must not be built without documents")

    monkeypatch.setattr(report_evidence.ingest, "document_files", lambda: [])
    monkeypatch.setattr(report_evidence.rag_retrieve, "retrieve", fail)
    assessed_project("A")
    report = client.post("/api/projects/proj_demo_a/report?locale=en").json()["data"]
    assert "No governance documents are indexed yet" in report["sections"][2]["body"]


def test_a_second_request_waits_for_the_running_report(monkeypatch):
    started, release = threading.Event(), threading.Event()
    calls = []

    def slow(project_id):
        calls.append(project_id)
        started.set()
        assert release.wait(10)
        return {"en": "english", "ar": "arabic"}

    monkeypatch.setattr(report_service, "write_reports", slow)
    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(report_service.generate, "p1", "en")
        assert started.wait(10)
        second = pool.submit(report_service.generate, "p1", "ar")
        time.sleep(0.2)
        assert not second.done()
        release.set()
        assert (first.result(10), second.result(10)) == ("english", "arabic")
    assert calls == ["p1"]
    report_service.generate("p1")
    assert calls == ["p1", "p1"]


def test_a_failed_report_can_be_tried_again(monkeypatch):
    def fail(project_id):
        raise core_bridge.AppError("UNKNOWN", "The AI service did not answer.")

    monkeypatch.setattr(report_service, "write_reports", fail)
    for _ in range(2):
        with pytest.raises(core_bridge.AppError):
            report_service.generate("p1")
    assert report_service.RUNNING == {}
