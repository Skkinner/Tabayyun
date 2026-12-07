"""The data module's view of a project in Member 1's core database (read the demo, mark stages).

Every call is best-effort: with no database or no such project (module tests, unknown ids) it
answers None / does nothing, and the data pages keep working.
"""
from __future__ import annotations

import logging

log = logging.getLogger("talia.data.project")

# Order of the project stages (contracts/project.ts DiscoveryStage).
STAGES = ("interview", "problem", "data", "quality", "cleaning", "integration", "feasibility", "report")
FINAL = ("done", "skipped")


def _session():
    from sqlmodel import Session

    from app.core.db import get_engine

    return Session(get_engine())


def project_demo(project_id: str | None) -> str | None:
    """ProjectRow.demo ("A", "C" …) of a project; None when it has none or cannot be read."""
    if not project_id:
        return None
    try:
        from app.core.db import ProjectRow

        with _session() as s:
            row = s.get(ProjectRow, project_id)
            return row.demo if row is not None else None
    except Exception:  # noqa: BLE001 — no database or no project table (module tests)
        return None


def is_demo_a(project_id: str | None) -> bool:
    return project_demo(project_id) == "A"


def mark_stage(project_id: str | None, stage: str, state: str) -> bool:
    """Set one of the data stages on the project (Member 1's stages map, merged like PATCH does).

    A stage that is already done or skipped is not moved back to in_progress. When the project's
    current stage is the one just finished, it moves on to the next stage. Returns True if saved.
    """
    if not project_id or stage not in STAGES:
        return False
    try:
        from app.core.db import ProjectRow, utcnow

        with _session() as s:
            row = s.get(ProjectRow, project_id)
            if row is None:
                return False
            stages = dict(row.stages or {})
            old = stages.get(stage)
            if old == state or (old in FINAL and state not in FINAL):
                return False
            stages[stage] = state
            row.stages = stages
            if state in FINAL and row.current_stage == stage:
                row.current_stage = STAGES[STAGES.index(stage) + 1]
            row.updated_at = utcnow()
            s.add(row)
            s.commit()
            return True
    except Exception as exc:  # noqa: BLE001 — no database (module tests): nothing to mark
        log.debug("stage %s not marked for %s: %s", stage, project_id, exc)
        return False


def cleaning_stage(project_id: str, session) -> None:
    """Cleaning stage: done when nothing is pending, needs_review while a question waits."""
    pending = [s for s in session.steps if s.decision == "pending"]
    state = "done" if not pending else ("needs_review" if any(s.kind == "ambiguous" for s in pending)
                                        else "in_progress")
    mark_stage(project_id, "cleaning", state)


def integration_stage(project_id: str, session) -> None:
    """Integration stage: skipped, needs_review while a match waits for a person, else done."""
    if session.skipped:
        state = "skipped"
    elif any(m.status == "needs_review" for m in session.matches):
        state = "needs_review"
    else:
        state = "done"
    mark_stage(project_id, "integration", state)
