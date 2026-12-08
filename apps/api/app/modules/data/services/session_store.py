"""Cleaning and matching decisions kept on disk, so they survive an API restart (review item 5).

One small JSON file per session in the storage volume (`STORAGE_DIR/data-sessions/`). When a session
is planned again after a restart, the saved decisions are replayed. Personal data is never saved:
only operation ids, decisions, column names and the hospital spellings of the match decisions.
Set TALIA_DATA_STATE=off to disable it (the module tests do, so each test starts clean).
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
from pathlib import Path

log = logging.getLogger("talia.data.state")


def enabled() -> bool:
    return os.environ.get("TALIA_DATA_STATE", "on").lower() not in ("off", "0", "false")


def _folder() -> Path:
    if os.environ.get("STORAGE_DIR"):   # read each time, so tests (and a changed setting) are honoured
        return Path(os.environ["STORAGE_DIR"]) / "data-sessions"
    try:
        from app.core.config import get_settings

        root = Path(get_settings().storage_dir)
    except Exception:  # noqa: BLE001 — no core settings: a temp folder
        root = Path(tempfile.gettempdir()) / "talia-data"
    return root / "data-sessions"


def _path(kind: str, *key: str) -> Path:
    digest = hashlib.sha1("|".join(key).encode("utf-8")).hexdigest()[:20]
    return _folder() / f"{kind}_{digest}.json"


def save(kind: str, key: tuple[str, ...], data: dict) -> None:
    if not enabled():
        return
    try:
        path = _path(kind, *key)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
    except OSError as exc:
        log.warning("%s state not saved: %s", kind, exc)


def load(kind: str, key: tuple[str, ...]) -> dict | None:
    if not enabled():
        return None
    try:
        path = _path(kind, *key)
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    except (OSError, ValueError) as exc:
        log.warning("%s state not read: %s", kind, exc)
        return None


def forget(kind: str, key: tuple[str, ...]) -> None:
    try:
        _path(kind, *key).unlink(missing_ok=True)
    except OSError:
        pass


def saved(kind: str, project_id: str) -> list[dict]:
    """Every saved state of one kind for a project, newest first (each has its key fields and "at").
    Used after a restart, when nothing is in memory yet."""
    if not enabled():
        return []
    out = []
    try:
        for path in _folder().glob(f"{kind}_*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if data.get("project_id") == project_id:
                out.append(data)
    except OSError:
        return []
    return sorted(out, key=lambda d: d.get("at") or "", reverse=True)
