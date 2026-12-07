/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/services/projects.service.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: projects.service: Platform projects service selecting mock or API adapter.
 *
 * Responsibilities:
 *   - Platform projects service selecting mock or API adapter.
 *   - Return ApiResponse<T> envelopes in both mock and API mode so callers handle one shape.
 *   - Mock results carry origin "simulated".
 *
 * Implementation Steps:
 *   1. Define the service interface (one method per endpoint the feature uses).
 *   2. Implement it for this mode.
 *   3. Load fixtures from ../mocks (mock) or call lib/api.ts (API).
 *   4. Test that mock and API shapes are identical.
 *
 * Required Technologies:
 *   - TypeScript
 *   - lib/api.ts
 *
 * Expected Interfaces:
 *   - Named exports for the service interface/implementation (see Responsibilities).
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *   - lib/api.ts (M1)
 *   - contracts/project.ts, contracts/agents.ts
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Fixture missing for a scenario → return ApiError NOT_FOUND, never throw.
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

import type { ApiResponse } from "@/contracts/common";
import type { Project } from "@/contracts/project";
import { ApiRequestError, dataSource } from "@/lib/api";
import {
  type ListOptions,
  type PlatformProjectRepository,
  getProjectRepository,
  projectsApi,
} from "@/lib/project-repository";

/** What the dashboard and /projects do with projects. Every method resolves to an envelope. */
export interface ProjectsService {
  list(options?: ListOptions): Promise<ApiResponse<Project[]>>;
  rename(id: string, name: string): Promise<ApiResponse<Project>>;
  archive(id: string): Promise<ApiResponse<Project>>;
  restore(id: string): Promise<ApiResponse<Project>>;
  remove(id: string): Promise<ApiResponse<Project>>;
}

/** Live service: the projects API (data persists in PostgreSQL). */
export const apiProjectsService: ProjectsService = {
  list: (options) => projectsApi.list(options),
  rename: (id, name) => projectsApi.update(id, { name }),
  archive: (id) => projectsApi.archive(id),
  restore: (id) => projectsApi.restore(id),
  remove: (id) => projectsApi.remove(id),
};

let mockRequest = 0;

/** Wraps an in-memory call in the same envelope as the API, with origin "simulated". */
async function simulated<T>(run: () => Promise<T>): Promise<ApiResponse<T>> {
  mockRequest += 1;
  const requestId = `mock-${mockRequest}`;
  try {
    return { ok: true, data: await run(), origin: "simulated", requestId };
  } catch (e) {
    if (e instanceof ApiRequestError) return { ...e.response, requestId };
    return { ok: false, error: { code: "UNKNOWN", message: String(e), details: { retryable: true } }, requestId };
  }
}

/** MOCK mode: the seeded in-memory repository (6 projects across statuses). */
export function mockProjectsService(repo: () => PlatformProjectRepository): ProjectsService {
  return {
    list: (options) => simulated(() => repo().list(options)),
    rename: (id, name) => simulated(() => repo().update(id, { name })),
    archive: (id) =>
      simulated(async () => {
        await repo().archive(id);
        const p = await repo().get(id);
        return p as Project;
      }),
    restore: (id) => simulated(() => repo().restore(id)),
    remove: (id) =>
      simulated(async () => {
        const p = await repo().get(id);
        await repo().remove(id);
        return p as Project;
      }),
  };
}

const mockService = mockProjectsService(getProjectRepository);

/** The service for the platform data-source switch (NEXT_PUBLIC_DATA_SOURCE_PLATFORM). */
export function getProjectsService(): ProjectsService {
  return dataSource("platform") === "api" ? apiProjectsService : mockService;
}
