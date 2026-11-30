/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/watch-me-work/components/results/DurationCompare.tsx
 * Module: Watch Me Work
 * Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
 * Branch: feature/watch-me-work
 * WBS Task ID: 4.6.2 Automation lab and results UI (P0, 3 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: DurationCompare — Manual vs automated duration — measured shown separately from
 *   estimate. Used on /automations/[id]/results (Automation results).
 *
 * Responsibilities:
 *   - Manual vs automated duration — measured shown separately from estimate.
 *   - Page context (P18): Summarize what was automated, how well, and what to do next.
 *
 * Implementation Steps:
 *   1. Define DurationCompareProps using types from contracts/watch-me-work.ts; do not redefine
 *      contract types locally.
 *   2. Render: Manual vs automated duration — measured shown separately from estimate.
 *   3. Compose shared components from src/components (Button, DataTable, StatusBadge, AiBadge,
 *      EmptyState, ErrorState, Skeleton) instead of re-creating them.
 *   4. Read all strings from the "wmw" next-intl namespace (features/watch-me-work/messages).
 *   5. Use logical CSS and tokens only; verify RTL, dark mode and 375 px width.
 *   6. Emit user actions through callbacks to the page/hook — no direct fetch calls inside the
 *      component.
 *   7. Add a component test in features/watch-me-work/tests.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function DurationCompare(props: DurationCompareProps)
 *
 * Dependencies:
 *   - [WBS 4.6.2 depends on] 4.6.1
 *   - features/watch-me-work/hooks and services
 *   - src/components/shared (M1)
 *
 * Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
 *   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
 *   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
 *   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
 *   to Compose on D3.
 *
 * Edge Cases:
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 4.6.2] Measured duration shown separately from estimate.
 *   - [Page spec P18] Estimated vs measured (simulated) shown; approval history; recommendations.
 *
 * Testing Instructions:
 *   - [WBS 4.6.2] Component tests.
 *   - Component test for DurationCompare: renders with fixture data in EN and AR; key interactions
 *     fire callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
 *   dependency on Discovery or Data at any point (section 25); it must not import their internals.
 *   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
 *   integration requests; sandbox/** changes need an M1 security review.
 */
