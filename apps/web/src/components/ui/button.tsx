/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/ui/button.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 1.3.2 Shared
 *   components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Fri 4 Dec 2026 (Days 1–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: Button: shadcn/ui primitive "Button" restyled with Tali'a tokens.
 *
 * Responsibilities:
 *   - shadcn/ui primitive "Button" restyled with Tali'a tokens.
 *   - Purpose (section 12): Actions.
 *   - Variants: primary, secondary, ghost, destructive, icon.
 *   - Appearance: 36 px, radius 8, 14/500.
 *   - Interaction: Hover, press, focus ring.
 *
 * Implementation Steps:
 *   1. Generate the primitive with the shadcn CLI on Day 1 (e.g. "pnpm dlx shadcn@latest add
 *      button") — the CLI output replaces this placeholder; do not hand-write it.
 *   2. Restyle with tokens: radius 6 for inputs/chips, 10 for cards/tables, 12 for dialogs;
 *      focus ring visible.
 *   3. Keep Radix accessibility roles intact.
 *   4. Verify RTL rendering.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *   - shadcn/ui
 *   - Radix UI
 *   - Tailwind
 *
 * Expected Interfaces:
 *   - export function Button(props: ButtonProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
 *   - src/styles/tokens.css
 *   - src/components/ui primitives
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Loading: Spinner + aria-busy.
 *   - Disabled: 50% opacity, no pointer.
 *   - Error: Destructive style only for deletes.
 *   - Arabic / RTL: Icon order mirrors.
 *   - Accessibility: Visible label or aria-label; min 36×36.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api;
 *     CI runs lint/type-check/tests for both; pushed by 11:00.
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.1.2] Clean-clone check by another member.
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of Button; RTL snapshot; keyboard interaction where
 *     interactive.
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
