/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/hooks/useModuleSummaries.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: useModuleSummaries — React hook: Load ModuleSummary for discovery, data and wmw
 *   (dashboard tiles).
 *
 * Responsibilities:
 *   - Load ModuleSummary for discovery, data and wmw (dashboard tiles).
 *   - Returns { data, status, error, actions } so components stay presentational.
 *   - Delegates I/O to the feature service (mock or API chosen by configuration).
 *
 * Implementation Steps:
 *   1. Define the return type using contract types.
 *   2. Call the feature service; map ApiError to the error field.
 *   3. Expose loading/empty/error status for the page states.
 *   4. Unit-test with the mock service.
 *
 * Required Technologies:
 *   - React hooks
 *   - Zustand (when shared state is needed)
 *
 * Expected Interfaces:
 *   - export function useModuleSummaries(…): { data; status; error; …actions }
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *   - features/platform/services
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Component unmounts during a request → ignore the late result.
 *   - Retry after an LLM failure must not duplicate a message or decision.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { ModuleSummary } from "@/contracts/agents";
import type { ApiError, ApiResponse, DataOrigin } from "@/contracts/common";
import { SUMMARY_MODULES, type SummaryModule, getHoursSaved, getModuleSummary } from "../services/summaries.service";

export interface Tile<T> {
  status: "loading" | "success" | "error";
  data?: T;
  origin?: DataOrigin;
  error?: ApiError;
}

export interface ModuleSummariesState {
  modules: Record<SummaryModule, Tile<ModuleSummary>>;
  hoursSaved: Tile<number | null>;
  reload: () => void;
}

export interface SummaryLoaders {
  summary?: (module: SummaryModule) => Promise<ApiResponse<ModuleSummary>>;
  hoursSaved?: () => Promise<ApiResponse<number | null>>;
}

const loading = { status: "loading" } as const;
const initial = () => ({
  modules: { discovery: loading, data: loading, wmw: loading } as Record<SummaryModule, Tile<ModuleSummary>>,
  hoursSaved: loading as Tile<number | null>,
});

function toTile<T>(res: ApiResponse<T>): Tile<T> {
  return res.ok ? { status: "success", data: res.data, origin: res.origin } : { status: "error", error: res };
}

/**
 * ModuleSummary for discovery, data and wmw, loaded independently: one failing endpoint marks only
 * its own tile as unavailable ("—"); the others still render.
 */
export function useModuleSummaries(loaders: SummaryLoaders = {}): ModuleSummariesState {
  const summary = loaders.summary ?? getModuleSummary;
  const hours = loaders.hoursSaved ?? getHoursSaved;
  const [state, setState] = useState(initial);
  const generation = useRef(0);

  const reload = useCallback(() => {
    const gen = ++generation.current;
    setState(initial());
    for (const m of SUMMARY_MODULES) {
      void summary(m).then((res) => {
        if (gen === generation.current) setState((s) => ({ ...s, modules: { ...s.modules, [m]: toTile(res) } }));
      });
    }
    void hours().then((res) => {
      if (gen === generation.current) setState((s) => ({ ...s, hoursSaved: toTile(res) }));
    });
  }, [summary, hours]);

  useEffect(() => {
    reload();
    return () => {
      generation.current += 1;
    };
  }, [reload]);

  return { ...state, reload };
}
