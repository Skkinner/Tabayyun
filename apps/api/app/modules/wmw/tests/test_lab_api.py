"""WBS 4.6.2 — lab state, simulated runs recorded on the script, approve needs a pass."""

from app.modules.wmw import router as wmw_router

from .test_router import inputs, new_workflow


def _proposed(client) -> str:
    wid = new_workflow(client)
    client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid))
    client.post(f"/api/workflows/{wid}/analyze")
    client.get(f"/api/workflows/{wid}/opportunities")
    return wid


def _status(client, wid):
    return client.get(f"/api/workflows/{wid}").json()["data"]["status"]


def test_lab_state_before_and_after_script(client):
    wid = _proposed(client)
    lab = client.get(f"/api/workflows/{wid}/lab").json()["data"]
    assert lab.get("script") is None and lab.get("lastRun") is None and lab["history"] == []
    assert lab["samples"]["source"] == "none"

    script = client.post(f"/api/workflows/{wid}/script").json()["data"]
    lab = client.get(f"/api/workflows/{wid}/lab").json()["data"]
    assert lab["script"]["id"] == script["id"]
    assert client.get(f"/api/scripts/{script['id']}").json()["data"]["code"] == script["code"]
    assert client.get("/api/workflows/wf_nope/lab").json()["error"]["code"] == "NOT_FOUND"


def test_approve_needs_a_passed_run_then_records_history(client):
    wmw_router._RUNS.clear()
    wid = _proposed(client)
    sid = client.post(f"/api/workflows/{wid}/script").json()["data"]["id"]

    early = client.post(f"/api/scripts/{sid}/decision", json={"decision": "approved"}).json()
    assert early["error"]["code"] == "VALIDATION"

    first = client.post(f"/api/scripts/{sid}/test").json()
    assert first["origin"] == "simulated" and first["data"]["status"] == "failed"
    assert first["data"]["scriptId"] == sid
    assert _status(client, wid) == "testing"
    lab = client.get(f"/api/workflows/{wid}/lab").json()["data"]
    assert lab["lastRun"]["status"] == "failed"
    assert client.post(f"/api/scripts/{sid}/decision", json={"decision": "approved"}).json()["ok"] is False

    client.post(f"/api/scripts/{sid}/test")
    ok = client.post(f"/api/scripts/{sid}/decision", json={"decision": "approved", "note": "Checked 10 rows"})
    rec = ok.json()["data"]
    assert rec["decision"] == "approved" and rec["note"] == "Checked 10 rows"
    assert _status(client, wid) == "approved"
    hist = client.get(f"/api/workflows/{wid}/lab").json()["data"]["history"]
    assert [h["decision"] for h in hist] == ["approved"]


def test_reject_and_only_latest_version(client):
    wmw_router._RUNS.clear()
    wid = _proposed(client)
    old = client.post(f"/api/workflows/{wid}/script").json()["data"]["id"]
    new = client.post(f"/api/workflows/{wid}/script").json()["data"]["id"]
    stale = client.post(f"/api/scripts/{old}/decision", json={"decision": "rejected"}).json()
    assert stale["error"]["code"] == "VALIDATION"
    assert client.post(f"/api/scripts/{new}/decision", json={"decision": "rejected"}).json()["ok"]
    assert _status(client, wid) == "rejected"
    bad = client.post(f"/api/scripts/{new}/decision", json={"decision": "maybe"})
    assert bad.json()["ok"] is False


def test_delete_workflow_removes_scripts(client):
    wid = _proposed(client)
    sid = client.post(f"/api/workflows/{wid}/script").json()["data"]["id"]
    client.delete(f"/api/workflows/{wid}")
    assert client.get(f"/api/scripts/{sid}").json()["error"]["code"] == "NOT_FOUND"


def test_lab_says_simulated_when_the_sandbox_is_off(client):
    # conftest sets WMW_SANDBOX=off: the page must not show the "locked container" banner.
    wid = new_workflow(client)
    assert client.get(f"/api/workflows/{wid}/lab").json()["origin"] == "simulated"
