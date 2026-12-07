"""WBS 4.3.2 — multipart upload: storage, type/size checks, keep/replace, recording deletion."""

import json
from pathlib import Path

import pytest

from app.modules.wmw import stubs
from app.modules.wmw.services import inputs as inputs_service

DEMO_B = Path(__file__).resolve().parents[4] / "data" / "demo_b"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 64
MP4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 64
GIF = b"GIF89a" + b"\x00" * 64
TEXT = {"description": "Every day I copy the invoice number, date and total into Excel.", "tools": ["Excel"]}


def new_workflow(client) -> str:
    r = client.post(
        "/api/workflows",
        json={
            "name": "Invoice data entry",
            "category": "data_entry",
            "frequency": {"perDay": 120, "workingDaysPerWeek": 5},
        },
    )
    return r.json()["data"]["id"]


def meta(**over) -> str:
    base = {"modes": ["text"], "privacyAcknowledged": True, "text": TEXT}
    base.update(over)
    return json.dumps(base)


def upload(client, wid, m, files=()):
    return client.post(f"/api/workflows/{wid}/inputs", data={"meta": m}, files=list(files))


def storage_files(tmp_path) -> list[Path]:
    root = tmp_path / "storage"
    return [p for p in root.rglob("*") if p.is_file()] if root.exists() else []


@pytest.fixture(autouse=True)
def _clean_registry():
    stubs._FILES.clear()
    yield
    stubs._FILES.clear()


def test_text_only_multipart(client):
    wid = new_workflow(client)
    r = upload(client, wid, meta())
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["ok"] and body["data"]["modes"] == ["text"]
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "input_ready"


def test_screenshots_and_video_are_stored_with_real_type_and_size(client, tmp_path):
    wid = new_workflow(client)
    m = meta(
        modes=["text", "screenshots", "video"],
        screenshots=[{"description": "Inbox"}, {"description": "Invoice PDF"}],
        video={"durationSec": 302},
    )
    files = [
        ("screenshots", ("01.png", PNG, "image/png")),
        # Client says PNG, bytes are JPEG: the server trusts the bytes.
        ("screenshots", ("02.png", JPEG, "image/png")),
        ("video", ("routine.mp4", MP4, "video/mp4")),
    ]
    r = upload(client, wid, m, files)
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    shots = data["screenshots"]
    assert [s["order"] for s in shots] == [1, 2]
    assert [s["mimeType"] for s in shots] == ["image/png", "image/jpeg"]
    assert shots[0]["sizeBytes"] == len(PNG) and shots[0]["description"] == "Inbox"
    assert all(s["id"].startswith("file_") for s in shots)
    assert data["video"] == {
        "fileName": "routine.mp4",
        "mimeType": "video/mp4",
        "sizeBytes": len(MP4),
        "durationSec": 302,
    }
    assert len(storage_files(tmp_path)) == 3
    # Stored under random ids, never the user's file name.
    assert not any(p.name in ("01.png", "routine.mp4") for p in storage_files(tmp_path))


def test_real_demo_b_screenshots(client):
    pngs = sorted((DEMO_B / "screenshots").glob("*.png"))
    assert len(pngs) == 5
    wid = new_workflow(client)
    m = meta(modes=["screenshots"], text=None, screenshots=[{} for _ in pngs])
    files = [("screenshots", (p.name, p.read_bytes(), "image/png")) for p in pngs]
    r = upload(client, wid, m, files)
    assert r.status_code == 200, r.text
    assert [s["fileName"] for s in r.json()["data"]["screenshots"]] == [p.name for p in pngs]


@pytest.mark.parametrize(
    ("field", "name", "data", "code"),
    [
        ("screenshots", "a.gif", GIF, "UNSUPPORTED_FILE"),
        ("screenshots", "fake.png", b"not an image at all", "UNSUPPORTED_FILE"),
        ("video", "clip.mov", PNG, "UNSUPPORTED_FILE"),
    ],
)
def test_wrong_type_rejected_with_reason(client, tmp_path, field, name, data, code):
    wid = new_workflow(client)
    if field == "screenshots":
        m = meta(modes=["screenshots"], screenshots=[{}])
    else:
        m = meta(modes=["video"], video={"durationSec": 10})
    r = upload(client, wid, m, [(field, (name, data, "application/octet-stream"))])
    assert r.status_code == 400
    err = r.json()["error"]
    assert err["code"] == code and err["details"]["file"] == name
    assert storage_files(tmp_path) == []  # nothing written on a rejected upload


def test_size_limits(client, monkeypatch, tmp_path):
    monkeypatch.setattr(inputs_service, "MAX_IMAGE_BYTES", 100)
    monkeypatch.setattr(inputs_service, "MAX_VIDEO_BYTES", 100)
    wid = new_workflow(client)
    big_png = PNG + b"\x00" * 200
    r = upload(
        client, wid, meta(modes=["screenshots"], screenshots=[{}]), [("screenshots", ("big.png", big_png))]
    )
    assert r.json()["error"]["code"] == "FILE_TOO_LARGE"
    r = upload(
        client,
        wid,
        meta(modes=["video"], video={"durationSec": 5}),
        [("video", ("big.mp4", MP4 + b"\x00" * 200))],
    )
    assert r.json()["error"]["code"] == "FILE_TOO_LARGE"
    assert storage_files(tmp_path) == []


def test_count_mismatch_and_too_many_screenshots(client):
    wid = new_workflow(client)
    r = upload(
        client, wid, meta(modes=["screenshots"], screenshots=[{}, {}]), [("screenshots", ("a.png", PNG))]
    )
    assert r.json()["error"]["code"] == "VALIDATION"
    many = [("screenshots", (f"{i}.png", PNG)) for i in range(21)]
    r = upload(client, wid, meta(modes=["screenshots"], screenshots=[{}] * 21), many)
    assert r.json()["error"]["code"] == "VALIDATION"


def test_mode_without_content_is_rejected(client):
    wid = new_workflow(client)
    r = upload(client, wid, meta(modes=["text", "video"]))
    err = r.json()["error"]
    assert err["code"] == "VALIDATION" and err["details"]["modes"] == ["video"]


def test_privacy_must_be_acknowledged(client):
    wid = new_workflow(client)
    r = upload(client, wid, meta(privacyAcknowledged=False))
    assert r.json()["error"]["code"] == "VALIDATION"


def test_keep_reorder_and_replace_screenshots(client, tmp_path):
    wid = new_workflow(client)
    m = meta(modes=["screenshots"], screenshots=[{}, {}])
    first = upload(client, wid, m, [("screenshots", ("a.png", PNG)), ("screenshots", ("b.png", JPEG))])
    a, b = first.json()["data"]["screenshots"]
    # Keep b first (new description), drop a, add c.
    m2 = meta(modes=["screenshots"], screenshots=[{"id": b["id"], "description": "second"}, {}])
    r = upload(client, wid, m2, [("screenshots", ("c.png", PNG))])
    shots = r.json()["data"]["screenshots"]
    assert [s["fileName"] for s in shots] == ["b.png", "c.png"]
    assert shots[0]["id"] == b["id"] and shots[0]["order"] == 1 and shots[0]["description"] == "second"
    assert a["id"] not in stubs._FILES  # dropped file removed from storage
    assert len(storage_files(tmp_path)) == 2


def test_keeping_unknown_screenshot_is_rejected(client):
    wid = new_workflow(client)
    r = upload(client, wid, meta(modes=["screenshots"], screenshots=[{"id": "file_nope"}]))
    assert r.json()["error"]["code"] == "VALIDATION"


def test_keep_video_without_reupload(client):
    wid = new_workflow(client)
    m = meta(modes=["video"], video={"durationSec": 302})
    upload(client, wid, m, [("video", ("r.mp4", MP4))])
    r = upload(client, wid, meta(modes=["text", "video"], video={"durationSec": 302}))
    assert r.json()["data"]["video"]["fileName"] == "r.mp4"
    # Dropping the video removes the file.
    upload(client, wid, meta())
    assert not any(f.scope.get("workflowId") == wid for f in stubs._FILES.values())


def test_supporting_files(client):
    wid = new_workflow(client)
    r = upload(client, wid, meta(), [("supportingFiles", ("expected.xlsx", b"PK\x03\x04data"))])
    assert r.json()["data"]["supportingFiles"] == [{"name": "expected.xlsx", "sizeBytes": 8, "kind": "xlsx"}]
    r = upload(client, wid, meta(), [("supportingFiles", ("run.exe", b"MZ"))])
    assert r.json()["error"]["code"] == "UNSUPPORTED_FILE"
    r = upload(client, wid, meta(keepSupportingFiles=["expected.xlsx"]))
    assert r.json()["data"]["supportingFiles"][0]["name"] == "expected.xlsx"


def test_path_in_file_name_is_stripped(client):
    wid = new_workflow(client)
    m = meta(modes=["screenshots"], screenshots=[{}])
    r = upload(client, wid, m, [("screenshots", ("..\\..\\secret\\x.png", PNG))])
    assert r.json()["data"]["screenshots"][0]["fileName"] == "x.png"


def test_bad_meta_json(client):
    wid = new_workflow(client)
    r = upload(client, wid, "{not json")
    assert r.json()["error"]["code"] == "VALIDATION"
    r = client.post(f"/api/workflows/{wid}/inputs", files=[("screenshots", ("a.png", PNG))])
    assert r.json()["error"]["code"] == "VALIDATION"


def test_unsupported_content_type(client):
    wid = new_workflow(client)
    r = client.post(f"/api/workflows/{wid}/inputs", content=b"hello", headers={"content-type": "text/plain"})
    assert r.status_code == 415 and r.json()["error"]["code"] == "UNSUPPORTED_FILE"


def test_recording_deleted_after_analysis(client, tmp_path):
    wid = new_workflow(client)
    m = meta(modes=["text", "video"], video={"durationSec": 302})
    upload(client, wid, m, [("video", ("r.mp4", MP4))])
    video_files = [f for f in stubs._FILES.values() if f.mime_type.startswith("video/")]
    assert len(video_files) == 1
    path = video_files[0].path
    stubs.EVENTS.clear()

    r = client.post(f"/api/workflows/{wid}/analyze")
    assert r.json()["data"]["status"] == "analyzed"
    assert not path.exists()  # recording removed once steps are extracted
    assert any("recording deleted" in e.get("action", "").lower() for e in stubs.EVENTS)
    # The descriptor stays so the summary and evidence timestamps still make sense.
    assert client.get(f"/api/workflows/{wid}/inputs").json()["data"]["video"]["durationSec"] == 302


def test_recording_deleted_after_an_api_restart(client):
    """The file list is memory only; after a restart the recording is found on disk by its id."""
    wid = new_workflow(client)
    m = meta(modes=["text", "video"], video={"durationSec": 302})
    upload(client, wid, m, [("video", ("r.mp4", MP4))])
    (path,) = [f.path for f in stubs._FILES.values() if f.mime_type.startswith("video/")]
    stubs._FILES.clear()  # what a restart does

    assert client.post(f"/api/workflows/{wid}/analyze").json()["data"]["status"] == "analyzed"
    assert not path.exists()


def test_screenshot_served_after_an_api_restart(client):
    wid = new_workflow(client)
    m = meta(modes=["screenshots"], text=None, screenshots=[{}])
    upload(client, wid, m, [("screenshots", ("a.png", PNG))])
    sid = client.get(f"/api/workflows/{wid}/inputs").json()["data"]["screenshots"][0]["id"]
    stubs._FILES.clear()
    r = client.get(f"/api/workflows/{wid}/screenshots/{sid}")
    assert r.status_code == 200 and r.content == PNG


def test_stored_file_lookup_stays_inside_the_storage_folder():
    for bad in ["../x", "file_../../etc", "file_ABCDEF0123", "*", "file_0123456789/.."]:
        assert stubs._on_disk(bad) is None
        stubs.delete(bad)  # never raises, never touches anything


def test_recording_kept_when_more_information_is_needed(client):
    wid = new_workflow(client)
    m = meta(modes=["screenshots"], text=None, screenshots=[{}])
    upload(client, wid, m, [("screenshots", ("a.png", PNG))])
    r = client.post(f"/api/workflows/{wid}/analyze")
    assert r.json()["data"]["status"] == "needs_info"
    assert len(stubs._FILES) == 1  # nothing deleted on the needs_info path


def test_workflow_delete_removes_files(client, tmp_path):
    wid = new_workflow(client)
    upload(client, wid, meta(modes=["screenshots"], screenshots=[{}]), [("screenshots", ("a.png", PNG))])
    assert storage_files(tmp_path)
    client.delete(f"/api/workflows/{wid}")
    assert storage_files(tmp_path) == []


def test_image_loader_only_serves_this_workflow(client, session):
    w1, w2 = new_workflow(client), new_workflow(client)
    m = meta(modes=["screenshots"], screenshots=[{}])
    s1 = upload(client, w1, m, [("screenshots", ("a.png", PNG))]).json()["data"]["screenshots"][0]["id"]
    upload(client, w2, m, [("screenshots", ("b.png", JPEG))])
    session.expire_all()
    assert inputs_service.image_loader(session, w1)(s1) == PNG
    with pytest.raises(stubs.AppError):
        inputs_service.image_loader(session, w2)(s1)


def test_sniff():
    assert inputs_service.sniff(PNG) == "image/png"
    assert inputs_service.sniff(JPEG) == "image/jpeg"
    assert inputs_service.sniff(b"RIFF\x00\x00\x00\x00WEBPVP8 ") == "image/webp"
    assert inputs_service.sniff(MP4) == "video/mp4"
    assert inputs_service.sniff(b"\x1a\x45\xdf\xa3rest") == "video/webm"
    assert inputs_service.sniff(GIF) is None
