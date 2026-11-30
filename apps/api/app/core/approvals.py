# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/approvals.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.4 Agent event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Human approval service: modules create a HumanApprovalRequest and pause that step; the
#   decide endpoint resumes it through a registered callback.
#
# Responsibilities:
#   - create(agent, scope, title, question, options, on_decide=callback_key) →
#     HumanApprovalRequest (status pending) + emits an awaiting_approval AgentEvent.
#   - decide(id, status, answer) → persists and invokes the module callback registered under
#     callback_key.
#   - Callback registry: modules register handlers at import time of their router (e.g.
#     "data.cleaning.ambiguous").
#
# Implementation Steps:
#   1. Define signatures (D1 stub stores in memory).
#   2. Persist ApprovalRequestRow.
#   3. Implement callback registry and invocation.
#   4. pytest create → decide → callback.
#
# Required Technologies:
#   - SQLModel
#
# Expected Interfaces:
#   - create_request(...) -> HumanApprovalRequest
#   - decide(request_id, status, answer=None) -> HumanApprovalRequest
#   - register_handler(key, fn)
#
# Dependencies:
#   - [WBS 1.2.4 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Double decide → return existing decision (idempotent).
#   - Handler raises → request stays decided, error event emitted.
#
# Acceptance Criteria:
#   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
#     module via callback.
#
# Testing Instructions:
#   - [WBS 1.2.4] pytest with TestClient streaming.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.
