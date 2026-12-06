"""WBS 4.6.2 — the lab knows when its script no longer matches the workflow.

Regression: after saving new inputs the workflow went back to input_ready, but the lab still
offered the old script; approving it failed with "Cannot move a workflow from input_ready to
approved". Now the lab reports the script as stale and refuses to test or decide on it.
"""

from .test_router import inputs, new_workflow


def _status(client, wid: str) -> str:
    return client.get(f"/api/workflows/{wid}").json()["data"]["status"]


def _lab(client, wid: str) -> dict:
    return client.get(f"/api/workflows/{wid}/lab").json()["data"]


def _pass(client, script_id: str) -> None:
    # Simulated runs: the first fails, the second passes.
    client.post(f"/api/scripts/{script_id}/test")
    assert client.post(f"/api/scripts/{script_id}/test").json()["data"]["status"] == "passed"


def test_new_inputs_make_the_script_stale_until_reanalysed_and_rewritten(client):
    wid = new_workflow(client)
    assert client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid)).json()["ok"]
    client.post(f"/api/workflows/{wid}/analyze")
    client.get(f"/api/workflows/{wid}/opportunities")
    old = client.post(f"/api/workflows/{wid}/script").json()["data"]["id"]
    _pass(client, old)
    assert _lab(client, wid).get("stale") is None

    # The user goes back and changes the inputs.
    assert client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid)).json()["ok"]
    assert _status(client, wid) == "input_ready"
    assert _lab(client, wid).get("stale") == "inputs_changed"
    for r in (
        client.post(f"/api/scripts/{old}/decision", json={"decision": "approved"}),
        client.post(f"/api/scripts/{old}/test"),
    ):
        err = r.json()["error"]
        assert r.status_code == 400 and err["code"] == "VALIDATION"
        assert err["details"] == {"stale": "inputs_changed"}
        assert "Analyze the workflow again" in err["message"]
    assert _status(client, wid) == "input_ready"
    # No new script from the old analysis either.
    r = client.post(f"/api/workflows/{wid}/script")
    assert r.status_code == 400 and r.json()["error"]["details"] == {"stale": "inputs_changed"}

    # Analysed again: the old script is still out of date.
    client.post(f"/api/workflows/{wid}/analyze")
    assert _lab(client, wid).get("stale") == "reanalyzed"
    r = client.post(f"/api/scripts/{old}/decision", json={"decision": "approved"}).json()
    assert r["error"]["details"] == {"stale": "reanalyzed"}

    # A new script from the new analysis (written from the lab, before the opportunities page).
    assert _status(client, wid) == "analyzed"
    new = client.post(f"/api/workflows/{wid}/script").json()["data"]["id"]
    assert _lab(client, wid).get("stale") is None
    _pass(client, new)
    r = client.post(f"/api/scripts/{new}/decision", json={"decision": "approved", "note": "ok"}).json()
    assert r["ok"], r
    assert _status(client, wid) == "approved"
