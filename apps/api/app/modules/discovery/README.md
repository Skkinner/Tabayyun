# Discovery module (backend)

Owner: Member 2 · branch `feature/ai-discovery` · done so far: WBS 2.1.1, 2.1.2, 2.2.1 (front end), 2.3.1, 2.3.2 (front end), 2.4.1, 2.5.1, 2.5.2, 2.5.3 (front end), 2.5.4, 2.6.0.

## Endpoints

All responses use the `ApiResponse` envelope `{ ok, data, origin, requestId }`, or `{ ok: false, error: { code, message, details? }, requestId }` on failure.

| Method | Path | Body / query | Returns |
|---|---|---|---|
| GET | `/api/projects/{id}/interview` | | `InterviewState` (messages, problem, progress, finished), used to resume |
| POST | `/api/projects/{id}/interview/messages` | `{ action: "start" \| "answer" \| "finish", text?, locale, project? }` | `{ reply, problem, userMessage, progress, finished }` |
| GET | `/api/projects/{id}/problem` | | latest `ProblemStatement`, or `NOT_FOUND` before the interview |
| PUT | `/api/projects/{id}/problem` | `{ version, ...changed fields }` (partial) | `ProblemStatement`; editing an approved version creates version N+1 with status `needs_review` |
| POST | `/api/projects/{id}/problem/approve` | | approved `ProblemStatement`, or `VALIDATION` with `details.missing` |
| GET | `/api/projects/{id}/problem/versions` | | `ProblemVersion[]` |
| GET | `/api/projects/{id}/feasibility` | `?locale=en\|ar&refresh=true` | `FeasibilityResult` measured on the project's data; `VALIDATION` with `details.needsApproval` before the problem is approved. `?scenario=go\|no_go\|needs_more_data` returns the recorded fixture instead |
| GET | `/api/projects/{id}/report` | `?locale=en\|ar` | stored `DiagnosticReport`; `VALIDATION` with `details.needsReport` before it is written |
| POST | `/api/projects/{id}/report` | `?locale=en\|ar` | writes the report in English and Arabic, returns the requested one; `VALIDATION` with `details.needsApproval` or `details.needsFeasibility` |
| GET | `/api/projects/{id}/report/evidence` | `?locale=en\|ar` | `ReportEvidence`: evidence items (id, kind, label, value, source) and the grounding result |
| POST | `/api/projects/{id}/report/approve` | `?locale=en\|ar` | approves both languages with one timestamp; `VALIDATION` with `details.groundingFailed` if any number is not in the inputs |
| GET | `/api/discovery/summary` | | `ModuleSummary` for the dashboard (path to confirm with M1, Q08) |

HTTP status by error code: `VALIDATION` 422, `NOT_FOUND` 404, `UNKNOWN` 503 (with `details.retry = true`, and `details.ai = true` when the model did not answer). A failed model call saves nothing, so the client can resend the same answer.

## Discovery Agent (2.3.1)

`agents/interview.py` builds a LangGraph graph that runs once per turn:

`START → extract → check_missing → ask | clarify | summarize → END` (`finish` goes straight to `summarize`).

- `extract`: one structured call (`InterviewTurn`: reply, kind, answer_was_vague, problem_patch, missing, suggested_answers, reply_language). Each `problem_patch` item carries a `quote`.
- `check_missing`: computes the 10 required fields in plain code (the model's own `missing` list is not trusted).
- `ask`, `clarify`, `summarize`: write the reply. `summarize` makes one more call (`InterviewSummary`) at the end.
- `run_turn(project_id, user_text, locale, action, project)` runs the graph, saves the messages and the problem version, and opens an approval request when the interview ends.

Guardrails:

- **Quote check:** an update is kept only if its quote appears in the client's own words (answers plus the project form), after Arabic letter normalization. `potentialAiTask` is the only field the agent sets from its own judgement.
- **Masking:** phones, national ID / Iqama numbers and emails are masked before any text reaches the model.
- **Turn limit:** at most 8 answers. One clarification at a time.
- **Language:** replies follow the client's language.

Required fields: businessObjective, painPoints, decisionToImprove, decisionMaker, currentProcess, decisionFrequency, targetVariable, potentialAiTask, successCriteria, constraints. Optional: stakeholders, businessImpact. Mandatory before approval: businessObjective, decisionToImprove, decisionMaker.

## Modes

| `LLM_MODE` | Brain | `origin` |
|---|---|---|
| `mock` (default) | `agents/scripted.py` over `fixtures/interview_script.json` | `simulated` |
| `live` | `app.core.llm.complete_structured(schema, get_prompt("discovery", name, 1), user=context, module="discovery", route="interview" \| "interview_summary" \| "feasibility", effort=..., project_id=...)` | `result.origin` (`ai`) |

Live mode needs `LLM_MODE=live` and the gateway settings in live mode too. Without `ANTHROPIC_API_KEY` the gateway forces mock, so the module stays on the scripted interviewer; the gateway's single-fixture mock is not used, because a multi-turn interview needs the scripted engine. The prompt file is the system prompt; the conversation, problem fields and data summary go in `user`. The module never reads `ANTHROPIC_API_KEY`; the key lives only in `apps/api/.env` and is used by M1's gateway.

## Prompts

`prompts/interview_turn.v1.md` (replaces `interview.v1.md`, kept for the record), `prompts/interview_summary.v1.md`, `prompts/feasibility.v1.md`, `prompts/report.v1.md`, and for the evaluation `prompts/roleplay_client.v1.md` and `prompts/judge.v2.md` (v1 kept). They follow `core/prompts/README.md`: role, inputs, output schema, guardrails, language rule, few-shot examples. The prompt version (or the script version in mock mode) is stored with every agent message.

## Problem statement (2.4.1)

`services/problem.py`:

- **Versions:** the interview creates version 1 as a draft; edits before approval update the same version (`origin: "user"`); edits after approval create version N+1 with status `needs_review` and a new approval request; saving without real changes never creates a version.
- **Approval:** approving needs the mandatory fields, closes the pending approval request and sets the project to `problem_approved`.
- **Conflicts:** a `PUT` with an outdated `version` returns `VALIDATION` with `details: { conflict: true, latestVersion }`.
- **Approval handler:** `discovery.problem.approve` is registered with core approvals, so deciding the request from the dashboard also approves the statement.

## Feasibility (2.5.1)

`services/feasibility.py` → `assess(project_id, locale=None, refresh=False)`:

1. Loads the approved problem statement and the project's cleaned dataset through `data_bridge.py` (Member 3's `data.public.get_clean_dataset`, or the stand-in fixture for Demo A and Demo C until Day 6).
2. `services/data_profile.py` finds the date, target, group and region columns (English and Arabic words), the forecast horizon, the history length, Hajj seasons covered, missing cells and strong one-column rules (for example "civil_defense_approval = no → status = on_hold in 100% of rows").
3. Four deterministic checks: `data_available`, `target_defined`, `history_sufficient`, `features_relevant`.
4. Runs the models in `ml/` when the checks pass.
5. Judgment for `business_fit` and `rule_alternative`: Claude through `prompts/feasibility.v1.md` in live mode (only summaries and metrics are sent, never rows); fixed rules in mock mode or when Claude fails.
6. Decision: a rule that explains the outcome → `no_go`; a failed data check → `needs_more_data`; best model at least 10% below the naive MAE (or +0.10 F1) → `go`; otherwise `no_go`.

Every criterion has a note in English or Arabic (`services/feasibility_text.py`). Results are cached per project and language until the problem version or the data changes; model results are shared between languages. `origin` is `simulated` on stand-in data, `ai` with Claude through the real gateway, `computed` otherwise.

## Models (2.5.2, 2.5.4)

`ml/runner.py` runs every model on the same time-ordered split (holdout = last 180 days; every feature is at least the horizon old, 14 days by default):

| Model | File | Notes |
|---|---|---|
| Naive seasonal | `ml/baselines.py` | value on the same Hijri day last year; the bar to beat |
| Linear regression (ridge) | `ml/baselines.py` | one-hot hospital/region, scaling fitted on train only |
| HistGradientBoosting | `ml/baselines.py` | small grid, 3-fold `TimeSeriesSplit` on the training period only |
| XGBoost | `ml/baselines.py` | same tuning; skipped with a note when not installed |
| AutoGluon Tabular | `ml/automl.py` | `DISCOVERY_AUTOGLUON_SECONDS` (default 300), no neural nets |
| LSTM (Keras) | `ml/timeseries.py` | 28-day windows ending 14 days before the target day, early stopping, op determinism |
| Prophet | `ml/timeseries.py` | Hajj, Ramadan, Dhu al-Qadah and late Dhu al-Hijjah holidays; refitted every `DISCOVERY_PROPHET_BLOCK_DAYS` (28) |

Features (`ml/features.py`): Hijri month/day, day of Dhu al-Hijjah, Hajj window and peak, Ramadan and its last ten days, day of week, lags at 14/21/28 days, 7-day mean before the horizon, same Hijri day last year. Missing days stay as gaps. Seed 1446. `DISCOVERY_MODELS` limits the models (tests use the four fast ones). Classification targets get majority-class, logistic regression and gradient boosting baselines with F1.

Stand-in Demo A result (synthetic data, 1,066 holdout rows): naive 27.08 MAE, linear 23.82, gradient boosting 22.13, XGBoost 21.37, AutoGluon 21.15, LSTM 21.46, Prophet 24.43 → Go.

## RAG index (2.6.0)

See `rag/README.md`. `retrieve(query, k=3)` returns snippets with source and page from the governance PDFs in `apps/api/data/docs`.

## Report (2.6.1)

`services/report_evidence.py` builds the evidence bundle: every fact gets a stable id (`problem.decisionMaker`, `data.rows`, `criterion.history_sufficient`, `model.xgboost.mae`, `model.improvement`, `governance.1`, and once Member 3 connects `data.public.get_summary`, `quality.score`, `cleaning.after`, `integration.matched`). `agents/report.py` writes the 11 sections from the bundle only: Claude with `report.v1` at effort `high` in live mode, a scripted writer in mock mode. Both languages are written together. `services/grounding.py` then extracts every number from the text (Western and Arabic-Indic digits, thousands separators, decimals), ignores evidence ids, and compares it with the numbers in the bundle; unknown evidence ids and sections without evidence also fail the check. In live mode a failed check gets one corrected retry; a draft that still fails is stored with its problems listed, and approval stays blocked. Governance snippets come from the RAG index only when PDFs are present in `apps/api/data/docs`.

## Connection to Member 1's code

`core_bridge.py` is the only file that imports M1's code. Since release 0.2 it calls these directly:

- `core.llm.complete_structured` (every model call; the stub is never used for live calls)
- `core.prompts.registry.get_prompt`

It tries these and uses `stubs.py` until they exist:

- `core.events.emit` and `schemas.common.AgentEvent`
- `core.approvals.create_request` / `decide` / `register_handler`
- `core.db.get_engine`
- `core.errors.AppError`
- `schemas.common.CamelModel`

Nothing needs editing when M1 releases. Delete `stubs.py` after Day 6.

`data_bridge.py` does the same for Member 3's `data.public.get_clean_dataset(project_id)`.

## Fixtures

See `fixtures/README.md`. To re-record the transcripts and copy every fixture to the web app, run this from `apps/api`:

```
uv run python -m app.modules.discovery.sync_fixtures
```

`--feasibility-only` re-records only the six feasibility fixtures (English and Arabic) by running the real assessment with all seven models (about one minute). `--report-only` re-writes the four report fixtures and their evidence (Demo A and C, English and Arabic) from the recorded feasibility results.

## Run and test

```
cd apps/api
LLM_MODE=mock uv run python -m pytest app/modules/discovery/tests -q
uv run python -m app.modules.discovery.rag.index --rebuild
uv run python -m app.modules.discovery.rag.evaluate
uv run uvicorn app.modules.discovery.dev_app:app --port 8000
```

`dev_app.py` is M1's `create_app()` (error handlers, CORS, `llm_calls` table, projects API) plus this router, until M1 mounts the router in `app/main.py` on Day 6. Mode comes from `apps/api/.env`: `LLM_MODE=live` with `ANTHROPIC_API_KEY` calls Claude through the gateway; without the key it stays in mock. `/health` shows the active `llmMode`. For the web app to use this API, set `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` and `NEXT_PUBLIC_DATA_SOURCE_DISCOVERY=api` in `apps/web/.env.local`.

## Evaluation status

- Demo A reaches the real need within 8 answers in English and Arabic (scripted mode).
- The recorded Claude session drops an invented field (quote check) and reaches the summary in 5 answers.
- Role-play evaluation (5.2.2): harness, 5 clients, rubric, judge and doc in `tests/eval_interview/`; mock run recorded in `docs/eval-discovery.md`, live run pending (`--live`, about $2-3).
- Report grounding: all four demo reports (A and C, EN and AR) are 100% grounded with the scripted writer.
- Feasibility: Demo A → go, Demo C → no_go (rule), Demo C without the approval column → needs_more_data, missing target → needs_more_data. The 10-case Go/No-Go evaluation is task 5.2.5.
- RAG top-3 relevance on the 10 questions: pending until the governance PDFs are added (see `rag/README.md`).
