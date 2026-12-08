"""WBS 4.6.1 — Automation Agent (files path): generate, one repair, sandbox-backed test endpoint."""

import json
from pathlib import Path

import pytest
from sqlmodel import select

from app.core.llm import complete_structured
from app.modules.wmw import stubs
from app.modules.wmw.agents import scriptgen
from app.modules.wmw.schemas import AutomationTestResult, LogLine, NewWorkflowInput
from app.modules.wmw.services import inputs as inputs_service
from app.modules.wmw.services import sandbox, scripts
from app.modules.wmw.services import workflows as wf
from app.modules.wmw.services.static_checks import check_script

DEMO_B = Path(__file__).resolve().parents[4] / "data" / "demo_b"
needs_docker = pytest.mark.skipif(
    not sandbox.docker_available(), reason="Docker or talia-sandbox image missing"
)


@pytest.fixture(autouse=True)
def _clean():
    stubs._FILES.clear()
    stubs.EVENTS.clear()
    yield
    stubs._FILES.clear()


@pytest.fixture
def demo(session):
    wf.seed_demo(session)
    return wf.get(session, "wf_demo_b")


def result(status: str, *, error: str | None = None, script_id: str = "scr_x") -> AutomationTestResult:
    return AutomationTestResult(
        id=stubs.new_id("run"),
        script_id=script_id,
        status=status,  # type: ignore[arg-type]
        simulated=False,
        logs=[LogLine(at=stubs.now_iso(), level="info", message=f"run {status}")],
        error=error,
        manual_duration_sec=250,
        automated_duration_sec=1.0,
        rows_compared=10,
        mismatches=0 if status == "passed" else 5,
    )


# ------------------------------------------------------------------ agent


def test_generate_v1_from_confirmed_steps(demo):
    prompts: list[str] = []

    def llm(schema, prompt, images=(), **kw):
        assert kw["route"] == "scriptgen" and kw["effort"] == "high" and kw["module"] == "wmw"
        res = complete_structured(schema, prompt, images, **kw)
        prompts.append(prompt.render(**kw["variables"]) + "\n" + kw["user"])
        assert res.origin == "simulated" and res.prompt_version == "wmw/scriptgen.v1"
        return res

    s = scriptgen.generate_script(demo, "opp_wf_demo_b", samples=["INV-1001.pdf"], llm=llm)
    assert s.version == 1 and s.opportunity_id == "opp_wf_demo_b" and s.id.startswith("scr_")
    assert s.outputs == ["/out/invoices.xlsx"]
    assert check_script(s.code) == []
    p = prompts[0]
    assert "{{" not in p and "pdfplumber" in p and "INV-1001.pdf" in p
    assert demo.steps[0].description in p
    assert "subprocess" in p  # named as forbidden
    assert stubs.EVENTS[-1]["agent"] == "automation"


def test_generate_needs_steps(session):
    w = wf.create(
        session,
        NewWorkflowInput(
            name="Empty one", category="data_entry", frequency={"perDay": 1, "workingDaysPerWeek": 5}
        ),
    )
    with pytest.raises(stubs.AppError) as e:
        scriptgen.generate_script(w, "opp_x")
    assert e.value.code == "INSUFFICIENT_DATA"


def test_repair_bumps_version_and_handles_amount_due(demo):
    v1 = scriptgen.generate_script(demo, "opp_wf_demo_b")
    logs = [LogLine(at=stubs.now_iso(), level="info", message="SKIPPED INV-1007.pdf: fields not found")]
    v2 = scriptgen.repair_script(v1, "Only 8 of 10 rows matched", logs, workflow_name=demo.name)
    assert v2.version == 2 and v2.id != v1.id and v2.opportunity_id == v1.opportunity_id
    assert "Amount Due" in v2.code and check_script(v2.code) == []


def test_repair_prompt_carries_error_logs_and_code(demo):
    v1 = scriptgen.generate_script(demo, "opp_wf_demo_b")
    seen = {}

    def llm(schema, prompt, images=(), **kw):
        seen.update(prompt=prompt.render(**kw["variables"]) + "\n" + kw["user"], route=kw["route"])
        return complete_structured(schema, prompt, images, **kw)

    logs = [LogLine(at=stubs.now_iso(), level="warn", message="SKIPPED INV-1007.pdf: fields not found")]
    scriptgen.repair_script(v1, "9 of 10", logs, workflow_name="Invoices", llm=llm)
    assert seen["route"] == "scriptgen_repair"
    assert "SKIPPED INV-1007.pdf" in seen["prompt"] and "9 of 10" in seen["prompt"]
    assert "TOTAL = re.compile" in seen["prompt"] and "{{" not in seen["prompt"]


# ------------------------------------------------------------------ test run with one repair


def test_failed_run_is_repaired_once(session, demo, monkeypatch):
    v1 = scripts.save(session, scriptgen.generate_script(demo, "opp_wf_demo_b"), demo.id)
    outcomes = iter([result("failed", error="Only 8 of 10 rows matched"), result("passed")])
    ran: list[int] = []

    def fake_test(script, *a, **k):
        ran.append(script.version)
        return next(outcomes)

    monkeypatch.setattr(sandbox, "test_script", fake_test)
    res = scripts.run_test(session, v1.id)
    assert ran == [1, 2] and res.status == "passed"
    messages = [line.message for line in res.logs]
    assert any("Run 1 failed: Only 8 of 10" in m for m in messages)
    assert any("Automatic repair: wrote script v2" in m for m in messages)
    assert any("synthetic Demo B invoices" in m for m in messages)
    rows = session.exec(select(scripts.ScriptRow)).all()
    assert len(rows) == 2
    v2_row = next(r for r in rows if r.version == 2)
    assert v2_row.repaired_from == v1.id and v2_row.last_run["status"] == "passed"


def test_no_second_repair(session, demo, monkeypatch):
    v1 = scripts.save(session, scriptgen.generate_script(demo, "opp_wf_demo_b"), demo.id)
    monkeypatch.setattr(sandbox, "test_script", lambda *a, **k: result("failed", error="boom"))
    calls: list[int] = []

    def repair(script, *a, **k):
        calls.append(script.version)
        return scriptgen.repair_script(script, *a, **k)

    res = scripts.run_test(session, v1.id, repair=repair)
    assert calls == [1] and res.status == "failed"
    assert "no further automatic retries" in res.logs[-1].message

    v2 = next(r for r in session.exec(select(scripts.ScriptRow)).all() if r.version == 2)
    again = scripts.run_test(session, v2.id, repair=repair)
    assert calls == [1] and again.status == "failed"  # the repaired script is never repaired again


def test_passing_run_is_not_repaired(session, demo, monkeypatch):
    v1 = scripts.save(session, scriptgen.generate_script(demo, "opp_wf_demo_b"), demo.id)
    monkeypatch.setattr(sandbox, "test_script", lambda *a, **k: result("passed"))
    res = scripts.run_test(session, v1.id, repair=lambda *a, **k: pytest.fail("repaired a passing script"))
    assert res.status == "passed"


def test_manual_time_covers_the_whole_sample_batch(session, demo, monkeypatch):
    """The sandbox times the whole batch, so the manual time must be per item × items.

    Regression: one invoice's manual time (27.5 s) was compared with the script's time for all
    ten, showing the manual time ten times too small in the lab and on the results page.
    """
    v1 = scripts.save(session, scriptgen.generate_script(demo, "opp_wf_demo_b"), demo.id)
    seen: dict[str, float] = {}

    def fake_test(script, *a, manual_duration_sec, **k):
        seen["manual"] = manual_duration_sec
        return result("passed")

    monkeypatch.setattr(sandbox, "test_script", fake_test)
    per_item = scripts.manual_seconds(session, demo.id)
    items = len(scripts.sample_names(session, demo.id))
    scripts.run_test(session, v1.id)
    assert per_item > 0 and items == 10
    assert seen["manual"] == pytest.approx(per_item * items)


def test_manual_time_counts_rows_in_tables_not_files(tmp_path):
    """One CSV with 8 orders is 8 items; a PDF is 1; an Excel sheet counts its data rows."""
    openpyxl = pytest.importorskip("openpyxl")
    rows = "\n".join(f"ORD-{i},Item {i},{i}" for i in range(8))
    (tmp_path / "orders.csv").write_text("order,item,qty\n" + rows + "\n\n", encoding="utf-8")
    (tmp_path / "invoice.pdf").write_bytes(b"%PDF-1.4")
    wb = openpyxl.Workbook()
    wb.active.append(["a", "b"])
    for i in range(3):
        wb.active.append([i, i])
    wb.save(tmp_path / "sheet.xlsx")
    (tmp_path / "broken.csv").write_bytes(b"")
    names = ["orders.csv", "invoice.pdf", "sheet.xlsx", "broken.csv"]
    samples = scripts.Samples(tmp_path, None, None, names, "")
    assert scripts.item_count(samples) == 8 + 1 + 3 + 1


# ------------------------------------------------------------------ sample inputs


def _upload_samples(session, workflow_id: str, files: dict[str, bytes]) -> None:
    meta = inputs_service.UploadMeta.model_validate(
        {
            "modes": ["text"],
            "privacyAcknowledged": True,
            "text": {"description": "Every day I copy the invoice number, date and total into Excel."},
        }
    )
    inputs_service.save_upload(
        session,
        workflow_id,
        meta,
        supporting=[inputs_service.Upload(name=n, data=d) for n, d in files.items()],
    )


def test_uploaded_samples_split_inputs_and_expected(session, demo, tmp_path, monkeypatch):
    monkeypatch.setenv("WMW_STORAGE_DIR", str(tmp_path / "storage"))
    pdf = (DEMO_B / "invoices" / "INV-1001.pdf").read_bytes()
    xlsx = (DEMO_B / "expected.xlsx").read_bytes()
    _upload_samples(session, demo.id, {"INV-1001.pdf": pdf, "Expected output.xlsx": xlsx})

    assert scripts.sample_names(session, demo.id) == ["INV-1001.pdf"]
    s = scripts.samples_for(session, demo.id)
    try:
        assert sorted(p.name for p in s.input_dir.iterdir()) == ["INV-1001.pdf"]
        assert s.expected is not None and s.expected.name == "Expected output.xlsx"
        assert s.expected.read_bytes() == xlsx
    finally:
        s.close()
    assert not s.input_dir.exists()


def test_no_samples_is_missing_target(session):
    w = wf.create(
        session,
        NewWorkflowInput(
            name="No files", category="data_entry", frequency={"perDay": 1, "workingDaysPerWeek": 5}
        ),
    )
    with pytest.raises(stubs.AppError) as e:
        scripts.samples_for(session, w.id)
    assert e.value.code == "MISSING_TARGET"


# ------------------------------------------------------------------ endpoints


def test_endpoints_simulated_without_sandbox(client):
    from app.modules.wmw.tests.test_router import inputs, new_workflow

    wid = new_workflow(client)
    client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid))
    client.post(f"/api/workflows/{wid}/analyze")
    r = client.post(f"/api/workflows/{wid}/script").json()
    assert r["ok"] and r["origin"] == "simulated" and r["data"]["version"] == 1
    t = client.post(f"/api/scripts/{r['data']['id']}/test").json()
    assert t["ok"] and t["origin"] == "simulated"
    missing = client.post("/api/scripts/scr_missing/test").json()
    assert missing["ok"] is False and missing["error"]["code"] == "NOT_FOUND"


@needs_docker
def test_demo_b_end_to_end_in_real_sandbox(client, engine, monkeypatch):
    """Generate → real container run on the 10 invoices → ≥ 9/10 rows (acceptance 4.6.1)."""
    pytest.importorskip("pandas")
    monkeypatch.setenv("WMW_SANDBOX", "auto")
    from sqlmodel import Session

    with Session(engine) as s:
        wf.seed_demo(s)
    script = client.post("/api/workflows/wf_demo_b/script").json()["data"]
    body = client.post(f"/api/scripts/{script['id']}/test").json()
    assert body["ok"] and body["origin"] == "computed", json.dumps(body)[:2000]
    res = body["data"]
    assert res["simulated"] is False and res["status"] == "passed"
    assert res["rowsCompared"] == 10 and res["rowsCompared"] - res["mismatches"] >= 9


@needs_docker
def test_broken_script_repaired_in_real_sandbox(session, demo, monkeypatch):
    """A v1 that crashes in the container is repaired once and the repaired v2 passes."""
    pytest.importorskip("pandas")
    good = scriptgen.generate_script(demo, "opp_wf_demo_b")
    broken = good.model_copy(update={"code": "raise ValueError('cannot read invoice layout')\n"})
    scripts.save(session, broken, demo.id)
    res = scripts.run_test(session, broken.id)
    messages = [line.message for line in res.logs]
    assert any("ValueError: cannot read invoice layout" in m for m in messages), messages
    assert res.status == "passed" and res.rows_compared == 10 and res.mismatches == 0, messages
