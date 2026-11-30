# Tali'a (طليعة)

> **Repository skeleton.** Every source file in this repository is a documented placeholder — no application code has been written yet. Each file tells its owner exactly what to build, derived from `talia-full-stack-plan-wbs.html` (the single source of truth).

**Owner:** Member 1 — Fahad (`feature/platform-foundation`) · **WBS:** 5.5.2 Root documentation · **Status:** skeleton, not implemented

Tali'a does the first week of every AI project with an agent: it interviews the client to find the real problem, tests and cleans Saudi data, joins sources, decides honestly whether AI helps (Go / No-Go with a baseline), and writes a grounded report. A second capability, **Watch Me Work**, turns a description, screenshots and/or a screen recording of a routine task into an editable workflow, estimates time savings, generates an automation script and runs it in a locked-down sandbox.

## Sprint

- Tuesday 1 December 2026 → Monday 7 December 2026 (submit before 18:00 Monday).
- Friday 4 December is a **half working day** (~4 h at each member's own time, no meetings, no deadlines).
- Contracts frozen Day 1 at 13:00 · P0 freeze Saturday 21:00 · integration Sunday · delivery Monday.

## Team and branches

| Member | Slice | Branch |
|---|---|---|
| Member 1 — Fahad | Team Leader · Platform, core backend & infrastructure | `feature/platform-foundation` |
| Member 2 — AI Discovery & Feasibility | AI Discovery & Feasibility (full stack) | `feature/ai-discovery` |
| Member 3 — Data Intelligence | Data Intelligence (full stack) | `feature/data-intelligence` |
| Member 4 — Watch Me Work | Watch Me Work (full stack) | `feature/watch-me-work` |

Other branches: `main` (release), `develop` (integration). See [docs/team-workflow.md](docs/team-workflow.md).

## Repository layout

```
talia/
├── apps/web/        Next.js 15 frontend (features: platform, discovery, data-intelligence, watch-me-work)
├── apps/api/        FastAPI backend (core + modules: discovery, data, wmw) · bench/ · data/
├── sandbox/         Docker image + allow-list for generated scripts
├── deploy/          Caddyfile (HTTPS)
├── docs/            architecture, contracts, ownership, member guides, evals, runbook
└── .github/         CODEOWNERS, CI, PR template
```
Full tree with owners: [docs/project-structure.md](docs/project-structure.md).

## Key decisions (from the plan)

- **No authentication** — no login, registration or auth middleware; the deployment is a private demo URL.
- **Vertical slices** — each member owns frontend + backend + AI of one module.
- **Contracts frozen Day 1 13:00** in TypeScript (`apps/web/src/contracts`) and Pydantic (`apps/api/app/schemas/common.py` + module `schemas.py`).
- **One LLM gateway** (`apps/api/app/core/llm.py`): Claude (`claude-opus-5-5`) or a local Ollama model, structured outputs, cost log.
- **MOCK mode for every service** so pages work before the backend is ready; AI outputs carry an "AI-generated" badge and mock outputs a "Simulated" badge.
- **Generated code runs only in a locked-down Docker container** (no network, 512 MB, 1 CPU, 30 s).

## Getting started (after Day-1 scaffold by M1)

Prerequisites: Node 20+, pnpm, Python 3.12 with uv, Docker Desktop, Git. Nothing is installed by this skeleton.

```bash
pnpm install                     # web dependencies (after M1 completes apps/web/package.json)
cd apps/api && uv sync           # api dependencies (after M1 completes pyproject.toml)
cp .env.example apps/api/.env    # fill values; LLM_MODE=mock needs no API key
docker compose up                # web + api + db
```
Details: [docs/development-guide.md](docs/development-guide.md).

## Documentation

- [docs/architecture.md](docs/architecture.md)
- [docs/project-structure.md](docs/project-structure.md)
- [docs/file-ownership.md](docs/file-ownership.md)
- [docs/development-guide.md](docs/development-guide.md)
- [docs/team-workflow.md](docs/team-workflow.md)
- [docs/api-contracts.md](docs/api-contracts.md)
- [docs/integration-guide.md](docs/integration-guide.md)
- [docs/dependency-plan.md](docs/dependency-plan.md)
- [docs/testing-strategy.md](docs/testing-strategy.md)
- [docs/benchmark.md](docs/benchmark.md)
- [docs/evals.md](docs/evals.md)
- [docs/security.md](docs/security.md)
- [docs/deployment.md](docs/deployment.md)
- [docs/demo-guide.md](docs/demo-guide.md)
- [docs/runbook.md](docs/runbook.md)
- [docs/wbs-file-mapping.md](docs/wbs-file-mapping.md)
- [docs/open-questions.md](docs/open-questions.md)
- Member guides: [M1](docs/members/member-1-platform.md) · [M2](docs/members/member-2-discovery.md) · [M3](docs/members/member-3-data-intelligence.md) · [M4](docs/members/member-4-watch-me-work.md)
