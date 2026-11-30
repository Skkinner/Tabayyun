/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/discovery/store/interview.store.ts
 * Module: AI Discovery & Feasibility
 * Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
 * Branch: feature/ai-discovery
 * WBS Task ID: 2.3.2 Interview UI: chat and live problem panel (P0, 4.5 h)
 * Priority: P0
 * Scheduled Date: Wed 2 Dec 2026 (Day 2)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: interview.store: Zustand store for the interview session (messages, draft problem,
 *   highlighted fields, progress).
 *
 * Responsibilities:
 *   - Zustand store for the interview session (messages, draft problem, highlighted fields,
 *     progress).
 *   - Only UI/session state — server data stays in hooks/services.
 *
 * Implementation Steps:
 *   1. Create the Zustand store with typed state and actions.
 *   2. Persist only what must survive reload (persistence of business data is the database's
 *      job).
 *   3. Unit-test actions.
 *
 * Required Technologies:
 *   - Zustand
 *
 * Expected Interfaces:
 *   - export const useInterviewStore
 *
 * Dependencies:
 *   - [WBS 2.3.2 depends on] 2.1.1
 *
 * Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
 *   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
 *   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
 *   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
 *   change only. Train and test on apps/api/data/demo_a clean fixture until
 *   data.public.get_clean_dataset() is wired on Day 6.
 *
 * Edge Cases:
 *   - Reset state when the project/workflow id changes.
 *
 * Acceptance Criteria:
 *   - [WBS 2.3.2] Works on mock and API; resume after reload; incomplete interview lists missing
 *     fields.
 *
 * Testing Instructions:
 *   - [WBS 2.3.2] Component tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
 *   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
 *   cross-module data is read only through data.public (backend) or the other feature's index.ts
 *   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
 *   pyproject.toml) are requested from M1 as integration requests.
 */
