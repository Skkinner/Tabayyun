"""WBS 4.4.3 — in mock mode the evidence panel must show the user's own screenshots.

Regression: the analysis fixtures reference the demo ids ``shot-01``…; uploaded screenshots get
ids like ``file_…``, so every evidence image returned 404.
"""

import json

import pytest

from .test_router import new_workflow

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64


def _upload(client, wid: str, n: int) -> list[str]:
    meta = {
        "modes": ["text", "screenshots"],
        "privacyAcknowledged": True,
        "text": {
            "description": "I copy the invoice number, date and total from each PDF into Excel.",
            "tools": ["Outlook", "Excel"],
        },
        "screenshots": [{"description": f"Step {i + 1}"} for i in range(n)],
        "keepSupportingFiles": [],
    }
    r = client.post(
        f"/api/workflows/{wid}/inputs",
        data={"meta": json.dumps(meta)},
        files=[("screenshots", (f"s{i}.png", PNG, "image/png")) for i in range(n)],
    ).json()
    assert r["ok"], r
    return [s["id"] for s in r["data"]["screenshots"]]


def _shot_refs(result: dict) -> list[str]:
    # "inferred" marks a step between screenshots, not an image, so it is left as is.
    return [
        e["ref"]
        for s in result["steps"]
        for e in s["evidence"]
        if e["source"] == "screenshots" and e["ref"] != "inferred"
    ]


@pytest.mark.parametrize("n", [5, 2])
def test_mock_evidence_points_at_uploaded_screenshots(client, n):
    wid = new_workflow(client)
    ids = _upload(client, wid, n)
    r = client.post(f"/api/workflows/{wid}/analyze").json()
    assert r["ok"], r
    refs = _shot_refs(r["data"])
    assert refs, "the fixture should cite at least one screenshot"
    assert set(refs) <= set(ids)
    for ref in refs:
        assert client.get(f"/api/workflows/{wid}/screenshots/{ref}").status_code == 200
