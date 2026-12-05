/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/store/preferences.store.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.6 Settings page (P0, 0.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.6 (Sat 5 Dec)
 *
 * Purpose: preferences.store: Zustand store for UI preferences (theme, drawer open, project list
 *   view mode).
 *
 * Responsibilities:
 *   - Zustand store for UI preferences (theme, drawer open, project list view mode).
 *   - Only UI/session state — server data stays in hooks/services.
 *
 * Implementation Steps:
 *   1. Create the Zustand store with typed state and actions.
 *   2. Persist only what must survive reload (persistence of business data is the database's
 *      job).
 *   3. Unit-test actions.
 *
 * Required Technologies:
 *   - Zustand
 *
 * Expected Interfaces:
 *   - export const usePreferencesStore
 *
 * Dependencies:
 *   - [WBS 1.3.6 depends on] 1.3.2
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Reset state when the project/workflow id changes.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.6] Preferences persist.
 *
 * Testing Instructions:
 *   - [WBS 1.3.6] Manual check.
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

import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

export type ProjectsViewPreference = "table" | "cards";

export interface PreferencesState {
  /** Last view chosen on /projects; null = not chosen yet (phones start on cards). */
  projectsView: ProjectsViewPreference | null;
  setProjectsView: (view: ProjectsViewPreference) => void;
  reset: () => void;
}

export const preferencesStorageKey = "talia-preferences";

/** UI preferences kept in this browser (localStorage). Server data stays in hooks/services. */
export const usePreferencesStore = create<PreferencesState>()(
  persist(
    (set) => ({
      projectsView: null,
      setProjectsView: (projectsView) => set({ projectsView }),
      reset: () => set({ projectsView: null }),
    }),
    {
      name: preferencesStorageKey,
      version: 1,
      storage: createJSONStorage(() => localStorage),
      partialize: ({ projectsView }) => ({ projectsView }),
    },
  ),
);
