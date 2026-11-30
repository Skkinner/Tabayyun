# Benchmark (bench/)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/bench/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.6.1 Benchmark: error injection and scoring (P0, 4.5 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Benchmark CLI + results proving the Saudi rules work: inject Saudi-style errors with known ground truth into clean data (Demo A clean set + Raha hospital/flights), run detection + repair, report precision/recall per error type, repair accuracy and match F1 vs baselines.

## Responsibilities

- One command, fixed seed, results JSON + docs/benchmark.md table + /quality table.
- Sub-folders public/ (M2, P1) and gui/ (M4, P1) are ownership exceptions — see docs/open-questions.md.

## Implementation Steps

1. Build injection → detection → repair → scoring.
2. Run baselines.
3. Commit results.

## Required Technologies

- pandas
- rules library

## Expected Interfaces

- CLI: python -m bench.cli run --seed N

## Dependencies

- [WBS 3.6.1 depends on] 3.2.2, 3.4.1, 3.5.1

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- Honest reporting of weak results.

## Acceptance Criteria

- [WBS 3.6.1] Reproducible with one command and a fixed seed; results table committed; honest about failures.

## Testing Instructions

- [WBS 3.6.1] The benchmark is the test.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
