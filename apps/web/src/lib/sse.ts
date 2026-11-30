/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/sse.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.3 API client and data-source switch (P0, 1 h); 1.3.5 Agent activity drawer
 *   (live SSE) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Fri 4 Dec – Sat 5 Dec 2026 (Days 4–5) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: SSE client hook for GET /api/events/stream?projectId|workflowId delivering AgentEvent
 *   objects to the drawer and to module pages with long-running tasks.
 *
 * Responsibilities:
 *   - useAgentEvents(scope) hook wrapping EventSource with reconnect and cleanup.
 *   - Parse each message as AgentEvent; ignore malformed lines.
 *   - In mock mode replay module fixture events on a timer, flagged simulated.
 *
 * Implementation Steps:
 *   1. Implement a small EventSource wrapper with exponential reconnect.
 *   2. Expose the hook returning { events, status }.
 *   3. Close the stream on unmount and on scope change.
 *   4. Test with a mocked EventSource.
 *
 * Required Technologies:
 *   - EventSource (SSE)
 *   - React hooks
 *
 * Expected Interfaces:
 *   - useAgentEvents(scope: { projectId?: ID; workflowId?: ID }): { events: AgentEvent[]; status:
 *     "connecting"|"open"|"closed" }
 *
 * Dependencies:
 *   - [WBS 1.3.3 depends on] 1.2.1
 *   - [WBS 1.3.5 depends on] 1.2.4
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Server restarts mid-stream → reconnect without duplicating events (dedupe by id).
 *   - Browser tab hidden for long periods.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.3] Each module flips to API by config only; errors map to ErrorState.
 *   - [WBS 1.3.5] Events from all modules appear live; approval request opens the right page.
 *   - Events appear in the UI within 1 s of emit (paired with 1.2.4).
 *
 * Testing Instructions:
 *   - [WBS 1.3.3] Unit tests.
 *   - [WBS 1.3.5] Test with mocked EventSource.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */
