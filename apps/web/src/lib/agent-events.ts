/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/agent-events.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.4 (Day 1, shared release 0.1)
 *
 * Purpose: Frontend emitAgentEvent stub (Day 1) so module UIs can record observable agent actions
 *   before the backend event bus exists.
 *
 * Responsibilities:
 *   - Signature from section 16: emitAgentEvent(e: Omit<AgentEvent, "id" | "at">): void.
 *   - Day 1: push to an in-memory list read by the drawer; later: no-op in API mode because events
 *     come from the backend SSE stream.
 *
 * Implementation Steps:
 *   1. Implement the stub with an in-memory store.
 *   2. Keep the signature frozen.
 *   3. Document the switch to SSE in shared release 0.3.
 *
 * Required Technologies:
 *   - TypeScript
 *
 * Expected Interfaces:
 *   - emitAgentEvent(e: Omit<AgentEvent, "id"|"at">): void
 *
 * Dependencies:
 *   - [WBS 1.1.4 depends on] 1.1.2
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Called during SSR → ignore.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import type { AgentEvent } from "@/contracts";

// Day-1 stub (shared release 0.1): events live in memory in the browser so module UIs can record
// agent actions before the backend bus exists. From shared release 0.3 the drawer reads the SSE
// stream (lib/sse.ts) in API mode and this stays the mock-mode source. The signature is frozen.

type Listener = (events: readonly AgentEvent[]) => void;

const MAX_EVENTS = 200;
let events: AgentEvent[] = [];
const listeners = new Set<Listener>();
let counter = 0;

function nextId(): string {
  counter += 1;
  return typeof crypto !== "undefined" && "randomUUID" in crypto ? crypto.randomUUID() : `evt_${Date.now()}_${counter}`;
}

export function emitAgentEvent(e: Omit<AgentEvent, "id" | "at">): void {
  if (typeof window === "undefined") return; // called during SSR → ignore
  const event: AgentEvent = { ...e, id: nextId(), at: new Date().toISOString() };
  events = [event, ...events].slice(0, MAX_EVENTS);
  listeners.forEach((listener) => listener(events));
}

/** Newest first. */
export function getAgentEvents(): readonly AgentEvent[] {
  return events;
}

/** Returns an unsubscribe function; works with React's useSyncExternalStore. */
export function subscribeAgentEvents(listener: Listener): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

/** Test helper. */
export function clearAgentEvents(): void {
  events = [];
  listeners.forEach((listener) => listener(events));
}
