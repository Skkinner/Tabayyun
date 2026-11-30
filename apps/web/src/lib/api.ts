/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/api.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.3 API client and data-source switch (P0, 1 h)
 * Priority: P0
 * Scheduled Date: Fri 4 Dec 2026 (Day 4) · includes Friday 4 Dec half day (~4 h at own time, no
 *   meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: Typed fetch wrapper returning ApiResponse<T>, plus the per-module data-source switch
 *   (NEXT_PUBLIC_DATA_SOURCE=mock|api) so each module flips from mock to API by configuration only.
 *
 * Responsibilities:
 *   - Build request URLs from NEXT_PUBLIC_API_BASE_URL (exact env name decided by M1; document in
 *     .env.example).
 *   - Parse the envelope { ok, data, origin, requestId } or { ok:false, error }.
 *   - Map network failures and non-JSON responses to ApiError UNKNOWN with retry hint.
 *   - Expose dataSource(module) returning "mock" | "api" for discovery, data, wmw and platform.
 *   - Never attach any API key — the browser never sees secrets.
 *
 * Implementation Steps:
 *   1. Define apiFetch<T>(path, init) returning Promise<ApiResponse<T>>.
 *   2. Define multipart upload helper for /api/files and module upload endpoints with progress
 *      callback.
 *   3. Define dataSource(module) reading the NEXT_PUBLIC_DATA_SOURCE value(s).
 *   4. Unit-test envelope parsing and error mapping.
 *
 * Required Technologies:
 *   - TypeScript
 *   - fetch API
 *
 * Expected Interfaces:
 *   - apiFetch<T>(path: string, init?: RequestInit): Promise<ApiResponse<T>>
 *   - apiUpload<T>(path, formData, onProgress?): Promise<ApiResponse<T>>
 *   - dataSource(module: "platform"|"discovery"|"data"|"wmw"): "mock"|"api"
 *
 * Dependencies:
 *   - [WBS 1.3.3 depends on] 1.2.1
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Plan names one variable NEXT_PUBLIC_DATA_SOURCE "per module" without exact per-module names
 *     — see docs/open-questions.md.
 *   - 204/empty bodies, timeouts on long AI calls, CORS errors.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.3] Each module flips to API by config only; errors map to ErrorState.
 *
 * Testing Instructions:
 *   - [WBS 1.3.3] Unit tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */
