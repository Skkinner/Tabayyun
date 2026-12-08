from app.modules.discovery import core_bridge, public
from app.modules.discovery.agents import scripted


def test_openapi_lists_discovery_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]
    for path in [
        "/api/projects/{project_id}/interview",
        "/api/projects/{project_id}/interview/messages",
        "/api/projects/{project_id}/problem",
        "/api/projects/{project_id}/problem/approve",
        "/api/projects/{project_id}/problem/versions",
        "/api/projects/{project_id}/feasibility",
        "/api/projects/{project_id}/report",
        "/api/discovery/summary",
    ]:
        assert path in paths


def test_feasibility_go_scenario_fixture(client):
    body = client.get("/api/projects/p1/feasibility?scenario=go").json()
    assert body["ok"] is True
    assert body["origin"] == "simulated"
    assert body["data"]["decision"] == "go"
    assert body["data"]["projectId"] == "p1"


def test_feasibility_without_scenario_needs_an_approved_problem(client):
    core_bridge.remember_project({"id": "proj_demo_c", "demo": "C"})
    response = client.get("/api/projects/proj_demo_c/feasibility")
    assert response.status_code == 422
    assert response.json()["error"]["details"]["needsApproval"] is True


def test_feasibility_scenario_parameter(client):
    body = client.get("/api/projects/p1/feasibility?scenario=needs_more_data").json()
    assert body["data"]["decision"] == "needs_more_data"


def test_report_needs_an_approved_problem_first(client):
    response = client.post("/api/projects/p1/report?locale=ar")
    assert response.status_code == 422
    assert response.json()["error"]["details"]["needsApproval"] is True


def test_interview_state_for_new_project(client):
    body = client.get("/api/projects/new_one/interview").json()
    assert body["ok"] is True
    assert body["data"]["messages"] == []
    assert body["data"]["problem"] is None
    assert body["data"]["progress"]["required"] == 10


def test_module_summary_counts_pending_reviews(client):
    project = {
        "id": "p9",
        "initialProblem": "We want a dashboard to manage emergency departments during Hajj.",
        "demo": "A",
    }
    client.post(
        "/api/projects/p9/interview/messages", json={"action": "start", "locale": "en", "project": project}
    )
    for question in scripted.load_script()["questions"]:
        client.post(
            "/api/projects/p9/interview/messages",
            json={"action": "answer", "text": question["suggestions"]["A"]["en"][0]},
        )
    body = client.get("/api/discovery/summary").json()
    assert body["data"]["module"] == "discovery"
    assert body["data"]["active"] == 1
    assert body["data"]["pendingReviews"] == 1
    client.post("/api/projects/p9/problem/approve")
    assert public.get_module_summary()["pendingReviews"] == 0
