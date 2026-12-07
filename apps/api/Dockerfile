# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/Dockerfile
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 5.5.1 Deploy
#   (staging Sun, production Mon) (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Mon 7 Dec 2026 (Days 1–7) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Implemented — WBS 1.1.2 (Day 1)
#
# Purpose: API image (small): python:3.12-slim + uv sync without the "ml" extra; runs uvicorn
#   app.main:app.
#
# Responsibilities:
#   - Multi-stage build with uv.
#   - Non-root user.
#   - No secrets baked in; .env provided at runtime.
#
# Implementation Steps:
#   1. Write the Dockerfile on Day 1.
#   2. docker compose build api in CI.
#
# Required Technologies:
#   - Docker
#   - uv
#
# Expected Interfaces:
#   - Exposes port 8000.
#
# Dependencies:
#   - [WBS 5.5.1 depends on] 5.1.2
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Keep image small — heavy ML deps go to Dockerfile.worker.
#
# Acceptance Criteria:
#   - [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api;
#     CI runs lint/type-check/tests for both; pushed by 11:00.
#   - [WBS 5.5.1] Staging up by Sunday 20:00; production smoke of Demos A–C by Monday 16:00; API
#     key absent from client bundle.
#
# Testing Instructions:
#   - [WBS 1.1.2] Clean-clone check by another member.
#   - [WBS 5.5.1] Production smoke checklist.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

# syntax=docker/dockerfile:1
# Build: docker build -t talia-api apps/api   (or `docker compose build api`)
ARG EXTRAS="--extra modules"

FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
# No uv cache in the layer: with the modules extra it would store ~2.5 GB of packages twice.
ENV UV_COMPILE_BYTECODE=1 UV_NO_CACHE=1 UV_PYTHON_DOWNLOADS=never
ARG EXTRAS
WORKDIR /app
COPY pyproject.toml uv.lock ./
# The module routers need the "modules" extra (pandas, scikit-learn, FAISS, CPU-only torch).
RUN uv sync --frozen --no-dev ${EXTRAS}
COPY app ./app
# Demo files, hospital directory, governance PDFs and benchmark results the modules read.
COPY data ./data
COPY bench/results.json ./bench/results.json

FROM python:3.12-slim AS runtime
# System libraries OpenCV (cv2) needs; the slim image has none of them.
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libxcb1 && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 1000 talia
WORKDIR /app
COPY --from=build --chown=talia:talia /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 STORAGE_DIR=/data/storage
RUN mkdir -p /data/storage && chown -R talia:talia /data
USER talia
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
