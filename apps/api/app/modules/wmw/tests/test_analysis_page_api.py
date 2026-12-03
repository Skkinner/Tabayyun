"""WBS 4.4.3 — API behind the analysis page: last analysis result and screenshot images."""

import pytest

from app.modules.wmw import stubs
from app.modules.wmw.tests.test_router import inputs as json_inputs
from app.modules.wmw.tests.test_uploads import PNG, meta, new_workflow, upload


@pytest.fixture(autouse=True)
def _clean():
    stubs._FILES.clear()
    yield
    stubs._FILES.clear()


def test_last_analysis_keeps_combination_and_shows_user_edits(client):
    wid = new_workflow(client)
    assert client.get(f"/api/workflows/{wid}/analysis").json()["error"]["code"] == "NOT_FOUND"

    client.post(f"/api/workflows/{wid}/inputs", json=json_inputs(wid))
    first = client.post(f"/api/workflows/{wid}/analyze").json()["data"]

    got = client.get(f"/api/workflows/{wid}/analysis").json()
    assert got["ok"] and got["origin"] == "simulated"
    data = got["data"]
    assert data["combination"] == first["combination"] == "C7"
    assert data["repetitions"] == first["repetitions"] and data["conflicts"] == first["conflicts"]

    # The user renames step 1: the page shows the edited steps, not the agent's originals.
    steps = first["steps"]
    steps[0]["description"] = "Open the invoice e-mail"
    r = client.patch(f"/api/workflows/{wid}", json={"steps": steps})
    assert r.status_code == 200, r.text
    again = client.get(f"/api/workflows/{wid}/analysis").json()["data"]
    assert again["steps"][0]["description"] == "Open the invoice e-mail"
    assert again["steps"][0]["editedByUser"] is True

    client.delete(f"/api/workflows/{wid}")
    assert client.get(f"/api/workflows/{wid}/analysis").json()["error"]["code"] == "NOT_FOUND"


def test_screenshot_image_is_served_only_for_its_workflow(client):
    wid = new_workflow(client)
    r = upload(
        client,
        wid,
        meta(modes=["screenshots"], text=None, screenshots=[{}, {}]),
        [
            ("screenshots", ("01.png", PNG, "image/png")),
            ("screenshots", ("02.png", PNG, "image/png")),
        ],
    )
    shot_id = r.json()["data"]["screenshots"][0]["id"]

    img = client.get(f"/api/workflows/{wid}/screenshots/{shot_id}")
    assert img.status_code == 200 and img.content == PNG
    assert img.headers["content-type"] == "image/png"
    assert img.headers["x-content-type-options"] == "nosniff"

    other = new_workflow(client)
    miss = client.get(f"/api/workflows/{other}/screenshots/{shot_id}")
    assert miss.status_code == 404 and miss.json()["error"]["code"] == "NOT_FOUND"
    assert client.get(f"/api/workflows/{wid}/screenshots/file_nope").status_code == 404
