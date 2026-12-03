# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/config.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.1 (Day 2)
#
# Purpose: Typed settings via pydantic-settings, read from apps/api/.env (server only).
#
# Responsibilities:
#   - DATABASE_URL (PostgreSQL 16; SQLite only in unit tests).
#   - ANTHROPIC_API_KEY (server only, never sent to the browser).
#   - LLM_MODE=mock|live (mock default in development and CI); LLM_PROVIDER=claude|ollama;
#     OLLAMA_BASE_URL and model names.
#   - LLM_MODEL=claude-opus-5-5.
#   - STORAGE_DIR (private volume), upload limits.
#   - SANDBOX_PROVIDER=docker|e2b, sandbox image name, limits (no network, 512 MB, 1 CPU, 30 s).
#   - CORS origins, environment name.
#
# Implementation Steps:
#   1. Define a Settings class with defaults safe for development (mock mode).
#   2. Expose a cached get_settings().
#   3. Document every variable in the root .env.example.
#
# Required Technologies:
#   - pydantic-settings
#
# Expected Interfaces:
#   - get_settings() -> Settings
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Missing ANTHROPIC_API_KEY → force LLM_MODE=mock and log a warning.
#   - Never log secret values.
#
# Acceptance Criteria:
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#
# Testing Instructions:
#   - [WBS 1.2.1] pytest for CRUD and errors.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Typed settings read from apps/api/.env (server only). Every variable is documented in .env.example."""

import logging
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

log = logging.getLogger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: Literal["development", "test", "staging", "production"] = "development"

    # PostgreSQL 16 in Compose and production (postgresql+psycopg://...). The SQLite default only
    # keeps `uv run uvicorn app.main:app` working on a clean clone; unit tests use in-memory SQLite.
    database_url: str = "sqlite:///./talia.db"
    database_echo: bool = False

    # LLM (1.2.2). Mock is the safe default in development and CI.
    llm_mode: Literal["mock", "live"] = "mock"
    llm_provider: Literal["claude", "ollama"] = "claude"
    llm_model: str = "claude-opus-5-5"
    anthropic_api_key: SecretStr | None = None
    # SDK retries on connection errors, 408/409/429 and 5xx (exponential backoff).
    llm_max_retries: int = Field(default=3, ge=0)
    # Server-side refusal fallback ("default" routing by refusal category) on Claude calls.
    llm_refusal_fallback: bool = True
    ollama_base_url: str = "http://localhost:11434"
    # Open models for on-premises mode: multilingual (Arabic + English) text and vision.
    ollama_text_model: str = "qwen3:8b"
    ollama_vision_model: str = "qwen2.5vl:7b"

    # Files (1.2.3): private volume, never served statically.
    storage_dir: str = "./storage"
    # Global ceiling; per-module limits are in core/storage.py (largest: 200 MB recordings).
    max_upload_mb: int = Field(default=200, gt=0)

    # Watch Me Work sandbox (4.6.1): no network, 512 MB, 1 CPU, 30 s.
    sandbox_provider: Literal["docker", "e2b"] = "docker"
    sandbox_image: str = "talia-sandbox:latest"
    sandbox_memory_mb: int = 512
    sandbox_cpus: float = 1.0
    sandbox_timeout_s: int = 30
    e2b_api_key: SecretStr | None = None

    cors_origins: list[str] = ["http://localhost:3000"]

    @model_validator(mode="after")
    def _force_mock_without_key(self) -> "Settings":
        if self.llm_mode == "live" and self.llm_provider == "claude" and not self.anthropic_api_key:
            log.warning("LLM_MODE=live but ANTHROPIC_API_KEY is missing; falling back to mock mode.")
            self.llm_mode = "mock"
        return self

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
