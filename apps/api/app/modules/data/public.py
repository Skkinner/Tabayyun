"""Public API of the data module (Member 3). Discovery and the dashboard import ONLY from here.

Signatures frozen on Day 1. A project that went through the data pages gets its own data: the
cleaned table (approved fixes only, linked to the reference list when integration ran), and a
summary computed from it. A project with no cleaning session yet: the Demo A files only when it is a
Demo A project (ProjectRow.demo == "A"); any other project, or one that is not found, gets None
(Discovery reports needs_more_data / its own rule for that project).
"""
from __future__ import annotations

import json
import re
import tempfile
from pathlib import Path

from app.modules.data.rules import pii
from app.modules.data.rules.types import is_blank
from app.modules.data.schemas import DataSummary

_DEMO_A = Path(__file__).resolve().parents[3] / "data" / "demo_a"
_FIXTURES = Path(__file__).resolve().parent / "fixtures"
_OUT = Path(tempfile.gettempdir()) / "talia-data-clean"
MASK = "[MASKED]"


def _has_file(dataset_id: str) -> bool:
    """The dataset's table is known (Demo A, or an upload found again in core storage)."""
    from app.modules.data.services import profiling

    if dataset_id in profiling.DATASET_FILES:
        return True
    try:
        from app.modules.data.router import _has_file as router_has_file

        return router_has_file(dataset_id)
    except Exception:  # noqa: BLE001 — router not importable here (no FastAPI)
        return False


def _session(project_id: str):
    """This project's cleaning session, the latest with a decision first; None when it has none.

    Review fix: after an API restart nothing is in memory, so the project's saved session (decisions
    on disk) is planned again here; the report and feasibility no longer wait for someone to open
    the cleaning page.
    """
    from app.modules.data.services import cleaning, session_store

    mine = [s for (p, _), s in cleaning._SESSIONS.items() if p == project_id]
    if not mine:
        for state in session_store.saved("cleaning", project_id):   # newest first
            dataset_id = state.get("dataset_id")
            if dataset_id and _has_file(dataset_id):
                return cleaning.session_for(dataset_id, project_id)
        return None
    decided = [s for s in mine if any(step.decision != "pending" for step in s.steps)]
    return (decided or mine)[-1]


def _linked(project_id: str, dataset_id: str):
    """The project's integration session for this dataset, unless it was skipped (a saved one is
    built again after a restart)."""
    from app.modules.data.services import matching, session_store

    for (p, left, _), s in matching._SESSIONS.items():
        if p == project_id and left == dataset_id:
            return None if s.skipped else s
    for state in session_store.saved("matching", project_id):
        if state.get("left_dataset_id") == dataset_id and not state.get("skipped"):
            try:
                s = matching.session_for(project_id, dataset_id, str(state.get("right_dataset_id")))
            except (KeyError, ValueError):
                continue
            return None if s.skipped else s
    return None


def _masked(df):
    """Personal data never leaves the module, approved or not."""
    out = df.copy()
    for col in pii.pii_columns(out):
        out[col] = out[col].map(lambda v: v if is_blank(v) else MASK)
    return out


def _demo_a(project_id: str) -> bool:
    from app.modules.data.services import project_link

    return project_link.is_demo_a(project_id)


def get_clean_dataset(project_id: str) -> Path | None:
    """Path of the cleaned dataset, ready for modeling (CSV, UTF-8). None when there is none yet,
    in which case Discovery reports needs_more_data.

    A project with a cleaning session: its own table with the approved fixes; when integration ran
    (not skipped), the reference columns are added (`hospital_id`, `ref_*`). Personal data is
    always masked. The file is written fresh on every call.
    A Demo A project with none: the Demo A model-ready file (visit_date, region_code, region,
    hospital_id, shift, er_visits, admitted, staff_on_shift, supervisor_name, supervisor_mobile).
    Any other project with none (Demo C, a new project, an unknown id): None.
    """
    session = _session(project_id)
    if session is None:
        path = _DEMO_A / "er_visits_model_ready.csv"
        return path if _demo_a(project_id) and path.exists() else None
    from app.modules.data.services import cleaning, matching

    link = _linked(project_id, session.dataset_id)
    frame = matching.merged_frame(link) if link is not None else _masked(cleaning.cleaned_frame(session))
    folder = _OUT / re.sub(r"[^A-Za-z0-9_-]", "_", project_id)[:40]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{re.sub(r'[^A-Za-z0-9_-]', '_', session.dataset_id)}_clean.csv"
    frame.to_csv(path, index=False, encoding="utf-8")
    return path


def get_summary(project_id: str) -> DataSummary | None:
    """Quality score, main issues, pending cleaning decisions and matching result.

    Computed from the project's cleaning and integration sessions. With none yet: the Demo A
    fixture for a Demo A project, None for any other project.
    """
    session = _session(project_id)
    if session is None:
        if not _demo_a(project_id):
            return None
        data = json.loads((_FIXTURES / "summary.json").read_text(encoding="utf-8"))
        return DataSummary.model_validate(dict(data, projectId=project_id))
    from app.modules.data.services import cleaning, matching, profiling

    result = cleaning.to_result(session)
    report = profiling.profile_frame(session.raw, session.dataset_id)   # no events: an internal re-score
    link = _linked(project_id, session.dataset_id)
    matched = matching.to_result(link).matched_count if link is not None else 0
    return DataSummary(
        project_id=project_id, quality_score=result.quality_after,
        rows=len(cleaning.cleaned_frame(session)),
        issues=[{"type": i.type, "affectedRows": i.affected_rows} for i in report.issues],
        operations_pending=sum(op.decision == "pending" for op in result.operations),
        matched_count=matched, origin="computed")


def get_module_summary() -> dict:
    """Dashboard tile (ModuleSummary shape from contracts, owned by Member 1). Not tied to a project,
    so it shows the Demo A fixture."""
    s = json.loads((_FIXTURES / "summary.json").read_text(encoding="utf-8"))
    return {"module": "data", "title": "Data Intelligence", "metric": s["qualityScore"],
            "metricLabel": "Quality score", "pending": s["operationsPending"], "origin": s["origin"]}
