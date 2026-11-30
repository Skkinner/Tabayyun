# Team workflow

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.1.3 | Skeleton documentation — implementation not started |

## Schedule

| Day | Date | Capacity | Objective | Goals |
|---|---|---|---|---|
| 1 | Tue 1 Dec 2026 | 8 h | Kickoff and module initialization | Monorepo (web + api), contracts and Pydantic schemas frozen 13:00; every member starts their backend/AI core and their frontend fixtures the same day. |
| 2 | Wed 2 Dec 2026 | 8 h | Core implementation | Core AI/engine services working from the command line and tests; primary pages on mock data; LLM gateway and projects API released by M1 at 18:00. |
| 3 | Thu 3 Dec 2026 | 8 h | Functional workflows | Each module’s endpoints return real results; pages switch from mock to API; happy path works end to end inside each module. |
| 4 | Fri 4 Dec 2026 | 4 h (half day) | Half working day (~4 h) | About 4 focused hours at each member’s own time to absorb the extra scope from the idea file. No meetings and no deadlines; work continues tasks already in progress. |
| 5 | Sat 5 Dec 2026 | 8 h | Completion and refinement | Finish remaining P0 (models, report, analysis UI, cleaning studio); states and localization; staging deploy; P0 freeze 21:00. |
| 6 | Sun 6 Dec 2026 | 8 h | Integration, benchmark and QA (main milestone) | Merge branches, connect data → feasibility → report, run the benchmark and AI evaluations, test Demo A, all 7 Watch Me Work combos, RTL. Owners fix their own bugs. |
| 7 | Mon 7 Dec 2026 | 4 h | Final delivery | Regression, critical fixes only, production deploy and verify, documentation, demo rehearsal, submit by 18:00. |

Milestones: Day 1: Contracts frozen 13:00 · Day 3: Functional v1 per module · Day 5: P0 freeze 21:00 · Day 6: Integration · Day 7: Delivery 18:00

## Rituals

- Daily stand-up 09:30 (15 min, online) — **not on Friday**.
- End-of-day push to your feature branch by 21:00.
- PR review by M1 within 3 working hours; module owners review M1 shared-component PRs that affect them (≤ 15 min).
- Shared releases by M1 at 18:00 on D1, D2, D3; members merge `develop` into their branch after each (no rebase of shared history).

## Branches

| Branch | Purpose |
|---|---|
| `main` | Release; protected (PR, 1 approval, CI) |
| `develop` | Integration; protected (PR, 1 approval, CI) |
| `feature/platform-foundation` | Team Leader · Platform, core backend & infrastructure |
| `feature/ai-discovery` | AI Discovery & Feasibility (full stack) |
| `feature/data-intelligence` | Data Intelligence (full stack) |
| `feature/watch-me-work` | Watch Me Work (full stack) |

Feature branches are created by M1 on Day 1 from `develop`. Each member opens a **draft PR to develop on Day 2** and pushes daily so CI runs continuously; merging happens on Day 6 (squash) in this order: platform → data → discovery → watch-me-work. Release: merge commit develop → main, tag `v1.0.0`.

## Commits

Conventional Commits with module scope: `type(scope): summary`. Types: feat, fix, refactor, test, docs, chore, style. Scopes: platform, api, ai, discovery, data, bench, workflow, sandbox, contracts, i18n, ci.

```
feat(discovery): implement interview interface
feat(data): add cleaning comparison table
feat(workflow): support screenshot input
fix(platform): resolve RTL navigation issue
chore(contracts): add needs_info to Workflow status (v1.1)
```

## Shared-file changes (integration requests)

Shared files (contracts, components, lib, i18n, core, routers, schemas/common.py, package.json, pyproject.toml, compose, CI, docs) belong to M1. To change one: raise it at stand-up, then open a small PR labelled `integration-request` (or `contracts`) against `develop`; M1 merges. Contract changes are additive only and need approval from affected owners.

## RACI

| Activity | M1 | M2 | M3 | M4 |
|---|---|---|---|---|
| Monorepo, CI, Docker Compose | A/R | I | I | I |
| Shared contracts (TS + Pydantic) | A/R | C | C | C |
| Design system & shared UI | A/R | C | C | C |
| Core backend (DB, storage, events, approvals) | A/R | I | I | I |
| LLM gateway & prompt registry | A/R | C | I | C |
| Landing, dashboard, projects, settings | A/R | I | I | I |
| Discovery: agents, ML, RAG, report + pages | A | R | I | I |
| Data: rules, profiling, cleaning, matching + pages | A | I | R | I |
| Benchmark | A | C | R | I |
| Watch Me Work: vision, video, scripts, sandbox + pages | A | I | I | R |
| Sandbox security review | A | I | I | R |
| Module tests & AI evaluations | C | R | R | R |
| Module localization (AR/EN) | C | R | R | R |
| Integration & merges | A/R | C | C | C |
| Deployment & secrets | A/R | I | I | I |
| Demo scripts A / B / C | C | R | R | R |
| Documentation | A/R | R | R | R |

## Definition of done (section 35)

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

