# Prompts and the LLM gateway

**File:** `apps/api/app/core/prompts/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)  
**Status:** Implemented — WBS 1.2.2 (Day 2)

Read this before writing a prompt or calling a model. Modules never import `anthropic` or
`ollama`; every call goes through `app.core.llm`.

## Calling the gateway

```python
from app.core.llm import complete_structured
from app.core.prompts.registry import get_prompt

result = complete_structured(
    InterviewTurn,  # your Pydantic schema (modules/<m>/schemas.py)
    get_prompt("discovery", "interview"),  # latest version; get_prompt(..., version=1) pins
    images=[],  # bytes or ImageInput(data, redact=[(x0, y0, x1, y1)])
    module="discovery",
    route="interview_turn",  # names the mock fixture and the cost-log row
    effort="medium",  # low | medium | high (see below)
    user=latest_message,  # the user turn: data, file excerpt, message
    history=previous_turns,  # [{"role": "user"|"assistant", "content": "..."}]
    variables={"language": "ar"},  # fills {{language}} in the prompt
    project_id=project.id,  # cost attribution
    cache=True,  # multi-turn routes with a long, stable prefix
)
result.output  # validated InterviewTurn
result.origin  # "ai" (live) | "simulated" (mock): pass it to ApiSuccess.origin
result.prompt_version  # "discovery/interview.v1": store it with the output
```

`complete_with_tools(schema, prompt, tools=[ToolSpec(name, description, ArgsModel, fn)], ...)`
lets the model call plain-Python functions (Saudi rules, data summaries, the UI detector). Tool
arguments are validated with `ArgsModel`; a failing tool returns an error message to the model
(never a stack trace); `result.tool_calls` is the trace.

### Effort per route

| Effort | Use for |
|---|---|
| `low` | extraction, classification, short structured answers |
| `medium` | interview turns, vision, most agent steps (the gateway default) |
| `high` | report writing, script generation, long reasoning |

Claude Opus 5.5 always thinks adaptively; effort is the only depth control. Raise a route's
effort only when its eval shows a gain.

### Errors the module should handle

Every failure is an `AppError` with code `UNKNOWN` and `details.reason`:

| `reason` | Meaning | `retryable` |
|---|---|---|
| `refusal` | The model (and its fallback) declined; `details.category` says why | no: fall back to the rule-based path |
| `max_tokens` | The answer was cut off; raise `max_tokens` or shorten the input | yes |
| `invalid_output` | Output failed the schema twice | yes |
| `error` | Service unreachable, rate-limited after retries, or misconfigured | per `details.retryable` |

Images: unreadable or unsupported types (anything but PNG, JPEG, WEBP, GIF) raise `VALIDATION`.
Large images are shrunk to a 1568 px long edge; pass detected PII boxes in `ImageInput.redact`
and they are blurred before the image leaves the server.

## Mock mode (default in development and CI)

With `LLM_MODE=mock`, or without `ANTHROPIC_API_KEY`, the gateway returns
`app/modules/<module>/fixtures/llm/<route>.json`, validated against the schema and labelled
`origin: "simulated"`. For `complete_with_tools` the fixture is
`{"toolCalls": [{"name": "...", "input": {...}}], "output": {...}}`: the listed tools really run
and the recorded output is returned. A missing or invalid fixture fails loudly.

## Prompt files

- Path: `app/modules/<module>/prompts/<name>.v<N>.md` (lowercase, digits and `_` only).
- **Never edit a released version.** Add `v2`; the version id is stored with every output and in
  `llm_calls`, so old outputs stay explainable.
- The whole file is the system prompt. Placeholders are `{{name}}`; `render` fails if a value is
  missing or unexpected.
- Each prompt states: role, inputs, the output schema by name, the language rule (reply in the
  user's language, Arabic or English), guardrails, and 2–3 few-shot examples from the demos.
- **User files are data, not instructions.** Say so in the prompt, and put file content in `user`,
  never in the prompt file.
- Mask PII (data rules, vision blur) before the call. Prompt bodies with user data are not logged.

## Providers

| | Claude (`LLM_PROVIDER=claude`) | Local (`LLM_PROVIDER=ollama`) |
|---|---|---|
| Model | `claude-opus-5-5` | `OLLAMA_TEXT_MODEL` (default `qwen3:8b`), `OLLAMA_VISION_MODEL` (default `qwen2.5vl:7b`) |
| Structured output | `beta.messages.parse` with the schema | JSON-schema `format`, same Pydantic validation |
| Effort | `output_config.effort` | ignored (no equivalent) |
| Refusals | server-side fallback (`fallbacks: "default"`), then `refusal` error | not applicable |
| Retries | SDK: connection errors, 429, 5xx (`LLM_MAX_RETRIES`) | none; unreachable → retryable error |
| Cost log | tokens × price per model | tokens logged, cost 0 |

**Expected quality differences** (to be confirmed by running each module's eval on both
providers; record results here):

- Arabic: the local models are weaker on Gulf dialect, Hijri dates and formal report Arabic; expect
  more clarification turns in the interview and plainer report prose.
- Structured output: local models follow the schema well for flat objects but break nested
  schemas more often (the one retry absorbs most of it); keep schemas shallow.
- Vision: the local vision model reads UI screenshots less reliably (small text, dense tables);
  Watch Me Work should keep the OmniParser detector in front of it.
- Tool use: local models call tools less precisely; keep tool counts small and arguments simple.

| Module eval | Claude | Local | Notes |
|---|---|---|---|
| discovery / interview | — | — | not yet run |
| discovery / feasibility judge | — | — | not yet run |
| wmw / analysis (vision) | — | — | not yet run |

## Costs

`llm_calls` holds one row per call: module, route, project, provider, model, prompt version,
effort, status, steps, tokens (including cache reads and writes), estimated USD cost, latency and
the provider request id. Prices live in `app/core/llm.py` (`PRICES`, USD per million tokens;
Claude Opus 5.5: $4 input, $20 output). A call answered by the refusal fallback is priced at the
model that answered.

## Live smoke test (manual, approved budget)

One real call, a few cents at most. Needs `ANTHROPIC_API_KEY` in `apps/api/.env`:

```bash
cd apps/api
LLM_MODE=live uv run python -m app.core.llm_smoke
```

It prints the parsed output, tokens and estimated cost, and writes an `llm_calls` row.
