/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/projects/[id]/data/page.tsx
 * Module: Data Intelligence
 * Owner: Member 3 — Data Intelligence · role: Data Intelligence (full stack)
 * Branch: feature/data-intelligence
 * WBS Task ID: 3.1.2 Routes, router and schemas skeleton (P0, 1 h); 3.3.1 Data sources UI (P0, 3
 *   h); 5.3.1 Data states, Arabic pass and tests (P0, 1 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Sun 6 Dec 2026 (Days 1–6) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: Collect the client’s files and show what is in them. This is the Next.js App Router
 *   page for /projects/[id]/data ("Data sources").
 *
 * Responsibilities:
 *   - Route: /projects/[id]/data (page id P07). Responsible member: M3.
 *   - Entry points: Problem approved. Exit / navigation: Start Analysis → quality.
 *   - UI sections (wireframe, top to bottom): Header · stepper | Drop CSV, Excel or PDF | File
 *     cards: name · size · type · progress · PII · OCR · remove | Preview (first rows) | Schema |
 *     Start analysis.
 *   - Required components: UploadZone, FileCard, UploadProgress, FilePreview, SchemaTable,
 *     PiiBadge, OcrStatus.
 *   - User interactions: Drop/browse, remove, retry, preview, start analysis.
 *   - Data requirements — inputs: CSV/XLSX/PDF files; outputs: Dataset[]; mock data: 4 Demo A
 *     files; failure case.
 *   - API endpoints: POST /api/projects/{id}/datasets (multipart, via core file storage) → Dataset
 *     · Dataset preview/schema come from the Dataset payload (schema.columns[].sample)
 *   - States: loading → Skeleton (aria-busy) and, for long AI calls, progress from the SSE stream;
 *     empty → EmptyState with a single CTA; success → content with AiBadge ("AI-generated" for
 *     origin "ai", "Simulated" for origin "simulated"); error → ErrorState with Retry mapped from
 *     ErrorCode (never a stack trace).
 *   - Arabic / English: every visible string comes from next-intl messages (no hard-coded text);
 *     Arabic is a full translation, not a mirror of English; numbers use Western digits in UI
 *     except when quoting source data.
 *   - Responsive and RTL: desktop-first 1280 px; sidebar collapses to icons at 1024 px; usable at
 *     768 px and 375 px (sidebar becomes a sheet); logical CSS only so dir="rtl" needs no
 *     overrides; charts and steppers mirror; code and media controls stay LTR.
 *   - Page file stays thin: it composes feature components exported from
 *     features/data-intelligence/index.ts and does no data fetching logic itself beyond calling
 *     the feature hooks.
 *
 * Implementation Steps:
 *   1. Create the page as a server or client component as needed (interactive pages are client
 *      components) and wrap it in the shell provided by M1 (ModuleShell until AppShell lands in
 *      shared release 0.2).
 *   2. Import the feature components for this page only from features/data-intelligence/index.ts
 *      (never from another member's feature).
 *   3. Use the feature hook(s) to load data; the hook decides mock vs API from the per-module
 *      data-source switch in lib/api.ts.
 *   4. Lay out the wireframe regions in this order: Header · stepper → Drop CSV, Excel or PDF →
 *      File cards: name · size · type · progress · PII · OCR · remove → Preview (first rows) →
 *      Schema → Start analysis.
 *   5. Wire the interactions: Drop/browse, remove, retry, preview, start analysis. Navigation on
 *      completion: Start Analysis → quality.
 *   6. Render loading, empty, success and error states with the shared Skeleton, EmptyState and
 *      ErrorState components; show AiBadge on every AI or simulated output.
 *   7. Add EN and AR strings to the data message namespace; verify the page in both languages
 *      and in dark mode.
 *   8. Check 1280, 1024, 768 and 375 px widths and RTL; keyboard-only navigation with visible
 *      focus; AA contrast.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - Default export: the page component for /projects/[id]/data receiving params.id (project or
 *     workflow id).
 *   - Consumes types from contracts/data.ts.
 *
 * Dependencies:
 *   - [WBS 3.1.2 depends on] 1.1.2
 *   - [WBS 3.3.1 depends on] 1.2.3 (local mock until then)
 *   - features/data-intelligence/index.ts (components and hooks for this page)
 *   - components/layout (ModuleShell / AppShell) and components/shared (M1)
 *   - lib/api.ts data-source switch (M1, 1.3.3)
 *
 * Independent Development Strategy: The rules library and profiling are pure Python and testable
 *   from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder),
 *   core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead
 *   of the approved ProblemStatement from Discovery. The frontend reads
 *   features/data-intelligence/mocks until the API is live (per-module data-source switch in
 *   lib/api.ts).
 *
 * Edge Cases:
 *   - Unknown or deleted id in the route → NOT_FOUND ErrorState with a link back to the list page.
 *   - API unavailable or slow LLM call → keep showing the last good data, show a retry, never a
 *     blank page.
 *   - Very long Arabic text, mixed Arabic/English content and RTL numbers inside LTR code blocks.
 *   - Unsupported file (e.g. .numbers) → inline UNSUPPORTED_FILE error; other files kept.
 *   - Failed upload → Retry on the card; Start Analysis disabled until resolved.
 *
 * Acceptance Criteria:
 *   - [WBS 3.1.2] Routes reachable; OpenAPI shows data endpoints.
 *   - [WBS 3.3.1] Validation messages; preview from API in live mode.
 *   - [WBS 5.3.1] Tests pass in CI.
 *   - [Page spec P07] Validation messages; progress; preview + schema; PII/OCR status; Start
 *     Analysis rules.
 *
 * Testing Instructions:
 *   - [WBS 3.1.2] Smoke tests.
 *   - [WBS 3.3.1] Validation tests.
 *   - Render test in EN and AR (dir="rtl") with mock data; loading, empty and error states;
 *     navigation targets.
 *
 * Integration Notes: On Day 6 the module flips from mock to API by config only. The page is linked
 *   from the sidebar / stepper (navigation owned by M1 in features/platform/navigation.ts).
 *
 * Ownership Boundary: Owned exclusively by Member 3 (feature/data-intelligence). It must not
 *   import internals of modules/discovery or modules/wmw; other modules consume data results only
 *   through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes
 *   (contracts, core, components, dependencies) go to M1 as integration requests.
 */

// Day-1 build stub added by M1 (WBS 1.1.2) so `next build` passes. Replace it when implementing this page.
export default function Page() {
  return null;
}
