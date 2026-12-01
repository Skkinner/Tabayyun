"""Public API of the data module (Member 3). Discovery and the dashboard import ONLY from here.

Signatures frozen on Day 1. Until the cleaning engine lands, they return the Demo A fixtures;
the real cleaned file replaces them before the P0 freeze (WBS 5.3.2).
"""
from __future__ import annotations

import json
from pathlib import Path

from app.modules.data.schemas import DataSummary

_DEMO_A = Path(__file__).resolve().parents[3] / "data" / "demo_a"
_FIXTURES = Path(__file__).resolve().parent / "fixtures"


def get_clean_dataset(project_id: str) -> Path | None:
    """Path of the cleaned dataset, ready for modeling (CSV, UTF-8). None when there is none yet,
    in which case Discovery reports needs_more_data.

    Demo A columns: visit_date, region_code, region, hospital_id, shift, er_visits, admitted,
    staff_on_shift, supervisor_name, supervisor_mobile (PII masked)."""
    path = _DEMO_A / "er_visits_model_ready.csv"
    return path if path.exists() else None


def get_summary(project_id: str) -> DataSummary:
    """Quality score, main issues, pending cleaning decisions and matching result."""
    data = json.loads((_FIXTURES / "summary.json").read_text(encoding="utf-8"))
    return DataSummary.model_validate(dict(data, projectId=project_id))


def get_module_summary() -> dict:
    """Dashboard tile (ModuleSummary shape from contracts, owned by Member 1)."""
    s = json.loads((_FIXTURES / "summary.json").read_text(encoding="utf-8"))
    return {"module": "data", "title": "Data Intelligence", "metric": s["qualityScore"],
            "metricLabel": "Quality score", "pending": s["operationsPending"], "origin": s["origin"]}
