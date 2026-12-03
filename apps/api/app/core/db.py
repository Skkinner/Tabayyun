# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/db.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h); 1.2.4 Agent event
#   bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Thu 3 Dec 2026 (Days 2–3)
# Status: Implemented — projects (1.2.1), llm_calls (1.2.2), files (1.2.3), agent_events and
#   approval_requests (1.2.4)
#
# Purpose: SQLModel engine/session for PostgreSQL 16 and the core tables: projects, files,
#   agent_events, approval_requests, llm_calls (token + cost log).
#
# Responsibilities:
#   - Engine from DATABASE_URL; session dependency for routers.
#   - create_all on start (no migration tool in this sprint).
#   - Core tables: Project (mirrors contracts/project.ts), StoredFile (random storage name,
#     project id, kind, size, owner module), AgentEventRow, ApprovalRequestRow, LlmCall (route,
#     model, input/output tokens, estimated cost at $4 / $20 per million tokens, prompt version).
#   - Module tables are defined inside each module (e.g. modules/data) and registered with the
#     same metadata.
#   - Named Docker volume so data survives container restarts.
#
# Implementation Steps:
#   1. Create engine + get_session dependency.
#   2. Define the core SQLModel tables.
#   3. Expose create_all().
#   4. pytest with SQLite in-memory for CRUD.
#
# Required Technologies:
#   - SQLModel
#   - PostgreSQL 16
#   - SQLite (tests only)
#
# Expected Interfaces:
#   - engine
#   - get_session() dependency
#   - create_all()
#   - core table models
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#   - [WBS 1.2.4 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Delete project cascades to files, events, approvals and module rows.
#   - JSON columns for nested contract fields (stages, schema).
#
# Acceptance Criteria:
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
#     module via callback.
#
# Testing Instructions:
#   - [WBS 1.2.1] pytest for CRUD and errors.
#   - [WBS 1.2.4] pytest with TestClient streaming.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""SQLModel engine, session dependency and core tables.

1.2.1 ships the engine, ``get_session`` and ``projects``; 1.2.2 adds ``llm_calls``; 1.2.3 ``files``;
1.2.4 ``agent_events`` and ``approval_requests``. Module tables register on
``SQLModel.metadata`` from their own packages, so ``create_all`` covers them.
"""

from collections.abc import Iterator
from datetime import UTC, datetime
from functools import lru_cache
from typing import Any

from sqlalchemy import JSON, Column, DateTime, ForeignKey, String, event
from sqlalchemy.engine import Engine
from sqlalchemy.pool import StaticPool
from sqlmodel import Field, Session, SQLModel, create_engine

from app.core.config import get_settings


def utcnow() -> datetime:
    return datetime.now(UTC)


def to_iso(value: datetime) -> str:
    """ISO 8601 in UTC with a Z suffix (SQLite drops tzinfo, so naive values are treated as UTC)."""
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


# ── Engine and session ───────────────────────────────────────────────────────


def _build_engine(url: str, echo: bool = False) -> Engine:
    if url.startswith("sqlite"):
        kwargs: dict[str, Any] = {"connect_args": {"check_same_thread": False}}
        if url in ("sqlite://", "sqlite:///:memory:"):
            # One shared connection, or every session would see its own empty in-memory database.
            kwargs["poolclass"] = StaticPool
        engine = create_engine(url, echo=echo, **kwargs)

        @event.listens_for(engine, "connect")
        def _enable_foreign_keys(dbapi_connection: Any, _record: Any) -> None:
            # SQLite ignores ON DELETE CASCADE unless asked; PostgreSQL always enforces it.
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        return engine
    return create_engine(url, echo=echo, pool_pre_ping=True)


@lru_cache
def get_engine() -> Engine:
    settings = get_settings()
    return _build_engine(settings.database_url, settings.database_echo)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: one session per request."""
    with Session(get_engine()) as session:
        yield session


def create_all() -> None:
    """Create every registered table (no migration tool in this sprint)."""
    SQLModel.metadata.create_all(get_engine())


# ── Core tables ──────────────────────────────────────────────────────────────


class ProjectRow(SQLModel, table=True):
    """Storage shape of contracts/project.ts ``Project``; the API maps it to the Pydantic contract."""

    __tablename__ = "projects"

    id: str = Field(primary_key=True, max_length=40)
    name: str = Field(max_length=200)
    organization: str = Field(max_length=200)
    industry: str = Field(max_length=120)
    initial_problem: str
    desired_outcome: str
    notes: str | None = None
    status: str = Field(index=True, max_length=32)
    current_stage: str = Field(max_length=32)
    stages: dict[str, str] = Field(sa_column=Column(JSON, nullable=False))
    demo: str | None = Field(default=None, max_length=1)
    # Status to restore when an archived project is brought back (not part of the contract).
    status_before_archive: str | None = Field(default=None, max_length=32)
    created_at: datetime = Field(
        default_factory=utcnow, sa_column=Column(DateTime(timezone=True), nullable=False)
    )
    updated_at: datetime = Field(
        default_factory=utcnow, sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )


class LlmCall(SQLModel, table=True):
    """One row per gateway call (mock calls included): token use, estimated cost, prompt version.

    ``project_id`` is kept without a foreign key on purpose: the cost log outlives deleted projects.
    """

    __tablename__ = "llm_calls"

    id: str = Field(primary_key=True, max_length=40)
    created_at: datetime = Field(
        default_factory=utcnow, sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
    module: str = Field(index=True, max_length=40)
    route: str = Field(max_length=80)
    project_id: str | None = Field(default=None, index=True, max_length=40)
    provider: str = Field(max_length=16)  # claude | ollama | mock
    model: str = Field(max_length=80)
    prompt_version: str | None = Field(default=None, max_length=120)
    effort: str = Field(max_length=8)
    origin: str = Field(max_length=16)  # ai | simulated
    status: str = Field(max_length=24)  # ok | refusal | max_tokens | invalid_output | error
    steps: int = 1  # model turns (tool loops make several)
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    provider_request_id: str | None = Field(default=None, max_length=120)
    error_code: str | None = Field(default=None, max_length=40)


class StoredFile(SQLModel, table=True):
    """Metadata for one uploaded file (1.2.3). The bytes live on the private storage volume under
    ``storage_name``; the original file name is kept for display only and never used on disk.

    Files belong to a project (rows cascade with it) or to a Watch Me Work workflow (``workflow_id``
    has no foreign key: the workflows table is owned by the wmw module, which deletes its files).
    """

    __tablename__ = "files"

    id: str = Field(primary_key=True, max_length=40)
    project_id: str | None = Field(
        default=None,
        sa_column=Column(
            String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
        ),
    )
    workflow_id: str | None = Field(default=None, index=True, max_length=40)
    owner_module: str = Field(index=True, max_length=16)  # discovery | data | wmw
    kind: str = Field(max_length=8)  # csv | xlsx | pdf | png | ... (validated, see core/storage.py)
    original_name: str = Field(max_length=255)
    mime_type: str = Field(max_length=120)
    size_bytes: int
    sha256: str = Field(max_length=64)
    # Path relative to STORAGE_DIR, e.g. projects/prj_x/3f2a....csv (random name, server-chosen).
    storage_name: str = Field(max_length=255, unique=True)
    created_at: datetime = Field(
        default_factory=utcnow, sa_column=Column(DateTime(timezone=True), nullable=False)
    )


class AgentEventRow(SQLModel, table=True):
    """Storage shape of contracts/agents.ts ``AgentEvent`` (1.2.4). ``seq`` orders events for SSE
    replay (Last-Event-ID); the contract id stays the public identifier."""

    __tablename__ = "agent_events"

    seq: int | None = Field(default=None, primary_key=True)
    id: str = Field(unique=True, max_length=40)
    project_id: str | None = Field(
        default=None,
        sa_column=Column(
            String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
        ),
    )
    workflow_id: str | None = Field(default=None, index=True, max_length=40)
    agent: str = Field(max_length=32)
    action: str = Field(max_length=200)
    status: str = Field(max_length=24)
    progress: float | None = None
    artifact: dict[str, str] | None = Field(default=None, sa_column=Column(JSON, nullable=True))
    message: str | None = None
    approval_request_id: str | None = Field(default=None, max_length=40)
    simulated: bool = False
    at: datetime = Field(
        default_factory=utcnow, sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )


class ApprovalRequestRow(SQLModel, table=True):
    """Storage shape of contracts/agents.ts ``HumanApprovalRequest`` plus the module callback key
    and context handed back to that callback on decide (1.2.4)."""

    __tablename__ = "approval_requests"

    id: str = Field(primary_key=True, max_length=40)
    project_id: str | None = Field(
        default=None,
        sa_column=Column(
            String(40), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True
        ),
    )
    workflow_id: str | None = Field(default=None, index=True, max_length=40)
    agent: str = Field(max_length=32)
    title: str = Field(max_length=200)
    question: str
    options: list[dict[str, str]] = Field(sa_column=Column(JSON, nullable=False))
    status: str = Field(index=True, max_length=16)
    answer: str | None = None
    decided_at: datetime | None = Field(
        default=None, sa_column=Column(DateTime(timezone=True), nullable=True)
    )
    # Not part of the contract: which module handler resumes the paused step, and its context.
    handler_key: str | None = Field(default=None, max_length=120)
    context: dict[str, Any] | None = Field(default=None, sa_column=Column(JSON, nullable=True))
    created_at: datetime = Field(
        default_factory=utcnow, sa_column=Column(DateTime(timezone=True), nullable=False, index=True)
    )
