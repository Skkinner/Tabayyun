/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/project-repository.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.3 Contracts v1: TypeScript + Pydantic (P0, 2 h); 1.3.4 Dashboard and projects
 *   page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Sat 5 Dec 2026 (Days 1–5) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: ProjectRepository implementations: an in-memory adapter (Day 1, used by M2/M3 in mock
 *   mode) and an API adapter over /api/projects (after 1.2.1).
 *
 * Responsibilities:
 *   - InMemoryProjectRepository seeded with Demo A and Demo C projects (seeds come from fixtures,
 *     not invented here).
 *   - ApiProjectRepository calling GET/POST/PATCH/DELETE /api/projects.
 *   - Factory choosing the adapter from dataSource("platform").
 *
 * Implementation Steps:
 *   1. Implement both adapters behind the ProjectRepository interface.
 *   2. Export getProjectRepository().
 *   3. Unit-test CRUD + archive on the in-memory adapter.
 *
 * Required Technologies:
 *   - TypeScript
 *
 * Expected Interfaces:
 *   - getProjectRepository(): ProjectRepository
 *
 * Dependencies:
 *   - [WBS 1.1.3 depends on] 1.1.2
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Concurrent edits in two tabs (last write wins).
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.3] All types compile (tsc, mypy-lite via ruff); reviewed by M2–M4; frozen 13:00,
 *     additive changes only after.
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *
 * Testing Instructions:
 *   - [WBS 1.1.3] tsc + pytest import test.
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

import type { ApiError, ApiResponse } from "@/contracts/common";
import type { DiscoveryStage, NewProjectInput, Project, ProjectRepository, ProjectStatus, StageState } from "@/contracts/project";
import seed from "./fixtures/projects.seed.json";
import { ApiRequestError, apiFetch, dataSource, unwrap } from "./api";

export interface ListOptions {
  /** Archived projects are left out unless asked for (same default as the API). */
  includeArchived?: boolean;
}

/** ProjectRepository plus the extras the projects page needs (archived listing, restore). */
export interface PlatformProjectRepository extends ProjectRepository {
  list(options?: ListOptions): Promise<Project[]>;
  restore(id: string): Promise<Project>;
}

export const STAGES: readonly DiscoveryStage[] = [
  "interview",
  "problem",
  "data",
  "quality",
  "cleaning",
  "integration",
  "feasibility",
  "report",
];

const path = (id: string) => `/api/projects/${encodeURIComponent(id)}`;

/**
 * The projects endpoints as ApiResponse-returning calls (never throw). The platform service uses
 * them directly; ApiProjectRepository unwraps them for code that prefers the repository interface.
 */
export const projectsApi = {
  list: (options: ListOptions = {}) =>
    apiFetch<Project[]>("/api/projects", { query: { includeArchived: options.includeArchived || undefined } }),
  get: (id: string) => apiFetch<Project>(path(id)),
  create: (input: NewProjectInput) => apiFetch<Project>("/api/projects", { method: "POST", json: input }),
  update: (id: string, patch: Partial<Project>) => apiFetch<Project>(path(id), { method: "PATCH", json: patch }),
  archive: (id: string) => apiFetch<Project>(`${path(id)}/archive`, { method: "POST" }),
  restore: (id: string) => apiFetch<Project>(`${path(id)}/restore`, { method: "POST" }),
  remove: (id: string) => apiFetch<Project>(path(id), { method: "DELETE" }),
} satisfies Record<string, (...args: never[]) => Promise<ApiResponse<unknown>>>;

/** Over /api/projects. Failures throw ApiRequestError (carrying the ApiError envelope). */
export class ApiProjectRepository implements PlatformProjectRepository {
  async list(options?: ListOptions) {
    return unwrap(await projectsApi.list(options));
  }
  async get(id: string) {
    const res = await projectsApi.get(id);
    if (!res.ok && res.error.code === "NOT_FOUND") return undefined;
    return unwrap(res);
  }
  async create(input: NewProjectInput) {
    return unwrap(await projectsApi.create(input));
  }
  async update(id: string, patch: Partial<Project>) {
    return unwrap(await projectsApi.update(id, patch));
  }
  async archive(id: string) {
    unwrap(await projectsApi.archive(id));
  }
  async restore(id: string) {
    return unwrap(await projectsApi.restore(id));
  }
  async remove(id: string) {
    unwrap(await projectsApi.remove(id));
  }
}

function notFound(id: string): ApiRequestError {
  const error: ApiError = {
    ok: false,
    error: { code: "NOT_FOUND", message: `Project ${id} was not found.`, details: { retryable: false } },
    requestId: "",
  };
  return new ApiRequestError(error);
}

const clone = <T>(value: T): T => JSON.parse(JSON.stringify(value)) as T;

/**
 * In-memory adapter for MOCK mode and tests, mirroring the API's rules: newest update first,
 * archived hidden by default, archive remembers the previous status, stages merge on update.
 * Returned objects are copies, so callers cannot mutate the store by accident.
 */
export class InMemoryProjectRepository implements PlatformProjectRepository {
  private projects = new Map<string, Project>();
  private statusBeforeArchive = new Map<string, ProjectStatus>();
  private counter = 0;

  constructor(initial: readonly Project[] = seed as Project[]) {
    for (const p of initial) this.projects.set(p.id, clone(p));
  }

  private now(): string {
    // Strictly increasing so "most recently updated first" is stable even within one millisecond.
    const t = Math.max(Date.now(), ...[...this.projects.values()].map((p) => Date.parse(p.updatedAt) + 1));
    return new Date(t).toISOString();
  }

  private load(id: string): Project {
    const p = this.projects.get(id);
    if (!p) throw notFound(id);
    return p;
  }

  private save(p: Project): Project {
    p.updatedAt = this.now();
    this.projects.set(p.id, p);
    return clone(p);
  }

  async list(options: ListOptions = {}) {
    return [...this.projects.values()]
      .filter((p) => options.includeArchived || p.status !== "archived")
      .sort((a, b) => Date.parse(b.updatedAt) - Date.parse(a.updatedAt))
      .map(clone);
  }

  async get(id: string) {
    const p = this.projects.get(id);
    return p ? clone(p) : undefined;
  }

  async create(input: NewProjectInput) {
    const stages = Object.fromEntries(STAGES.map((s) => [s, "not_started"])) as Record<DiscoveryStage, StageState>;
    stages.interview = "in_progress";
    const now = this.now();
    this.counter += 1;
    const project: Project = {
      ...clone(input),
      id: `prj_mock_${this.counter}_${Date.now().toString(36)}`,
      status: "interviewing",
      currentStage: "interview",
      stages,
      createdAt: now,
      updatedAt: now,
    };
    this.projects.set(project.id, project);
    return clone(project);
  }

  async update(id: string, patch: Partial<Project>) {
    const current = this.load(id);
    const { stages, status, ...rest } = clone(patch);
    // id and timestamps are owned by the store, as on the API.
    delete rest.id;
    delete rest.createdAt;
    delete rest.updatedAt;
    const next: Project = { ...current, ...rest };
    if (stages) next.stages = { ...current.stages, ...stages };
    if (status && status !== current.status) {
      if (status === "archived") this.statusBeforeArchive.set(id, current.status);
      next.status = status;
    }
    return this.save(next);
  }

  async archive(id: string) {
    const p = this.load(id);
    if (p.status === "archived") return;
    this.statusBeforeArchive.set(id, p.status);
    this.save({ ...p, status: "archived" });
  }

  async restore(id: string) {
    const p = this.load(id);
    if (p.status !== "archived") return clone(p);
    const status = this.statusBeforeArchive.get(id) ?? "draft";
    this.statusBeforeArchive.delete(id);
    return this.save({ ...p, status });
  }

  async remove(id: string) {
    this.load(id);
    this.projects.delete(id);
    this.statusBeforeArchive.delete(id);
  }
}

let mockRepository: InMemoryProjectRepository | undefined;
let apiRepository: ApiProjectRepository | undefined;

/** The adapter for the platform data source: API over /api/projects, or the seeded in-memory store. */
export function getProjectRepository(): PlatformProjectRepository {
  if (dataSource("platform") === "api") return (apiRepository ??= new ApiProjectRepository());
  return (mockRepository ??= new InMemoryProjectRepository());
}

/** Test helper: start the mock store again from the seed. */
export function resetMockProjectRepository(initial?: readonly Project[]): void {
  mockRepository = new InMemoryProjectRepository(initial);
}
