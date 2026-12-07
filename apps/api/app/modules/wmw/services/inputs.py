"""Workflow inputs (WBS 4.3.2). Owner: Member 4.

Two ways to save the inputs of one workflow:

* ``save_metadata`` — JSON WorkflowInput (mock mode, demo fixtures, tests).
* ``save_upload``  — multipart upload: the real screenshot / video / supporting files are
  stored through core storage (wmw stub until M1's release) and the WorkflowInput is built
  on the server from what was actually received (type sniffed from the bytes, real size).

Privacy (plan section 31, risk "recordings"): the screen recording is deleted as soon as the
steps have been extracted (``delete_recording``); the deletion is logged and emitted as an
event. Keyframes are kept (blurred) by the video pipeline (WBS 4.4.2, Day 3).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path, PurePath

from pydantic import Field as PydField
from sqlalchemy import JSON, Column
from sqlmodel import Field, Session, SQLModel

from .. import stubs
from ..schemas import (
    MAX_ANNOTATIONS,
    Annotation,
    CamelModel,
    InputMode,
    Screenshot,
    SupportingFile,
    TextInput,
    VideoInput,
    WorkflowInput,
)
from ..stubs import AppError, now_iso

log = logging.getLogger("talia.wmw.inputs")

MAX_SCREENSHOTS = 20
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_VIDEO_BYTES = 200 * 1024 * 1024
MAX_SUPPORTING_FILES = 5
MAX_SUPPORTING_BYTES = 10 * 1024 * 1024
MIN_TEXT_CHARS = 1

SUPPORTING_KINDS = {"pdf", "xlsx", "xls", "csv", "docx", "txt"}


class WorkflowInputRow(SQLModel, table=True):
    __tablename__ = "wmw_workflow_input"

    workflow_id: str = Field(primary_key=True)
    data: dict = Field(sa_column=Column(JSON, nullable=False))
    # Server-only bookkeeping, never sent to the client: {"video": file_id, "supporting": {name: id},
    # "videoDeletedAt": iso}. Screenshot file ids are the Screenshot.id values in ``data``.
    files: dict = Field(default_factory=dict, sa_column=Column(JSON, nullable=False, default=dict))
    updated_at: str


# ------------------------------------------------------------------ validation


def validate(inp: WorkflowInput) -> None:
    if not inp.modes:
        raise AppError("VALIDATION", "Choose at least one input method.")
    if len(set(inp.modes)) != len(inp.modes):
        raise AppError("VALIDATION", "Each input method can be chosen once.")
    if not inp.privacy_acknowledged:
        raise AppError("VALIDATION", "Acknowledge the privacy notice.")
    shots = inp.screenshots or []
    if len(shots) > MAX_SCREENSHOTS:
        raise AppError("VALIDATION", f"At most {MAX_SCREENSHOTS} screenshots.", {"max": MAX_SCREENSHOTS})
    for s in shots:
        if s.size_bytes > MAX_IMAGE_BYTES:
            raise AppError("FILE_TOO_LARGE", f"{s.file_name} is larger than 10 MB.", {"file": s.file_name})
    if inp.video and inp.video.size_bytes > MAX_VIDEO_BYTES:
        raise AppError(
            "FILE_TOO_LARGE", f"{inp.video.file_name} is larger than 200 MB.", {"file": inp.video.file_name}
        )
    if len(inp.supporting_files or []) > MAX_SUPPORTING_FILES:
        raise AppError("VALIDATION", f"At most {MAX_SUPPORTING_FILES} supporting files.")
    # Every chosen mode needs content (the analysis agent decides whether it is *enough*).
    missing: list[str] = []
    if "text" in inp.modes and not (inp.text and inp.text.description.strip()):
        missing.append("text")
    if "screenshots" in inp.modes and not shots:
        missing.append("screenshots")
    if "video" in inp.modes and not inp.video:
        missing.append("video")
    if missing:
        raise AppError("VALIDATION", "A chosen input method has no content.", {"modes": missing})


# ------------------------------------------------------------------ JSON metadata


def _write(session: Session, inp: WorkflowInput, files: dict) -> WorkflowInput:
    row = session.get(WorkflowInputRow, inp.workflow_id)
    data = inp.model_dump(by_alias=True, exclude_none=True, mode="json")
    if row:
        row.data, row.files, row.updated_at = data, files, now_iso()
    else:
        row = WorkflowInputRow(workflow_id=inp.workflow_id, data=data, files=files, updated_at=now_iso())
    session.add(row)
    session.commit()
    return inp


def save_metadata(session: Session, inp: WorkflowInput) -> WorkflowInput:
    validate(inp)
    row = session.get(WorkflowInputRow, inp.workflow_id)
    return _write(session, inp, dict(row.files) if row else {})


def get(session: Session, workflow_id: str) -> WorkflowInput | None:
    row = session.get(WorkflowInputRow, workflow_id)
    return WorkflowInput.model_validate(row.data) if row else None


def files_of(session: Session, workflow_id: str) -> dict:
    row = session.get(WorkflowInputRow, workflow_id)
    return dict(row.files) if row else {}


# ------------------------------------------------------------------ multipart upload


@dataclass
class Upload:
    """One received file, already read with a size cap by the router."""

    name: str
    data: bytes
    truncated: bool = False  # True when the client sent more than the cap allowed


class ScreenshotMeta(CamelModel):
    id: str | None = None  # set → keep this already-uploaded screenshot
    description: str | None = PydField(default=None, max_length=1000)
    annotations: list[Annotation] | None = PydField(default=None, max_length=MAX_ANNOTATIONS)


class VideoMeta(CamelModel):
    duration_sec: float = PydField(ge=0, le=4 * 3600)


class UploadMeta(CamelModel):
    """The ``meta`` form field: everything except the file bytes."""

    modes: list[InputMode]
    privacy_acknowledged: bool
    text: TextInput | None = None
    overall_description: str | None = PydField(default=None, max_length=4000)
    # Ordered: an item with ``id`` keeps an existing screenshot, an item without consumes the
    # next file of the ``screenshots`` form field.
    screenshots: list[ScreenshotMeta] = PydField(default_factory=list)
    # Present + ``video`` file → new recording; present without file → keep the current one.
    video: VideoMeta | None = None
    keep_supporting_files: list[str] = PydField(default_factory=list)
    frequency_per_day: float | None = PydField(default=None, ge=0)
    manual_seconds_per_run: float | None = PydField(default=None, ge=0)


def sniff(data: bytes) -> str | None:
    """Real media type from the first bytes; the client's Content-Type is not trusted."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[4:8] == b"ftyp":
        return "video/mp4"
    if data.startswith(b"\x1a\x45\xdf\xa3"):
        return "video/webm"
    return None


def _safe_name(name: str) -> str:
    # Keep the display name only; never use it as a path.
    base = PurePath(name.replace("\\", "/")).name.strip() or "file"
    return base[:200]


def _check_image(u: Upload) -> str:
    if u.truncated or len(u.data) > MAX_IMAGE_BYTES:
        raise AppError("FILE_TOO_LARGE", f"{u.name} is larger than 10 MB.", {"file": u.name, "maxMb": 10})
    mime = sniff(u.data)
    if mime not in ("image/png", "image/jpeg", "image/webp"):
        raise AppError("UNSUPPORTED_FILE", f"{u.name} is not a PNG, JPEG or WebP image.", {"file": u.name})
    return mime


def _check_video(u: Upload) -> str:
    if u.truncated or len(u.data) > MAX_VIDEO_BYTES:
        raise AppError("FILE_TOO_LARGE", f"{u.name} is larger than 200 MB.", {"file": u.name, "maxMb": 200})
    mime = sniff(u.data)
    if mime not in ("video/mp4", "video/webm"):
        raise AppError("UNSUPPORTED_FILE", f"{u.name} is not an MP4 or WebM video.", {"file": u.name})
    return mime


def _check_supporting(u: Upload) -> str:
    if u.truncated or len(u.data) > MAX_SUPPORTING_BYTES:
        raise AppError("FILE_TOO_LARGE", f"{u.name} is larger than 10 MB.", {"file": u.name, "maxMb": 10})
    kind = PurePath(u.name).suffix.lower().lstrip(".")
    if kind not in SUPPORTING_KINDS:
        raise AppError(
            "UNSUPPORTED_FILE",
            f"{u.name}: supporting files must be {', '.join(sorted(SUPPORTING_KINDS))}.",
            {"file": u.name},
        )
    return kind


def _store(u: Upload, mime: str, workflow_id: str) -> stubs.StoredFile:
    try:
        return stubs.save(u.data, name=_safe_name(u.name), mime_type=mime, workflow_id=workflow_id)
    except AppError:
        raise
    except Exception as e:  # disk full, permissions …
        log.exception("upload failed for workflow %s", workflow_id)
        raise AppError("UPLOAD_FAILED", f"Could not save {u.name}. Try again.", {"file": u.name}) from e


def save_upload(
    session: Session,
    workflow_id: str,
    meta: UploadMeta,
    *,
    screenshots: list[Upload] | None = None,
    video: Upload | None = None,
    supporting: list[Upload] | None = None,
) -> WorkflowInput:
    """Validate everything first, then store new files, then drop files no longer referenced."""
    screenshots, supporting = screenshots or [], supporting or []
    previous = get(session, workflow_id)
    prev_files = files_of(session, workflow_id)
    prev_shots = {s.id: s for s in (previous.screenshots or [])} if previous else {}

    # ---- 1. validate (nothing is written before this block passes)
    new_items = [m for m in meta.screenshots if not m.id]
    if len(new_items) != len(screenshots):
        raise AppError(
            "VALIDATION",
            "The screenshot list does not match the uploaded files.",
            {"expected": len(new_items), "received": len(screenshots)},
        )
    if len(meta.screenshots) > MAX_SCREENSHOTS:
        raise AppError("VALIDATION", f"At most {MAX_SCREENSHOTS} screenshots.", {"max": MAX_SCREENSHOTS})
    for m in meta.screenshots:
        if m.id and m.id not in prev_shots:
            raise AppError("VALIDATION", "A kept screenshot no longer exists.", {"id": m.id})
    shot_mimes = [_check_image(u) for u in screenshots]

    video_mime = None
    if video is not None:
        if meta.video is None:
            raise AppError("VALIDATION", "Send the video duration with the recording.")
        video_mime = _check_video(video)
    elif meta.video is not None and not (previous and previous.video):
        raise AppError("VALIDATION", "No recording to keep; upload the video again.")

    prev_support = {f.name: f for f in (previous.supporting_files or [])} if previous else {}
    for name in meta.keep_supporting_files:
        if name not in prev_support:
            raise AppError("VALIDATION", "A kept supporting file no longer exists.", {"name": name})
    if len(meta.keep_supporting_files) + len(supporting) > MAX_SUPPORTING_FILES:
        raise AppError("VALIDATION", f"At most {MAX_SUPPORTING_FILES} supporting files.")
    support_kinds = [_check_supporting(u) for u in supporting]

    # ---- 2. build the WorkflowInput as it will be after the save (validated before storing)
    shots_out: list[Screenshot] = []
    pending: list[tuple[int, Upload, str]] = []
    uploads = iter(zip(screenshots, shot_mimes, strict=True))
    for order, m in enumerate(meta.screenshots, start=1):
        if m.id:
            kept = prev_shots[m.id]
            shots_out.append(
                kept.model_copy(
                    update={"order": order, "description": m.description, "annotations": m.annotations}
                )
            )
        else:
            u, mime = next(uploads)
            pending.append((len(shots_out), u, mime))
            shots_out.append(
                Screenshot(
                    id="pending",
                    file_name=_safe_name(u.name),
                    mime_type=mime,
                    size_bytes=len(u.data),
                    order=order,
                    description=m.description,
                    annotations=m.annotations,
                )
            )

    if video is not None:
        video_out = VideoInput(
            file_name=_safe_name(video.name),
            mime_type=video_mime,
            size_bytes=len(video.data),
            duration_sec=meta.video.duration_sec,
        )
    elif meta.video is not None and previous and previous.video:
        video_out = previous.video
    else:
        video_out = None

    support_out = [prev_support[n] for n in meta.keep_supporting_files] + [
        SupportingFile(name=_safe_name(u.name), size_bytes=len(u.data), kind=k)
        for u, k in zip(supporting, support_kinds, strict=True)
    ]

    inp = WorkflowInput(
        workflow_id=workflow_id,
        modes=meta.modes,
        privacy_acknowledged=meta.privacy_acknowledged,
        text=meta.text,
        screenshots=shots_out or None,
        overall_description=meta.overall_description,
        video=video_out,
        supporting_files=support_out or None,
        frequency_per_day=meta.frequency_per_day,
        manual_seconds_per_run=meta.manual_seconds_per_run,
    )
    validate(inp)

    # ---- 3. store new files (roll back what was stored if one fails)
    stored: list[str] = []
    files: dict = {k: v for k, v in prev_files.items() if k not in ("video", "supporting")}
    try:
        for idx, u, mime in pending:
            f = _store(u, mime, workflow_id)
            stored.append(f.id)
            shots_out[idx] = shots_out[idx].model_copy(update={"id": f.id})
        if video is not None:
            f = _store(video, video_mime, workflow_id)
            stored.append(f.id)
            files["video"] = f.id
            files.pop("videoDeletedAt", None)
        elif video_out is not None and "video" in prev_files:
            files["video"] = prev_files["video"]
        prev_support_ids = prev_files.get("supporting", {})
        support_ids = {n: prev_support_ids[n] for n in meta.keep_supporting_files if n in prev_support_ids}
        for u, kind in zip(supporting, support_kinds, strict=True):
            f = _store(u, f"application/x-{kind}", workflow_id)
            stored.append(f.id)
            support_ids[_safe_name(u.name)] = f.id
        if support_ids:
            files["supporting"] = support_ids
    except AppError:
        for fid in stored:
            stubs.delete(fid)
        raise

    inp = inp.model_copy(update={"screenshots": shots_out or None})

    # ---- 4. drop files the new input no longer references
    keep_ids = {s.id for s in shots_out} | set(files.get("supporting", {}).values())
    if "video" in files:
        keep_ids.add(files["video"])
    old_ids = set(prev_shots) | set(prev_files.get("supporting", {}).values())
    if "video" in prev_files:
        old_ids.add(prev_files["video"])
    for fid in old_ids - keep_ids:
        stubs.delete(fid)

    return _write(session, inp, files)


# ------------------------------------------------------------------ privacy


def delete_recording(session: Session, workflow_id: str, *, reason: str = "steps_extracted") -> bool:
    """Delete the stored screen recording once steps are extracted. Returns True if one was deleted.

    The WorkflowInput keeps the video descriptor (name, size, duration) so the summary and the
    evidence timestamps still make sense; only the file is removed.
    """
    row = session.get(WorkflowInputRow, workflow_id)
    if not row or "video" not in (row.files or {}):
        return False
    fid = row.files["video"]
    stubs.delete(fid)
    from . import video as video_service  # the scan cache holds frames of the recording

    video_service.clear_scan_cache()
    files = {k: v for k, v in row.files.items() if k != "video"}
    files["videoDeletedAt"] = now_iso()
    row.files = files
    session.add(row)
    session.commit()
    log.info("recording deleted: workflow=%s file=%s reason=%s", workflow_id, fid, reason)
    stubs.emit(
        {
            "agent": "workflow_analysis",
            "scope": {"workflowId": workflow_id},
            "action": "Screen recording deleted after step extraction",
            "status": "succeeded",
        }
    )
    return True


def image_loader(session: Session, workflow_id: str):
    """Loader for the analysis agent: screenshot id → bytes (only this workflow's files)."""
    inp = get(session, workflow_id)
    allowed = {s.id for s in (inp.screenshots or [])} if inp else set()

    def load(screenshot_id: str) -> bytes:
        if screenshot_id not in allowed:
            raise AppError("NOT_FOUND", "Screenshot not found.", status=404)
        return stubs.open_for_module(screenshot_id).read_bytes()

    return load


def video_loader(session: Session, workflow_id: str):
    """Loader for the analysis agent: path of this workflow's stored recording, or None."""
    files = files_of(session, workflow_id)

    def load() -> Path | None:
        fid = files.get("video")
        if not fid or files.get("videoDeletedAt"):
            return None
        try:
            return stubs.open_for_module(fid)
        except AppError:
            return None

    return load
