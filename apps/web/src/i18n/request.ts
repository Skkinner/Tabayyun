/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/i18n/request.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.4 (Day 1, shared release 0.1)
 *
 * Purpose: next-intl getRequestConfig: reads the locale cookie and merges message namespaces from
 *   src/messages/platform and each feature's messages folder.
 *
 * Responsibilities:
 *   - Load messages/platform/{locale}.json plus
 *     features/{discovery,data-intelligence,watch-me-work}/messages/{locale}.json under their
 *     namespaces.
 *   - Module message files live inside modules (conflict prevention rule).
 *
 * Implementation Steps:
 *   1. Implement getRequestConfig with cookie lookup.
 *   2. Merge namespaces: platform, discovery, data, wmw.
 *   3. Test locale persistence.
 *
 * Required Technologies:
 *   - next-intl
 *
 * Expected Interfaces:
 *   - default export getRequestConfig(...)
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
 *   - Missing key in AR → show the key in dev and fail a test, never silently fall back.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *   - Locale persistence test (1.1.4).
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import { cookies } from "next/headers";
import { getRequestConfig } from "next-intl/server";
import { resolveLocale, localeCookie } from "./config";
import { loadMessages } from "./messages";

export default getRequestConfig(async () => {
  const store = await cookies();
  const locale = resolveLocale(store.get(localeCookie)?.value);
  return {
    locale,
    messages: await loadMessages(locale),
    // A missing key renders as "namespace.key" so it is obvious in dev; a test checks AR/EN key parity.
    getMessageFallback: ({ namespace, key }) => [namespace, key].filter(Boolean).join("."),
  };
});
