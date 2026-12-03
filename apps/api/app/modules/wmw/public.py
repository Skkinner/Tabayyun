"""Public API of Watch Me Work (read-only for other modules). Owner: Member 4.

Only this file may be imported by other modules (section 13.2). Signature frozen on Day 1.
"""

from __future__ import annotations

from sqlmodel import Session, select

from .schemas import ModuleSummary
from .services.workflows import WorkflowRow

ACTIVE = {"draft", "input_ready", "analyzing", "analyzed", "needs_info", "automation_proposed", "testing"}
NEEDS_REVIEW = {"analyzed", "needs_info", "automation_proposed", "testing"}


def get_module_summary(session: Session) -> ModuleSummary:
    rows = session.exec(select(WorkflowRow.status, WorkflowRow.updated_at)).all()
    last: str | None = max((u for _, u in rows), default=None)
    return ModuleSummary(
        module="wmw",
        active=sum(1 for s, _ in rows if s in ACTIVE),
        pending_reviews=sum(1 for s, _ in rows if s in NEEDS_REVIEW),
        last_activity_at=last,
    )


__all__ = ["get_module_summary", "ModuleSummary"]
