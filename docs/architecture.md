# Architecture

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.5.2 | Skeleton documentation — implementation not started |

## Product architecture

Two capabilities share one shell, one API and one LLM gateway. Every agent is a backend service with a typed contract and a MOCK mode.

### Capability A · AI Project Discovery

| # | Step | Technique | Owner |
|---|---|---|---|
| 1 | Business problem discovery | AI client interview (LangGraph + Claude) | M2 |
| 2 | Structured problem definition | Structured output (Pydantic) | M2 |
| 3 | Approval | Human approval gate | M2 |
| 4 | Data collection | Upload API | M3 |
| 5 | Data profiling | pandas + Saudi rules + pandera + ydata-profiling | M3 |
| 6 | Data cleaning | Engine + generated pandas script | M3 |
| 7 | Data integration | RapidFuzz + Splink | M3 |
| 8 | AI feasibility | Deterministic checks + LLM judgment | M2 |
| 9 | Baseline model evaluation | scikit-learn, XGBoost, AutoGluon, LSTM, Prophet | M2 |
| 10 | Diagnostic report | RAG (e5 + FAISS) + grounded LLM writer | M2 |

### Capability B · Watch Me Work (all steps M4)

Task information → inputs (text, screenshots, video — any combination) → text analysis (LLM) · screenshot analysis (OmniParser + vision) · video keyframes (PySceneDetect/OpenCV + vision) → unified workflow with evidence and certainty → human review of steps → repetition detection → time-saving estimate → script generation (LLM, allow-listed libraries) → Docker sandbox run and output comparison → approval and export.

## Layers

| Layer | Technology | Owner |
|---|---|---|
| Pages and components | Next.js 15, TypeScript, Tailwind, shadcn/ui, next-intl | Route owner; shared UI M1 |
| API client | Typed fetch + SSE hook; NEXT_PUBLIC_DATA_SOURCE=mock\|api per module | M1 |
| HTTP API | FastAPI routers per module, ApiResponse envelope, OpenAPI | M1 core; module owners their routers |
| Agents | Claude API via the LLM gateway (structured outputs, vision) | M2, M4 (M1 gateway) |
| Data & ML engines | pandas, hijridate, rapidfuzz, scikit-learn, sentence-transformers + FAISS | M3 (data), M2 (ML, RAG) |
| Vision pipeline | OpenCV keyframes → Claude vision | M4 |
| Events & approvals | Event bus + SSE; approval requests in DB | M1 |
| Storage | PostgreSQL 16 via SQLModel, files on a private volume | M1 |
| Sandbox | Docker container: no network, 512 MB, 1 CPU, 30 s | M4 (image), M1 (compose) |
| Deployment | Docker Compose on one VM behind Caddy (HTTPS) | M1 |

## Request flow

```
Next.js page → lib/api.ts (mock | api) → FastAPI module router → module service / agent
            → core: llm · storage · db · events → ApiResponse + AgentEvents (SSE)
```

- One app, four routers: `app/main.py` (M1) mounts core routers and the three module routers.
- Each module lives in `app/modules/<name>/` with `router.py, schemas.py, services/, agents/, prompts/, tests/, public.py`.
- Cross-module calls go **only** through `public.py` (e.g. `data.public.get_clean_dataset(project_id)`).
- Long tasks (large profiling, video analysis, sandbox runs) run as FastAPI background tasks and report progress through `events.emit()`; the client follows the SSE stream.
- Human approvals: a service creates a `HumanApprovalRequest` and pauses; the decide endpoint resumes it.
- Errors map to `ErrorCode`; LLM failures return `UNKNOWN` with a retry hint, never a stack trace.

## AI design

| Agent (UI name) | Owner | Input → output | Technique | Guardrail | Files |
|---|---|---|---|---|---|
| Discovery Agent | M2 | Chat history → reply + ProblemStatement patch | LangGraph state graph; structured output each turn; slot filling | Fields only from user words; clarification on vague answers | `modules/discovery/agents/interview.py` |
| Profiling Agent | M3 | File → QualityReport | Deterministic Python (pandas, pandera, ydata-profiling, Saudi rules, PaddleOCR) | Formula shown; prototype score | `modules/data/services/profiling.py` |
| Cleaning Agent | M3 | Issues → operations, diff, pandas script | Deterministic rules; ambiguous → approval | Original untouched; script reproduces output | `modules/data/services/cleaning.py` |
| Matching Agent | M3 | Two datasets → matches with confidence | RapidFuzz + Splink on CAMeL-normalized names + codes | 0.7–0.9 needs a human | `modules/data/services/matching.py` |
| Feasibility Agent | M2 | Problem + data summary + model results → decision | Deterministic checks + LLM judgment; sklearn, XGBoost, AutoGluon, LSTM, Prophet | Every criterion has a note; No-Go valid | `modules/discovery/services/feasibility.py`, `ml/` |
| Reporting Agent | M2 | Stage JSON + RAG snippets → AR/EN report | Grounded generation with evidence ids | No number absent from inputs | `modules/discovery/agents/report.py`, `rag/` |
| Workflow Analysis Agent | M4 | Text, screenshots, keyframes → steps with evidence | LangGraph; OmniParser; vision; PySceneDetect/OpenCV; repetition | Inferred steps confirmed; PII masked | `modules/wmw/agents/analysis.py` |
| Automation Agent | M4 | Confirmed workflow → script → sandbox result | Code generation with allow-list; one repair | Static checks + Docker limits | `modules/wmw/agents/scriptgen.py`, `services/sandbox.py` |

## LLM gateway conventions (`apps/api/app/core/llm.py`)

- Model `claude-opus-5-5` for every call; effort per route: low (extraction, classification), medium (interview turns, vision), high (report writing, script generation).
- Structured outputs via `client.messages.parse()` with the module Pydantic model; invalid output → one retry, then a clean error.
- Vision: images as content blocks, resized to ≤ 1568 px, PII regions blurred when detected.
- Check `stop_reason` (refusal, max_tokens) before reading content; SDK retries 429/5xx.
- Prompts are versioned files (`prompts/interview.v1.md`); the version is stored with every output.
- Every call logs tokens and estimated cost ($4 input / $20 output per million tokens) to `llm_calls`.
- `LLM_MODE=mock` (default in dev and CI) returns module fixtures labelled `origin: "simulated"`.
- `LLM_PROVIDER=claude|ollama`: local open multilingual + vision models for organisations whose data cannot leave their servers; same validation, same evals.

## Data exchanged between modules

| From | To | Payload | Live | Until integration |
|---|---|---|---|---|
| Discovery (M2) | Data (M3) | ProblemStatement (approved) | `discovery.public.get_problem(project_id)` | M3 mock project |
| Data (M3) | Discovery (M2) | Clean dataset path, QualityReport, CleaningResult, IntegrationResult | `data.public.get_clean_dataset`, `get_summary` | M2 uses `data/demo_a/clean` fixture |
| All modules | Platform (M1) | AgentEvent, HumanApprovalRequest | `core.events.emit()`, approvals service | Local stub, same signature |
| M2, M4 | Platform (M1) | LLM requests | `core.llm.complete_structured()` | Stub returning fixtures |
| All modules | Dashboard (M1) | ModuleSummary | `GET /api/<module>/summary` | Dashboard fixture |

## Design system (section 11)

Enterprise, calm, data-first; no gradients, glassmorphism or decorative motion; desktop-first, responsive to 375 px. Tokens: primary #0E6B5A, primary-dark #142B25, text #14211F, background #F3F6F5, surface #FFFFFF, accent #DCEFE9, muted #56645F, border #D5DEDA, warning #A5520F, error #B3261E (dark: primary #5CC9B0, surface #16201E). Fonts: Bricolage Grotesque (display EN), IBM Plex Sans, IBM Plex Sans Arabic, IBM Plex Mono. 4-px spacing scale; radius 6/10/12; one shadow level; sidebar 264 px; content max 1280 px; logical CSS everywhere.

