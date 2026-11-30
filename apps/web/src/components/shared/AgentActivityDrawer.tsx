/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/AgentActivityDrawer.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.5 Agent activity drawer (live SSE) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: AgentActivityDrawer: Global drawer (page G1) reading the SSE stream: filter by agent;
 *   status, time, progress, artifact link, warnings, approval requests. Shows actions only, never
 *   model reasoning.
 *
 * Responsibilities:
 *   - Global drawer (page G1) reading the SSE stream: filter by agent; status, time, progress,
 *     artifact link, warnings, approval requests. Shows actions only, never model reasoning.
 *   - Purpose (section 12): Observable agent actions.
 *   - Variants: project scope, workflow scope.
 *   - Appearance: Sheet 420 px, event list.
 *   - Interaction: Filter, open artifact, go to approval.
 *   - Page G1 spec: Show observable agent actions across the project or workflow. Components:
 *     Sheet, AgentFilter, AgentEventItem, ProgressBar, ApprovalLink.
 *
 * Implementation Steps:
 *   1. Define the props interface for AgentActivityDrawer using types from src/contracts (no
 *      local re-definitions of contract types).
 *   2. Build it from shadcn/ui primitives in components/ui and design tokens (no raw hex
 *      colours, no gradients, one shadow level only on dialogs/drawer).
 *   3. Implement each listed variant and the loading / disabled / error presentations.
 *   4. Use logical CSS (ms-*, me-*, start, end) so RTL needs no overrides; mirror directional
 *      icons only.
 *   5. Take all user-visible text as props or translated keys — no hard-coded strings.
 *   6. Write a render test per variant in EN and AR.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function AgentActivityDrawer(props: AgentActivityDrawerProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.5 depends on] 1.2.4
 *   - lib/sse.ts
 *   - contracts/agents.ts (AgentEvent)
 *   - components/ui/sheet.tsx
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Loading: Event skeleton.
 *   - Error: Failed event red with message.
 *   - Arabic / RTL: Opens from left.
 *   - Accessibility: aria-live for new events.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.5] Events from all modules appear live; approval request opens the right page.
 *   - [Page spec G1] Name, action, status, time, progress, artifact, warning, approval request; no
 *     model reasoning; Simulated label.
 *
 * Testing Instructions:
 *   - [WBS 1.3.5] Test with mocked EventSource.
 *   - Test with a mocked EventSource (1.3.5).
 *
 * Integration Notes: Released in a shared release; module owners import it from src/components and
 *   review M1 PRs that change it (≤ 15 min).
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */
