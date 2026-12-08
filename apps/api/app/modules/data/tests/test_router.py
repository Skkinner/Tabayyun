"""WBS 3.1.2 · smoke test: data endpoints reachable (fixtures, origin "simulated")."""
import pytest

fastapi = pytest.importorskip("fastapi")
from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.modules.data.router import router  # noqa: E402

app = FastAPI()
app.include_router(router, prefix="/api")
client = TestClient(app)


@pytest.mark.parametrize("path", ["/api/projects/p1/datasets", "/api/datasets/ds_hajj_stats/quality", "/api/datasets/ds_hajj_stats/cleaning",
                                  "/api/data/summary"])
def test_get_endpoints(path):
    r = client.get(path)
    assert r.status_code == 200 and r.json()["ok"] is True and r.json()["origin"] == "simulated"


def test_bench_results_come_from_the_benchmark_run():
    body = client.get("/api/bench/results").json()
    assert body["ok"] is True and body["origin"] == "computed"   # bench/results.json (3.6.1)
    assert body["data"]["status"] == "ok" and "perSeed" not in body["data"]


def test_upload_csv():
    r = client.post("/api/projects/p1/datasets", files={"file": ("visits.csv", b"a,b\n1,2\n", "text/csv")})
    assert r.status_code == 200 and r.json()["data"]["fileName"] == "visits.csv"


def test_upload_unsupported_file():
    r = client.post("/api/projects/p1/datasets", files={"file": ("visits.numbers", b"x", "application/octet-stream")})
    assert r.status_code == 415 and r.json()["error"]["code"] == "UNSUPPORTED_FILE"


def test_decisions_and_integration():
    r = client.post("/api/datasets/ds_hajj_stats/cleaning/decisions", json=[{"operationId": "op_01", "decision": "approved"}])
    assert r.json()["data"]["operations"][0]["decision"] == "approved"
    r = client.post("/api/projects/p1/integration", json={"leftDatasetId": "a", "rightDatasetId": "b", "skip": True})
    assert r.json()["data"]["skipped"] is True


def test_openapi_lists_data_endpoints():
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/datasets/{dataset_id}/quality" in paths


def test_demo_a_quality_is_computed_by_the_profiler():
    body = client.get("/api/datasets/ds_er_visits/quality").json()
    assert body["ok"] and body["origin"] == "computed"
    assert len(body["data"]["issues"]) == 10


def test_a_file_without_a_hospital_column_can_skip_integration():
    """Demo C: building permits have nothing to link to the hospital directory."""
    permits = b"permit_id,district,status\nP-1,Al Malaz,approved\nP-2,Al Nakheel,on_hold\n"
    r = client.post("/api/projects/p_permits/datasets", files={"file": ("permits.csv", permits, "text/csv")})
    pair = {"leftDatasetId": r.json()["data"]["id"], "rightDatasetId": "ds_hospitals"}
    url = "/api/projects/p_permits/integration"
    r = client.post(url, json=pair)
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"   # the page offers Skip
    r = client.post(url, json=dict(pair, leftColumn="nope"))
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION"
    r = client.post(url, json=dict(pair, skip=True))
    assert r.status_code == 200 and r.json()["data"]["skipped"] is True and r.json()["data"]["matches"] == []
