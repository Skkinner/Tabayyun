# Integration guide

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.1.1, 5.1.2 | Skeleton documentation — implementation not started |

## Integration plan (section 33)

| When | Step | Who | Exit check |
|---|---|---|---|
| D1 18:00 | Shared release 0.1: monorepo, contracts (TS + Pydantic), tokens, ModuleShell, i18n, event stubs | M1 | Everyone runs web + api locally and merged develop |
| D2 18:00 | Shared release 0.2: projects API, LLM gateway (live + mock), AppShell | M1 | M2/M4 agents call the gateway; modules render in AppShell |
| D3 18:00 | Shared release 0.3: storage, events/SSE, approvals, shared components | M1 | Each module's own endpoints return real results |
| D5 18:00 | Staging dry-run: docker compose on the VM with develop + current branches | M1 | Containers start; sandbox image builds on the VM |
| D5 21:00 | P0 feature freeze; modules expose public.py + index.ts | All | Module self-test checklist ticked |
| D6 09:30 | Merge platform → develop | M1 | Both builds green |
| D6 10:30 | Merge data-intelligence; switch to live storage/events | M1 + M3 | Upload → quality → cleaning → integration live |
| D6 11:30 | Merge ai-discovery; feasibility reads data.public; report reads all stages | M1 + M2 | Demo A end to end on live services |
| D6 12:30 | Merge watch-me-work; sandbox in compose; dashboard summaries | M1 + M4 | Demo B with all 7 combos and a real sandbox run |
| D6 13:00–19:00 | Benchmark run, AI evals, cross-module QA; bugs assigned to owners | All | No P0 bug open by 19:00; eval numbers in docs/ |
| D6 20:00 | Staging deploy of develop | M1 | Demos A–C on staging |
| D7 10:00 | Regression, AR/RTL sweep, cost log check | All | Final delivery checklist |
| D7 14:00 | develop → main, tag v1.0.0, production deploy | M1 | Production smoke of Demos A, B, C |

## Module public surfaces (frozen at P0 freeze, Sat 21:00)

| Module | Frontend | Backend |
|---|---|---|
| Platform (M1) | `features/platform/index.ts`, `navigation.ts` | `core/*`, `routers/*`, `schemas/common.py` |
| Discovery (M2) | `features/discovery/index.ts` | `modules/discovery/public.py`: `get_problem`, `get_module_summary` |
| Data (M3) | `features/data-intelligence/index.ts` | `modules/data/public.py`: `get_clean_dataset`, `get_summary`, `get_module_summary` |
| Watch Me Work (M4) | `features/watch-me-work/index.ts` | `modules/wmw/public.py`: `get_module_summary` |

## Switching from stubs to shared services

1. After each shared release, merge `develop` into your branch.
2. Replace the import of `modules/<m>/stubs.py` with the real `app.core.*` module (same function names).
3. Flip your frontend data source from mock to api when your endpoints return real results.
4. On Day 6 M1 registers module routers in `app/main.py` and wires `data.public` into Discovery; module code is not rewritten.

## Integration request process

Need a change in a shared file? Describe it at stand-up, open a small PR labelled `integration-request` to `develop`, link the WBS task, and tag M1. Never edit shared files in your feature branch.

## Day-6 checks after each merge

`pnpm build && pnpm test && pnpm e2e:smoke` plus `uv run pytest`; failures go back to the module owner. QA log: [qa-day6.md](qa-day6.md).

