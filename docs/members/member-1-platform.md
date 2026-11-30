# Member 1 — Fahad

**Role:** Team Leader · Platform, core backend & infrastructure  
**Branch:** `feature/platform-foundation`  
**Sprint:** Tue 1 Dec – Mon 7 Dec 2026 (Fri 4 Dec half day)  
**Planned effort:** 45 h P0 + 2.5 h P1 (capacity ≈ 48 h)

## Responsibilities

Monorepo, contracts, design system, app shell, landing, dashboard, projects, settings, i18n; FastAPI core (database, projects API, file storage, event bus + SSE, approvals), LLM gateway, Docker Compose, CI, deployment, integration, documentation.

## Owned directories

- `apps/web/src/app/{layout.tsx,page.tsx,dashboard/,settings/,projects/page.tsx,projects/[id]/layout.tsx}`
- `apps/web/src/{components,contracts,lib,i18n,messages/platform,styles}/**`
- `apps/web/src/features/platform/**`
- `apps/web config files, apps/web/e2e/`
- `apps/api/{pyproject.toml,Dockerfile*,README.md}, apps/api/app/{main.py,core/**,routers/**,schemas/**}, apps/api/tests/core/**`
- `root config, deploy/**, .github/**, docs/** (except module eval docs)`

Exact file list (175 files): see [file-ownership.md](../file-ownership.md#per-file-list).

## WBS tasks

| ID | Task | Priority | Scheduled | Hours | Deliverable |
|---|---|---|---|---|---|
| 1.1.1 | Kickoff session & ownership sign-off | P0 | Tue 1 Dec 2026 (Day 1) | 0.5 | Signed ownership table |
| 1.1.2 | Monorepo scaffold: web, api, Docker Compose, CI | P0 | Tue 1 Dec 2026 (Day 1) | 3.5 | Running monorepo with main, develop and 4 feature branches |
| 1.1.3 | Contracts v1: TypeScript + Pydantic | P0 | Tue 1 Dec 2026 (Day 1) | 2 | apps/web/src/contracts + apps/api/app/schemas/common.py |
| 1.1.4 | Design tokens, i18n/RTL, ModuleShell, event stub | P0 | Tue 1 Dec 2026 (Day 1) | 2.5 | Shared release 0.1 |
| 1.2.1 | API core: config, PostgreSQL, projects API | P0 | Wed 2 Dec 2026 (Day 2) | 3.5 | Projects API |
| 1.2.2 | LLM gateway: Claude + local model (Ollama) | P0 | Wed 2 Dec 2026 (Day 2) | 4.5 | app.core.llm used by M2 and M4 |
| 1.3.1 | App shell: sidebar, header, breadcrumbs, language switch | P0 | Thu 3 Dec 2026 (Day 3) | 2 | Shared release 0.2 |
| 1.2.3 | File storage and upload endpoint | P0 | Sat 5 Dec 2026 (Day 5) | 1.5 | app.core.storage |
| 1.2.4 | Agent event bus, SSE stream, approvals API | P0 | Thu 3 Dec 2026 (Day 3) | 2.5 | Live agent activity backend |
| 1.3.2 | Shared components | P0 | Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 3.5 | Shared release 0.3 |
| 1.3.3 | API client and data-source switch | P0 | Fri 4 Dec 2026 (Day 4) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 1 | apps/web/src/lib/api.ts |
| 1.3.4 | Dashboard and projects page on the real API | P0 | Sat 5 Dec 2026 (Day 5) | 3.5 | /dashboard, /projects |
| 1.3.5 | Agent activity drawer (live SSE) | P0 | Sat 5 Dec 2026 (Day 5) | 2 | Global drawer |
| 1.3.6 | Settings page | P0 | Sat 5 Dec 2026 (Day 5) | 0.5 | /settings |
| 1.3.7 | Landing page | P0 | Sun 6 Dec 2026 (Day 6) | 2 | / |
| 1.3.8 | Landing interactive preview | P1 | Sun 6 Dec 2026 (Day 6) | 1.5 | Preview block |
| 5.1.1 | Merge feature branches into develop | P0 | Sun 6 Dec 2026 (Day 6) | 2.5 | Integrated develop |
| 5.1.2 | Cross-module wiring and end-to-end QA | P0 | Sun 6 Dec 2026 (Day 6) | 2 | QA log |
| 5.1.3 | PR reviews and daily stand-ups | P0 | Tue 1 Dec – Mon 7 Dec 2026 (Days 1–7) · includes Friday 4 Dec half day (~4 h at own time, no meetings) | 2 | Stand-up notes |
| 5.5.1 | Deploy (staging Sun, production Mon) | P0 | Sun 6 Dec – Mon 7 Dec 2026 (Days 6–7) | 2.5 | Production URL + runbook |
| 5.5.2 | Root documentation | P0 | Mon 7 Dec 2026 (Day 7) | 1 | README.md, docs/* |
| 5.5.3 | Business one-pager: customers, pricing, NDMO angle | P1 | Mon 7 Dec 2026 (Day 7) | 1 | docs/business.md |

## Recommended implementation order

1. **1.1.4** Design tokens, i18n/RTL, ModuleShell, event stub (P0, Tue 1 Dec)
2. **1.1.3** Contracts v1: TypeScript + Pydantic (P0, Tue 1 Dec)
3. **1.1.2** Monorepo scaffold: web, api, Docker Compose, CI (P0, Tue 1 Dec)
4. **1.1.1** Kickoff session & ownership sign-off (P0, Tue 1 Dec)
5. **5.1.3** PR reviews and daily stand-ups (P0, Tue 1 Dec → Mon 7 Dec)
6. **1.2.2** LLM gateway: Claude + local model (Ollama) (P0, Wed 2 Dec)
7. **1.2.1** API core: config, PostgreSQL, projects API (P0, Wed 2 Dec)
8. **1.2.4** Agent event bus, SSE stream, approvals API (P0, Thu 3 Dec)
9. **1.3.1** App shell: sidebar, header, breadcrumbs, language switch (P0, Thu 3 Dec)
10. **1.3.2** Shared components (P0, Thu 3 Dec → Fri 4 Dec)
11. **1.3.3** API client and data-source switch (P0, Fri 4 Dec)
12. **1.3.6** Settings page (P0, Sat 5 Dec)
13. **1.3.5** Agent activity drawer (live SSE) (P0, Sat 5 Dec)
14. **1.3.4** Dashboard and projects page on the real API (P0, Sat 5 Dec)
15. **1.2.3** File storage and upload endpoint (P0, Sat 5 Dec)
16. **5.1.2** Cross-module wiring and end-to-end QA (P0, Sun 6 Dec)
17. **5.1.1** Merge feature branches into develop (P0, Sun 6 Dec)
18. **1.3.7** Landing page (P0, Sun 6 Dec)
19. **1.3.8** Landing interactive preview (P1, Sun 6 Dec)
20. **5.5.1** Deploy (staging Sun, production Mon) (P0, Sun 6 Dec → Mon 7 Dec)
21. **5.5.2** Root documentation (P0, Mon 7 Dec)
22. **5.5.3** Business one-pager: customers, pricing, NDMO angle (P1, Mon 7 Dec)

## Daily plan

### Day 1 — Tue 1 Dec

Team objective: Kickoff and module initialization.

- [ ] 1.1.1 Kickoff session & ownership sign-off — ~0.5 h → Signed ownership table
- [ ] 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI — ~3.5 h → Running monorepo with main, develop and 4 feature branches
- [ ] 1.1.3 Contracts v1: TypeScript + Pydantic — ~2 h → apps/web/src/contracts + apps/api/app/schemas/common.py
- [ ] 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub — ~2.5 h → Shared release 0.1
- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes

### Day 2 — Wed 2 Dec

Team objective: Core implementation.

- [ ] 1.2.1 API core: config, PostgreSQL, projects API — ~3.5 h → Projects API
- [ ] 1.2.2 LLM gateway: Claude + local model (Ollama) — ~4.5 h → app.core.llm used by M2 and M4
- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes

### Day 3 — Thu 3 Dec

Team objective: Functional workflows.

- [ ] 1.3.1 App shell: sidebar, header, breadcrumbs, language switch — ~2 h → Shared release 0.2
- [ ] 1.2.4 Agent event bus, SSE stream, approvals API — ~2.5 h → Live agent activity backend
- [ ] 1.3.2 Shared components — ~1.8 h → Shared release 0.3
- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes

### Day 4 — Fri 4 Dec (half day, ~4 h, no meetings)

Team objective: Half working day (~4 h).

- [ ] 1.3.2 Shared components — ~1.8 h → Shared release 0.3
- [ ] 1.3.3 API client and data-source switch — ~1 h → apps/web/src/lib/api.ts
- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes

### Day 5 — Sat 5 Dec

Team objective: Completion and refinement.

- [ ] 1.2.3 File storage and upload endpoint — ~1.5 h → app.core.storage
- [ ] 1.3.4 Dashboard and projects page on the real API — ~3.5 h → /dashboard, /projects
- [ ] 1.3.5 Agent activity drawer (live SSE) — ~2 h → Global drawer
- [ ] 1.3.6 Settings page — ~0.5 h → /settings
- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes

### Day 6 — Sun 6 Dec

Team objective: Integration, benchmark and QA (main milestone).

- [ ] 1.3.7 Landing page — ~2 h → /
- [ ] 1.3.8 Landing interactive preview — ~1.5 h → Preview block
- [ ] 5.1.1 Merge feature branches into develop — ~2.5 h → Integrated develop
- [ ] 5.1.2 Cross-module wiring and end-to-end QA — ~2 h → QA log
- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes
- [ ] 5.5.1 Deploy (staging Sun, production Mon) — ~1.3 h → Production URL + runbook

### Day 7 — Mon 7 Dec

Team objective: Final delivery.

- [ ] 5.1.3 PR reviews and daily stand-ups — ~0.3 h → Stand-up notes
- [ ] 5.5.1 Deploy (staging Sun, production Mon) — ~1.3 h → Production URL + runbook
- [ ] 5.5.2 Root documentation — ~1 h → README.md, docs/*
- [ ] 5.5.3 Business one-pager: customers, pricing, NDMO angle — ~1 h → docs/business.md

## Required technologies

- Next.js 15, TypeScript strict, Tailwind, shadcn/ui, Lucide, next-intl, Zustand, Recharts, TanStack Table, sonner, Vitest
- FastAPI, Pydantic v2, pydantic-settings, uvicorn, SQLModel + PostgreSQL 16
- anthropic SDK (claude-opus-5-5), Ollama
- Docker Compose, Caddy, GitHub Actions

## Dependencies and mock-mode strategy

M1 is upstream: ship stubs first (D1: ModuleShell, emitAgentEvent, events.emit, llm stub), then real services in releases 0.2 and 0.3. Dashboard and projects use seed fixtures and the in-memory ProjectRepository until the API exists; module summaries use a dashboard fixture until Day 6.

| Dependency | Direction | Ready | Workaround |
|---|---|---|---|
| Monorepo scaffold (1.1.2) | M1 → all | D1 11:00 | Members write rules, fixtures and prompts in plain files and drop them in after the push. |
| Contracts v1 TS + Pydantic (1.1.3) | M1 → all | D1 13:00 | Draft shared at 09:30; module Pydantic models are written by each owner from the TS spec. |
| Design tokens, ModuleShell, i18n (1.1.4) | M1 → all | D1 | Plain wrapper and Tailwind defaults until then. |
| LLM gateway (1.2.2) | M1 → M2, M4 | D2 18:00 | Agents are written against llm.complete_structured(); a local stub returning fixtures is used on D1–D2. |
| Projects API (1.2.1) | M1 → all | D2 | Frontends use the in-memory adapter; backends accept project_id without checking. |
| File storage (1.2.3) | M1 → M3, M4 | D3 | Temp folder until then; same function signature. |
| Events + approvals (1.2.4) | M1 → M2, M3, M4 | D3 | events.emit() stub from D1; approvals stored locally until the API lands. |
| Shared components (1.3.2) | M1 → M2, M3, M4 | D3 | shadcn primitives or local component; swap later. |
| Sandbox container in Compose | M4 → M1 (deploy) | D3 | M4 owns the image; M1 includes it in compose files. |
| Module summaries for dashboard | M2, M3, M4 → M1 | D6 | Dashboard fixture until merge. |

## Acceptance criteria

- **1.1.1:** All four confirm folders, branch, contract draft and the rule that the Anthropic API key lives only in apps/api/.env.
- **1.1.2:** pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api; CI runs lint/type-check/tests for both; pushed by 11:00.
- **1.1.3:** All types compile (tsc, mypy-lite via ruff); reviewed by M2–M4; frozen 13:00, additive changes only after.
- **1.1.4:** Locale switch flips dir/fonts and persists; modules render in ModuleShell; events.emit() accepts AgentEvent.
- **1.2.1:** OpenAPI lists all project endpoints; envelope matches contract; data survives container restarts (named volume).
- **1.2.2:** complete_structured(schema, prompt, images=[]) returns a validated model; cost per call logged; with no key, calls return fixtures labeled simulated; the API key is never sent to the browser. The same module code runs on claude and ollama by config only.
- **1.3.1:** Swap needs zero module changes; keyboard reachable; RTL correct.
- **1.2.3:** Rejects wrong type/size with ErrorCode; files never served publicly; delete cascades.
- **1.2.4:** Events appear in the stream within 1 s; approvals persist and notify the waiting module via callback.
- **1.3.2:** Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap focus.
- **1.3.3:** Each module flips to API by config only; errors map to ErrorState.
- **1.3.4:** Data comes from the API; Continue resumes currentStage; no login anywhere; actions persist in the database.
- **1.3.5:** Events from all modules appear live; approval request opens the right page.
- **1.3.6:** Preferences persist.
- **1.3.7:** Enter Workspace → /dashboard; a11y ≥ 90; full Arabic version.
- **1.3.8:** Keyboard accessible.
- **5.1.1:** All merged by 13:00; CI green; no edits inside other members’ folders.
- **5.1.2:** Demos A–C complete in EN and AR on real services; every bug has an owner.
- **5.1.3:** No PR waits more than 3 working hours.
- **5.5.1:** Staging up by Sunday 20:00; production smoke of Demos A–C by Monday 16:00; API key absent from client bundle.
- **5.5.2:** A new developer runs everything from README alone.
- **5.5.3:** Matches the idea file; marked as assumptions to test.

## Testing checklist

- [ ] Open / → Enter Workspace → dashboard with no login prompt
- [ ] Create project, reload, resume at saved stage (from DB)
- [ ] Rename, archive, delete (with confirm) persist
- [ ] LLM gateway returns validated model; MOCK mode works without key
- [ ] SSE: event emitted by a module appears in the drawer within 1 s
- [ ] Upload rejects wrong type/size; files not publicly reachable
- [ ] Language switch flips dir and persists

Plus the common checklist in [testing-strategy.md](../testing-strategy.md).

## Integration checklist

- [ ] Release 0.1 (D1 18:00), 0.2 (D2 18:00), 0.3 (D3 18:00) announced with notes.
- [ ] Staging dry-run D5 18:00.
- [ ] Merge order D6: platform → data → discovery → watch-me-work; register module routers in main.py.
- [ ] Flip modules to API mode; wire data.public into Discovery; dashboard summaries.
- [ ] Staging deploy D6 20:00; production + tag v1.0.0 D7 14:00.

## Git and contribution

1. Work only on `feature/platform-foundation` (created by M1 from `develop` on Day 1).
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

