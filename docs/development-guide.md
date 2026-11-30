# Development guide

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.5.2 | Skeleton documentation — implementation not started |

## Prerequisites

Node 20+, pnpm, Python 3.12 with uv, Docker Desktop, Git. Heavy ML/OCR packages (TensorFlow, AutoGluon, PaddleOCR) are installed and smoke-tested **in Docker**, not on host Python (risk R16).

## First run (once M1 has completed 1.1.2 on Day 1, pushed by 11:00)

1. Clone, checkout your feature branch (`feature/...`).
2. `pnpm install` at the root.
3. `cd apps/api && uv sync`.
4. Copy `.env.example` to `apps/api/.env`; keep `LLM_MODE=mock` unless you are running an approved live test.
5. `pnpm dev` (web) and `uv run uvicorn app.main:app --reload` (api), or `docker compose up`.

## Mock vs live

- Frontend: per-module data-source switch (`NEXT_PUBLIC_DATA_SOURCE=mock|api`, see `apps/web/src/lib/api.ts`). Start in mock; flip when your endpoints return real results (Day 3 goal).
- Backend: `LLM_MODE=mock` returns module fixtures labelled `simulated`. Each module has `stubs.py` with the same signatures as `core.llm`, `core.events`, `core.storage`, `core.approvals` until M1 releases them.

## Conventions

- **Contracts:** import types from `@/contracts` and `app/schemas/common.py`; never redefine them. Changes are additive only, via a PR labelled `contracts`.
- **Isolation:** frontend imports other features only through `features/<m>/index.ts`; backend only through `modules/<m>/public.py`.
- **i18n:** no hard-coded strings; keys in `features/<m>/messages/{en,ar}.json` (platform: `src/messages/platform`).
- **RTL:** logical CSS (`ms-*`, `me-*`, `start`, `end`); code and media controls stay LTR.
- **Honesty:** show `AiBadge` on every AI/simulated output; never display invented numbers.
- **Prompts:** versioned files `prompts/<name>.v<N>.md`; never edit a released version.
- **Privacy:** mask PII before any LLM call; screenshots/keyframes resized and blurred.

## Root configuration placeholders

- `package.json` (root): pnpm workspace root; scripts `dev`, `build`, `test`, `lint`, `typecheck`, `e2e:smoke` to be added by M1. JSON cannot hold comments, so its documentation is here.
- `apps/web/package.json`, `tsconfig.json`, `components.json`: documented in `apps/web/README.md`.
- Lockfiles (`pnpm-lock.yaml`, `apps/api/uv.lock`) are generated on Day 1 — see `pnpm-lock.README.md` and `apps/api/uv.lock.README.md`.
- Message files (`*.json`) contain only a `_placeholder` key until strings are added — see the `messages/README.md` next to them.

## Commands (planned)

| Purpose | Command |
|---|---|
| Web type-check | `pnpm --filter @talia/web typecheck` |
| Web lint | `pnpm --filter @talia/web lint` |
| Web tests | `pnpm --filter @talia/web test` |
| API lint | `cd apps/api && uv run ruff check` |
| API tests | `cd apps/api && uv run pytest` |
| Benchmark | `cd apps/api && uv run python -m bench.cli run --seed 42` |
| E2E smoke | `pnpm e2e:smoke` |

