import json
from pathlib import Path

from app.modules.discovery import core_bridge, stubs
from app.modules.discovery.agents import scripted
from app.modules.discovery.tests.fakes import recorded_gateway

RECORDED = Path(__file__).resolve().parent.parent / "fixtures" / "llm" / "interview.json"
DEMO_A = {
    "id": "proj_demo_a",
    "name": "Hajj ER staffing 1446",
    "organization": "Makkah Health Cluster",
    "industry": "healthcare",
    "initialProblem": "We want a dashboard to manage emergency departments during Hajj.",
    "desiredOutcome": "Fewer overcrowded emergency departments during the Hajj season.",
    "demo": "A",
}


def send(client, action, text="", locale="en", project=None, project_id="proj_demo_a"):
    body = {"action": action, "text": text, "locale": locale}
    if project is not None:
        body["project"] = project
    return client.post("/api/projects/" + project_id + "/interview/messages", json=body)


def demo_answers(demo, locale):
    answers = []
    for question in scripted.load_script()["questions"]:
        answers.append(question["suggestions"][demo][locale][0])
    return answers


def recorded_answers():
    with open(RECORDED, encoding="utf-8") as file:
        return json.load(file)["answers"]


def test_start_returns_first_question_with_suggestions(client):
    response = send(client, "start", project=DEMO_A)
    body = response.json()
    assert response.status_code == 200
    assert body["ok"] is True
    assert body["origin"] == "simulated"
    assert body["requestId"].startswith("req_")
    reply = body["data"]["reply"]
    assert reply["role"] == "agent"
    assert reply["kind"] == "question"
    assert len(reply["suggestedAnswers"]) == 1
    assert body["data"]["progress"]["filled"] == 0


def test_start_twice_does_not_duplicate(client):
    send(client, "start", project=DEMO_A)
    send(client, "start", project=DEMO_A)
    state = client.get("/api/projects/proj_demo_a/interview").json()["data"]
    assert len(state["messages"]) == 1


def test_demo_a_reaches_the_real_need_in_eight_turns(client):
    send(client, "start", project=DEMO_A)
    data = None
    for answer in demo_answers("A", "en"):
        data = send(client, "answer", answer).json()["data"]
    assert data["finished"] is True
    assert data["reply"]["kind"] == "summary"
    assert data["progress"]["userTurns"] <= 8
    problem = data["problem"]
    assert "ER visits per hospital per shift" in problem["targetVariable"]
    assert problem["potentialAiTask"] == "forecasting"
    assert problem["missingInformation"] == []
    assert problem["summary"] != ""


def test_every_extracted_field_comes_from_the_user(client):
    send(client, "start", project=DEMO_A)
    answers = demo_answers("A", "en")
    data = None
    for answer in answers:
        data = send(client, "answer", answer).json()["data"]
    all_text = " ".join(answers)
    problem = data["problem"]
    for name in [
        "businessObjective",
        "decisionMaker",
        "decisionToImprove",
        "currentProcess",
        "decisionFrequency",
        "targetVariable",
        "businessImpact",
    ]:
        assert problem[name] in all_text
    for name in ["constraints", "successCriteria", "painPoints", "stakeholders"]:
        for item in problem[name]:
            assert item in all_text


def test_arabic_interview_replies_in_arabic(client):
    send(client, "start", locale="ar", project=DEMO_A)
    data = None
    for answer in demo_answers("A", "ar"):
        data = send(client, "answer", answer, locale="ar").json()["data"]
    assert data["finished"] is True
    assert "شكرًا" in data["reply"]["text"]
    assert data["problem"]["potentialAiTask"] == "forecasting"


def test_language_follows_the_user(client):
    send(client, "start", locale="en", project=DEMO_A)
    data = send(client, "answer", demo_answers("A", "ar")[0], locale="en").json()["data"]
    assert data["reply"]["text"] == scripted.load_script()["questions"][1]["ar"]


def test_vague_answer_gets_a_clarification_then_moves_on(client):
    send(client, "start", project=DEMO_A)
    first = send(client, "answer", "not sure").json()["data"]
    assert first["reply"]["kind"] == "clarification"
    assert first["reply"]["fieldsUpdated"] == []
    second = send(client, "answer", "I don't know, maybe").json()["data"]
    assert second["reply"]["kind"] == "question"
    assert second["reply"]["text"] == scripted.load_script()["questions"][1]["en"]


def test_finish_early_lists_missing_information(client):
    send(client, "start", project=DEMO_A)
    send(client, "answer", demo_answers("A", "en")[0])
    data = send(client, "finish").json()["data"]
    assert data["finished"] is True
    assert data["reply"]["kind"] == "summary"
    assert "Target variable" in data["problem"]["missingInformation"]
    assert "Still missing" in data["reply"]["text"]


def test_finishing_creates_an_approval_request(client):
    send(client, "start", project=DEMO_A)
    send(client, "answer", demo_answers("A", "en")[0])
    send(client, "finish")
    requests = list(stubs.APPROVALS.values())
    assert len(requests) == 1
    assert requests[0]["status"] == "pending"
    assert requests[0]["scope"] == {"projectId": "proj_demo_a"}
    assert requests[0]["onDecide"] == "discovery.problem.approve"


def test_resume_returns_full_history(client):
    send(client, "start", project=DEMO_A)
    send(client, "answer", demo_answers("A", "en")[0])
    state = client.get("/api/projects/proj_demo_a/interview").json()["data"]
    assert [message["role"] for message in state["messages"]] == ["agent", "user", "agent"]
    assert state["progress"]["filled"] == 2
    assert state["problem"]["businessObjective"] != ""


def test_empty_answer_is_rejected(client):
    send(client, "start", project=DEMO_A)
    response = send(client, "answer", "   ")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION"


def test_finish_before_start_is_rejected(client):
    response = send(client, "finish")
    assert response.status_code == 422


def test_live_mode_replays_recorded_claude_answers(client, monkeypatch):
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway())
    start = send(client, "start", project=DEMO_A).json()
    assert start["origin"] == "ai"
    assert start["data"]["problem"]["businessObjective"] == "Manage emergency departments during Hajj"
    answers = recorded_answers()
    first = send(client, "answer", answers[0]).json()["data"]
    assert first["problem"]["currentProcess"] == ""
    assert "currentProcess" not in first["reply"]["fieldsUpdated"]
    assert first["problem"]["decisionMaker"] == "The Makkah health cluster operations director"
    second = send(client, "answer", answers[1]).json()["data"]
    assert second["reply"]["kind"] == "clarification"
    third = send(client, "answer", answers[2]).json()["data"]
    assert third["reply"]["kind"] == "question"
    fourth = send(client, "answer", answers[3]).json()["data"]
    assert fourth["progress"]["missing"] == []
    assert fourth["reply"]["kind"] == "question"
    fifth = send(client, "answer", answers[4]).json()["data"]
    assert fifth["finished"] is True
    assert fifth["reply"]["kind"] == "summary"
    assert fifth["progress"]["userTurns"] == 5
    assert fifth["problem"]["stakeholders"] == ["ER managers", "Nursing supervisors"]
    assert fifth["problem"]["initialRecommendation"].startswith("Compare a naive seasonal baseline")


def test_live_output_is_labelled_ai_when_the_real_gateway_exists(client, monkeypatch):
    calls = []
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway(calls))
    body = send(client, "start", project=DEMO_A).json()
    assert body["origin"] == "ai"
    assert body["data"]["reply"]["origin"] == "ai"
    assert calls[0]["module"] == "discovery"
    assert calls[0]["route"] == "interview"
    assert calls[0]["effort"] == "medium"
    assert "CONVERSATION" in calls[0]["user"]


def test_gateway_in_mock_mode_keeps_the_scripted_interviewer(client, monkeypatch):
    class MockSettings:
        llm_mode = "mock"

    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_get_settings", MockSettings)
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway())
    body = send(client, "start", project=DEMO_A).json()
    assert body["origin"] == "simulated"


def test_personal_data_never_reaches_the_model(client, monkeypatch):
    calls = []
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway(calls))
    send(client, "start", project=DEMO_A)
    send(client, "answer", "Call me on 0551234567 or email sara@moh.gov.sa about ER shifts.")
    assert "0551234567" not in calls[-1]["text"]
    assert "sara@moh.gov.sa" not in calls[-1]["text"]
    assert "[PHONE]" in calls[-1]["user"]
    assert "discovery/interview_turn.v1" in calls[-1]["text"]


def test_live_mode_without_a_gateway_fails_with_retry(client, monkeypatch):
    monkeypatch.setenv("LLM_MODE", "live")
    response = send(client, "start", project=DEMO_A)
    assert response.status_code == 503
    assert response.json()["error"]["details"]["retry"] is True


def test_llm_failure_returns_retry_error_and_saves_nothing(client, monkeypatch):
    send(client, "start", project=DEMO_A)

    def broken(schema, prompt, images=(), **rest):
        raise RuntimeError("timeout")

    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", broken)
    response = send(client, "answer", "How many nurses to put on each shift, decided by the director.")
    body = response.json()
    assert response.status_code == 503
    assert body["ok"] is False
    assert body["error"]["code"] == "UNKNOWN"
    assert body["error"]["details"]["retry"] is True
    state = client.get("/api/projects/proj_demo_a/interview").json()["data"]
    assert len(state["messages"]) == 1


def test_agent_events_are_emitted(client):
    send(client, "start", project=DEMO_A)
    send(client, "answer", demo_answers("A", "en")[0])
    actions = [event["action"] for event in stubs.EVENTS]
    assert "Extracted problem fields" in actions
    assert "Asked the next question" in actions
    for event in stubs.EVENTS:
        assert event["agent"] == "discovery"
        assert event["scope"]["projectId"] == "proj_demo_a"


def route_state(text, live, turn, history=None, previous_was_clarification=False):
    return {
        "turn": turn,
        "action": "answer",
        "text": text,
        "live": live,
        "previous_was_clarification": previous_was_clarification,
        "user_turns": 2,
        "fallback": {"text": "Next question?", "key": "target", "suggestions": []},
        "missing": ["targetVariable"],
        "fields": {},
        "required_complete_before": False,
        "history": history or [],
    }


def test_a_detailed_answer_that_is_unsure_about_one_detail_is_not_vague():
    from app.modules.discovery.agents import interview as agent

    text = "I am not sure how close the numbers must be, but rosters are set every day for the next 14 days."
    question = {"kind": "question", "reply": "What would success look like?", "answer_was_vague": False}
    assert agent.route_after_check(route_state(text, True, question)) == "ask"
    assert agent.route_after_check(route_state(text, False, question)) == "ask"


def test_a_short_unsure_answer_still_gets_one_clarification():
    from app.modules.discovery.agents import interview as agent

    question = {"kind": "question", "reply": "Next?", "answer_was_vague": False}
    assert agent.route_after_check(route_state("not sure really", False, question)) == "clarify"
    claude = {"kind": "clarification", "reply": "Could you describe last season?", "answer_was_vague": True}
    assert agent.route_after_check(route_state("It depends on the season.", True, claude)) == "clarify"


def test_the_generic_clarification_is_never_asked_twice():
    from app.modules.discovery.agents import interview as agent
    from app.modules.discovery.agents import scripted as script

    generic = script.load_script()["clarification"]["en"]
    history = [{"role": "agent", "text": generic}, {"role": "user", "text": "Some detail."}]
    question = {"kind": "question", "reply": "Next?", "answer_was_vague": False}
    assert agent.route_after_check(route_state("not sure really", False, question, history)) == "ask"
