"""Keyframe thumbnails kept after the recording is deleted (WBS 4.4.3). Owner: Member 4.

The recording itself is deleted once its steps are extracted (privacy promise on the input
page). The analysis page still needs to show *where* in the recording each step came from, so
the key moments found by the video pipeline (at most 30, one loop when there is one) are kept
as small, fully blurred JPEG thumbnails (WBS 4.3.2: only blurred keyframes may be kept after the
recording is deleted). The blur is strong enough that text such as IDs, phone numbers or names
can't be read; the thumbnail only shows the screen's layout. They go with the workflow when it
is deleted and are replaced when a new recording is analysed.

Scanning is OpenCV only (no model call), so it runs in mock and live mode alike; the scan is
cached in services/video.py, so the live analysis graph does not read the recording twice.
"""

from __future__ import annotations

import logging
from pathlib import Path

from sqlmodel import Field, Session, SQLModel, select

from .. import stubs
from ..schemas import CamelModel
from . import video as video_service

log = logging.getLogger(__name__)

THUMB_WIDTH = 320  # px; enough to recognise the screen, small enough to keep
JPEG_QUALITY = 80
BLUR_WIDTH = 24  # px; the image is shrunk to this width and back, which removes every glyph


class KeyframeRow(SQLModel, table=True):
    __tablename__ = "wmw_keyframe"

    id: str = Field(primary_key=True)
    workflow_id: str = Field(index=True)
    idx: int
    start_sec: float
    end_sec: float
    file_id: str


class KeyframeInfo(CamelModel):
    index: int
    start_sec: float
    end_sec: float


def thumbnail(image: bytes) -> bytes:
    """Any OpenCV-readable image → blurred JPEG at most THUMB_WIDTH wide (aspect kept).

    The whole image is blurred (personal data can be anywhere on screen): shrinking to
    BLUR_WIDTH px keeps only the layout's colours, the Gaussian blur hides the pixel blocks.
    """
    import cv2  # "modules" extra, like services/video.py
    import numpy as np

    frame = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError("not an image")
    h, w = frame.shape[:2]
    if w > THUMB_WIDTH:
        frame = cv2.resize(frame, (THUMB_WIDTH, round(h * THUMB_WIDTH / w)), interpolation=cv2.INTER_AREA)
    frame = _blur(cv2, frame)
    ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    if not ok:
        raise ValueError("could not encode the thumbnail")
    return jpg.tobytes()


def _blur(cv2, frame):
    h, w = frame.shape[:2]
    small_w = min(BLUR_WIDTH, w)
    small = cv2.resize(frame, (small_w, max(1, round(h * small_w / w))), interpolation=cv2.INTER_AREA)
    frame = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(frame, (0, 0), sigmaX=max(2.0, w / 80))


def _rows(session: Session, workflow_id: str) -> list[KeyframeRow]:
    rows = session.exec(select(KeyframeRow).where(KeyframeRow.workflow_id == workflow_id)).all()
    return sorted(rows, key=lambda r: r.idx)


def delete_for_workflow(session: Session, workflow_id: str) -> None:
    for r in _rows(session, workflow_id):
        stubs.delete(r.file_id)
        session.delete(r)
    session.commit()


def save(session: Session, workflow_id: str, keyframes: list[video_service.Keyframe]) -> list[KeyframeInfo]:
    """Replace this workflow's keyframes with thumbnails of ``keyframes`` (in time order)."""
    delete_for_workflow(session, workflow_id)
    for i, kf in enumerate(sorted(keyframes, key=lambda k: k.start_sec)):
        stored = stubs.save(
            thumbnail(kf.image),
            name=f"keyframe-{i + 1:02d}.jpg",
            mime_type="image/jpeg",
            workflow_id=workflow_id,
        )
        session.add(
            KeyframeRow(
                id=stubs.new_id("kf"),
                workflow_id=workflow_id,
                idx=i,
                start_sec=round(kf.start_sec, 2),
                end_sec=round(kf.end_sec, 2),
                file_id=stored.id,
            )
        )
    session.commit()
    return list_for(session, workflow_id)


def save_from_recording(session: Session, workflow_id: str, path: Path) -> list[KeyframeInfo]:
    """Scan the stored recording and keep its key moments. Never fails the analysis."""
    try:
        return save(session, workflow_id, video_service.scan_video(path).keyframes)
    except Exception:  # noqa: BLE001 — an unreadable recording is reported by the analysis itself
        log.warning("Could not keep keyframes for %s", workflow_id, exc_info=True)
        return list_for(session, workflow_id)


def list_for(session: Session, workflow_id: str) -> list[KeyframeInfo]:
    return [
        KeyframeInfo(index=r.idx, start_sec=r.start_sec, end_sec=r.end_sec)
        for r in _rows(session, workflow_id)
    ]


def image(session: Session, workflow_id: str, index: int) -> bytes:
    row = next((r for r in _rows(session, workflow_id) if r.idx == index), None)
    if row is None:
        raise stubs.AppError("NOT_FOUND", "Keyframe not found.", status=404)
    return stubs.open_for_module(row.file_id).read_bytes()
