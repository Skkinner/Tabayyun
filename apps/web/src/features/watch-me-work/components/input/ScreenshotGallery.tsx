/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/watch-me-work/components/input/ScreenshotGallery.tsx
 * Module: Watch Me Work
 * Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
 * Branch: feature/watch-me-work
 * WBS Task ID: 4.3.1 Input studio UI (P0, 5.5 h)
 * Priority: P0
 * Scheduled Date: Wed 2 Dec – Thu 3 Dec 2026 (Days 2–3)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: ScreenshotGallery — Ordered thumbnails (object URLs revoked on remove), move up/down
 *   (drag P1), remove, replace, description per screenshot. Used on /automations/[id]/input (Watch
 *   Me Work input studio).
 *
 * Responsibilities:
 *   - Ordered thumbnails (object URLs revoked on remove), move up/down (drag P1), remove, replace,
 *     description per screenshot.
 *   - Section 12 spec "Screenshot gallery": grid/list, 160 px thumbnails with index badge; order
 *     runs right-to-left in RTL; alt text from description.
 *   - Page context (P14): Collect any combination of text, screenshots and video for one task.
 *
 * Implementation Steps:
 *   1. Define ScreenshotGalleryProps using types from contracts/watch-me-work.ts; do not
 *      redefine contract types locally.
 *   2. Render: Ordered thumbnails (object URLs revoked on remove), move up/down (drag P1),
 *      remove, replace, description per screenshot.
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
 *   - export function ScreenshotGallery(props: ScreenshotGalleryProps)
 *
 * Dependencies:
 *   - [WBS 4.3.1 depends on] 4.2.1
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
 *   - [WBS 4.3.1] All 7 combinations can be submitted; invalid files rejected with reason; object
 *     URLs revoked.
 *   - [Page spec P14] Any combination allowed; Analyze rules; validation; summary accurate;
 *     privacy acknowledged.
 *
 * Testing Instructions:
 *   - [WBS 4.3.1] Validation + combo tests.
 *   - Component test for ScreenshotGallery: renders with fixture data in EN and AR; key
 *     interactions fire callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
 *   dependency on Discovery or Data at any point (section 25); it must not import their internals.
 *   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
 *   integration requests; sandbox/** changes need an M1 security review.
 */
