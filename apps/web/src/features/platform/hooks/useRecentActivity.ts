"use client";

import { useMemo } from "react";
import type { AgentEvent } from "@/contracts/agents";
import { dataSource } from "@/lib/api";
import { type AgentEventsState, useAgentEvents } from "@/lib/sse";
import { seededEvents } from "../services/summaries.service";

export const RECENT_ACTIVITY_LIMIT = 12;

/**
 * Latest agent events for the dashboard. API mode: history + live SSE (lib/sse.ts). MOCK mode: the
 * 12 seeded events plus anything module mocks emit on the in-memory bus.
 */
export function useRecentActivity(limit = RECENT_ACTIVITY_LIMIT): AgentEventsState {
  const source = dataSource("platform");
  const live = useAgentEvents({}, { history: limit, max: limit * 4 });
  const events = useMemo(() => {
    const all = source === "mock" ? [...live.events, ...(seededEvents as AgentEvent[])] : live.events;
    const seen = new Set<string>();
    return all
      .filter((e) => (seen.has(e.id) ? false : (seen.add(e.id), true)))
      .sort((a, b) => Date.parse(b.at) - Date.parse(a.at))
      .slice(0, limit);
  }, [source, live.events, limit]);
  return { ...live, events };
}
