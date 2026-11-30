/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/data-intelligence/components/sources/OcrStatus.tsx
 * Module: Data Intelligence
 * Owner: Member 3 — Data Intelligence · role: Data Intelligence (full stack)
 * Branch: feature/data-intelligence
 * WBS Task ID: 3.3.1 Data sources UI (P0, 3 h); 3.7.1 PDF tables and OCR (pdfplumber + PaddleOCR)
 *   (P0, 4 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Sat 5 Dec 2026 (Days 1–5) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: OcrStatus — Dataset.ocrStatus badge with OCR confidence for scanned PDFs. Used on
 *   /projects/[id]/data (Data sources).
 *
 * Responsibilities:
 *   - Dataset.ocrStatus badge with OCR confidence for scanned PDFs.
 *   - Page context (P07): Collect the client’s files and show what is in them.
 *
 * Implementation Steps:
 *   1. Define OcrStatusProps using types from contracts/data.ts; do not redefine contract types
 *      locally.
 *   2. Render: Dataset.ocrStatus badge with OCR confidence for scanned PDFs.
 *   3. Compose shared components from src/components (Button, DataTable, StatusBadge, AiBadge,
 *      EmptyState, ErrorState, Skeleton) instead of re-creating them.
 *   4. Read all strings from the "data" next-intl namespace
 *      (features/data-intelligence/messages).
 *   5. Use logical CSS and tokens only; verify RTL, dark mode and 375 px width.
 *   6. Emit user actions through callbacks to the page/hook — no direct fetch calls inside the
 *      component.
 *   7. Add a component test in features/data-intelligence/tests.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function OcrStatus(props: OcrStatusProps)
 *
 * Dependencies:
 *   - [WBS 3.3.1 depends on] 1.2.3 (local mock until then)
 *   - [WBS 3.7.1 depends on] 3.2.2
 *   - features/data-intelligence/hooks and services
 *   - src/components/shared (M1)
 *
 * Independent Development Strategy: The rules library and profiling are pure Python and testable
 *   from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder),
 *   core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead
 *   of the approved ProblemStatement from Discovery. The frontend reads
 *   features/data-intelligence/mocks until the API is live (per-module data-source switch in
 *   lib/api.ts).
 *
 * Edge Cases:
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 3.3.1] Validation messages; preview from API in live mode.
 *   - [WBS 3.7.1] An MOH-style PDF table and a scanned page both become datasets; low-confidence
 *     cells flagged.
 *   - [Page spec P07] Validation messages; progress; preview + schema; PII/OCR status; Start
 *     Analysis rules.
 *
 * Testing Instructions:
 *   - [WBS 3.3.1] Validation tests.
 *   - [WBS 3.7.1] pytest on sample PDFs.
 *   - Component test for OcrStatus: renders with fixture data in EN and AR; key interactions fire
 *     callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 3 (feature/data-intelligence). It must not
 *   import internals of modules/discovery or modules/wmw; other modules consume data results only
 *   through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes
 *   (contracts, core, components, dependencies) go to M1 as integration requests.
 */
