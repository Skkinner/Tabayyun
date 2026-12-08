"""PR #3 review fixes: personal data, per-project sessions, uploads, skip, export names."""
import pandas as pd
import pytest

from app.modules.data import router as data_router
from app.modules.data.services import cleaning, matching, profiling

fastapi = pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

app = fastapi.FastAPI()
app.include_router(data_router.router, prefix="/api")
client = TestClient(app)


@pytest.fixture(autouse=True)
def _fresh():
    cleaning.reset()
    matching.reset()
    yield
    cleaning.reset()
    matching.reset()


def test_personal_values_never_reach_the_cleaning_preview():
    df = pd.DataFrame({
        "er_visits": ["١٢", "14", "15", "16"],
        "supervisor_mobile": ["+٩٦٦٥٥١٢٣٤٥٦٧", "+966551234568", "+966551234569", "+966551234570"],
    }, index=range(1, 5))
    session = cleaning.plan_frame(df, "ds_test")
    assert "supervisor_mobile" in session.pii_columns
    result = cleaning.to_result(session)
    for change in result.changes:
        if change.column == "supervisor_mobile":
            assert "٥٥١٢٣٤٥٦٧" not in (change.before or "") and "551234567" not in str(change.after or "")
    report = profiling.profile_frame(df, "ds_test")
    examples = [e for i in report.issues for e in i.examples]
    assert not any("551234567" in e or "٥٥١٢٣٤٥٦٧" in e for e in examples)


def test_cleaning_sessions_are_per_project():
    ops = client.get("/api/datasets/ds_er_visits/cleaning?projectId=p_a").json()["data"]["operations"]
    r = client.post("/api/datasets/ds_er_visits/cleaning/decisions?projectId=p_a",
                    json=[{"operationId": ops[0]["id"], "decision": "approved"}])
    assert r.json()["data"]["operations"][0]["decision"] == "approved"
    other = client.get("/api/datasets/ds_er_visits/cleaning?projectId=p_b").json()["data"]
    assert other["operations"][0]["decision"] == "pending" and other["history"] == []


def test_unknown_dataset_is_not_found_and_export_name_is_safe():
    paths = ("/api/datasets/nope/quality", "/api/datasets/nope/cleaning",
             "/api/datasets/nope/cleaning/export")
    for path in paths:
        r = client.get(path)
        assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
    assert data_router.safe_name('a"b\r\nc') == "a_b__c"


def test_upload_is_listed_and_profiled_from_its_own_file():
    csv = "visit_date,er_visits\n2024-06-15,12\n2024-06-16,١٣\n".encode()
    r = client.post("/api/projects/p1/datasets", files={"file": ("mine.csv", csv, "text/csv")})
    data = r.json()["data"]
    assert data["rowCount"] == 2 and data["columnCount"] == 2 and data["origin"] == "computed"
    listed = client.get("/api/projects/p1/datasets").json()["data"]
    assert data["id"] in [d["id"] for d in listed]
    quality = client.get(f"/api/datasets/{data['id']}/quality").json()
    assert quality["origin"] == "computed"


def test_upload_rejects_a_path_like_project_id():
    r = client.post("/api/projects/a..b/datasets", files={"file": ("x.csv", b"a\n1\n", "text/csv")})
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION"


def test_integration_uses_the_cleaned_table_and_keeps_a_skip():
    body = {"leftDatasetId": "ds_er_visits", "rightDatasetId": "ds_hospitals", "skip": True}
    assert client.post("/api/projects/p1/integration", json=body).json()["data"]["skipped"] is True
    body["skip"] = False
    assert client.post("/api/projects/p1/integration", json=body).json()["data"]["skipped"] is True

    clean = cleaning.session_for("ds_er_visits", "p2")
    drop = next(s for s in clean.steps if s.rule == "drop_aggregate_row")
    cleaning.decide(clean, [(drop.id, "approved")])
    session = matching.session_for("p2", "ds_er_visits", "ds_hospitals")
    assert len(session.left) == len(cleaning.cleaned_frame(clean)) < len(clean.raw)
