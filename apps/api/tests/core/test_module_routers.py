"""WBS 5.1.1: the data and discovery modules answer through the real app and share its projects."""


def new_project(client, demo: str) -> str:
    body = {
        "name": "Wiring test",
        "organization": "Makkah Health Cluster",
        "industry": "healthcare",
        "initialProblem": "We want a dashboard for emergency departments.",
        "desiredOutcome": "Plan shifts before the Hajj peak.",
    }
    response = client.post("/api/projects", json=body)
    assert response.status_code in (200, 201), response.text
    project_id = response.json()["data"]["id"]
    # the same second call the "Demo A" / "Demo C" buttons make
    patched = client.patch(f"/api/projects/{project_id}", json={"demo": demo})
    assert patched.status_code == 200 and patched.json()["data"]["demo"] == demo
    return project_id


def test_openapi_lists_the_module_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]
    for path in (
        "/api/projects/{project_id}/datasets",
        "/api/datasets/{dataset_id}/cleaning",
        "/api/projects/{project_id}/integration",
        "/api/projects/{project_id}/interview",
        "/api/projects/{project_id}/feasibility",
        "/api/projects/{project_id}/report",
    ):
        assert path in paths
    assert not any(path.startswith("/api/api") for path in paths)


def test_data_module_works_on_a_core_project(client):
    project_id = new_project(client, "A")
    datasets = client.get(f"/api/projects/{project_id}/datasets").json()
    assert datasets["ok"] and datasets["data"]
    cleaning = client.get(f"/api/datasets/ds_er_visits/cleaning?projectId={project_id}").json()
    assert cleaning["ok"] and cleaning["origin"] == "computed"
    # its questions for the user are real approvals of this project
    approvals = client.get(f"/api/approvals?projectId={project_id}").json()["data"]
    assert any(item["agent"] == "cleaning" for item in approvals)


def test_discovery_module_works_on_a_core_project(client):
    project_id = new_project(client, "C")
    interview = client.get(f"/api/projects/{project_id}/interview")
    assert interview.status_code == 200 and interview.json()["ok"]
    # feasibility waits for an approved problem statement, in the shared error envelope
    feasibility = client.get(f"/api/projects/{project_id}/feasibility")
    assert feasibility.status_code == 422
    assert feasibility.json()["error"]["code"] == "VALIDATION"


def test_watch_me_work_answers_with_its_demo(client):
    workflows = client.get("/api/workflows").json()
    assert workflows["ok"] and any(item["id"] == "wf_demo_b" for item in workflows["data"])
    assert client.get("/api/wmw/summary").json()["data"]["module"] == "wmw"
