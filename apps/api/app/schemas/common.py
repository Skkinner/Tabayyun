# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/schemas/common.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.1.3 Contracts v1: TypeScript + Pydantic (P0, 2 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec 2026 (Day 1)
# Status: Implemented — WBS 1.1.3 Contracts v1 (Day 1)
#
# Purpose: Shared Pydantic models mirroring contracts/common.ts, project.ts and agents.ts:
#   ApiSuccess[T], ApiErrorBody, ApiError, DataOrigin, ErrorCode, Project, NewProjectInput,
#   AgentEvent, HumanApprovalRequest, ModuleSummary.
#
# Responsibilities:
#   - DataOrigin = Literal["simulated","computed","user","ai"] ("ai" = live Claude output).
#   - Generic ApiSuccess[T] { ok: True, data, origin, requestId }; ApiError { ok: False, error,
#     requestId }.
#   - camelCase on the wire via model_config alias_generator so TS and Python match 1:1.
#   - Module models live in modules/<m>/schemas.py (written by module owners from the same TS
#     spec).
#
# Implementation Steps:
#   1. Transcribe section 16 Pydantic mirror.
#   2. Add the alias generator config shared by all models (a base model class).
#   3. Write the shared-fixture serialization test (same JSON validated in TS and Python).
#
# Required Technologies:
#   - Pydantic v2
#
# Expected Interfaces:
#   - ApiSuccess[T], ApiError, ApiErrorBody, CamelModel base, Project, AgentEvent,
#     HumanApprovalRequest, ModuleSummary
#
# Dependencies:
#   - [WBS 1.1.3 depends on] 1.1.2
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - DataOrigin "ai" now exists in both TS and Pydantic (kickoff decision Q01); the
#     shared-fixture test must cover all four values.
#
# Acceptance Criteria:
#   - [WBS 1.1.3] All types compile (tsc, mypy-lite via ruff); reviewed by M2–M4; frozen 13:00,
#     additive changes only after.
#
# Testing Instructions:
#   - [WBS 1.1.3] tsc + pytest import test.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Contracts v1 (frozen Tue 1 Dec 13:00): Pydantic mirror of contracts/{common,project,agents}.ts."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

ID = str
ISODate = str
Locale = Literal["en", "ar"]
Confidence = float  # 0..1
DataOrigin = Literal["simulated", "computed", "user", "ai"]  # "ai" = produced by Claude in live mode (Q01)
ErrorCode = Literal[
    "VALIDATION",
    "UNSUPPORTED_FILE",
    "FILE_TOO_LARGE",
    "UPLOAD_FAILED",
    "NOT_FOUND",
    "INSUFFICIENT_DATA",
    "MISSING_TARGET",
    "SANDBOX_FAILED",
    "UNKNOWN",
]


class CamelModel(BaseModel):
    """Base for every contract model: snake_case in Python, camelCase on the wire.

    Serialize with ``model_dump(by_alias=True)`` (FastAPI does this for response models).
    """

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


# ── Envelopes ────────────────────────────────────────────────────────────────


class ApiSuccess[T](CamelModel):
    ok: Literal[True] = True
    data: T
    origin: DataOrigin
    request_id: str


class ApiErrorBody(CamelModel):
    code: ErrorCode
    message: str
    details: dict[str, Any] | None = None


class ApiError(CamelModel):
    ok: Literal[False] = False
    error: ApiErrorBody
    request_id: str


# ── Projects (contracts/project.ts) ──────────────────────────────────────────

ProjectStatus = Literal[
    "draft",
    "interviewing",
    "problem_approved",
    "data_preparation",
    "feasibility",
    "reporting",
    "completed",
    "archived",
]
DiscoveryStage = Literal[
    "interview", "problem", "data", "quality", "cleaning", "integration", "feasibility", "report"
]
StageState = Literal["not_started", "in_progress", "needs_review", "done", "skipped"]


class NewProjectInput(CamelModel):
    name: str
    organization: str
    industry: str
    initial_problem: str
    desired_outcome: str
    notes: str | None = None


class Project(NewProjectInput):
    id: ID
    status: ProjectStatus
    current_stage: DiscoveryStage
    stages: dict[DiscoveryStage, StageState]
    created_at: ISODate
    updated_at: ISODate
    demo: Literal["A", "C"] | None = None


# ── Agents (contracts/agents.ts) ─────────────────────────────────────────────

AgentName = Literal[
    "discovery",
    "profiling",
    "cleaning",
    "matching",
    "feasibility",
    "reporting",
    "workflow_analysis",
    "automation",
]


class AgentScope(CamelModel):
    project_id: ID | None = None
    workflow_id: ID | None = None


class ArtifactLink(CamelModel):
    label: str
    href: str


class AgentEvent(CamelModel):
    id: ID
    agent: AgentName
    scope: AgentScope
    action: str
    status: Literal["queued", "running", "succeeded", "warning", "failed", "awaiting_approval"]
    progress: float | None = None
    artifact: ArtifactLink | None = None
    message: str | None = None
    approval_request_id: ID | None = None
    at: ISODate
    simulated: bool


class ApprovalOption(CamelModel):
    value: str
    label: str


class HumanApprovalRequest(CamelModel):
    id: ID
    agent: AgentName
    scope: AgentScope
    title: str
    question: str
    options: list[ApprovalOption]
    status: Literal["pending", "approved", "rejected", "answered"]
    answer: str | None = None
    decided_at: ISODate | None = None


class ModuleSummary(CamelModel):
    """Read by the dashboard from GET /api/<module>/summary."""

    module: Literal["discovery", "data", "wmw"]
    active: int
    pending_reviews: int
    last_activity_at: ISODate | None = None
