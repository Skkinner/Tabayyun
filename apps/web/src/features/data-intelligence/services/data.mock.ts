/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/data-intelligence/services/data.mock.ts
 * Module: Data Intelligence
 * Owner: Member 3 — Data Intelligence · role: Data Intelligence (full stack)
 * Branch: feature/data-intelligence
 * WBS Task ID: 3.1.1 Data fixtures (Demo A) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: data.mock: Mock implementation returning the Demo A fixtures (4 files + failure case,
 *   quality report with 8 Saudi issues, 8 cleaning ops incl. 2 ambiguous, 12 match candidates).
 *
 * Responsibilities:
 *   - Mock implementation returning the Demo A fixtures (4 files + failure case, quality report
 *     with 8 Saudi issues, 8 cleaning ops incl. 2 ambiguous, 12 match candidates).
 *   - Return ApiResponse<T> envelopes in both mock and API mode so callers handle one shape.
 *   - Mock results carry origin "simulated".
 *
 * Implementation Steps:
 *   1. Define the service interface (one method per endpoint the feature uses).
 *   2. Implement it for this mode.
 *   3. Load fixtures from ../mocks (mock) or call lib/api.ts (API).
 *   4. Test that mock and API shapes are identical.
 *
 * Required Technologies:
 *   - TypeScript
 *   - lib/api.ts
 *
 * Expected Interfaces:
 *   - Named exports for the service interface/implementation (see Responsibilities).
 *
 * Dependencies:
 *   - [WBS 3.1.1 depends on] Contracts draft
 *   - lib/api.ts (M1)
 *   - contracts/data.ts
 *
 * Independent Development Strategy: The rules library and profiling are pure Python and testable
 *   from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder),
 *   core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead
 *   of the approved ProblemStatement from Discovery. The frontend reads
 *   features/data-intelligence/mocks until the API is live (per-module data-source switch in
 *   lib/api.ts).
 *
 * Edge Cases:
 *   - Fixture missing for a scenario → return ApiError NOT_FOUND, never throw.
 *
 * Acceptance Criteria:
 *   - [WBS 3.1.1] Raw and clean versions align row by row.
 *
 * Testing Instructions:
 *   - [WBS 3.1.1] Fixture checks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Owned exclusively by Member 3 (feature/data-intelligence). It must not
 *   import internals of modules/discovery or modules/wmw; other modules consume data results only
 *   through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes
 *   (contracts, core, components, dependencies) go to M1 as integration requests.
 */
