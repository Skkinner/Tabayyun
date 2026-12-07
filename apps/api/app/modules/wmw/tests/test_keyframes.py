"""WBS 4.4.3 — the recording's key moments are kept as thumbnails after it is deleted.

The analysis page shows them in the keyframe strip; the recording itself is still removed once
its steps are extracted (privacy promise on the input page).
"""

import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")

from app.modules.wmw import stubs  # noqa: E402
from app.modules.wmw.services import keyframes, video  # noqa: E402

from .test_inputs import TEXT, meta, new_workflow, upload  # noqa: E402
from .test_video import routine, write_video  # noqa: E402

JPEG = b"\xff\xd8"


@pytest.fixture
def recording(tmp_path):
    return write_video(tmp_path / "routine.mp4", routine(3)).read_bytes()


def _analyze_with_video(client, data: bytes) -> str:
    wid = new_workflow(client)
    m = meta(modes=["text", "video"], text=TEXT, video={"durationSec": 30})
    r = upload(client, wid, m, [("video", ("routine.mp4", data, "video/mp4"))]).json()
    assert r["ok"], r
    assert client.post(f"/api/workflows/{wid}/analyze").json()["ok"]
    return wid


def test_thumbnail_is_a_small_jpeg():
    big = cv2.imencode(".png", np.full((720, 1280, 3), 200, np.uint8))[1].tobytes()
    thumb = keyframes.thumbnail(big)
    assert thumb[:2] == JPEG
    img = cv2.imdecode(np.frombuffer(thumb, np.uint8), cv2.IMREAD_COLOR)
    assert img.shape[1] == keyframes.THUMB_WIDTH and img.shape[0] == 180


def test_thumbnail_is_blurred_so_personal_data_cannot_be_read():
    """WBS 4.3.2: only blurred keyframes are kept. An ID and a phone number must not survive."""
    page = np.full((720, 1280, 3), 255, np.uint8)
    for i, text in enumerate(["National ID 1098765432", "Phone 0551234567", "Invoice INV-2026-0042"]):
        cv2.putText(page, text, (60, 160 + 160 * i), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (0, 0, 0), 5)
    png = cv2.imencode(".png", page)[1].tobytes()
    thumb = cv2.imdecode(np.frombuffer(keyframes.thumbnail(png), np.uint8), cv2.IMREAD_GRAYSCALE)
    small = cv2.resize(page, thumb.shape[::-1], interpolation=cv2.INTER_AREA)
    sharp = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

    def edges(img):
        return cv2.Laplacian(img, cv2.CV_64F).var()

    assert edges(thumb) < edges(sharp) / 100, (edges(thumb), edges(sharp))
    # No black glyph strokes are left, only a soft grey band where the text was.
    assert thumb.min() > 150, thumb.min()


def test_scan_is_cached_per_file(tmp_path):
    path = write_video(tmp_path / "r.mp4", routine(2))
    assert video.scan_video(path) is video.scan_video(path)


def test_scan_cache_cleared_when_the_recording_is_deleted(client, recording):
    _analyze_with_video(client, recording)
    assert video._SCAN_CACHE == {}


def test_keyframes_survive_the_deleted_recording(client, recording):
    wid = _analyze_with_video(client, recording)
    assert client.get(f"/api/workflows/{wid}/inputs").json()["data"]  # inputs kept
    kfs = client.get(f"/api/workflows/{wid}/keyframes").json()["data"]
    assert 1 <= len(kfs) <= video.MAX_KEYFRAMES
    assert [k["index"] for k in kfs] == list(range(len(kfs)))
    assert all(k["endSec"] >= k["startSec"] >= 0 for k in kfs)
    assert [k["startSec"] for k in kfs] == sorted(k["startSec"] for k in kfs)
    img = client.get(f"/api/workflows/{wid}/keyframes/0")
    assert img.status_code == 200 and img.headers["content-type"] == "image/jpeg"
    assert img.content[:2] == JPEG
    assert client.get(f"/api/workflows/{wid}/keyframes/99").status_code == 404
    assert img.headers["cache-control"] == "no-store"

    # An API restart forgets the in-memory file list; the thumbnails are found on disk.
    stubs._FILES.clear()
    assert client.get(f"/api/workflows/{wid}/keyframes/0").content == img.content

    # The recording is gone, the thumbnails stay through a re-analysis.
    assert client.post(f"/api/workflows/{wid}/analyze").json()["ok"]
    assert len(client.get(f"/api/workflows/{wid}/keyframes").json()["data"]) == len(kfs)


def test_inputs_without_a_recording_clear_the_keyframes(client, recording):
    wid = _analyze_with_video(client, recording)
    assert client.get(f"/api/workflows/{wid}/keyframes").json()["data"]
    assert upload(client, wid, meta(modes=["text"], text=TEXT)).json()["ok"]
    client.post(f"/api/workflows/{wid}/analyze")
    assert client.get(f"/api/workflows/{wid}/keyframes").json()["data"] == []


def test_keyframes_go_with_the_workflow(client, recording):
    wid = _analyze_with_video(client, recording)
    assert client.delete(f"/api/workflows/{wid}").json()["ok"]
    assert client.get(f"/api/workflows/{wid}/keyframes").status_code == 404
