# Dependency plan

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 1.1.1 | Skeleton documentation — implementation not started |

Nothing on this list stops a member from starting. "Integration-only" means the link is made on Sunday by Member 1 without rewriting module code.

## Dependency matrix (section 25)

| Dependency | Type | Direction | Ready | Workaround until ready |
|---|---|---|---|---|
| Monorepo scaffold (1.1.2) | Shared | M1 → all | D1 11:00 | Members write rules, fixtures and prompts in plain files and drop them in after the push. |
| Contracts v1 TS + Pydantic (1.1.3) | Shared | M1 → all | D1 13:00 | Draft shared at 09:30; module Pydantic models are written by each owner from the TS spec. |
| Design tokens, ModuleShell, i18n (1.1.4) | Shared | M1 → all | D1 | Plain wrapper and Tailwind defaults until then. |
| LLM gateway (1.2.2) | Optional | M1 → M2, M4 | D2 18:00 | Agents are written against llm.complete_structured(); a local stub returning fixtures is used on D1–D2. |
| Projects API (1.2.1) | Integration | M1 → all | D2 | Frontends use the in-memory adapter; backends accept project_id without checking. |
| File storage (1.2.3) | Optional | M1 → M3, M4 | D3 | Temp folder until then; same function signature. |
| Events + approvals (1.2.4) | Optional | M1 → M2, M3, M4 | D3 | events.emit() stub from D1; approvals stored locally until the API lands. |
| Shared components (1.3.2) | Optional | M1 → M2, M3, M4 | D3 | shadcn primitives or local component; swap later. |
| Cleaned dataset + quality summary | Cross | M3 → M2 | D6 | M2 trains and tests on apps/api/data/demo_a/clean fixture; public.py swaps in the real file at integration. |
| Approved problem statement | Cross | M2 → M3 | D6 | M3 uses its own mock project. |
| Sandbox container in Compose | Shared | M4 → M1 (deploy) | D3 | M4 owns the image; M1 includes it in compose files. |
| Module summaries for dashboard | Integration | M2, M3, M4 → M1 | D6 | Dashboard fixture until merge. |
| Watch Me Work | Independent | — | — | No dependency on Discovery or Data at any point. |
| Saudi rules library, benchmark | Independent | — | — | Pure Python, testable from day 1. |

## Critical path

1.1.2 Scaffold (D1 AM) → 1.1.3 Contracts v1 frozen (D1 13:00) → 1.2.2 LLM gateway (D2) → 4.4.1 → 4.6.1 Watch Me Work analysis + sandbox (done D6 AM) → 5.1.1 Merge to develop (D6 13:00) → 5.1.2 E2E QA (D6) → 5.5.1 Deploy + tag v1.0.0 (D7). Slack: about 4 h before Monday noon.

## Unavoidable integration dependencies (section 02)

- Monorepo + contracts (Day 1, 11:00 / 13:00): before that, members write fixtures, rules and prompts in plain files.
- LLM gateway (Day 2): M2 and M4 code agents against `llm.complete_structured()`; a local stub returns fixtures until M1 releases the gateway.
- Storage, events, approvals (Day 3): modules use the same function names with local stubs.
- Cleaned dataset → feasibility (Day 6): M2 trains on the clean fixture until M3's cleaning output is wired in.

## Task-level dependencies

| Task | Owner | Depends on |
|---|---|---|
| 1.1.3 Contracts v1: TypeScript + Pydantic | M1 | 1.1.2 |
| 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub | M1 | 1.1.2 |
| 1.2.1 API core: config, PostgreSQL, projects API | M1 | 1.1.3 |
| 1.2.2 LLM gateway: Claude + local model (Ollama) | M1 | 1.2.1 |
| 1.3.1 App shell: sidebar, header, breadcrumbs, language switch | M1 | 1.1.4 |
| 1.2.3 File storage and upload endpoint | M1 | 1.2.1 |
| 1.2.4 Agent event bus, SSE stream, approvals API | M1 | 1.2.1 |
| 1.3.2 Shared components | M1 | 1.3.1 |
| 1.3.3 API client and data-source switch | M1 | 1.2.1 |
| 1.3.4 Dashboard and projects page on the real API | M1 | 1.2.1, 1.3.3 |
| 1.3.5 Agent activity drawer (live SSE) | M1 | 1.2.4 |
| 1.3.6 Settings page | M1 | 1.3.2 |
| 1.3.7 Landing page | M1 | 1.3.2 |
| 1.3.8 Landing interactive preview | M1 | 1.3.7 |
| 5.1.1 Merge feature branches into develop | M1 | All module P0 |
| 5.1.2 Cross-module wiring and end-to-end QA | M1 | 5.1.1 |
| 5.5.1 Deploy (staging Sun, production Mon) | M1 | 5.1.2 |
| 2.1.1 Discovery fixtures and mock services | M2 | Contracts draft |
| 2.1.2 Routes, router and schemas skeleton | M2 | 1.1.2 |
| 2.2.1 Create AI project form | M2 | Contracts v1 |
| 2.3.1 Interview agent (LangGraph + Claude) | M2 | 1.2.2 (MOCK mode until then) |
| 2.3.2 Interview UI: chat and live problem panel | M2 | 2.1.1 |
| 2.4.1 Problem statement review, edit, approve (front + back) | M2 | 2.3.1 |
| 2.5.1 Feasibility checks (backend) | M2 | Data summary fixture (real data at integration) |
| 2.6.0 RAG index over data-governance documents | M2 | 1.1.2 |
| 2.5.2 Baseline models: scikit-learn, XGBoost, AutoGluon | M2 | Cleaned dataset (fixture CSV until integration) |
| 2.5.3 Feasibility UI | M2 | 2.5.1 |
| 2.5.4 Time-series models: LSTM (Keras) and Prophet | M2 | 2.5.2 |
| 2.6.1 Report writer agent (backend) | M2 | 2.5.1, 2.6.0 |
| 2.6.2 Report UI and print export | M2 | 2.6.1 |
| 5.2.5 Go / No-Go decision accuracy eval | M2 | 2.5.1 |
| 5.2.6 Time-saved study | M2 | 5.1.2 |
| 5.2.7 Public agent benchmarks (subsets) | M2 | 2.5.2 |
| 5.2.3 Discovery integration fixes | M2 | 5.1.1 |
| 5.2.4 Discovery regression and README | M2 | 5.5.1 |
| 3.1.1 Data fixtures (Demo A) | M3 | Contracts draft |
| 3.1.2 Routes, router and schemas skeleton | M3 | 1.1.2 |
| 3.3.1 Data sources UI | M3 | 1.2.3 (local mock until then) |
| 3.2.2 Profiling and quality scoring service | M3 | 3.2.1, 3.1.3 |
| 3.3.2 Quality UI | M3 | 3.2.2 (fixture until then) |
| 3.4.1 Cleaning engine (backend) | M3 | 3.2.1, 1.2.4 (approvals; local stub before) |
| 3.4.2 Cleaning studio UI | M3 | 3.4.1 |
| 3.5.1 Matching service: RapidFuzz + Splink | M3 | 3.2.1 |
| 3.5.2 Integration UI | M3 | 3.5.1 |
| 3.6.1 Benchmark: error injection and scoring | M3 | 3.2.2, 3.4.1, 3.5.1 |
| 3.6.2 Raha / Baran baseline | M3 | 3.6.1 |
| 3.7.1 PDF tables and OCR (pdfplumber + PaddleOCR) | M3 | 3.2.2 |
| 5.3.2 Data integration fixes | M3 | 5.1.1 |
| 5.3.3 Data regression and README | M3 | 5.5.1 |
| 4.1.2 Routes, router and schemas skeleton | M4 | 1.1.2 |
| 4.2.1 Workspace and create workflow (front + back) | M4 | 1.1.3 |
| 4.4.1 Workflow analysis agent: text + screenshots | M4 | 1.2.2 (MOCK until then) |
| 4.3.1 Input studio UI | M4 | 4.2.1 |
| 4.3.2 Input upload API | M4 | 1.2.3 (local temp until then) |
| 4.4.2 Video pipeline and repetition detection | M4 | 4.4.1 |
| 4.4.4 UI element detection: OmniParser (YOLO) | M4 | 4.4.1 |
| 4.4.3 Workflow analysis UI | M4 | 4.4.1, 4.4.2 (fixtures until then) |
| 4.5.1 Opportunities and time-saving calculator | M4 | 4.4.1 |
| 4.6.1 Script generation and Docker sandbox runner | M4 | 4.4.1 |
| 4.6.3 Web-form automation with Playwright | M4 | 4.6.1 |
| 4.6.4 E2B hosted sandbox option | M4 | 4.6.1 |
| 4.6.5 Desktop automation with pyautogui (local only) | M4 | 4.6.1 |
| 4.6.2 Automation lab and results UI | M4 | 4.6.1 |
| 4.8.1 Screenshot annotations | M4 | 4.3.1 |
| 5.4.5 GUI benchmarks (subsets) | M4 | 4.4.1, 4.6.1 |
| 5.4.3 Watch Me Work integration fixes | M4 | 5.1.1 |
| 5.4.4 Watch Me Work regression and README | M4 | 5.5.1 |

