"""Opportunity advice (WBS 4.5.1). Owner: Member 4 (feature/watch-me-work).

The model only judges the approach (feasibility, technology, inputs, outputs, risks, a
reduction share). Every hour figure comes from services/opportunities.compute_savings, never
from the model. Prompt wmw/opportunities.v1; in mock mode the gateway serves
fixtures/llm/opportunities.json.

The advice is cached per workflow and keyed by a hash of the confirmed steps, so reopening the
page or changing the calculator does not call the model again; editing the steps does.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from typing import Any

from pydantic import Field
from sqlalchemy import JSON, Column
from sqlmodel import Field as SqlField
from sqlmodel import Session, SQLModel

from app.core.llm import complete_structured
from app.core.prompts.registry import get_prompt

from .. import stubs
from ..schemas import CamelModel, Feasibility, Workflow
from ..stubs import now_iso

LLM = Callable[..., Any]


class OpportunityAdvice(CamelModel):
    title: str = Field(min_length=1, max_length=200)
    feasibility: Feasibility
    reduction_pct: float = Field(ge=0, le=100)
    step_ids: list[str] = Field(default_factory=list, max_length=100)
    technology: list[str] = Field(default_factory=list, max_length=10)
    required_inputs: list[str] = Field(default_factory=list, max_length=10)
    expected_outputs: list[str] = Field(default_factory=list, max_length=10)
    risks: list[str] = Field(default_factory=list, max_length=6)
    reason: str = Field(default="", max_length=600)


class AdviceRow(SQLModel, table=True):
    __tablename__ = "wmw_opportunity_advice"

    workflow_id: str = SqlField(primary_key=True)
    steps_hash: str
    origin: str
    data: dict = SqlField(sa_column=Column(JSON, nullable=False))
    created_at: str


def steps_hash(workflow: Workflow) -> str:
    raw = json.dumps(
        [
            [s.order, s.description, s.application, s.input, s.output, s.estimated_seconds]
            for s in sorted(workflow.steps, key=lambda s: s.order)
        ],
        ensure_ascii=False,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _user_turn(workflow: Workflow, seconds_per_run: float) -> str:
    freq = workflow.frequency
    lines = [
        f"Routine: {workflow.name}",
        f"Runs: {freq.per_day:g} per day, {freq.working_days_per_week:g} days a week",
        f"Seconds per run: {seconds_per_run:g}",
        "",
        "Confirmed steps:",
    ]
    for s in sorted(workflow.steps, key=lambda s: s.order):
        extra = "; ".join(
            x for x in (s.input and f"input: {s.input}", s.output and f"output: {s.output}") if x
        )
        secs = f" ({s.estimated_seconds:g} s)" if s.estimated_seconds else ""
        lines.append(
            f"- id={s.id} [{s.application}] {s.description}{secs}" + (f" — {extra}" if extra else "")
        )
    return "\n".join(lines)


def advise(
    workflow: Workflow, seconds_per_run: float, *, llm: LLM | None = None
) -> tuple[OpportunityAdvice, str]:
    """Ask the model for the approach. Returns (advice, origin)."""
    if not workflow.steps:
        raise stubs.AppError("INSUFFICIENT_DATA", "Analyse the workflow before estimating savings.")
    res = (llm or complete_structured)(
        OpportunityAdvice,
        get_prompt("wmw", "opportunities", version=1),
        module="wmw",
        route="opportunities",
        effort="medium",
        user=_user_turn(workflow, seconds_per_run),
    )
    out = res.output
    assert isinstance(out, OpportunityAdvice)
    known = {s.id for s in workflow.steps}
    step_ids = [i for i in out.step_ids if i in known] or [s.id for s in workflow.steps]
    out = out.model_copy(update={"step_ids": step_ids})
    if out.feasibility == "not_feasible":
        out = out.model_copy(update={"reduction_pct": 0})
    origin = getattr(res, "origin", "ai")
    return out, ("simulated" if origin == "simulated" else "ai")


def cached_advice(
    session: Session, workflow: Workflow, seconds_per_run: float, *, llm: LLM | None = None
) -> tuple[OpportunityAdvice, str]:
    """Advice for the current steps, from the cache when the steps have not changed."""
    key = steps_hash(workflow)
    row = session.get(AdviceRow, workflow.id)
    if row and row.steps_hash == key:
        return OpportunityAdvice.model_validate(row.data), row.origin
    advice, origin = advise(workflow, seconds_per_run, llm=llm)
    row = row or AdviceRow(
        workflow_id=workflow.id, steps_hash=key, origin=origin, data={}, created_at=now_iso()
    )
    row.steps_hash, row.origin, row.data, row.created_at = key, origin, advice.dump(), now_iso()
    session.add(row)
    session.commit()
    stubs.emit(
        {
            "agent": "automation",
            "scope": {"workflowId": workflow.id},
            "action": f"Proposed automation ({advice.feasibility})",
            "status": "succeeded",
        }
    )
    return advice, origin


def delete(session: Session, workflow_id: str) -> None:
    row = session.get(AdviceRow, workflow_id)
    if row:
        session.delete(row)
        session.commit()
