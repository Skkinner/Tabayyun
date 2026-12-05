from app.modules.discovery import public, stubs
from app.modules.discovery.agents import scripted
from app.modules.discovery.services import problem as problem_service
from app.schemas.common import HumanApprovalRequest

DEMO_A = {
    "id": "proj_demo_a",
    "initialProblem": "We want a dashboard to manage emergency departments during Hajj.",
    "demo": "A",
}
BASE = "/api/projects/proj_demo_a"


def finish_demo(client):
    client.post(BASE + "/interview/messages", json={"action": "start", "locale": "en", "project": DEMO_A})
    for question in scripted.load_script()["questions"]:
        client.post(
            BASE + "/interview/messages",
            json={"action": "answer", "text": question["suggestions"]["A"]["en"][0]},
        )


def test_problem_not_found_before_interview(client):
    response = client.get(BASE + "/problem")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_edit_one_field_before_approval_keeps_the_version(client):
    finish_demo(client)
    saved = client.put(BASE + "/problem", json={"version": 1, "decisionMaker": "Operations director"}).json()
    assert saved["origin"] == "user"
    assert saved["data"]["version"] == 1
    assert saved["data"]["status"] == "draft"
    assert saved["data"]["decisionMaker"] == "Operations director"
    assert saved["data"]["targetVariable"] == "The number of ER visits per hospital per shift, 14 days ahead"


def test_approve_then_edit_creates_version_two(client):
    finish_demo(client)
    approved = client.post(BASE + "/problem/approve").json()["data"]
    assert approved["status"] == "approved"
    assert approved["approvedAt"] is not None
    second = client.put(
        BASE + "/problem",
        json={"version": 1, "constraints": approved["constraints"] + ["Arabic and English reports"]},
    ).json()["data"]
    assert second["version"] == 2
    assert second["status"] == "needs_review"
    assert second["approvedAt"] is None
    versions = client.get(BASE + "/problem/versions").json()["data"]
    assert [item["version"] for item in versions] == [1, 2]
    assert [item["status"] for item in versions] == ["approved", "needs_review"]
    assert stubs.PROJECTS["proj_demo_a"]["currentStage"] == "problem"
    again = client.post(BASE + "/problem/approve").json()["data"]
    assert again["version"] == 2
    assert again["status"] == "approved"


def test_saving_without_changes_keeps_the_version(client):
    finish_demo(client)
    approved = client.post(BASE + "/problem/approve").json()["data"]
    same = client.put(
        BASE + "/problem", json={"version": 1, "decisionMaker": approved["decisionMaker"]}
    ).json()["data"]
    assert same["version"] == 1
    assert same["status"] == "approved"


def test_stale_version_is_a_conflict(client):
    finish_demo(client)
    client.post(BASE + "/problem/approve")
    client.put(BASE + "/problem", json={"version": 1, "decisionMaker": "Operations director"})
    response = client.put(BASE + "/problem", json={"version": 1, "decisionMaker": "Someone else"})
    body = response.json()
    assert response.status_code == 422
    assert body["error"]["code"] == "VALIDATION"
    assert body["error"]["details"] == {"conflict": True, "latestVersion": 2}


def test_approval_needs_mandatory_fields(client):
    questions = scripted.load_script()["questions"]
    client.post(BASE + "/interview/messages", json={"action": "start", "locale": "en", "project": DEMO_A})
    client.post(
        BASE + "/interview/messages",
        json={"action": "answer", "text": questions[0]["suggestions"]["A"]["en"][0]},
    )
    client.post(BASE + "/interview/messages", json={"action": "finish"})
    response = client.post(BASE + "/problem/approve")
    body = response.json()
    assert response.status_code == 422
    assert body["error"]["code"] == "VALIDATION"
    assert body["error"]["details"]["missing"] == ["decisionToImprove", "decisionMaker"]


def test_approve_twice_is_safe(client):
    finish_demo(client)
    first = client.post(BASE + "/problem/approve").json()["data"]
    second = client.post(BASE + "/problem/approve").json()["data"]
    assert first["approvedAt"] == second["approvedAt"]


def test_approving_closes_the_approval_request(client):
    finish_demo(client)
    request = list(stubs.APPROVALS.values())[0]
    assert request["status"] == "pending"
    client.post(BASE + "/problem/approve")
    assert request["status"] == "approved"
    assert stubs.PROJECTS["proj_demo_a"]["status"] == "problem_approved"


def test_deciding_the_approval_request_approves_the_problem(client):
    finish_demo(client)
    request = list(stubs.APPROVALS.values())[0]
    stubs.decide(request["id"], "approved")
    latest = client.get(BASE + "/problem").json()["data"]
    assert latest["status"] == "approved"


def test_editing_after_approval_asks_for_approval_again(client):
    finish_demo(client)
    client.post(BASE + "/problem/approve")
    client.put(BASE + "/problem", json={"version": 1, "decisionMaker": "Operations director"})
    pending = [item for item in stubs.APPROVALS.values() if item["status"] == "pending"]
    assert len(pending) == 1
    assert "version 2" in pending[0]["title"]


def test_interview_after_approval_creates_new_version(client):
    questions = scripted.load_script()["questions"]
    client.post(BASE + "/interview/messages", json={"action": "start", "locale": "en", "project": DEMO_A})
    client.post(
        BASE + "/interview/messages",
        json={"action": "answer", "text": questions[0]["suggestions"]["A"]["en"][0]},
    )
    client.post(
        BASE + "/interview/messages",
        json={"action": "answer", "text": questions[1]["suggestions"]["A"]["en"][0]},
    )
    client.post(BASE + "/interview/messages", json={"action": "finish"})
    client.post(BASE + "/problem/approve")
    reopened = client.post(
        BASE + "/interview/messages",
        json={"action": "answer", "text": "We would like to add more detail now."},
    ).json()["data"]
    assert reopened["reply"]["text"] == questions[2]["en"]
    assert reopened["problem"]["version"] == 1
    changed = client.post(
        BASE + "/interview/messages",
        json={"action": "answer", "text": questions[2]["suggestions"]["A"]["en"][0]},
    ).json()["data"]
    assert changed["problem"]["version"] == 2
    assert changed["problem"]["status"] == "needs_review"


def test_public_api_returns_only_the_approved_problem(client):
    finish_demo(client)
    assert public.get_problem("proj_demo_a") is None
    client.post(BASE + "/problem/approve")
    assert public.get_problem("proj_demo_a")["status"] == "approved"
    client.put(BASE + "/problem", json={"version": 1, "decisionMaker": "Operations director"})
    assert public.get_problem("proj_demo_a")["version"] == 1


def test_core_approval_callback_approves_the_problem(client):
    finish_demo(client)
    request = HumanApprovalRequest.model_validate(
        {
            "id": "apr_core",
            "agent": "discovery",
            "scope": {"projectId": "proj_demo_a"},
            "title": "Approve problem statement (version 1)",
            "question": "Is this the right problem to solve?",
            "options": [],
            "status": "approved",
        }
    )
    problem_service.on_approval_decided(request, {"projectId": "proj_demo_a"})
    latest = client.get(BASE + "/problem").json()["data"]
    assert latest["status"] == "approved"
