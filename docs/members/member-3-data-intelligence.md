# Member 3 — Data Intelligence

**Role:** Data Intelligence (full stack)  
**Branch:** `feature/data-intelligence`  
**Sprint:** Tue 1 Dec – Mon 7 Dec 2026 (Fri 4 Dec half day)  
**Planned effort:** 47.5 h P0 + 2 h P1 (capacity ≈ 48 h)

## Responsibilities

Saudi data rules library, profiling and quality scoring, cleaning engine with generated pandas script, fuzzy matching, the benchmark; plus the 4 data pages and their API endpoints.

## Owned directories

- `apps/web/src/app/projects/[id]/{data,quality,cleaning,integration}/`
- `apps/web/src/features/data-intelligence/**`
- `apps/api/app/modules/data/** (router, schemas, rules, services, fixtures, tests, public.py)`
- `apps/api/bench/** (except public/ and gui/)`
- `apps/api/data/{demo_a,real}/**`
- `docs/{benchmark,error-inventory}.md`

Exact file list (118 files): see [file-ownership.md](../file-ownership.md#per-file-list).

## WBS tasks

| ID | Task | Priority | Scheduled | Hours | Deliverable |
|---|---|---|---|---|---|
| 3.1.1 | Data fixtures (Demo A) | P0 | Tue 1 Dec 2026 (Day 1) | 2 | Fixtures |
| 3.1.2 | Routes, router and schemas skeleton | P0 | Tue 1 Dec 2026 (Day 1) | 1 | Skeleton front + back |
| 3.1.3 | Collect real messy Saudi files | P0 | Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2) | 1.5 | data/real/* + error inventory |
| 3.2.1 | Saudi data rules library (Python) | P0 | Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2) | 7 | talia_rules package |
| 3.3.1 | Data sources UI | P0 | Tue 1 Dec – Thu 3 Dec 2026 (Days 1–3) | 3 | /data |
| 3.2.2 | Profiling and quality scoring service | P0 | Wed 2 Dec – Thu 3 Dec 2026 (Days 2–3) | 5 | GET /datasets/{id}/quality |
| 3.3.2 | Quality UI | P0 | Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 3.5 | /quality |
| 3.4.1 | Cleaning engine (backend) | P0 | Thu 3 Dec – Sat 5 Dec 2026 (Days 3–5) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 4 | POST /datasets/{id}/cleaning/decisions |
| 3.4.2 | Cleaning studio UI | P0 | Sat 5 Dec 2026 (Day 5) | 3.5 | /cleaning |
| 3.5.1 | Matching service: RapidFuzz + Splink | P0 | Sat 5 Dec 2026 (Day 5) | 3 | POST /projects/{id}/integration |
| 3.5.2 | Integration UI | P0 | Sun 6 Dec 2026 (Day 6) | 2 | /integration |
| 3.6.1 | Benchmark: error injection and scoring | P0 | Sun 6 Dec 2026 (Day 6) | 4.5 | bench/ results |
| 3.6.2 | Raha / Baran baseline | P1 | Sun 6 Dec 2026 (Day 6) | 2 | Extra benchmark columns |
| 3.7.1 | PDF tables and OCR (pdfplumber + PaddleOCR) | P0 | Wed 2 Dec – Sat 5 Dec 2026 (Days 2–5) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 4 | PDF and scanned-PDF support |
| 5.3.1 | Data states, Arabic pass and tests | P0 | Sun 6 Dec 2026 (Day 6) | 1 | Complete states |
| 5.3.2 | Data integration fixes | P0 | Mon 7 Dec 2026 (Day 7) | 1 | Bugs closed |
| 5.3.3 | Data regression and README | P0 | Mon 7 Dec 2026 (Day 7) | 1.5 | Module README |

## Recommended implementation order

1. **3.1.2** Routes, router and schemas skeleton (P0, Tue 1 Dec)
2. **3.1.1** Data fixtures (Demo A) (P0, Tue 1 Dec)
3. **3.2.1** Saudi data rules library (Python) (P0, Tue 1 Dec → Wed 2 Dec)
4. **3.1.3** Collect real messy Saudi files (P0, Tue 1 Dec → Wed 2 Dec)
5. **3.3.1** Data sources UI (P0, Tue 1 Dec → Thu 3 Dec)
6. **3.2.2** Profiling and quality scoring service (P0, Wed 2 Dec → Thu 3 Dec)
7. **3.7.1** PDF tables and OCR (pdfplumber + PaddleOCR) (P0, Wed 2 Dec → Sat 5 Dec)
8. **3.3.2** Quality UI (P0, Thu 3 Dec → Fri 4 Dec)
9. **3.4.1** Cleaning engine (backend) (P0, Thu 3 Dec → Sat 5 Dec)
10. **3.5.1** Matching service: RapidFuzz + Splink (P0, Sat 5 Dec)
11. **3.4.2** Cleaning studio UI (P0, Sat 5 Dec)
12. **5.3.1** Data states, Arabic pass and tests (P0, Sun 6 Dec)
13. **3.6.1** Benchmark: error injection and scoring (P0, Sun 6 Dec)
14. **3.5.2** Integration UI (P0, Sun 6 Dec)
15. **3.6.2** Raha / Baran baseline (P1, Sun 6 Dec)
16. **5.3.3** Data regression and README (P0, Mon 7 Dec)
17. **5.3.2** Data integration fixes (P0, Mon 7 Dec)

## Daily plan

### Day 1 — Tue 1 Dec

Team objective: Kickoff and module initialization.

- [ ] 3.1.1 Data fixtures (Demo A) — ~2 h → Fixtures
- [ ] 3.1.2 Routes, router and schemas skeleton — ~1 h → Skeleton front + back
- [ ] 3.1.3 Collect real messy Saudi files — ~0.8 h → data/real/* + error inventory
- [ ] 3.2.1 Saudi data rules library (Python) — ~3.5 h → talia_rules package
- [ ] 3.3.1 Data sources UI — ~1 h → /data

### Day 2 — Wed 2 Dec

Team objective: Core implementation.

- [ ] 3.1.3 Collect real messy Saudi files — ~0.8 h → data/real/* + error inventory
- [ ] 3.2.1 Saudi data rules library (Python) — ~3.5 h → talia_rules package
- [ ] 3.3.1 Data sources UI — ~1 h → /data
- [ ] 3.2.2 Profiling and quality scoring service — ~2.5 h → GET /datasets/{id}/quality
- [ ] 3.7.1 PDF tables and OCR (pdfplumber + PaddleOCR) — ~1 h → PDF and scanned-PDF support

### Day 3 — Thu 3 Dec

Team objective: Functional workflows.

- [ ] 3.3.1 Data sources UI — ~1 h → /data
- [ ] 3.2.2 Profiling and quality scoring service — ~2.5 h → GET /datasets/{id}/quality
- [ ] 3.3.2 Quality UI — ~1.8 h → /quality
- [ ] 3.4.1 Cleaning engine (backend) — ~1.3 h → POST /datasets/{id}/cleaning/decisions
- [ ] 3.7.1 PDF tables and OCR (pdfplumber + PaddleOCR) — ~1 h → PDF and scanned-PDF support

### Day 4 — Fri 4 Dec (half day, ~4 h, no meetings)

Team objective: Half working day (~4 h).

- [ ] 3.3.2 Quality UI — ~1.8 h → /quality
- [ ] 3.4.1 Cleaning engine (backend) — ~1.3 h → POST /datasets/{id}/cleaning/decisions
- [ ] 3.7.1 PDF tables and OCR (pdfplumber + PaddleOCR) — ~1 h → PDF and scanned-PDF support

### Day 5 — Sat 5 Dec

Team objective: Completion and refinement.

- [ ] 3.4.1 Cleaning engine (backend) — ~1.3 h → POST /datasets/{id}/cleaning/decisions
- [ ] 3.4.2 Cleaning studio UI — ~3.5 h → /cleaning
- [ ] 3.5.1 Matching service: RapidFuzz + Splink — ~3 h → POST /projects/{id}/integration
- [ ] 3.7.1 PDF tables and OCR (pdfplumber + PaddleOCR) — ~1 h → PDF and scanned-PDF support

### Day 6 — Sun 6 Dec

Team objective: Integration, benchmark and QA (main milestone).

- [ ] 3.5.2 Integration UI — ~2 h → /integration
- [ ] 3.6.1 Benchmark: error injection and scoring — ~4.5 h → bench/ results
- [ ] 3.6.2 Raha / Baran baseline — ~2 h → Extra benchmark columns
- [ ] 5.3.1 Data states, Arabic pass and tests — ~1 h → Complete states

### Day 7 — Mon 7 Dec

Team objective: Final delivery.

- [ ] 5.3.2 Data integration fixes — ~1 h → Bugs closed
- [ ] 5.3.3 Data regression and README — ~1.5 h → Module README

## Required technologies

- pandas, openpyxl, hijridate, CAMeL Tools, pandera, ydata-profiling
- RapidFuzz, Splink, Presidio (+ Saudi recognizers)
- pdfplumber, PaddleOCR
- Next.js frontend stack, Recharts, TanStack Table

## Dependencies and mock-mode strategy

Rules and profiling are pure Python from Day 1; `modules/data/stubs.py` for storage (temp folder), events and approvals until D3; a local mock project instead of the approved ProblemStatement; frontend on `features/data-intelligence/mocks` until the API is live.

| Dependency | Direction | Ready | Workaround |
|---|---|---|---|
| Monorepo scaffold (1.1.2) | M1 → all | D1 11:00 | Members write rules, fixtures and prompts in plain files and drop them in after the push. |
| Contracts v1 TS + Pydantic (1.1.3) | M1 → all | D1 13:00 | Draft shared at 09:30; module Pydantic models are written by each owner from the TS spec. |
| Design tokens, ModuleShell, i18n (1.1.4) | M1 → all | D1 | Plain wrapper and Tailwind defaults until then. |
| Projects API (1.2.1) | M1 → all | D2 | Frontends use the in-memory adapter; backends accept project_id without checking. |
| File storage (1.2.3) | M1 → M3, M4 | D3 | Temp folder until then; same function signature. |
| Events + approvals (1.2.4) | M1 → M2, M3, M4 | D3 | events.emit() stub from D1; approvals stored locally until the API lands. |
| Shared components (1.3.2) | M1 → M2, M3, M4 | D3 | shadcn primitives or local component; swap later. |
| Cleaned dataset + quality summary | M3 → M2 | D6 | M2 trains and tests on apps/api/data/demo_a/clean fixture; public.py swaps in the real file at integration. |
| Approved problem statement | M2 → M3 | D6 | M3 uses its own mock project. |
| Module summaries for dashboard | M2, M3, M4 → M1 | D6 | Dashboard fixture until merge. |

## Acceptance criteria

- **3.1.1:** Raw and clean versions align row by row.
- **3.1.2:** Routes reachable; OpenAPI shows data endpoints.
- **3.1.3:** Each file has source URL, licence note and its error types.
- **3.2.1:** ≥ 40 unit tests; each rule returns changes with row, column, before, after, rule id; never mutates input.
- **3.3.1:** Validation messages; preview from API in live mode.
- **3.2.2:** Demo A file produces all 8 Saudi issue types with correct counts; score formula documented and labeled prototype (not NDMO certification).
- **3.3.2:** All numbers come from the API in live mode; RTL charts mirrored.
- **3.4.1:** Original file never modified; generated script reproduces the cleaned file exactly (test).
- **3.4.2:** Rejected ops absent from cleaned view and script.
- **3.5.1:** Demo A hospital names match the directory; uncertain matches create approval requests.
- **3.5.2:** Uncertain matches must be decided before continue; skip works.
- **3.6.1:** Reproducible with one command and a fixed seed; results table committed; honest about failures.
- **3.6.2:** Results added to docs/benchmark.md or the reason they could not run.
- **3.7.1:** An MOH-style PDF table and a scanned page both become datasets; low-confidence cells flagged.
- **5.3.1:** Tests pass in CI.
- **5.3.2:** All P0 bugs assigned to M3 closed.
- **5.3.3:** README complete.

## Testing checklist

- [ ] Rules library ≥ 40 unit tests incl. Arabic text
- [ ] Profiling finds all 8 Saudi issue types in Demo A
- [ ] Rejected cleaning operation keeps original and is absent from script
- [ ] Generated pandas script reproduces the cleaned file
- [ ] Ambiguous match must be decided before continue
- [ ] Original file unchanged after cleaning
- [ ] Hijri fiscal period "Q3 1445" converts to correct Gregorian dates
- [ ] Presidio masks national ID / Iqama and +9665 numbers
- [ ] Scanned PDF page becomes a dataset via OCR
- [ ] Splink and RapidFuzz agree on Demo A matches
- [ ] Benchmark runs with one command; rules-off and ydata-profiling baselines included

Plus the common checklist in [testing-strategy.md](../testing-strategy.md).

## Integration checklist

- [ ] Replace stubs with core storage/events/approvals after release 0.3.
- [ ] Expose `public.py` (get_clean_dataset, get_summary, get_module_summary) and `features/data-intelligence/index.ts` by D5 21:00.
- [ ] D6 10:30 merge: live storage/events; upload → quality → cleaning → integration live.
- [ ] Fix own bugs and expose data summary for discovery (5.3.2); regression (5.3.3).

## Git and contribution

1. Work only on `feature/data-intelligence` (created by M1 from `develop` on Day 1).
2. Conventional Commits with your scope; push by 21:00 daily.
3. Draft PR to `develop` from Day 2 so CI runs; final squash-merge on Day 6.
4. Merge `develop` into your branch after each shared release (no rebase of shared history).
5. Never edit files outside your folders; shared changes go to M1 as `integration-request` PRs (contracts: label `contracts`).

## Definition of done

- [ ] The feature works end to end: page → API → service/agent → database, in live mode.
- [ ] MOCK mode still works (for tests and as a demo fallback).
- [ ] TypeScript and Python type-check; frontend lint and ruff pass.
- [ ] Frontend tests and pytest pass; AI features have their evaluation recorded.
- [ ] Loading, empty and error states are handled, including slow or failed LLM calls.
- [ ] It follows the design system (tokens, shared components, spacing).
- [ ] English and Arabic strings exist for every mandatory screen; RTL checked.
- [ ] AI outputs show the AI-generated badge; mock outputs show Simulated; no invented numbers.
- [ ] No secrets in code or the web bundle; personal data masked before any LLM call.
- [ ] Code is committed to the owner's feature branch; no edits outside owned folders.
- [ ] Module README updated (endpoints, prompts, fixtures, how to test, eval results).
- [ ] The task's acceptance criteria are satisfied.

