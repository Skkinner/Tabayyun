/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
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
 * Status: Implemented — useAgentEvents for WBS 1.3.3 (Fri 4 Dec); the drawer UI is 1.3.5.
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

import { useEffect, useState } from "react";
import type { ApiError, ID } from "@/contracts/common";
import type { AgentEvent } from "@/contracts";
import { getAgentEvents, subscribeAgentEvents } from "./agent-events";
import { apiFetch, apiUrl, dataSource, type DataSource } from "./api";

export interface AgentEventScope {
  projectId?: ID;
  workflowId?: ID;
}

export type StreamStatus = "connecting" | "open" | "closed";

export interface UseAgentEventsOptions {
  /** Default true. False closes the stream (e.g. drawer hidden). */
  enabled?: boolean;
  /** Overrides the platform data-source switch (tests, storybook-style pages). */
  source?: DataSource;
  /** Most events kept in memory (newest first). Default 200. */
  max?: number;
  /** How many stored events to load before going live. Default 50. */
  history?: number;
}

export interface AgentEventsState {
  /** Newest first, unique by id. */
  events: AgentEvent[];
  status: StreamStatus;
  /** Set when the history request failed; the live stream still runs. */
  error?: ApiError;
}

const STATUSES = new Set(["queued", "running", "succeeded", "warning", "failed", "awaiting_approval"]);

/** One SSE `data` payload → AgentEvent, or null for anything malformed (ignored, never thrown). */
export function parseAgentEvent(data: string): AgentEvent | null {
  try {
    const v = JSON.parse(data) as Partial<AgentEvent> | null;
    if (!v || typeof v.id !== "string" || typeof v.agent !== "string" || typeof v.action !== "string") return null;
    if (typeof v.status !== "string" || !STATUSES.has(v.status) || typeof v.at !== "string") return null;
    return { ...v, scope: v.scope ?? {}, simulated: v.simulated === true } as AgentEvent;
  } catch {
    return null;
  }
}

/** Whether an event belongs to the scope (no scope = everything, for the dashboard). */
export function matchesScope(event: AgentEvent, scope: AgentEventScope): boolean {
  if (scope.projectId && event.scope?.projectId !== scope.projectId) return false;
  if (scope.workflowId && event.scope?.workflowId !== scope.workflowId) return false;
  return true;
}

/** Adds events (any order) to a newest-first list, skipping ids already there. */
export function mergeEvents(current: readonly AgentEvent[], incoming: readonly AgentEvent[], max = 200): AgentEvent[] {
  const seen = new Set(current.map((e) => e.id));
  const fresh: AgentEvent[] = [];
  for (const e of incoming) {
    if (!seen.has(e.id)) {
      seen.add(e.id);
      fresh.push(e);
    }
  }
  if (!fresh.length) return current as AgentEvent[];
  fresh.reverse(); // incoming is oldest first
  return [...fresh, ...current].slice(0, max);
}

/** Client reconnect delay after the browser gave up: 1 s, 2 s, 4 s … capped at 30 s. */
export function reconnectDelay(attempt: number): number {
  return Math.min(30_000, 1000 * 2 ** Math.max(0, attempt));
}

/**
 * Live AgentEvents for a project, a workflow, or everything (no scope).
 *
 * API mode: loads the latest stored events (`GET /api/events`), then opens
 * `GET /api/events/stream` from the newest one, so nothing is missed or shown twice. The browser
 * reconnects by itself (sending Last-Event-ID); if it gives up, the hook reopens the stream with
 * `?lastEventId=` and exponential backoff. Closed on unmount and when the scope changes.
 *
 * Mock mode: reads the in-memory bus in lib/agent-events.ts, which module mocks fill with
 * simulated events through emitAgentEvent().
 */
export function useAgentEvents(scope: AgentEventScope = {}, options: UseAgentEventsOptions = {}): AgentEventsState {
  const { enabled = true, max = 200, history = 50 } = options;
  const source = options.source ?? dataSource("platform");
  const { projectId, workflowId } = scope;
  const [state, setState] = useState<AgentEventsState>({ events: [], status: enabled ? "connecting" : "closed" });

  useEffect(() => {
    if (!enabled) {
      setState((s) => ({ ...s, status: "closed" }));
      return;
    }
    const target = { projectId, workflowId };

    if (source === "mock") {
      const sync = (all: readonly AgentEvent[]) =>
        setState({ events: all.filter((e) => matchesScope(e, target)).slice(0, max), status: "open" });
      sync(getAgentEvents());
      return subscribeAgentEvents(sync);
    }

    let disposed = false;
    let es: EventSource | null = null;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let attempt = 0;
    let lastId: string | undefined;
    const controller = new AbortController();
    setState({ events: [], status: "connecting" });

    const add = (incoming: AgentEvent[]) => setState((s) => ({ ...s, events: mergeEvents(s.events, incoming, max) }));

    const open = () => {
      if (disposed) return;
      es = new EventSource(apiUrl("/api/events/stream", { projectId, workflowId, lastEventId: lastId }));
      es.onopen = () => {
        attempt = 0;
        setState((s) => ({ ...s, status: "open" }));
      };
      es.onmessage = (msg: MessageEvent<string>) => {
        const event = parseAgentEvent(msg.data);
        if (!event || !matchesScope(event, target)) return;
        lastId = msg.lastEventId || event.id;
        add([event]);
      };
      es.onerror = () => {
        if (disposed || !es) return;
        if (es.readyState === EventSource.CLOSED) {
          // The browser gave up (e.g. the API answered with an error): retry ourselves.
          es.close();
          es = null;
          setState((s) => ({ ...s, status: "connecting" }));
          timer = setTimeout(open, reconnectDelay(attempt++));
        } else {
          setState((s) => ({ ...s, status: "connecting" })); // the browser is reconnecting
        }
      };
    };

    void (async () => {
      const res = await apiFetch<AgentEvent[]>("/api/events", {
        query: { projectId, workflowId, limit: history },
        signal: controller.signal,
      });
      if (disposed) return;
      if (res.ok) {
        const stored = res.data ?? [];
        lastId = stored.at(-1)?.id;
        add(stored);
      } else {
        setState((s) => ({ ...s, error: res }));
      }
      open();
    })();

    return () => {
      disposed = true;
      controller.abort();
      clearTimeout(timer);
      es?.close();
    };
  }, [enabled, source, projectId, workflowId, max, history]);

  return state;
}
