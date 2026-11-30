# Member 2 — AI Discovery & Feasibility

**Role:** AI Discovery & Feasibility (full stack)  
**Branch:** `feature/ai-discovery`  
**Sprint:** Tue 1 Dec – Mon 7 Dec 2026 (Fri 4 Dec half day)  
**Planned effort:** 46.5 h P0 + 4 h P1 (capacity ≈ 48 h)

## Responsibilities

Interview agent (LLM), problem statement extraction, feasibility checks, baseline ML models, RAG over data-governance documents, report writer agent; plus the 5 discovery pages and their API endpoints.

## Owned directories

- `apps/web/src/app/projects/{new,[id]/interview,[id]/problem,[id]/feasibility,[id]/report}/`
- `apps/web/src/features/discovery/**`
- `apps/api/app/modules/discovery/** (router, schemas, agents, ml, rag, prompts, services, fixtures, tests, public.py)`
- `apps/api/data/docs/**`
- `apps/api/bench/public/** (P1)`
- `docs/{eval-discovery,eval-feasibility,time-saved,public-benchmarks}.md`

Exact file list (102 files): see [file-ownership.md](../file-ownership.md#per-file-list).

## WBS tasks

| ID | Task | Priority | Scheduled | Hours | Deliverable |
|---|---|---|---|---|---|
| 2.1.1 | Discovery fixtures and mock services | P0 | Tue 1 Dec 2026 (Day 1) | 2 | Frontend mocks |
| 2.1.2 | Routes, router and schemas skeleton | P0 | Tue 1 Dec 2026 (Day 1) | 1.5 | Skeleton front + back |
| 2.2.1 | Create AI project form | P0 | Tue 1 Dec 2026 (Day 1) | 1.5 | /projects/new |
| 2.3.1 | Interview agent (LangGraph + Claude) | P0 | Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2) | 5.5 | POST /interview/messages |
| 2.3.2 | Interview UI: chat and live problem panel | P0 | Wed 2 Dec 2026 (Day 2) | 4.5 | /interview |
| 2.4.1 | Problem statement review, edit, approve (front + back) | P0 | Thu 3 Dec 2026 (Day 3) | 2.5 | /problem + endpoint |
| 2.5.1 | Feasibility checks (backend) | P0 | Thu 3 Dec 2026 (Day 3) | 3 | GET /feasibility |
| 2.6.0 | RAG index over data-governance documents | P0 | Sat 5 Dec 2026 (Day 5) | 2 | app.modules.discovery.rag |
| 2.5.2 | Baseline models: scikit-learn, XGBoost, AutoGluon | P0 | Fri 4 Dec – Sat 5 Dec 2026 (Days 4–5) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 5 | Model service |
| 2.5.3 | Feasibility UI | P0 | Sat 5 Dec 2026 (Day 5) | 2 | /feasibility |
| 2.5.4 | Time-series models: LSTM (Keras) and Prophet | P0 | Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 3.5 | Time-series models in feasibility |
| 2.6.1 | Report writer agent (backend) | P0 | Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6) | 3 | POST /report |
| 2.6.2 | Report UI and print export | P0 | Sun 6 Dec 2026 (Day 6) | 2 | /report |
| 5.2.1 | Discovery states and Arabic pass | P0 | Sun 6 Dec 2026 (Day 6) | 1 | Complete states |
| 5.2.2 | Discovery tests and AI evaluation | P0 | Sun 6 Dec 2026 (Day 6) | 2 | Eval report in docs |
| 5.2.5 | Go / No-Go decision accuracy eval | P0 | Sun 6 Dec 2026 (Day 6) | 1.5 | docs/eval-feasibility.md |
| 5.2.6 | Time-saved study | P0 | Sun 6 Dec – Mon 7 Dec 2026 (Days 6–7) | 1.5 | docs/time-saved.md |
| 5.2.7 | Public agent benchmarks (subsets) | P1 | Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6) | 4 | docs/public-benchmarks.md |
| 5.2.3 | Discovery integration fixes | P0 | Mon 7 Dec 2026 (Day 7) | 1 | Bugs closed |
| 5.2.4 | Discovery regression and README | P0 | Mon 7 Dec 2026 (Day 7) | 1.5 | Module README |

## Recommended implementation order

1. **2.2.1** Create AI project form (P0, Tue 1 Dec)
2. **2.1.2** Routes, router and schemas skeleton (P0, Tue 1 Dec)
3. **2.1.1** Discovery fixtures and mock services (P0, Tue 1 Dec)
4. **2.3.1** Interview agent (LangGraph + Claude) (P0, Tue 1 Dec → Wed 2 Dec)
5. **2.3.2** Interview UI: chat and live problem panel (P0, Wed 2 Dec)
6. **2.5.1** Feasibility checks (backend) (P0, Thu 3 Dec)
7. **2.4.1** Problem statement review, edit, approve (front + back) (P0, Thu 3 Dec)
8. **2.5.4** Time-series models: LSTM (Keras) and Prophet (P0, Thu 3 Dec → Fri 4 Dec)
9. **2.5.2** Baseline models: scikit-learn, XGBoost, AutoGluon (P0, Fri 4 Dec → Sat 5 Dec)
10. **2.5.3** Feasibility UI (P0, Sat 5 Dec)
11. **2.6.0** RAG index over data-governance documents (P0, Sat 5 Dec)
12. **2.6.1** Report writer agent (backend) (P0, Sat 5 Dec → Sun 6 Dec)
13. **5.2.7** Public agent benchmarks (subsets) (P1, Sat 5 Dec → Sun 6 Dec)
14. **5.2.5** Go / No-Go decision accuracy eval (P0, Sun 6 Dec)
15. **5.2.2** Discovery tests and AI evaluation (P0, Sun 6 Dec)
16. **5.2.1** Discovery states and Arabic pass (P0, Sun 6 Dec)
17. **2.6.2** Report UI and print export (P0, Sun 6 Dec)
18. **5.2.6** Time-saved study (P0, Sun 6 Dec → Mon 7 Dec)
19. **5.2.4** Discovery regression and README (P0, Mon 7 Dec)
20. **5.2.3** Discovery integration fixes (P0, Mon 7 Dec)

## Daily plan

### Day 1 — Tue 1 Dec

Team objective: Kickoff and module initialization.

- [ ] 2.1.1 Discovery fixtures and mock services — ~2 h → Frontend mocks
- [ ] 2.1.2 Routes, router and schemas skeleton — ~1.5 h → Skeleton front + back
- [ ] 2.2.1 Create AI project form — ~1.5 h → /projects/new
- [ ] 2.3.1 Interview agent (LangGraph + Claude) — ~2.8 h → POST /interview/messages

### Day 2 — Wed 2 Dec

Team objective: Core implementation.

- [ ] 2.3.1 Interview agent (LangGraph + Claude) — ~2.8 h → POST /interview/messages
- [ ] 2.3.2 Interview UI: chat and live problem panel — ~4.5 h → /interview

### Day 3 — Thu 3 Dec

Team objective: Functional workflows.

- [ ] 2.4.1 Problem statement review, edit, approve (front + back) — ~2.5 h → /problem + endpoint
- [ ] 2.5.1 Feasibility checks (backend) — ~3 h → GET /feasibility
- [ ] 2.5.4 Time-series models: LSTM (Keras) and Prophet — ~1.8 h → Time-series models in feasibility

### Day 4 — Fri 4 Dec (half day, ~4 h, no meetings)

Team objective: Half working day (~4 h).

- [ ] 2.5.2 Baseline models: scikit-learn, XGBoost, AutoGluon — ~2.5 h → Model service
- [ ] 2.5.4 Time-series models: LSTM (Keras) and Prophet — ~1.8 h → Time-series models in feasibility

### Day 5 — Sat 5 Dec

Team objective: Completion and refinement.

- [ ] 2.6.0 RAG index over data-governance documents — ~2 h → app.modules.discovery.rag
- [ ] 2.5.2 Baseline models: scikit-learn, XGBoost, AutoGluon — ~2.5 h → Model service
- [ ] 2.5.3 Feasibility UI — ~2 h → /feasibility
- [ ] 2.6.1 Report writer agent (backend) — ~1.5 h → POST /report
- [ ] 5.2.7 Public agent benchmarks (subsets) — ~2 h → docs/public-benchmarks.md

### Day 6 — Sun 6 Dec

Team objective: Integration, benchmark and QA (main milestone).

- [ ] 2.6.1 Report writer agent (backend) — ~1.5 h → POST /report
- [ ] 2.6.2 Report UI and print export — ~2 h → /report
- [ ] 5.2.1 Discovery states and Arabic pass — ~1 h → Complete states
- [ ] 5.2.2 Discovery tests and AI evaluation — ~2 h → Eval report in docs
- [ ] 5.2.5 Go / No-Go decision accuracy eval — ~1.5 h → docs/eval-feasibility.md
- [ ] 5.2.6 Time-saved study — ~0.8 h → docs/time-saved.md
- [ ] 5.2.7 Public agent benchmarks (subsets) — ~2 h → docs/public-benchmarks.md

### Day 7 — Mon 7 Dec

Team objective: Final delivery.

- [ ] 5.2.6 Time-saved study — ~0.8 h → docs/time-saved.md
- [ ] 5.2.3 Discovery integration fixes — ~1 h → Bugs closed
- [ ] 5.2.4 Discovery regression and README — ~1.5 h → Module README

## Required technologies

- LangGraph, Claude via the gateway (structured outputs)
- scikit-learn, XGBoost, AutoGluon Tabular, TensorFlow/Keras (LSTM), Prophet
- sentence-transformers (multilingual-e5-small) + faiss-cpu, pdfplumber
- Next.js frontend stack, Recharts

## Dependencies and mock-mode strategy

LLM_MODE=mock + discovery fixtures; `modules/discovery/stubs.py` for llm/events/approvals until D2/D3; in-memory ProjectRepository until the projects API; train and evaluate on `apps/api/data/demo_a/clean` until `data.public` is wired on Day 6.

| Dependency | Direction | Ready | Workaround |
|---|---|---|---|
| Monorepo scaffold (1.1.2) | M1 → all | D1 11:00 | Members write rules, fixtures and prompts in plain files and drop them in after the push. |
| Contracts v1 TS + Pydantic (1.1.3) | M1 → all | D1 13:00 | Draft shared at 09:30; module Pydantic models are written by each owner from the TS spec. |
| Design tokens, ModuleShell, i18n (1.1.4) | M1 → all | D1 | Plain wrapper and Tailwind defaults until then. |
| LLM gateway (1.2.2) | M1 → M2, M4 | D2 18:00 | Agents are written against llm.complete_structured(); a local stub returning fixtures is used on D1–D2. |
| Projects API (1.2.1) | M1 → all | D2 | Frontends use the in-memory adapter; backends accept project_id without checking. |
| Events + approvals (1.2.4) | M1 → M2, M3, M4 | D3 | events.emit() stub from D1; approvals stored locally until the API lands. |
| Shared components (1.3.2) | M1 → M2, M3, M4 | D3 | shadcn primitives or local component; swap later. |
| Cleaned dataset + quality summary | M3 → M2 | D6 | M2 trains and tests on apps/api/data/demo_a/clean fixture; public.py swaps in the real file at integration. |
| Approved problem statement | M2 → M3 | D6 | M3 uses its own mock project. |
| Module summaries for dashboard | M2, M3, M4 → M1 | D6 | Dashboard fixture until merge. |

## Acceptance criteria

- **2.1.1:** Fixtures type-check; the same JSON feeds frontend mocks and backend MOCK mode.
- **2.1.2:** Routes reachable; OpenAPI shows discovery endpoints.
- **2.2.1:** Required fields validated AR/EN; creates project with status interviewing.
- **2.3.1:** Demo A conversation reaches the target need in ≤ 8 turns; every extracted field quotes or paraphrases the user; works in Arabic.
- **2.3.2:** Works on mock and API; resume after reload; incomplete interview lists missing fields.
- **2.4.1:** Approval required to continue; versions stored in DB.
- **2.5.1:** Demo C returns no_go or needs_more_data; missing target returns needs_more_data; every criterion has a note.
- **2.6.0:** Top-3 results relevant for 10 test questions (AR + EN); every chunk keeps its source.
- **2.5.2:** No leakage (split by time); results reproducible with fixed seed; numbers shown are measured, not illustrative.
- **2.5.3:** Three decisions render; chart readable in RTL/dark.
- **2.5.4:** Both models evaluated on the same time split; results appear in the comparison chart; seeds fixed.
- **2.6.1:** No number appears that is not in the input JSON (automatic check); both languages generated.
- **2.6.2:** Print preview correct in EN and AR.
- **5.2.1:** No hard-coded strings; LLM failure shows a clear retry.
- **5.2.2:** Rubric average recorded; all tests pass in CI.
- **5.2.5:** % correct decisions recorded; every wrong case explained.
- **5.2.6:** Both timings and issue counts recorded with the setup described.
- **5.2.7:** Subset scores recorded with exact task ids.
- **5.2.3:** All P0 bugs assigned to M2 closed.
- **5.2.4:** README complete; demos pass on production.

## Testing checklist

- [ ] Interview reaches the real need for Demo A in ≤ 8 turns (live)
- [ ] Vague answer triggers clarification
- [ ] Arabic-only interview works
- [ ] Edited problem after approval creates v2 and flags later stages
- [ ] No-Go (Demo C) and needs-more-data paths
- [ ] Baseline models: time split, measured MAE/MAPE vs naive
- [ ] LSTM and Prophet evaluated on the same holdout
- [ ] RAG: top-3 relevant for 10 test questions
- [ ] Report has no numbers that are not in the inputs
- [ ] Role-play eval: 5 clients scored with rubric
- [ ] Go/No-Go accuracy on 10 mixed cases
- [ ] Time-saved study recorded

Plus the common checklist in [testing-strategy.md](../testing-strategy.md).

## Integration checklist

- [ ] Replace stubs with core.llm / core.events / core.approvals after releases 0.2 and 0.3.
- [ ] Expose `public.py` (get_problem, get_module_summary) and `features/discovery/index.ts` by D5 21:00.
- [ ] D6 11:30 merge: feasibility reads `data.public`; report reads all stages.
- [ ] Fix own bugs (5.2.3); regression on production (5.2.4).

## Git and contribution

1. Work only on `feature/ai-discovery` (created by M1 from `develop` on Day 1).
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

