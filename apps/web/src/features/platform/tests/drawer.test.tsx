/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/drawer.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.5 Agent activity drawer (live SSE) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: In progress — 1.1.4 event stub tests done (Day 1); drawer UI tests with 1.3.5
 *
 * Purpose: Frontend test placeholder: AgentActivityDrawer with mocked EventSource.
 *
 * Responsibilities:
 *   - AgentActivityDrawer with mocked EventSource.
 *
 * Implementation Steps:
 *   1. Write Vitest + Testing Library tests against the mock service.
 *   2. Render in both locales (dir ltr/rtl).
 *   3. Run in CI with tsc and lint.
 *
 * Required Technologies:
 *   - Vitest
 *   - Testing Library
 *
 * Expected Interfaces:
 *   - describe/it test suites (no production exports).
 *
 * Dependencies:
 *   - [WBS 1.3.5 depends on] 1.2.4
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Avoid real network calls; use the mock service.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.5] Events from all modules appear live; approval request opens the right page.
 *
 * Testing Instructions:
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

import { afterEach, describe, expect, it, vi } from "vitest";
import { clearAgentEvents, emitAgentEvent, getAgentEvents, subscribeAgentEvents } from "@/lib/agent-events";

// Day 1 (1.1.4): the event stub. The drawer UI tests are added with 1.3.5.
describe("emitAgentEvent stub", () => {
  afterEach(() => clearAgentEvents());

  it("accepts an AgentEvent without id/at and stores it newest first with both filled in", () => {
    emitAgentEvent({ agent: "profiling", scope: { projectId: "p1" }, action: "Profiling", status: "running", simulated: true });
    emitAgentEvent({ agent: "cleaning", scope: { projectId: "p1" }, action: "Cleaning", status: "queued", simulated: true });

    const [latest, first] = getAgentEvents();
    expect(latest.agent).toBe("cleaning");
    expect(first.agent).toBe("profiling");
    expect(latest.id).not.toBe(first.id);
    expect(Number.isNaN(Date.parse(latest.at))).toBe(false);
  });

  it("notifies subscribers until they unsubscribe", () => {
    const listener = vi.fn();
    const unsubscribe = subscribeAgentEvents(listener);
    emitAgentEvent({ agent: "automation", scope: { workflowId: "w1" }, action: "Run", status: "succeeded", simulated: false });
    unsubscribe();
    emitAgentEvent({ agent: "automation", scope: { workflowId: "w1" }, action: "Run", status: "failed", simulated: false });

    expect(listener).toHaveBeenCalledOnce();
    expect(listener.mock.calls[0][0][0].status).toBe("succeeded");
  });
});
