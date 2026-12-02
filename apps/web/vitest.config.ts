/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/vitest.config.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.2 (Day 1)
 *
 * Purpose: Vitest configuration for frontend unit/component tests (jsdom, Testing Library setup,
 *   "@" alias).
 *
 * Responsibilities:
 *   - Include src/**\/tests/**\/*.test.{ts,tsx}.
 *   - Setup file registering Testing Library matchers.
 *
 * Implementation Steps:
 *   1. Create config.
 *   2. Add pnpm test script.
 *
 * Required Technologies:
 *   - Vitest
 *   - jsdom
 *   - Testing Library
 *
 * Expected Interfaces:
 *   - default export defineConfig(...)
 *
 * Dependencies:
 *   - None beyond the shared contracts.
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - EventSource is not in jsdom — tests mock it.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api;
 *     CI runs lint/type-check/tests for both; pushed by 11:00.
 *
 * Testing Instructions:
 *   - [WBS 1.1.2] Clean-clone check by another member.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import { globSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

const testGlob = "src/**/tests/**/*.test.{ts,tsx}";

// Skeleton test files that are still briefs (no tests yet) would fail as "no test suite found".
// Skip them until their owner implements them; they are picked up automatically after that.
const placeholderTests = globSync(testGlob)
  .map((file) => file.replaceAll("\\", "/"))
  .filter((file) => readFileSync(file, "utf8").includes("Status: Not started — PLACEHOLDER"));

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./vitest.setup.ts"],
    include: [testGlob],
    exclude: ["node_modules/**", ...placeholderTests],
    css: false,
  },
});
