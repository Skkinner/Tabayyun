# Watch Me Work module (backend) — README

> **In progress (Day 1 done).** The brief below is from `talia-full-stack-plan-wbs.html`; the final README is written on Day 7 (5.4.4).

## Status — Tue 1 Dec (Day 1)

| Area | State |
|---|---|
| Schemas (`schemas.py`) | Pydantic mirror of section 16 + Q01 (`origin: "ai"`) and Q03 (`simulated: bool`) |
| Stubs (`stubs.py`) | LLM (mock), storage, events, approvals, errors, DB — same signatures as `core/*`; swap at releases 0.2/0.3 |
| Fixtures (`fixtures/`) | C1–C7 + insufficient, workflows, opportunity, script, test runs, summary — built by `build_fixtures.py`, copied to the web mocks |
| Demo B assets (`data/demo_b/`) | Synthetic: 10 invoice PDFs, expected.xlsx, 5 screenshots, ground truth; video via `--video` (not committed, 12 MB) |
| Workflows CRUD + status machine | Done (SQLModel) |
| Router | All endpoints reachable; analyze/opportunities/script/test on fixtures until their tasks land |
| Analysis agent | LangGraph graph: gate → text → screenshots → video (Day 3) → merge → repetition → conflicts |
| Pure services | static checks + allow-list, savings calculator, Excel compare (Hijri-aware), repetition detection |
| Sandbox image | `sandbox/Dockerfile` written; not built yet (Docker Desktop was off) |

## Run it now (before M1's `main.py`)

```bash
cd apps/api
python app/modules/wmw/fixtures/build_fixtures.py      # regenerate JSON fixtures (+ web mocks)
python data/demo_b/generate_assets.py --video          # regenerate Demo B assets
python -m pytest app/modules/wmw/tests                 # 107 tests
uvicorn app.modules.wmw.dev_app:app --reload --port 8004   # standalone API, LLM_MODE=mock
```

**File:** `apps/api/app/modules/wmw/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 5.4.4 Watch Me Work regression and README (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Mon 7 Dec 2026 (Day 7)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Module README (DoD): endpoints, prompts, sandbox limits, eval results.

## Responsibilities

- Pipeline: inputs → text/vision/video analysis → unified steps → repetition → opportunities → script → sandbox → comparison → approval.
- Sandbox limits: no network, 512 MB, 1 CPU, 30 s, read-only inputs, output dir.
- Allow-list and static checks.
- Eval results (step accuracy, loop detection, script success, security tests).

## Implementation Steps

1. Finalize Mon 7 Dec (5.4.4).

## Required Technologies

- Markdown

## Expected Interfaces

- —

## Dependencies

- [WBS 5.4.4 depends on] 5.5.1

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- —

## Acceptance Criteria

- [WBS 5.4.4] README complete; Demo B passes on production.

## Testing Instructions

- [WBS 5.4.4] Regression checklist.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
