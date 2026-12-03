"""WBS 4.5.1 — opportunity advice: numbers from the formula, approach from the agent, cached
until the steps change, not-feasible path, status moves."""

from types import SimpleNamespace

import pytest

from app.core.llm import complete_structured
from app.modules.wmw import stubs
from app.modules.wmw.agents import opportunities as opps
from app.modules.wmw.schemas import WorkflowPatch
from app.modules.wmw.services import workflows as wf

from .test_router import inputs, new_workflow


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


def test_prompt_carries_steps_and_no_numbers_from_model(demo):
    seen: dict = {}

    def llm(schema, prompt, images=(), **kw):
        assert kw["route"] == "opportunities" and kw["module"] == "wmw"
        seen["user"] = kw["user"]
        res = complete_structured(schema, prompt, images, **kw)
        assert res.prompt_version == "wmw/opportunities.v1"
        return res

    advice, origin = opps.advise(demo, 25, llm=llm)
    assert origin == "simulated" and advice.feasibility == "high" and advice.reduction_pct == 90
    assert "Seconds per run: 25" in seen["user"] and "id=step-1" in seen["user"]
    assert set(advice.step_ids) <= {s.id for s in demo.steps}


def test_unknown_step_ids_fall_back_to_all_and_not_feasible_zeroes_reduction(demo):
    out = opps.OpportunityAdvice(
        title="Negotiate",
        feasibility="not_feasible",
        reduction_pct=60,
        step_ids=["nope"],
        reason="Judgement.",
    )
    advice, origin = opps.advise(demo, 25, llm=lambda *a, **k: SimpleNamespace(output=out, origin="ai"))
    assert origin == "ai" and advice.reduction_pct == 0
    assert advice.step_ids == [s.id for s in demo.steps]


def test_advice_is_cached_until_steps_change(session, demo):
    calls = []

    def llm(schema, prompt, images=(), **kw):
        calls.append(1)
        return complete_structured(schema, prompt, images, **kw)

    opps.cached_advice(session, demo, 25, llm=llm)
    opps.cached_advice(session, demo, 25, llm=llm)
    assert len(calls) == 1
    steps = [
        s.model_copy(update={"description": s.description + "!"}) if s.order == 1 else s for s in demo.steps
    ]
    wf.patch(session, demo.id, WorkflowPatch(steps=steps))
    opps.cached_advice(session, wf.get(session, demo.id), 25, llm=llm)
    assert len(calls) == 2


def _analysed(client) -> str:
    wid = new_workflow(client)
    client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid))
    client.post(f"/api/workflows/{wid}/analyze")
    return wid


def test_endpoint_formula_and_status(client):
    wid = _analysed(client)
    r = client.get(f"/api/workflows/{wid}/opportunities").json()
    opp = r["data"][0]
    assert r["origin"] == "simulated"
    assert opp["feasibility"] == "high" and opp["reductionPct"] == 90 and opp["isEstimate"] is True
    manual = opp["secondsPerTransaction"] * 120 * 5 / 3600
    assert opp["weeklyManualHours"] == round(manual, 2)
    assert opp["weeklySavingsHours"] == round(manual * 0.9, 2)
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "automation_proposed"

    opp50 = client.get(f"/api/workflows/{wid}/opportunities?reduction_pct=50").json()["data"][0]
    assert opp50["reductionPct"] == 50 and opp50["weeklySavingsHours"] == round(manual * 0.5, 2)
    bad = client.get(f"/api/workflows/{wid}/opportunities?reduction_pct=150")
    assert bad.json()["error"]["code"] == "VALIDATION"


def test_small_savings_are_not_feasible(client):
    wid = _analysed(client)
    client.patch(f"/api/workflows/{wid}", json={"frequency": {"perDay": 1, "workingDaysPerWeek": 1}})
    opp = client.get(f"/api/workflows/{wid}/opportunities").json()["data"][0]
    assert opp["feasibility"] == "not_feasible"
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "not_feasible"

    # More volume later: the workflow becomes a proposal again.
    client.patch(f"/api/workflows/{wid}", json={"frequency": {"perDay": 120, "workingDaysPerWeek": 5}})
    opp = client.get(f"/api/workflows/{wid}/opportunities").json()["data"][0]
    assert opp["feasibility"] == "high"
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "automation_proposed"


def test_needs_steps(client):
    wid = new_workflow(client)
    assert client.get(f"/api/workflows/{wid}/opportunities").json()["error"]["code"] == "INSUFFICIENT_DATA"
