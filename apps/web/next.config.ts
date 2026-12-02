/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/next.config.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.2 (Day 1)
 *
 * Purpose: Next.js configuration: next-intl plugin (no locale routing), strict mode, output
 *   standalone for the Docker image.
 *
 * Responsibilities:
 *   - Register the next-intl plugin pointing to src/i18n/request.ts.
 *   - output: "standalone" for the web Docker image.
 *   - No rewrites that would expose API secrets; the API base URL is public config only.
 *
 * Implementation Steps:
 *   1. Create the config with the next-intl wrapper.
 *   2. Verify pnpm build.
 *
 * Required Technologies:
 *   - Next.js 15
 *   - next-intl
 *
 * Expected Interfaces:
 *   - default export NextConfig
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
 *   - Build must not inline any server secret.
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

import type { NextConfig } from "next";
import createNextIntlPlugin from "next-intl/plugin";

const withNextIntl = createNextIntlPlugin("./src/i18n/request.ts");

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Standalone output is for the Docker image (set in apps/web/Dockerfile). It needs symlinks,
  // which plain Windows accounts cannot create, so local builds skip it.
  output: process.env.NEXT_OUTPUT_STANDALONE === "1" ? "standalone" : undefined,
  poweredByHeader: false,
};

export default withNextIntl(nextConfig);
