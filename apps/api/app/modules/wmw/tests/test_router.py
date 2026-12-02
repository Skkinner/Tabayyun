"""WBS 4.1.2 — endpoints reachable, envelope shape, Demo B happy path in MOCK mode."""

SHOT = {"fileName": "01.png", "mimeType": "image/png", "sizeBytes": 1000}


def new_workflow(client):
    r = client.post(
        "/api/workflows",
        json={
            "name": "Invoice data entry",
            "category": "data_entry",
            "applications": ["Outlook", "Adobe Reader", "Excel"],
            "frequency": {"perDay": 120, "workingDaysPerWeek": 5},
        },
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["ok"] is True and body["origin"] == "user" and body["requestId"].startswith("req_")
    return body["data"]["id"]


def inputs(wid, **over):
    base = {
        "workflowId": wid,
        "modes": ["text", "screenshots", "video"],
        "privacyAcknowledged": True,
        "text": {
            "description": (
                "Every day I copy the invoice number, date and total from PDF invoices into Excel."
            ),
            "tools": ["Outlook", "Adobe Reader", "Excel"],
        },
        "screenshots": [{**SHOT, "id": f"shot-0{i}", "order": i} for i in range(1, 6)],
        "video": {
            "fileName": "invoice_routine.mp4",
            "mimeType": "video/mp4",
            "sizeBytes": 11_000_000,
            "durationSec": 302,
        },
        "frequencyPerDay": 120,
        "manualSecondsPerRun": 25,
    }
    base.update(over)
    return base


def test_openapi_lists_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]
    for p in [
        "/api/workflows",
        "/api/workflows/{workflow_id}",
        "/api/workflows/{workflow_id}/inputs",
        "/api/workflows/{workflow_id}/analyze",
        "/api/workflows/{workflow_id}/opportunities",
        "/api/workflows/{workflow_id}/script",
        "/api/scripts/{script_id}/test",
        "/api/wmw/summary",
    ]:
        assert p in paths, p


def test_validation_error_envelope(client):
    r = client.post("/api/workflows", json={"name": "x", "category": "nope"})
    assert r.status_code == 422
    body = r.json()
    assert (
        body["ok"] is False and body["error"]["code"] == "VALIDATION" and body["error"]["details"]["errors"]
    )


def test_not_found_envelope(client):
    r = client.get("/api/workflows/wf_missing")
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"


def test_demo_b_happy_path(client):
    wid = new_workflow(client)
    assert client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid)).json()["ok"]
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "input_ready"

    r = client.post(f"/api/workflows/{wid}/analyze").json()
    assert r["ok"] and r["origin"] == "simulated"
    a = r["data"]
    assert a["combination"] == "C7" and a["status"] == "analyzed" and len(a["steps"]) == 6 and a["conflicts"]
    w = client.get(f"/api/workflows/{wid}").json()["data"]
    assert w["status"] == "analyzed" and len(w["steps"]) == 6

    opp = client.get(f"/api/workflows/{wid}/opportunities").json()["data"][0]
    assert opp["weeklyManualHours"] == 4.17 and opp["isEstimate"] is True

    script = client.post(f"/api/workflows/{wid}/script").json()["data"]
    first = client.post(f"/api/scripts/{script['id']}/test").json()["data"]
    second = client.post(f"/api/scripts/{script['id']}/test").json()["data"]
    assert (first["status"], second["status"]) == ("failed", "passed")

    s = client.get("/api/wmw/summary").json()["data"]
    assert s == {**s, "module": "wmw", "active": 1, "pendingReviews": 1}


def test_analyze_without_inputs(client):
    wid = new_workflow(client)
    r = client.post(f"/api/workflows/{wid}/analyze")
    assert r.status_code == 400 and r.json()["error"]["code"] == "INSUFFICIENT_DATA"


def test_single_screenshot_needs_info(client):
    wid = new_workflow(client)
    body = inputs(
        wid, modes=["screenshots"], text=None, video=None, screenshots=[{**SHOT, "id": "shot-01", "order": 1}]
    )
    client.post(f"/api/workflows/{wid}/inputs", json=body)
    a = client.post(f"/api/workflows/{wid}/analyze").json()["data"]
    assert a["status"] == "needs_info" and a["clarificationQuestions"] and not a["steps"]
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "needs_info"


def test_rejects_oversized_video(client):
    wid = new_workflow(client)
    body = inputs(
        wid,
        video={
            "fileName": "big.mp4",
            "mimeType": "video/mp4",
            "sizeBytes": 300 * 1024 * 1024,
            "durationSec": 900,
        },
    )
    r = client.post(f"/api/workflows/{wid}/inputs", json=body)
    assert r.status_code == 400 and r.json()["error"]["code"] == "FILE_TOO_LARGE"


def test_rejects_bad_mime(client):
    wid = new_workflow(client)
    body = inputs(wid, screenshots=[{**SHOT, "id": "s1", "order": 1, "mimeType": "image/gif"}])
    assert client.post(f"/api/workflows/{wid}/inputs", json=body).json()["error"]["code"] == "VALIDATION"


def test_requires_privacy_ack(client):
    wid = new_workflow(client)
    r = client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid, privacyAcknowledged=False))
    assert r.json()["error"]["code"] == "VALIDATION"
