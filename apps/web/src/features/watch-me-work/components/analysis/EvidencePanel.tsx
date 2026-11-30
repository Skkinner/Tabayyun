/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/watch-me-work/components/analysis/EvidencePanel.tsx
 * Module: Watch Me Work
 * Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
 * Branch: feature/watch-me-work
 * WBS Task ID: 4.4.3 Workflow analysis UI (P0, 4.5 h); 4.4.4 UI element detection: OmniParser
 *   (YOLO) (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Wed 2 Dec – Sat 5 Dec 2026 (Days 2–5) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: EvidencePanel — Evidence panel adapting to the combination (text / screens / video /
 *   unified for C4–C7), with OmniParser boxes on screenshots and keyframes. Used on
 *   /automations/[id]/analysis (Workflow analysis).
 *
 * Responsibilities:
 *   - Evidence panel adapting to the combination (text / screens / video / unified for C4–C7),
 *     with OmniParser boxes on screenshots and keyframes.
 *   - Page context (P15): Show the extracted workflow with its evidence and let the user correct
 *     it.
 *
 * Implementation Steps:
 *   1. Define EvidencePanelProps using types from contracts/watch-me-work.ts; do not redefine
 *      contract types locally.
 *   2. Render: Evidence panel adapting to the combination (text / screens / video / unified for
 *      C4–C7), with OmniParser boxes on screenshots and keyframes.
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
 *   - export function EvidencePanel(props: EvidencePanelProps)
 *
 * Dependencies:
 *   - [WBS 4.4.3 depends on] 4.4.1, 4.4.2 (fixtures until then)
 *   - [WBS 4.4.4 depends on] 4.4.1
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
 *   - [WBS 4.4.3] Inferred steps need confirmation; edits saved through the API.
 *   - [WBS 4.4.4] Buttons and fields detected on Demo B screenshots; step accuracy compared with
 *     and without detector.
 *   - [Page spec P15] Layout adapts per combo; every step shows evidence and certainty; conflicts
 *     need confirmation.
 *
 * Testing Instructions:
 *   - [WBS 4.4.3] 7 combo render tests.
 *   - [WBS 4.4.4] pytest on sample screenshot.
 *   - Component test for EvidencePanel: renders with fixture data in EN and AR; key interactions
 *     fire callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
 *   dependency on Discovery or Data at any point (section 25); it must not import their internals.
 *   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
 *   integration requests; sandbox/** changes need an M1 security review.
 */
