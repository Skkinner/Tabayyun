# File ownership

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 1.1.1 | Skeleton documentation — implementation not started |

Enforced with `.github/CODEOWNERS` and branch protection. "PR to M1" means the change is proposed in a PR and only Member 1 merges it. **No file is owned by two people.**

## Ownership matrix (section 15)

| Path | Owner | Others may edit? |
|---|---|---|
| Root: package.json, pnpm-workspace.yaml, docker-compose*.yml, .env.example, deploy/** | m1 | PR to M1 |
| .github/** (CODEOWNERS, CI, PR template) | m1 | No |
| apps/web config: next.config.ts, tsconfig.json, tailwind.config.ts, components.json | m1 | PR to M1 |
| apps/web/src/app/layout.tsx, page.tsx, dashboard/, settings/, projects/page.tsx, projects/[id]/layout.tsx | m1 | No |
| apps/web/src/app/projects/new/, [id]/interview, problem, feasibility, report | m2 | No |
| apps/web/src/app/projects/[id]/data, quality, cleaning, integration | m3 | No |
| apps/web/src/app/automations/** | m4 | No |
| apps/web/src/components/** (ui, layout, shared) | m1 | PR to M1 |
| apps/web/src/contracts/** | m1 | PR to M1 + affected owners approve (additive only) |
| apps/web/src/lib/**, src/i18n/**, src/messages/platform/**, src/styles/** | m1 | PR to M1 |
| apps/web/src/features/platform/** | m1 | No |
| apps/web/src/features/discovery/** | m2 | No |
| apps/web/src/features/data-intelligence/** | m3 | No |
| apps/web/src/features/watch-me-work/** | m4 | No |
| apps/api/pyproject.toml, uv.lock, app/main.py | m1 | PR to M1 (dependencies added D1) |
| apps/api/app/core/** (config, db, errors, llm, prompts registry, storage, events) | m1 | PR to M1 |
| apps/api/app/schemas/common.py, app/routers/{projects,files,events,approvals}.py | m1 | PR to M1 |
| apps/api/app/modules/discovery/** (router, schemas, agents, ml, rag, prompts, tests) | m2 | No |
| apps/api/app/modules/data/** (router, schemas, rules, services, tests) | m3 | No |
| apps/api/bench/** | m3 | No |
| apps/api/app/modules/wmw/** (router, schemas, agents, services, prompts, tests) | m4 | No |
| sandbox/** (Dockerfile, allow-list) | m4 | PR review by M1 (security) |
| apps/api/data/demo_a/** · data/docs/** · data/demo_b/** | m3 / m2 / m4 | No |
| README.md, docs/** (module docs inside each module) | m1 | PR to M1 |
| Module public APIs: features/*/index.ts and modules/*/public.py | module owner | Read-only import for others |

## Exceptions and clarifications

- `apps/api/bench/**` is M3, except `bench/public/**` (M2, WBS 5.2.7) and `bench/gui/**` (M4, WBS 5.4.5) — sub-folder ownership resolves the overlap.
- `docs/**` is M1, except evaluation/benchmark documents assigned by the WBS to module owners: `eval-discovery.md`, `eval-feasibility.md`, `time-saved.md`, `public-benchmarks.md` (M2); `benchmark.md`, `error-inventory.md` (M3); `eval-wmw.md`, `gui-benchmarks.md` (M4).
- `sandbox/**` is M4 with mandatory M1 security review.
- `apps/api/data/docs/**` is M2; `data/demo_a/**`, `data/real/**` M3; `data/demo_b/**` M4.

## Per-file list

### Member 1 — Fahad — 157 files

| File | WBS |
|---|---|
| `.env.example` | 1.1.2, 1.2.1, 1.2.2, 5.1.1 |
| `.github/CODEOWNERS` | 1.1.2 |
| `.github/pull_request_template.md` | 1.1.2 |
| `.github/workflows/ci.yml` | 1.1.2 |
| `.gitignore` | 1.1.2 |
| `apps/api/app/__init__.py` | 1.1.2 |
| `apps/api/app/core/__init__.py` | 1.2.1 |
| `apps/api/app/core/approvals.py` | 1.2.4 |
| `apps/api/app/core/config.py` | 1.2.1 |
| `apps/api/app/core/db.py` | 1.2.1, 1.2.4 |
| `apps/api/app/core/errors.py` | 1.2.1 |
| `apps/api/app/core/events.py` | 1.1.4, 1.2.4 |
| `apps/api/app/core/llm.py` | 1.2.2 |
| `apps/api/app/core/prompts/__init__.py` | 1.2.2 |
| `apps/api/app/core/prompts/README.md` | 1.2.2 |
| `apps/api/app/core/prompts/registry.py` | 1.2.2 |
| `apps/api/app/core/storage.py` | 1.2.3 |
| `apps/api/app/main.py` | 1.1.2, 1.2.1, 5.1.1 |
| `apps/api/app/modules/__init__.py` | 1.1.2 |
| `apps/api/app/routers/__init__.py` | 1.2.1 |
| `apps/api/app/routers/approvals.py` | 1.2.4 |
| `apps/api/app/routers/events.py` | 1.2.4 |
| `apps/api/app/routers/files.py` | 1.2.3 |
| `apps/api/app/routers/projects.py` | 1.2.1 |
| `apps/api/app/schemas/__init__.py` | 1.1.3 |
| `apps/api/app/schemas/common.py` | 1.1.3 |
| `apps/api/Dockerfile` | 1.1.2, 5.5.1 |
| `apps/api/Dockerfile.worker` | 1.1.2 |
| `apps/api/pyproject.toml` | 1.1.2 |
| `apps/api/README.md` | 1.1.2, 5.5.2 |
| `apps/api/tests/__init__.py` | 1.1.2 |
| `apps/api/tests/core/__init__.py` | 1.1.2 |
| `apps/api/tests/core/conftest.py` | 1.2.1 |
| `apps/api/tests/core/test_approvals.py` | 1.2.4 |
| `apps/api/tests/core/test_contracts_fixtures.py` | 1.1.3 |
| `apps/api/tests/core/test_errors.py` | 1.2.1 |
| `apps/api/tests/core/test_events_sse.py` | 1.2.4 |
| `apps/api/tests/core/test_llm_gateway.py` | 1.2.2 |
| `apps/api/tests/core/test_projects.py` | 1.2.1 |
| `apps/api/tests/core/test_storage.py` | 1.2.3 |
| `apps/api/uv.lock.README.md` | 1.1.2 |
| `apps/web/components.json` | 1.1.2 |
| `apps/web/e2e/smoke.spec.ts` | 5.1.2 |
| `apps/web/eslint.config.mjs` | 1.1.2 |
| `apps/web/next.config.ts` | 1.1.2 |
| `apps/web/package.json` | 1.1.2 |
| `apps/web/README.md` | 1.1.2, 5.5.2 |
| `apps/web/src/app/dashboard/page.tsx` | 1.3.4 |
| `apps/web/src/app/layout.tsx` | 1.1.4, 1.3.1, 5.1.1 |
| `apps/web/src/app/page.tsx` | 1.3.7, 1.3.8 |
| `apps/web/src/app/projects/[id]/layout.tsx` | 1.1.4, 1.3.1 |
| `apps/web/src/app/projects/page.tsx` | 1.3.4 |
| `apps/web/src/app/settings/page.tsx` | 1.3.6 |
| `apps/web/src/components/layout/AppShell.tsx` | 1.3.1 |
| `apps/web/src/components/layout/Breadcrumbs.tsx` | 1.3.1 |
| `apps/web/src/components/layout/Header.tsx` | 1.3.1 |
| `apps/web/src/components/layout/LanguageSwitch.tsx` | 1.1.4, 1.3.1 |
| `apps/web/src/components/layout/ModuleShell.tsx` | 1.1.4 |
| `apps/web/src/components/layout/Sidebar.tsx` | 1.3.1 |
| `apps/web/src/components/layout/ThemeSwitch.tsx` | 1.3.1, 1.3.6 |
| `apps/web/src/components/shared/AgentActivityDrawer.tsx` | 1.3.5 |
| `apps/web/src/components/shared/AgentEventItem.tsx` | 1.3.5 |
| `apps/web/src/components/shared/AiBadge.tsx` | 1.3.2 |
| `apps/web/src/components/shared/ConfirmDialog.tsx` | 1.3.2 |
| `apps/web/src/components/shared/DataTable.tsx` | 1.3.2 |
| `apps/web/src/components/shared/EmptyState.tsx` | 1.3.2 |
| `apps/web/src/components/shared/ErrorState.tsx` | 1.3.2, 1.3.3 |
| `apps/web/src/components/shared/FileDropzone.tsx` | 1.3.2 |
| `apps/web/src/components/shared/HumanApprovalPanel.tsx` | 1.3.2, 1.2.4 |
| `apps/web/src/components/shared/MetricCard.tsx` | 1.3.2 |
| `apps/web/src/components/shared/ProgressBar.tsx` | 1.3.2 |
| `apps/web/src/components/shared/SimulatedBanner.tsx` | 1.3.2 |
| `apps/web/src/components/shared/Skeleton.tsx` | 1.3.2 |
| `apps/web/src/components/shared/StatusBadge.tsx` | 1.3.2 |
| `apps/web/src/components/shared/Stepper.tsx` | 1.3.2 |
| `apps/web/src/components/ui/badge.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/button.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/dialog.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/input.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/select.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/sheet.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/sonner.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/tabs.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/components/ui/textarea.tsx` | 1.1.2, 1.3.2 |
| `apps/web/src/contracts/agents.ts` | 1.1.3 |
| `apps/web/src/contracts/common.ts` | 1.1.3 |
| `apps/web/src/contracts/data.ts` | 1.1.3 |
| `apps/web/src/contracts/discovery.ts` | 1.1.3 |
| `apps/web/src/contracts/feasibility.ts` | 1.1.3 |
| `apps/web/src/contracts/index.ts` | 1.1.3 |
| `apps/web/src/contracts/project.ts` | 1.1.3 |
| `apps/web/src/contracts/watch-me-work.ts` | 1.1.3 |
| `apps/web/src/features/platform/components/dashboard/DashboardMetrics.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/dashboard/PendingReviews.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/dashboard/ProjectList.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/dashboard/RecentActivity.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/dashboard/WorkflowsTile.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/landing/FeatureBlocks.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/landing/Footer.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/landing/Hero.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/landing/HowItWorks.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/landing/LandingCta.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/landing/Navbar.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/landing/ProductPreview.tsx` | 1.3.8 |
| `apps/web/src/features/platform/components/landing/SaudiDataSection.tsx` | 1.3.7 |
| `apps/web/src/features/platform/components/projects/ProjectCard.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/projects/ProjectsTable.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/projects/ProjectsToolbar.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/projects/RowActions.tsx` | 1.3.4 |
| `apps/web/src/features/platform/components/settings/ResetLocalData.tsx` | 1.3.6 |
| `apps/web/src/features/platform/components/settings/ThemeSelect.tsx` | 1.3.6 |
| `apps/web/src/features/platform/hooks/useModuleSummaries.ts` | 1.3.4 |
| `apps/web/src/features/platform/hooks/usePendingApprovals.ts` | 1.3.4 |
| `apps/web/src/features/platform/hooks/useProjects.ts` | 1.3.4 |
| `apps/web/src/features/platform/index.ts` | 1.3.4 |
| `apps/web/src/features/platform/messages/ar.json` | 1.1.4 |
| `apps/web/src/features/platform/messages/en.json` | 1.1.4 |
| `apps/web/src/features/platform/messages/README.md` | 1.1.4 |
| `apps/web/src/features/platform/mocks/README.md` | 1.3.4 |
| `apps/web/src/features/platform/navigation.ts` | 5.1.2 |
| `apps/web/src/features/platform/README.md` | 1.3.4, 1.3.7 |
| `apps/web/src/features/platform/services/projects.service.ts` | 1.3.4 |
| `apps/web/src/features/platform/services/summaries.service.ts` | 1.3.4, 5.1.2 |
| `apps/web/src/features/platform/store/preferences.store.ts` | 1.3.6 |
| `apps/web/src/features/platform/tests/api-client.test.ts` | 1.3.3 |
| `apps/web/src/features/platform/tests/dashboard.test.tsx` | 1.3.4 |
| `apps/web/src/features/platform/tests/drawer.test.tsx` | 1.3.5 |
| `apps/web/src/features/platform/tests/landing.test.tsx` | 1.3.7 |
| `apps/web/src/features/platform/tests/projects.test.tsx` | 1.3.4 |
| `apps/web/src/features/platform/tests/shared-components.test.tsx` | 1.3.2 |
| `apps/web/src/features/platform/tests/shell.test.tsx` | 1.3.1, 1.1.4 |
| `apps/web/src/i18n/config.ts` | 1.1.4 |
| `apps/web/src/i18n/request.ts` | 1.1.4 |
| `apps/web/src/lib/agent-events.ts` | 1.1.4 |
| `apps/web/src/lib/api.ts` | 1.3.3 |
| `apps/web/src/lib/format.ts` | 1.1.4 |
| `apps/web/src/lib/project-repository.ts` | 1.1.3, 1.3.4 |
| `apps/web/src/lib/sse.ts` | 1.3.3, 1.3.5 |
| `apps/web/src/messages/platform/ar.json` | 1.1.4 |
| `apps/web/src/messages/platform/en.json` | 1.1.4 |
| `apps/web/src/messages/platform/README.md` | 1.1.4 |
| `apps/web/src/styles/fonts.ts` | 1.1.4 |
| `apps/web/src/styles/globals.css` | 1.1.4 |
| `apps/web/src/styles/tokens.css` | 1.1.4 |
| `apps/web/tailwind.config.ts` | 1.1.2, 1.1.4 |
| `apps/web/tsconfig.json` | 1.1.2 |
| `apps/web/vitest.config.ts` | 1.1.2 |
| `deploy/Caddyfile` | 5.5.1 |
| `deploy/README.md` | 5.5.1 |
| `docker-compose.prod.yml` | 5.5.1 |
| `docker-compose.yml` | 1.1.2, 1.2.1, 4.6.1 |
| `docs/architecture.md` | 5.5.2 |
| `docs/project-structure.md` | 1.1.2 |
| `package.json` | 1.1.2 |
| `pnpm-lock.README.md` | 1.1.2 |
| `pnpm-workspace.yaml` | 1.1.2 |
| `README.md` | 5.5.2 |

### Member 2 — AI Discovery & Feasibility — 98 files

| File | WBS |
|---|---|
| `apps/api/app/modules/discovery/__init__.py` | 2.1.2 |
| `apps/api/app/modules/discovery/agents/__init__.py` | 2.3.1 |
| `apps/api/app/modules/discovery/agents/interview.py` | 2.3.1 |
| `apps/api/app/modules/discovery/agents/report.py` | 2.6.1 |
| `apps/api/app/modules/discovery/fixtures/README.md` | 2.1.1 |
| `apps/api/app/modules/discovery/ml/__init__.py` | 2.5.2 |
| `apps/api/app/modules/discovery/ml/automl.py` | 2.5.2 |
| `apps/api/app/modules/discovery/ml/baselines.py` | 2.5.2 |
| `apps/api/app/modules/discovery/ml/evaluation.py` | 2.5.2, 2.5.4 |
| `apps/api/app/modules/discovery/ml/features.py` | 2.5.2 |
| `apps/api/app/modules/discovery/ml/split.py` | 2.5.2 |
| `apps/api/app/modules/discovery/ml/timeseries.py` | 2.5.4 |
| `apps/api/app/modules/discovery/prompts/feasibility.v1.md` | 2.5.1 |
| `apps/api/app/modules/discovery/prompts/interview.v1.md` | 2.3.1 |
| `apps/api/app/modules/discovery/prompts/judge.v1.md` | 5.2.2 |
| `apps/api/app/modules/discovery/prompts/report.v1.md` | 2.6.1 |
| `apps/api/app/modules/discovery/public.py` | 5.2.3 |
| `apps/api/app/modules/discovery/rag/__init__.py` | 2.6.0 |
| `apps/api/app/modules/discovery/rag/chunking.py` | 2.6.0 |
| `apps/api/app/modules/discovery/rag/embeddings.py` | 2.6.0 |
| `apps/api/app/modules/discovery/rag/index.py` | 2.6.0 |
| `apps/api/app/modules/discovery/rag/ingest.py` | 2.6.0 |
| `apps/api/app/modules/discovery/rag/README.md` | 2.6.0 |
| `apps/api/app/modules/discovery/rag/retrieve.py` | 2.6.0 |
| `apps/api/app/modules/discovery/README.md` | 5.2.4 |
| `apps/api/app/modules/discovery/router.py` | 2.1.2, 2.3.1, 2.4.1, 2.5.1, 2.6.1 |
| `apps/api/app/modules/discovery/schemas.py` | 2.1.2 |
| `apps/api/app/modules/discovery/services/__init__.py` | 2.4.1 |
| `apps/api/app/modules/discovery/services/feasibility.py` | 2.5.1 |
| `apps/api/app/modules/discovery/services/problem.py` | 2.4.1 |
| `apps/api/app/modules/discovery/stubs.py` | 2.1.1 |
| `apps/api/app/modules/discovery/tests/__init__.py` | 5.2.2 |
| `apps/api/app/modules/discovery/tests/eval_feasibility/README.md` | 5.2.5 |
| `apps/api/app/modules/discovery/tests/eval_interview/README.md` | 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_baselines.py` | 2.5.2, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_feasibility.py` | 2.5.1, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_interview.py` | 2.3.1, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_problem.py` | 2.4.1, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_rag.py` | 2.6.0, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_report_grounding.py` | 2.6.1, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_router.py` | 2.1.2, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_schemas.py` | 2.1.2, 5.2.2 |
| `apps/api/app/modules/discovery/tests/test_timeseries.py` | 2.5.4, 5.2.2 |
| `apps/api/bench/public/README.md` | 5.2.7 |
| `apps/api/bench/public/run_public.py` | 5.2.7 |
| `apps/api/data/docs/README.md` | 2.6.0 |
| `apps/web/src/app/projects/[id]/feasibility/page.tsx` | 2.1.2, 2.5.3, 5.2.1 |
| `apps/web/src/app/projects/[id]/interview/page.tsx` | 2.1.2, 2.3.2, 5.2.1 |
| `apps/web/src/app/projects/[id]/problem/page.tsx` | 2.1.2, 2.4.1, 5.2.1 |
| `apps/web/src/app/projects/[id]/report/page.tsx` | 2.1.2, 2.6.2, 5.2.1 |
| `apps/web/src/app/projects/new/page.tsx` | 2.1.2, 2.2.1, 5.2.1 |
| `apps/web/src/features/discovery/components/feasibility/DecisionCard.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/components/feasibility/MetricsTable.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/components/feasibility/ModelComparisonChart.tsx` | 2.5.3, 2.5.4 |
| `apps/web/src/features/discovery/components/feasibility/NextSteps.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/components/feasibility/ReadinessChecklist.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/components/feasibility/RuleAlternativeCard.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/components/feasibility/ScenarioSwitch.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/components/interview/ChatPanel.tsx` | 2.3.2 |
| `apps/web/src/features/discovery/components/interview/InterviewProgress.tsx` | 2.3.2 |
| `apps/web/src/features/discovery/components/interview/LiveProblemPanel.tsx` | 2.3.2 |
| `apps/web/src/features/discovery/components/interview/MissingInfoList.tsx` | 2.3.2 |
| `apps/web/src/features/discovery/components/interview/SuggestedAnswers.tsx` | 2.3.2 |
| `apps/web/src/features/discovery/components/new-project/DemoPrefillButton.tsx` | 2.2.1 |
| `apps/web/src/features/discovery/components/new-project/NewProjectForm.tsx` | 2.2.1 |
| `apps/web/src/features/discovery/components/problem/EditableField.tsx` | 2.4.1 |
| `apps/web/src/features/discovery/components/problem/ListEditor.tsx` | 2.4.1 |
| `apps/web/src/features/discovery/components/problem/ProblemApprovalGate.tsx` | 2.4.1 |
| `apps/web/src/features/discovery/components/problem/ProblemStatementEditor.tsx` | 2.4.1 |
| `apps/web/src/features/discovery/components/problem/VersionBadge.tsx` | 2.4.1 |
| `apps/web/src/features/discovery/components/report/EvidenceRef.tsx` | 2.6.2 |
| `apps/web/src/features/discovery/components/report/report-print.css` | 2.6.2 |
| `apps/web/src/features/discovery/components/report/ReportApproveBar.tsx` | 2.6.2 |
| `apps/web/src/features/discovery/components/report/ReportContents.tsx` | 2.6.2 |
| `apps/web/src/features/discovery/components/report/ReportExportButton.tsx` | 2.6.2 |
| `apps/web/src/features/discovery/components/report/ReportLangToggle.tsx` | 2.6.2 |
| `apps/web/src/features/discovery/components/report/ReportSection.tsx` | 2.6.2 |
| `apps/web/src/features/discovery/hooks/useFeasibility.ts` | 2.5.3 |
| `apps/web/src/features/discovery/hooks/useInterview.ts` | 2.3.2 |
| `apps/web/src/features/discovery/hooks/useProblemStatement.ts` | 2.4.1 |
| `apps/web/src/features/discovery/hooks/useReport.ts` | 2.6.2 |
| `apps/web/src/features/discovery/index.ts` | 2.1.2 |
| `apps/web/src/features/discovery/messages/ar.json` | 5.2.1 |
| `apps/web/src/features/discovery/messages/en.json` | 5.2.1 |
| `apps/web/src/features/discovery/messages/README.md` | 5.2.1 |
| `apps/web/src/features/discovery/mocks/README.md` | 2.1.1 |
| `apps/web/src/features/discovery/README.md` | 2.1.2, 5.2.4 |
| `apps/web/src/features/discovery/services/discovery.api.ts` | 2.1.1, 2.3.2 |
| `apps/web/src/features/discovery/services/discovery.mock.ts` | 2.1.1 |
| `apps/web/src/features/discovery/services/discovery.service.ts` | 2.1.1 |
| `apps/web/src/features/discovery/store/interview.store.ts` | 2.3.2 |
| `apps/web/src/features/discovery/tests/discovery-services.test.ts` | 2.1.1 |
| `apps/web/src/features/discovery/tests/discovery-states.test.tsx` | 5.2.1 |
| `apps/web/src/features/discovery/tests/feasibility.test.tsx` | 2.5.3 |
| `apps/web/src/features/discovery/tests/interview.test.tsx` | 2.3.2 |
| `apps/web/src/features/discovery/tests/new-project.test.tsx` | 2.2.1 |
| `apps/web/src/features/discovery/tests/problem.test.tsx` | 2.4.1 |
| `apps/web/src/features/discovery/tests/report.test.tsx` | 2.6.2 |

### Member 3 — Data Intelligence — 116 files

| File | WBS |
|---|---|
| `apps/api/app/modules/data/__init__.py` | 3.1.2 |
| `apps/api/app/modules/data/fixtures/README.md` | 3.1.1 |
| `apps/api/app/modules/data/public.py` | 5.3.2 |
| `apps/api/app/modules/data/README.md` | 5.3.3 |
| `apps/api/app/modules/data/router.py` | 3.1.2, 3.2.2, 3.4.1, 3.5.1, 3.6.1 |
| `apps/api/app/modules/data/rules/__init__.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/aggregate_rows.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/arabic_normalization.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/digits.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/duplicates.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/fiscal_periods.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/hijri.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/hospitals.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/missing_values.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/pii.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/README.md` | 3.2.1 |
| `apps/api/app/modules/data/rules/reference/README.md` | 3.2.1, 3.1.3 |
| `apps/api/app/modules/data/rules/regions.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/registry.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/saudi_recognizers.py` | 3.2.1 |
| `apps/api/app/modules/data/rules/types.py` | 3.2.1 |
| `apps/api/app/modules/data/schemas.py` | 3.1.2 |
| `apps/api/app/modules/data/services/__init__.py` | 3.2.2 |
| `apps/api/app/modules/data/services/cleaning_script.py` | 3.4.1 |
| `apps/api/app/modules/data/services/cleaning.py` | 3.4.1 |
| `apps/api/app/modules/data/services/datasets.py` | 3.3.1 |
| `apps/api/app/modules/data/services/matching.py` | 3.5.1 |
| `apps/api/app/modules/data/services/ocr.py` | 3.7.1 |
| `apps/api/app/modules/data/services/pdf_tables.py` | 3.7.1 |
| `apps/api/app/modules/data/services/profiling.py` | 3.2.2 |
| `apps/api/app/modules/data/services/quality_score.py` | 3.2.2 |
| `apps/api/app/modules/data/services/summary.py` | 5.3.2 |
| `apps/api/app/modules/data/stubs.py` | 3.1.1 |
| `apps/api/app/modules/data/tests/__init__.py` | 5.3.1 |
| `apps/api/app/modules/data/tests/test_cleaning_script_repro.py` | 3.4.1 |
| `apps/api/app/modules/data/tests/test_cleaning.py` | 3.4.1 |
| `apps/api/app/modules/data/tests/test_matching.py` | 3.5.1 |
| `apps/api/app/modules/data/tests/test_pdf_ocr.py` | 3.7.1 |
| `apps/api/app/modules/data/tests/test_profiling.py` | 3.2.2 |
| `apps/api/app/modules/data/tests/test_router.py` | 3.1.2 |
| `apps/api/app/modules/data/tests/test_rules_aggregate_missing.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_rules_arabic.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_rules_digits.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_rules_fiscal_periods.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_rules_hijri.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_rules_pii.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_rules_regions.py` | 3.2.1 |
| `apps/api/app/modules/data/tests/test_schemas.py` | 3.1.2 |
| `apps/api/bench/__init__.py` | 3.6.1 |
| `apps/api/bench/baselines/__init__.py` | 3.6.1 |
| `apps/api/bench/baselines/no_rules.py` | 3.6.1 |
| `apps/api/bench/baselines/raha.py` | 3.6.2 |
| `apps/api/bench/baselines/ydata_alerts.py` | 3.6.1 |
| `apps/api/bench/cli.py` | 3.6.1 |
| `apps/api/bench/datasets/README.md` | 3.6.1 |
| `apps/api/bench/inject_errors.py` | 3.6.1 |
| `apps/api/bench/README.md` | 3.6.1 |
| `apps/api/bench/results/README.md` | 3.6.1 |
| `apps/api/bench/scoring.py` | 3.6.1 |
| `apps/api/data/demo_a/README.md` | 3.1.1 |
| `apps/api/data/real/README.md` | 3.1.3 |
| `apps/web/src/app/projects/[id]/cleaning/page.tsx` | 3.1.2, 3.4.2, 5.3.1 |
| `apps/web/src/app/projects/[id]/data/page.tsx` | 3.1.2, 3.3.1, 5.3.1 |
| `apps/web/src/app/projects/[id]/integration/page.tsx` | 3.1.2, 3.5.2, 5.3.1 |
| `apps/web/src/app/projects/[id]/quality/page.tsx` | 3.1.2, 3.3.2, 5.3.1 |
| `apps/web/src/features/data-intelligence/components/cleaning/AmbiguousDecision.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/BulkApprove.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/ChangeHistory.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/CleanedDownload.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/DatasetTabs.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/DiffTable.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/OperationList.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/QualityDelta.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/cleaning/ScriptViewer.tsx` | 3.4.2 |
| `apps/web/src/features/data-intelligence/components/integration/ColumnMapping.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/integration/MatchReview.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/integration/MergedPreview.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/integration/RelationDiagram.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/integration/SkipIntegration.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/integration/SourcePicker.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/integration/UnmatchedList.tsx` | 3.5.2 |
| `apps/web/src/features/data-intelligence/components/quality/BenchmarkResultsTable.tsx` | 3.6.1 |
| `apps/web/src/features/data-intelligence/components/quality/DimensionBars.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/DistributionChart.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/IssueTable.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/KpiRow.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/MissingChart.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/QualityScore.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/SeverityFilter.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/quality/StatsTable.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/components/sources/FileCard.tsx` | 3.3.1 |
| `apps/web/src/features/data-intelligence/components/sources/FilePreview.tsx` | 3.3.1 |
| `apps/web/src/features/data-intelligence/components/sources/OcrStatus.tsx` | 3.3.1, 3.7.1 |
| `apps/web/src/features/data-intelligence/components/sources/PiiBadge.tsx` | 3.3.1 |
| `apps/web/src/features/data-intelligence/components/sources/SchemaTable.tsx` | 3.3.1 |
| `apps/web/src/features/data-intelligence/components/sources/UploadProgress.tsx` | 3.3.1 |
| `apps/web/src/features/data-intelligence/components/sources/UploadZone.tsx` | 3.3.1 |
| `apps/web/src/features/data-intelligence/hooks/useCleaning.ts` | 3.4.2 |
| `apps/web/src/features/data-intelligence/hooks/useDatasets.ts` | 3.3.1 |
| `apps/web/src/features/data-intelligence/hooks/useIntegration.ts` | 3.5.2 |
| `apps/web/src/features/data-intelligence/hooks/useQualityReport.ts` | 3.3.2 |
| `apps/web/src/features/data-intelligence/index.ts` | 3.1.2 |
| `apps/web/src/features/data-intelligence/messages/ar.json` | 5.3.1 |
| `apps/web/src/features/data-intelligence/messages/en.json` | 5.3.1 |
| `apps/web/src/features/data-intelligence/messages/README.md` | 5.3.1 |
| `apps/web/src/features/data-intelligence/mocks/README.md` | 3.1.1 |
| `apps/web/src/features/data-intelligence/README.md` | 3.1.2, 5.3.3 |
| `apps/web/src/features/data-intelligence/services/data.api.ts` | 3.3.1 |
| `apps/web/src/features/data-intelligence/services/data.mock.ts` | 3.1.1 |
| `apps/web/src/features/data-intelligence/services/data.service.ts` | 3.1.1 |
| `apps/web/src/features/data-intelligence/store/cleaning.store.ts` | 3.4.2 |
| `apps/web/src/features/data-intelligence/tests/cleaning.test.tsx` | 3.4.2, 5.3.1 |
| `apps/web/src/features/data-intelligence/tests/data-services.test.ts` | 3.1.1 |
| `apps/web/src/features/data-intelligence/tests/integration.test.tsx` | 3.5.2, 5.3.1 |
| `apps/web/src/features/data-intelligence/tests/quality.test.tsx` | 3.3.2 |
| `apps/web/src/features/data-intelligence/tests/sources.test.tsx` | 3.3.1 |

### Member 4 — Watch Me Work — 127 files

| File | WBS |
|---|---|
| `apps/api/app/modules/wmw/__init__.py` | 4.1.2 |
| `apps/api/app/modules/wmw/agents/__init__.py` | 4.4.1 |
| `apps/api/app/modules/wmw/agents/analysis.py` | 4.4.1, 4.4.2, 4.4.4 |
| `apps/api/app/modules/wmw/agents/desktopgen.py` | 4.6.5 |
| `apps/api/app/modules/wmw/agents/scriptgen.py` | 4.6.1 |
| `apps/api/app/modules/wmw/agents/webgen.py` | 4.6.3 |
| `apps/api/app/modules/wmw/fixtures/README.md` | 4.1.1 |
| `apps/api/app/modules/wmw/prompts/analysis.v1.md` | 4.4.1 |
| `apps/api/app/modules/wmw/prompts/desktopgen.v1.md` | 4.6.5 |
| `apps/api/app/modules/wmw/prompts/opportunities.v1.md` | 4.5.1 |
| `apps/api/app/modules/wmw/prompts/scriptgen_repair.v1.md` | 4.6.1 |
| `apps/api/app/modules/wmw/prompts/scriptgen.v1.md` | 4.6.1 |
| `apps/api/app/modules/wmw/prompts/vision.v1.md` | 4.4.1, 4.4.4 |
| `apps/api/app/modules/wmw/prompts/webgen.v1.md` | 4.6.3 |
| `apps/api/app/modules/wmw/public.py` | 5.4.3 |
| `apps/api/app/modules/wmw/README.md` | 5.4.4 |
| `apps/api/app/modules/wmw/router.py` | 4.1.2, 4.2.1, 4.3.2, 4.4.1, 4.5.1, 4.6.1 |
| `apps/api/app/modules/wmw/schemas.py` | 4.1.2 |
| `apps/api/app/modules/wmw/services/__init__.py` | 4.2.1 |
| `apps/api/app/modules/wmw/services/compare.py` | 4.6.1 |
| `apps/api/app/modules/wmw/services/inputs.py` | 4.3.2 |
| `apps/api/app/modules/wmw/services/opportunities.py` | 4.5.1 |
| `apps/api/app/modules/wmw/services/repetition.py` | 4.4.2 |
| `apps/api/app/modules/wmw/services/sandbox_e2b.py` | 4.6.4 |
| `apps/api/app/modules/wmw/services/sandbox.py` | 4.6.1 |
| `apps/api/app/modules/wmw/services/static_checks.py` | 4.6.1 |
| `apps/api/app/modules/wmw/services/video.py` | 4.4.2 |
| `apps/api/app/modules/wmw/services/workflows.py` | 4.2.1 |
| `apps/api/app/modules/wmw/stubs.py` | 4.1.1 |
| `apps/api/app/modules/wmw/tests/__init__.py` | 5.4.2 |
| `apps/api/app/modules/wmw/tests/eval/README.md` | 5.4.2 |
| `apps/api/app/modules/wmw/tests/test_analysis_combos.py` | 4.4.1, 5.4.2 |
| `apps/api/app/modules/wmw/tests/test_inputs.py` | 4.3.2 |
| `apps/api/app/modules/wmw/tests/test_opportunities.py` | 4.5.1 |
| `apps/api/app/modules/wmw/tests/test_repetition.py` | 4.4.2 |
| `apps/api/app/modules/wmw/tests/test_router.py` | 4.1.2 |
| `apps/api/app/modules/wmw/tests/test_sandbox_run.py` | 4.6.1 |
| `apps/api/app/modules/wmw/tests/test_sandbox_security.py` | 4.6.1, 5.4.2 |
| `apps/api/app/modules/wmw/tests/test_schemas.py` | 4.1.2 |
| `apps/api/app/modules/wmw/tests/test_static_checks.py` | 4.6.1 |
| `apps/api/app/modules/wmw/tests/test_ui_detector.py` | 4.4.4 |
| `apps/api/app/modules/wmw/tests/test_video.py` | 4.4.2 |
| `apps/api/app/modules/wmw/tests/test_webgen.py` | 4.6.3 |
| `apps/api/app/modules/wmw/tests/test_workflows.py` | 4.2.1 |
| `apps/api/app/modules/wmw/vision/__init__.py` | 4.4.4 |
| `apps/api/app/modules/wmw/vision/image_prep.py` | 4.4.1, 4.3.2 |
| `apps/api/app/modules/wmw/vision/ui_detector.py` | 4.4.4 |
| `apps/api/bench/gui/README.md` | 5.4.5 |
| `apps/api/bench/gui/run_gui.py` | 5.4.5 |
| `apps/api/data/demo_b/README.md` | 4.1.1 |
| `apps/web/src/app/automations/[id]/analysis/page.tsx` | 4.1.2, 4.4.3, 5.4.1 |
| `apps/web/src/app/automations/[id]/input/page.tsx` | 4.1.2, 4.3.1, 5.4.1 |
| `apps/web/src/app/automations/[id]/opportunities/page.tsx` | 4.1.2, 4.5.1, 5.4.1 |
| `apps/web/src/app/automations/[id]/results/page.tsx` | 4.1.2, 4.6.2, 5.4.1 |
| `apps/web/src/app/automations/[id]/test/page.tsx` | 4.1.2, 4.6.2, 5.4.1 |
| `apps/web/src/app/automations/new/page.tsx` | 4.1.2, 4.2.1, 5.4.1 |
| `apps/web/src/app/automations/page.tsx` | 4.1.2, 4.2.1, 5.4.1 |
| `apps/web/src/features/watch-me-work/components/analysis/ClarificationQuestions.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/analysis/ConflictWarning.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/analysis/EvidencePanel.tsx` | 4.4.3, 4.4.4 |
| `apps/web/src/features/watch-me-work/components/analysis/KeyframeStrip.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/analysis/ScreenshotSequence.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/analysis/VideoPlayer.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/analysis/VideoTimeline.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/analysis/WorkflowEditor.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/components/input/AnnotationLayer.tsx` | 4.8.1 |
| `apps/web/src/features/watch-me-work/components/input/InputSummary.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/ModeSelector.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/PrivacyNotice.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/ScreenshotGallery.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/ScreenshotUploader.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/SupportingFiles.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/TextDescriptionInput.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/input/VideoInput.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/components/lab/CodeViewer.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/lab/ComparisonTable.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/lab/InputFilePicker.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/lab/LibraryList.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/lab/LogConsole.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/lab/RunButton.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/lab/SandboxBanner.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/new/DemoPrefill.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/components/new/NewWorkflowForm.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/components/new/TagInput.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/components/opportunities/OpportunityCard.tsx` | 4.5.1 |
| `apps/web/src/features/watch-me-work/components/opportunities/RiskList.tsx` | 4.5.1 |
| `apps/web/src/features/watch-me-work/components/opportunities/SavingsCalculator.tsx` | 4.5.1 |
| `apps/web/src/features/watch-me-work/components/opportunities/SavingsChart.tsx` | 4.5.1 |
| `apps/web/src/features/watch-me-work/components/opportunities/TechList.tsx` | 4.5.1 |
| `apps/web/src/features/watch-me-work/components/results/ApprovalHistory.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/results/BeforeAfterWorkflow.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/results/Downloads.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/results/DurationCompare.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/results/ResultsSummary.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/results/SavingsCompare.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/results/ValidationTable.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/components/workspace/SavingsChip.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/components/workspace/StatusFilter.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/components/workspace/WorkflowTable.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/components/workspace/WorkspaceKpis.tsx` | 4.2.1 |
| `apps/web/src/features/watch-me-work/hooks/useAutomationLab.ts` | 4.6.2 |
| `apps/web/src/features/watch-me-work/hooks/useOpportunities.ts` | 4.5.1 |
| `apps/web/src/features/watch-me-work/hooks/useWorkflowAnalysis.ts` | 4.4.3 |
| `apps/web/src/features/watch-me-work/hooks/useWorkflowInput.ts` | 4.3.1 |
| `apps/web/src/features/watch-me-work/hooks/useWorkflows.ts` | 4.2.1 |
| `apps/web/src/features/watch-me-work/index.ts` | 4.1.2 |
| `apps/web/src/features/watch-me-work/messages/ar.json` | 5.4.1 |
| `apps/web/src/features/watch-me-work/messages/en.json` | 5.4.1 |
| `apps/web/src/features/watch-me-work/messages/README.md` | 5.4.1 |
| `apps/web/src/features/watch-me-work/mocks/README.md` | 4.1.1 |
| `apps/web/src/features/watch-me-work/README.md` | 4.1.2, 5.4.4 |
| `apps/web/src/features/watch-me-work/services/savings.ts` | 4.5.1 |
| `apps/web/src/features/watch-me-work/services/wmw.api.ts` | 4.2.1 |
| `apps/web/src/features/watch-me-work/services/wmw.mock.ts` | 4.1.1 |
| `apps/web/src/features/watch-me-work/services/wmw.service.ts` | 4.1.1 |
| `apps/web/src/features/watch-me-work/store/input-studio.store.ts` | 4.3.1 |
| `apps/web/src/features/watch-me-work/tests/analysis.test.tsx` | 4.4.3 |
| `apps/web/src/features/watch-me-work/tests/input-combos.test.tsx` | 4.3.1 |
| `apps/web/src/features/watch-me-work/tests/lab.test.tsx` | 4.6.2 |
| `apps/web/src/features/watch-me-work/tests/savings.test.ts` | 4.5.1 |
| `apps/web/src/features/watch-me-work/tests/wmw-states.test.tsx` | 5.4.1 |
| `apps/web/src/features/watch-me-work/tests/workspace.test.tsx` | 4.2.1 |
| `sandbox/allowlist.txt` | 4.6.1 |
| `sandbox/Dockerfile` | 4.6.1 |
| `sandbox/README.md` | 4.6.1, 4.6.3 |
| `sandbox/web/demo-form/README.md` | 4.6.3 |
| `sandbox/web/README.md` | 4.6.3 |

