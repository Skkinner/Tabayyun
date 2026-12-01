# Discovery module (backend)

Owner: Member 2 · branch `feature/ai-discovery` · done so far: WBS 2.1.1, 2.1.2, 2.2.1 (front end), 2.3.1, 2.3.2 (front end), 2.4.1.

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
| GET | `/api/projects/{id}/feasibility` | `?scenario=go\|no_go\|needs_more_data` | fixture until 2.5.1 |
| GET / POST | `/api/projects/{id}/report` | `?locale=en\|ar` | fixture until 2.6.1 |
| GET | `/api/discovery/summary` | | `ModuleSummary` for the dashboard (path to confirm with M1, Q08) |

HTTP status by error code: `VALIDATION` 422, `NOT_FOUND` 404, `UNKNOWN` 503 (with `details.retry = true`). A failed model call saves nothing, so the client can resend the same answer.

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
| `live` | `complete_structured(schema, prompt, route="interview" \| "interview_summary", effort="medium", module="discovery")` | `ai` with M1's gateway; `simulated` while the stub replays `fixtures/llm/*.json` |

`LLM_MODE` is read from the environment first, then from `core.config.get_settings()`. The module never reads `ANTHROPIC_API_KEY`; the key lives only in `apps/api/.env` and is used by M1's gateway.

## Prompts

`prompts/interview.v1.md` and `prompts/interview_summary.v1.md`. They follow `core/prompts/README.md`: role, inputs, output schema, guardrails, language rule, few-shot examples. The prompt version (or the script version in mock mode) is stored with every agent message.

## Problem statement (2.4.1)

`services/problem.py`:

- **Versions:** the interview creates version 1 as a draft; edits before approval update the same version (`origin: "user"`); edits after approval create version N+1 with status `needs_review` and a new approval request; saving without real changes never creates a version.
- **Approval:** approving needs the mandatory fields, closes the pending approval request and sets the project to `problem_approved`.
- **Conflicts:** a `PUT` with an outdated `version` returns `VALIDATION` with `details: { conflict: true, latestVersion }`.
- **Approval handler:** `discovery.problem.approve` is registered with core approvals, so deciding the request from the dashboard also approves the statement.

## Connection to Member 1's code

`core_bridge.py` is the only file that imports M1's code. It tries each of these and uses `stubs.py` until it exists:

- `core.llm.complete_structured`
- `core.events.emit` and `schemas.common.AgentEvent`
- `core.approvals.create_request` / `decide` / `register_handler`
- `core.db.engine`
- `core.prompts.registry.get_prompt`
- `core.errors.AppError`
- `schemas.common.CamelModel`

Nothing needs editing when M1 releases. Delete `stubs.py` after Day 6.

## Fixtures

See `fixtures/README.md`. To re-record the transcripts and copy every fixture to the web app, run this from `apps/api`:

```
uv run python -m app.modules.discovery.sync_fixtures
```

## Run and test

```
cd apps/api
LLM_MODE=mock uv run python -m pytest app/modules/discovery/tests -q
LLM_MODE=mock uv run uvicorn app.modules.discovery.dev_app:app --port 8000
```

`dev_app.py` runs only this module until M1 mounts the router in `app/main.py` on Day 6.

## Evaluation status

- Demo A reaches the real need within 8 answers in English and Arabic (scripted mode).
- The recorded Claude session drops an invented field (quote check) and reaches the summary in 5 answers.
- The live role-play evaluation (5 clients, task 5.2.2) needs M1's gateway and an API key.
