"""WBS 4.4.2 — video pipeline: keyframes, screen states, loop, and the video node of the agent.

A small synthetic recording is drawn in each test (no binary fixture in git). The real Demo B
recording (12 MB, not committed) is used when present: ``python data/demo_b/generate_assets.py
--video`` creates it.
"""

from pathlib import Path
from types import SimpleNamespace

import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")

from app.modules.wmw import stubs  # noqa: E402
from app.modules.wmw.schemas import VisionAnalysis, WorkflowInput  # noqa: E402
from app.modules.wmw.services import video  # noqa: E402

DEMO_B = Path(__file__).resolve().parents[4] / "data" / "demo_b"
RECORDING = DEMO_B / "invoice_routine.mp4"
W, H = 640, 360
APPS = {"Mail": (40, 90, 200), "Viewer": (200, 200, 200), "Sheet": (60, 150, 60)}


def screen(app: str, *, highlight: bool = False, rows: int = 0, cursor: tuple[int, int] | None = None):
    img = np.full((H, W, 3), 245, np.uint8)
    cv2.rectangle(img, (0, 0), (W, 40), APPS[app], -1)  # title bar in the app's colour
    cv2.putText(img, app, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    for r in range(rows):
        cv2.putText(img, f"row {r}", (20, 80 + 18 * r), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (30, 30, 30), 1)
    if highlight:
        cv2.rectangle(img, (100, 150), (420, 185), (80, 200, 255), -1)  # selected text
    if cursor:
        cv2.circle(img, cursor, 4, (0, 0, 0), -1)
    return img


def write_video(path: Path, plan: list[tuple[np.ndarray, float]], fps: int = 4) -> Path:
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    for img, secs in plan:
        for f in range(round(secs * fps)):
            frame = img.copy()
            cv2.circle(frame, (300 + 3 * f, 250), 4, (0, 0, 0), -1)  # moving cursor must not split
            vw.write(frame)
    vw.release()
    return path


def routine(loops: int) -> list[tuple[np.ndarray, float]]:
    plan = []
    for k in range(loops):
        plan += [
            (screen("Mail", rows=k % 3), 3.0),
            (screen("Viewer", highlight=True), 4.0),
            (screen("Sheet", rows=k + 2), 3.0),
        ]
    return plan


# ------------------------------------------------------------------ pipeline


def test_loop_found_in_synthetic_recording(tmp_path):
    path = write_video(tmp_path / "r.mp4", routine(4))
    scan = video.scan_video(path)
    assert len(scan.segments) == 12, [(s.start_sec, s.end_sec) for s in scan.segments]
    assert scan.loop is not None
    assert (scan.loop.length, scan.loop.repeats) == (3, 4)
    assert scan.loop.seconds_per_repetition == pytest.approx(10, abs=1)
    assert scan.loop.step_seconds == pytest.approx([3, 4, 3], abs=1)
    # Only the first iteration goes to the vision model.
    assert [k.start_sec for k in scan.keyframes] == pytest.approx([0, 3, 7], abs=1)
    assert all(k.image.startswith(b"\x89PNG") for k in scan.keyframes)


def test_small_highlight_is_a_new_screen_but_cursor_is_not(tmp_path):
    plan = [(screen("Viewer"), 3.0), (screen("Viewer", highlight=True), 3.0), (screen("Sheet"), 3.0)]
    scan = video.scan_video(write_video(tmp_path / "h.mp4", plan))
    assert len(scan.segments) == 3
    assert scan.loop is None
    assert len(scan.keyframes) == 3


def test_flash_shorter_than_a_second_is_folded(tmp_path):
    plan = [(screen("Mail"), 3.0), (screen("Viewer"), 0.25), (screen("Sheet"), 3.0)]
    scan = video.scan_video(write_video(tmp_path / "f.mp4", plan), sample_fps=4)
    assert len(scan.segments) == 2


def test_keyframes_capped_and_spread_without_loop(tmp_path):
    plan = []
    for i in range(14):  # 14 different screens, nothing repeats
        img = screen("Mail", rows=i)
        cv2.rectangle(img, (0, 0), (W, 40), (i * 18 % 256, 255 - i * 15, (i * 70) % 256), -1)
        cv2.rectangle(img, (0, 300), (W, H), (i * 18 % 256, (i * 40) % 256, 255 - i * 15), -1)
        plan.append((img, 2.0))
    scan = video.scan_video(write_video(tmp_path / "c.mp4", plan), max_keyframes=5)
    assert len(scan.segments) == 14 and scan.loop is None
    assert len(scan.keyframes) == 5
    assert scan.keyframes[0].index == 0 and scan.keyframes[-1].index == 13


def test_unreadable_file_is_unsupported(tmp_path):
    bad = tmp_path / "x.mp4"
    bad.write_bytes(b"not a video")
    with pytest.raises(stubs.AppError) as e:
        video.scan_video(bad)
    assert e.value.code == "UNSUPPORTED_FILE"


def test_fmt_time():
    assert (
        video.fmt_time(0) == "00:00" and video.fmt_time(83.9) == "01:23" and video.fmt_time(3725) == "1:02:05"
    )


@pytest.mark.skipif(not RECORDING.exists(), reason="Demo B recording not generated")
def test_demo_b_recording_acceptance():
    """Acceptance 4.4.2: the 6-step loop and its repeat count (± 1); < 2 min for 5 min."""
    scan = video.scan_video(RECORDING)
    assert scan.loop is not None
    assert scan.loop.length == 6
    assert abs(scan.loop.repeats - 11) <= 1
    assert scan.loop.seconds_per_repetition == pytest.approx(27.5, abs=1)
    assert scan.loop.step_seconds == pytest.approx([4.0, 4.5, 4.0, 5.0, 6.0, 4.0], abs=1)
    assert len(scan.keyframes) == 6
    assert scan.runtime_sec < 120


# ------------------------------------------------------------------ agent video node


def test_video_node_builds_one_iteration_with_the_loop(tmp_path):
    pytest.importorskip("langgraph")
    from app.modules.wmw.agents import analysis

    path = write_video(tmp_path / "r.mp4", routine(5))
    actions = iter(
        [("Mail", "Open next message"), ("Viewer", "Copy the reference"), ("Sheet", "Paste into the sheet")]
    )
    calls: list[str] = []

    def llm(schema, prompt, images=(), *, route, user=None, **kw):
        calls.append(route)
        assert schema is VisionAnalysis and images and images[0].startswith(b"\x89PNG")
        ref = user.split("Image ref: ")[1].split("\n")[0]
        app, action = next(actions)
        return SimpleNamespace(
            output=VisionAnalysis(ref=ref, application=app, likely_action=action, confidence=0.9)
        )

    inp = WorkflowInput.model_validate(
        {
            "workflowId": "wf1",
            "modes": ["video"],
            "privacyAcknowledged": True,
            "video": {"fileName": "r.mp4", "mimeType": "video/mp4", "sizeBytes": 1, "durationSec": 50},
        }
    )
    r = analysis.analyze("wf1", inp, llm=llm, load_video=lambda: path, mode="live")
    assert calls == ["analysis_vision"] * 3  # one vision call per screen of one iteration
    assert r.status == "analyzed" and r.combination == "C3"
    assert [s.description for s in r.steps] == [
        "Open next message",
        "Copy the reference",
        "Paste into the sheet",
    ]
    assert all(s.repeated and s.repetition_group == "rep-1" for s in r.steps)
    assert [s.estimated_seconds for s in r.steps] == pytest.approx([3, 4, 3], abs=1)
    ev = r.steps[1].evidence[0]
    assert ev.source == "video" and ev.ref == "t=00:03" and ev.start_sec == pytest.approx(3, abs=1)
    rep = r.repetitions[0]
    assert (rep.loop_length, rep.repeat_count) == (3, 5)
    assert rep.seconds_per_repetition == pytest.approx(10, abs=1)


def test_video_node_skips_when_recording_already_deleted():
    pytest.importorskip("langgraph")
    from app.modules.wmw.agents import analysis

    inp = WorkflowInput.model_validate(
        {
            "workflowId": "wf1",
            "modes": ["video"],
            "privacyAcknowledged": True,
            "video": {"fileName": "r.mp4", "mimeType": "video/mp4", "sizeBytes": 1, "durationSec": 50},
        }
    )
    r = analysis.analyze(
        "wf1", inp, llm=lambda *a, **k: pytest.fail("no LLM call"), load_video=lambda: None, mode="live"
    )
    assert r.status == "needs_info" and r.steps == []
