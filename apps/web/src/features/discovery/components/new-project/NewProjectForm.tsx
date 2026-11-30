/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/discovery/components/new-project/NewProjectForm.tsx
 * Module: AI Discovery & Feasibility
 * Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
 * Branch: feature/ai-discovery
 * WBS Task ID: 2.2.1 Create AI project form (P0, 1.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: NewProjectForm — Form: project name, organization, industry (Select), initial business
 *   problem (textarea), desired outcome, notes; inline AR/EN validation; "Begin discovery" submits.
 *   Used on /projects/new (Create AI project).
 *
 * Responsibilities:
 *   - Form: project name, organization, industry (Select), initial business problem (textarea),
 *     desired outcome, notes; inline AR/EN validation; "Begin discovery" submits.
 *   - Page context (P04): Capture the client’s initial request in plain language.
 *
 * Implementation Steps:
 *   1. Define NewProjectFormProps using types from contracts/discovery.ts,
 *      contracts/feasibility.ts, contracts/project.ts; do not redefine contract types locally.
 *   2. Render: Form: project name, organization, industry (Select), initial business problem
 *      (textarea), desired outcome, notes; inline AR/EN validation; "Begin discovery" submits.
 *   3. Compose shared components from src/components (Button, DataTable, StatusBadge, AiBadge,
 *      EmptyState, ErrorState, Skeleton) instead of re-creating them.
 *   4. Read all strings from the "discovery" next-intl namespace (features/discovery/messages).
 *   5. Use logical CSS and tokens only; verify RTL, dark mode and 375 px width.
 *   6. Emit user actions through callbacks to the page/hook — no direct fetch calls inside the
 *      component.
 *   7. Add a component test in features/discovery/tests.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function NewProjectForm(props: NewProjectFormProps)
 *
 * Dependencies:
 *   - [WBS 2.2.1 depends on] Contracts v1
 *   - features/discovery/hooks and services
 *   - src/components/shared (M1)
 *
 * Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
 *   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
 *   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
 *   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
 *   change only. Train and test on apps/api/data/demo_a clean fixture until
 *   data.public.get_clean_dataset() is wired on Day 6.
 *
 * Edge Cases:
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 2.2.1] Required fields validated AR/EN; creates project with status interviewing.
 *   - [Page spec P04] Required fields validated inline; Arabic input; creates project and opens
 *     interview.
 *
 * Testing Instructions:
 *   - [WBS 2.2.1] Form tests.
 *   - Component test for NewProjectForm: renders with fixture data in EN and AR; key interactions
 *     fire callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
 *   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
 *   cross-module data is read only through data.public (backend) or the other feature's index.ts
 *   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
 *   pyproject.toml) are requested from M1 as integration requests.
 */
