# Project structure

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 1.1.2 | Skeleton documentation — implementation not started |

Generated from the skeleton. `[M1]`…`[M4]` marks the owner of each file. Follows section 14 of the plan, expanded to every file required by the WBS.

```
talia/
├── .github/
│   ├── workflows/
│   │   └── ci.yml  [M1]
│   ├── CODEOWNERS  [M1]
│   └── pull_request_template.md  [M1]
├── apps/
│   ├── api/
│   │   ├── app/
│   │   │   ├── core/
│   │   │   │   ├── prompts/
│   │   │   │   │   ├── __init__.py  [M1]
│   │   │   │   │   ├── README.md  [M1]
│   │   │   │   │   └── registry.py  [M1]
│   │   │   │   ├── __init__.py  [M1]
│   │   │   │   ├── approvals.py  [M1]
│   │   │   │   ├── config.py  [M1]
│   │   │   │   ├── db.py  [M1]
│   │   │   │   ├── errors.py  [M1]
│   │   │   │   ├── events.py  [M1]
│   │   │   │   ├── llm.py  [M1]
│   │   │   │   └── storage.py  [M1]
│   │   │   ├── modules/
│   │   │   │   ├── data/
│   │   │   │   │   ├── fixtures/
│   │   │   │   │   │   └── README.md  [M3]
│   │   │   │   │   ├── rules/
│   │   │   │   │   │   ├── reference/
│   │   │   │   │   │   │   └── README.md  [M3]
│   │   │   │   │   │   ├── __init__.py  [M3]
│   │   │   │   │   │   ├── aggregate_rows.py  [M3]
│   │   │   │   │   │   ├── arabic_normalization.py  [M3]
│   │   │   │   │   │   ├── digits.py  [M3]
│   │   │   │   │   │   ├── duplicates.py  [M3]
│   │   │   │   │   │   ├── fiscal_periods.py  [M3]
│   │   │   │   │   │   ├── hijri.py  [M3]
│   │   │   │   │   │   ├── hospitals.py  [M3]
│   │   │   │   │   │   ├── missing_values.py  [M3]
│   │   │   │   │   │   ├── pii.py  [M3]
│   │   │   │   │   │   ├── README.md  [M3]
│   │   │   │   │   │   ├── regions.py  [M3]
│   │   │   │   │   │   ├── registry.py  [M3]
│   │   │   │   │   │   ├── saudi_recognizers.py  [M3]
│   │   │   │   │   │   └── types.py  [M3]
│   │   │   │   │   ├── services/
│   │   │   │   │   │   ├── __init__.py  [M3]
│   │   │   │   │   │   ├── cleaning_script.py  [M3]
│   │   │   │   │   │   ├── cleaning.py  [M3]
│   │   │   │   │   │   ├── datasets.py  [M3]
│   │   │   │   │   │   ├── matching.py  [M3]
│   │   │   │   │   │   ├── ocr.py  [M3]
│   │   │   │   │   │   ├── pdf_tables.py  [M3]
│   │   │   │   │   │   ├── profiling.py  [M3]
│   │   │   │   │   │   ├── quality_score.py  [M3]
│   │   │   │   │   │   └── summary.py  [M3]
│   │   │   │   │   ├── tests/
│   │   │   │   │   │   ├── __init__.py  [M3]
│   │   │   │   │   │   ├── test_cleaning_script_repro.py  [M3]
│   │   │   │   │   │   ├── test_cleaning.py  [M3]
│   │   │   │   │   │   ├── test_matching.py  [M3]
│   │   │   │   │   │   ├── test_pdf_ocr.py  [M3]
│   │   │   │   │   │   ├── test_profiling.py  [M3]
│   │   │   │   │   │   ├── test_router.py  [M3]
│   │   │   │   │   │   ├── test_rules_aggregate_missing.py  [M3]
│   │   │   │   │   │   ├── test_rules_arabic.py  [M3]
│   │   │   │   │   │   ├── test_rules_digits.py  [M3]
│   │   │   │   │   │   ├── test_rules_fiscal_periods.py  [M3]
│   │   │   │   │   │   ├── test_rules_hijri.py  [M3]
│   │   │   │   │   │   ├── test_rules_pii.py  [M3]
│   │   │   │   │   │   ├── test_rules_regions.py  [M3]
│   │   │   │   │   │   └── test_schemas.py  [M3]
│   │   │   │   │   ├── __init__.py  [M3]
│   │   │   │   │   ├── public.py  [M3]
│   │   │   │   │   ├── README.md  [M3]
│   │   │   │   │   ├── router.py  [M3]
│   │   │   │   │   ├── schemas.py  [M3]
│   │   │   │   │   └── stubs.py  [M3]
│   │   │   │   ├── discovery/
│   │   │   │   │   ├── agents/
│   │   │   │   │   │   ├── __init__.py  [M2]
│   │   │   │   │   │   ├── interview.py  [M2]
│   │   │   │   │   │   └── report.py  [M2]
│   │   │   │   │   ├── fixtures/
│   │   │   │   │   │   └── README.md  [M2]
│   │   │   │   │   ├── ml/
│   │   │   │   │   │   ├── __init__.py  [M2]
│   │   │   │   │   │   ├── automl.py  [M2]
│   │   │   │   │   │   ├── baselines.py  [M2]
│   │   │   │   │   │   ├── evaluation.py  [M2]
│   │   │   │   │   │   ├── features.py  [M2]
│   │   │   │   │   │   ├── split.py  [M2]
│   │   │   │   │   │   └── timeseries.py  [M2]
│   │   │   │   │   ├── prompts/
│   │   │   │   │   │   ├── feasibility.v1.md  [M2]
│   │   │   │   │   │   ├── interview.v1.md  [M2]
│   │   │   │   │   │   ├── judge.v1.md  [M2]
│   │   │   │   │   │   └── report.v1.md  [M2]
│   │   │   │   │   ├── rag/
│   │   │   │   │   │   ├── __init__.py  [M2]
│   │   │   │   │   │   ├── chunking.py  [M2]
│   │   │   │   │   │   ├── embeddings.py  [M2]
│   │   │   │   │   │   ├── index.py  [M2]
│   │   │   │   │   │   ├── ingest.py  [M2]
│   │   │   │   │   │   ├── README.md  [M2]
│   │   │   │   │   │   └── retrieve.py  [M2]
│   │   │   │   │   ├── services/
│   │   │   │   │   │   ├── __init__.py  [M2]
│   │   │   │   │   │   ├── feasibility.py  [M2]
│   │   │   │   │   │   └── problem.py  [M2]
│   │   │   │   │   ├── tests/
│   │   │   │   │   │   ├── eval_feasibility/
│   │   │   │   │   │   │   └── README.md  [M2]
│   │   │   │   │   │   ├── eval_interview/
│   │   │   │   │   │   │   └── README.md  [M2]
│   │   │   │   │   │   ├── __init__.py  [M2]
│   │   │   │   │   │   ├── test_baselines.py  [M2]
│   │   │   │   │   │   ├── test_feasibility.py  [M2]
│   │   │   │   │   │   ├── test_interview.py  [M2]
│   │   │   │   │   │   ├── test_problem.py  [M2]
│   │   │   │   │   │   ├── test_rag.py  [M2]
│   │   │   │   │   │   ├── test_report_grounding.py  [M2]
│   │   │   │   │   │   ├── test_router.py  [M2]
│   │   │   │   │   │   ├── test_schemas.py  [M2]
│   │   │   │   │   │   └── test_timeseries.py  [M2]
│   │   │   │   │   ├── __init__.py  [M2]
│   │   │   │   │   ├── public.py  [M2]
│   │   │   │   │   ├── README.md  [M2]
│   │   │   │   │   ├── router.py  [M2]
│   │   │   │   │   ├── schemas.py  [M2]
│   │   │   │   │   └── stubs.py  [M2]
│   │   │   │   ├── wmw/
│   │   │   │   │   ├── agents/
│   │   │   │   │   │   ├── __init__.py  [M4]
│   │   │   │   │   │   ├── analysis.py  [M4]
│   │   │   │   │   │   ├── desktopgen.py  [M4]
│   │   │   │   │   │   ├── scriptgen.py  [M4]
│   │   │   │   │   │   └── webgen.py  [M4]
│   │   │   │   │   ├── fixtures/
│   │   │   │   │   │   └── README.md  [M4]
│   │   │   │   │   ├── prompts/
│   │   │   │   │   │   ├── analysis.v1.md  [M4]
│   │   │   │   │   │   ├── desktopgen.v1.md  [M4]
│   │   │   │   │   │   ├── opportunities.v1.md  [M4]
│   │   │   │   │   │   ├── scriptgen_repair.v1.md  [M4]
│   │   │   │   │   │   ├── scriptgen.v1.md  [M4]
│   │   │   │   │   │   ├── vision.v1.md  [M4]
│   │   │   │   │   │   └── webgen.v1.md  [M4]
│   │   │   │   │   ├── services/
│   │   │   │   │   │   ├── __init__.py  [M4]
│   │   │   │   │   │   ├── compare.py  [M4]
│   │   │   │   │   │   ├── inputs.py  [M4]
│   │   │   │   │   │   ├── opportunities.py  [M4]
│   │   │   │   │   │   ├── repetition.py  [M4]
│   │   │   │   │   │   ├── sandbox_e2b.py  [M4]
│   │   │   │   │   │   ├── sandbox.py  [M4]
│   │   │   │   │   │   ├── static_checks.py  [M4]
│   │   │   │   │   │   ├── video.py  [M4]
│   │   │   │   │   │   └── workflows.py  [M4]
│   │   │   │   │   ├── tests/
│   │   │   │   │   │   ├── eval/
│   │   │   │   │   │   │   └── README.md  [M4]
│   │   │   │   │   │   ├── __init__.py  [M4]
│   │   │   │   │   │   ├── test_analysis_combos.py  [M4]
│   │   │   │   │   │   ├── test_inputs.py  [M4]
│   │   │   │   │   │   ├── test_opportunities.py  [M4]
│   │   │   │   │   │   ├── test_repetition.py  [M4]
│   │   │   │   │   │   ├── test_router.py  [M4]
│   │   │   │   │   │   ├── test_sandbox_run.py  [M4]
│   │   │   │   │   │   ├── test_sandbox_security.py  [M4]
│   │   │   │   │   │   ├── test_schemas.py  [M4]
│   │   │   │   │   │   ├── test_static_checks.py  [M4]
│   │   │   │   │   │   ├── test_ui_detector.py  [M4]
│   │   │   │   │   │   ├── test_video.py  [M4]
│   │   │   │   │   │   ├── test_webgen.py  [M4]
│   │   │   │   │   │   └── test_workflows.py  [M4]
│   │   │   │   │   ├── vision/
│   │   │   │   │   │   ├── __init__.py  [M4]
│   │   │   │   │   │   ├── image_prep.py  [M4]
│   │   │   │   │   │   └── ui_detector.py  [M4]
│   │   │   │   │   ├── __init__.py  [M4]
│   │   │   │   │   ├── public.py  [M4]
│   │   │   │   │   ├── README.md  [M4]
│   │   │   │   │   ├── router.py  [M4]
│   │   │   │   │   ├── schemas.py  [M4]
│   │   │   │   │   └── stubs.py  [M4]
│   │   │   │   └── __init__.py  [M1]
│   │   │   ├── routers/
│   │   │   │   ├── __init__.py  [M1]
│   │   │   │   ├── approvals.py  [M1]
│   │   │   │   ├── events.py  [M1]
│   │   │   │   ├── files.py  [M1]
│   │   │   │   └── projects.py  [M1]
│   │   │   ├── schemas/
│   │   │   │   ├── __init__.py  [M1]
│   │   │   │   └── common.py  [M1]
│   │   │   ├── __init__.py  [M1]
│   │   │   └── main.py  [M1]
│   │   ├── bench/
│   │   │   ├── baselines/
│   │   │   │   ├── __init__.py  [M3]
│   │   │   │   ├── no_rules.py  [M3]
│   │   │   │   ├── raha.py  [M3]
│   │   │   │   └── ydata_alerts.py  [M3]
│   │   │   ├── datasets/
│   │   │   │   └── README.md  [M3]
│   │   │   ├── gui/
│   │   │   │   ├── README.md  [M4]
│   │   │   │   └── run_gui.py  [M4]
│   │   │   ├── public/
│   │   │   │   ├── README.md  [M2]
│   │   │   │   └── run_public.py  [M2]
│   │   │   ├── results/
│   │   │   │   └── README.md  [M3]
│   │   │   ├── __init__.py  [M3]
│   │   │   ├── cli.py  [M3]
│   │   │   ├── inject_errors.py  [M3]
│   │   │   ├── README.md  [M3]
│   │   │   └── scoring.py  [M3]
│   │   ├── data/
│   │   │   ├── demo_a/
│   │   │   │   └── README.md  [M3]
│   │   │   ├── demo_b/
│   │   │   │   └── README.md  [M4]
│   │   │   ├── docs/
│   │   │   │   └── README.md  [M2]
│   │   │   └── real/
│   │   │       └── README.md  [M3]
│   │   ├── tests/
│   │   │   ├── core/
│   │   │   │   ├── __init__.py  [M1]
│   │   │   │   ├── conftest.py  [M1]
│   │   │   │   ├── test_approvals.py  [M1]
│   │   │   │   ├── test_contracts_fixtures.py  [M1]
│   │   │   │   ├── test_errors.py  [M1]
│   │   │   │   ├── test_events_sse.py  [M1]
│   │   │   │   ├── test_llm_gateway.py  [M1]
│   │   │   │   ├── test_projects.py  [M1]
│   │   │   │   └── test_storage.py  [M1]
│   │   │   └── __init__.py  [M1]
│   │   ├── Dockerfile  [M1]
│   │   ├── Dockerfile.worker  [M1]
│   │   ├── pyproject.toml  [M1]
│   │   ├── README.md  [M1]
│   │   └── uv.lock.README.md  [M1]
│   └── web/
│       ├── e2e/
│       │   └── smoke.spec.ts  [M1]
│       ├── src/
│       │   ├── app/
│       │   │   ├── automations/
│       │   │   │   ├── [id]/
│       │   │   │   │   ├── analysis/
│       │   │   │   │   │   └── page.tsx  [M4]
│       │   │   │   │   ├── input/
│       │   │   │   │   │   └── page.tsx  [M4]
│       │   │   │   │   ├── opportunities/
│       │   │   │   │   │   └── page.tsx  [M4]
│       │   │   │   │   ├── results/
│       │   │   │   │   │   └── page.tsx  [M4]
│       │   │   │   │   └── test/
│       │   │   │   │       └── page.tsx  [M4]
│       │   │   │   ├── new/
│       │   │   │   │   └── page.tsx  [M4]
│       │   │   │   └── page.tsx  [M4]
│       │   │   ├── dashboard/
│       │   │   │   └── page.tsx  [M1]
│       │   │   ├── projects/
│       │   │   │   ├── [id]/
│       │   │   │   │   ├── cleaning/
│       │   │   │   │   │   └── page.tsx  [M3]
│       │   │   │   │   ├── data/
│       │   │   │   │   │   └── page.tsx  [M3]
│       │   │   │   │   ├── feasibility/
│       │   │   │   │   │   └── page.tsx  [M2]
│       │   │   │   │   ├── integration/
│       │   │   │   │   │   └── page.tsx  [M3]
│       │   │   │   │   ├── interview/
│       │   │   │   │   │   └── page.tsx  [M2]
│       │   │   │   │   ├── problem/
│       │   │   │   │   │   └── page.tsx  [M2]
│       │   │   │   │   ├── quality/
│       │   │   │   │   │   └── page.tsx  [M3]
│       │   │   │   │   ├── report/
│       │   │   │   │   │   └── page.tsx  [M2]
│       │   │   │   │   └── layout.tsx  [M1]
│       │   │   │   ├── new/
│       │   │   │   │   └── page.tsx  [M2]
│       │   │   │   └── page.tsx  [M1]
│       │   │   ├── settings/
│       │   │   │   └── page.tsx  [M1]
│       │   │   ├── layout.tsx  [M1]
│       │   │   └── page.tsx  [M1]
│       │   ├── components/
│       │   │   ├── layout/
│       │   │   │   ├── AppShell.tsx  [M1]
│       │   │   │   ├── Breadcrumbs.tsx  [M1]
│       │   │   │   ├── Header.tsx  [M1]
│       │   │   │   ├── LanguageSwitch.tsx  [M1]
│       │   │   │   ├── ModuleShell.tsx  [M1]
│       │   │   │   ├── Sidebar.tsx  [M1]
│       │   │   │   └── ThemeSwitch.tsx  [M1]
│       │   │   ├── shared/
│       │   │   │   ├── AgentActivityDrawer.tsx  [M1]
│       │   │   │   ├── AgentEventItem.tsx  [M1]
│       │   │   │   ├── AiBadge.tsx  [M1]
│       │   │   │   ├── ConfirmDialog.tsx  [M1]
│       │   │   │   ├── DataTable.tsx  [M1]
│       │   │   │   ├── EmptyState.tsx  [M1]
│       │   │   │   ├── ErrorState.tsx  [M1]
│       │   │   │   ├── FileDropzone.tsx  [M1]
│       │   │   │   ├── HumanApprovalPanel.tsx  [M1]
│       │   │   │   ├── MetricCard.tsx  [M1]
│       │   │   │   ├── ProgressBar.tsx  [M1]
│       │   │   │   ├── SimulatedBanner.tsx  [M1]
│       │   │   │   ├── Skeleton.tsx  [M1]
│       │   │   │   ├── StatusBadge.tsx  [M1]
│       │   │   │   └── Stepper.tsx  [M1]
│       │   │   └── ui/
│       │   │       ├── badge.tsx  [M1]
│       │   │       ├── button.tsx  [M1]
│       │   │       ├── dialog.tsx  [M1]
│       │   │       ├── input.tsx  [M1]
│       │   │       ├── select.tsx  [M1]
│       │   │       ├── sheet.tsx  [M1]
│       │   │       ├── sonner.tsx  [M1]
│       │   │       ├── tabs.tsx  [M1]
│       │   │       └── textarea.tsx  [M1]
│       │   ├── contracts/
│       │   │   ├── agents.ts  [M1]
│       │   │   ├── common.ts  [M1]
│       │   │   ├── data.ts  [M1]
│       │   │   ├── discovery.ts  [M1]
│       │   │   ├── feasibility.ts  [M1]
│       │   │   ├── index.ts  [M1]
│       │   │   ├── project.ts  [M1]
│       │   │   └── watch-me-work.ts  [M1]
│       │   ├── features/
│       │   │   ├── data-intelligence/
│       │   │   │   ├── components/
│       │   │   │   │   ├── cleaning/
│       │   │   │   │   │   ├── AmbiguousDecision.tsx  [M3]
│       │   │   │   │   │   ├── BulkApprove.tsx  [M3]
│       │   │   │   │   │   ├── ChangeHistory.tsx  [M3]
│       │   │   │   │   │   ├── CleanedDownload.tsx  [M3]
│       │   │   │   │   │   ├── DatasetTabs.tsx  [M3]
│       │   │   │   │   │   ├── DiffTable.tsx  [M3]
│       │   │   │   │   │   ├── OperationList.tsx  [M3]
│       │   │   │   │   │   ├── QualityDelta.tsx  [M3]
│       │   │   │   │   │   └── ScriptViewer.tsx  [M3]
│       │   │   │   │   ├── integration/
│       │   │   │   │   │   ├── ColumnMapping.tsx  [M3]
│       │   │   │   │   │   ├── MatchReview.tsx  [M3]
│       │   │   │   │   │   ├── MergedPreview.tsx  [M3]
│       │   │   │   │   │   ├── RelationDiagram.tsx  [M3]
│       │   │   │   │   │   ├── SkipIntegration.tsx  [M3]
│       │   │   │   │   │   ├── SourcePicker.tsx  [M3]
│       │   │   │   │   │   └── UnmatchedList.tsx  [M3]
│       │   │   │   │   ├── quality/
│       │   │   │   │   │   ├── BenchmarkResultsTable.tsx  [M3]
│       │   │   │   │   │   ├── DimensionBars.tsx  [M3]
│       │   │   │   │   │   ├── DistributionChart.tsx  [M3]
│       │   │   │   │   │   ├── IssueTable.tsx  [M3]
│       │   │   │   │   │   ├── KpiRow.tsx  [M3]
│       │   │   │   │   │   ├── MissingChart.tsx  [M3]
│       │   │   │   │   │   ├── QualityScore.tsx  [M3]
│       │   │   │   │   │   ├── SeverityFilter.tsx  [M3]
│       │   │   │   │   │   └── StatsTable.tsx  [M3]
│       │   │   │   │   └── sources/
│       │   │   │   │       ├── FileCard.tsx  [M3]
│       │   │   │   │       ├── FilePreview.tsx  [M3]
│       │   │   │   │       ├── OcrStatus.tsx  [M3]
│       │   │   │   │       ├── PiiBadge.tsx  [M3]
│       │   │   │   │       ├── SchemaTable.tsx  [M3]
│       │   │   │   │       ├── UploadProgress.tsx  [M3]
│       │   │   │   │       └── UploadZone.tsx  [M3]
│       │   │   │   ├── hooks/
│       │   │   │   │   ├── useCleaning.ts  [M3]
│       │   │   │   │   ├── useDatasets.ts  [M3]
│       │   │   │   │   ├── useIntegration.ts  [M3]
│       │   │   │   │   └── useQualityReport.ts  [M3]
│       │   │   │   ├── messages/
│       │   │   │   │   ├── ar.json  [M3]
│       │   │   │   │   ├── en.json  [M3]
│       │   │   │   │   └── README.md  [M3]
│       │   │   │   ├── mocks/
│       │   │   │   │   └── README.md  [M3]
│       │   │   │   ├── services/
│       │   │   │   │   ├── data.api.ts  [M3]
│       │   │   │   │   ├── data.mock.ts  [M3]
│       │   │   │   │   └── data.service.ts  [M3]
│       │   │   │   ├── store/
│       │   │   │   │   └── cleaning.store.ts  [M3]
│       │   │   │   ├── tests/
│       │   │   │   │   ├── cleaning.test.tsx  [M3]
│       │   │   │   │   ├── data-services.test.ts  [M3]
│       │   │   │   │   ├── integration.test.tsx  [M3]
│       │   │   │   │   ├── quality.test.tsx  [M3]
│       │   │   │   │   └── sources.test.tsx  [M3]
│       │   │   │   ├── index.ts  [M3]
│       │   │   │   └── README.md  [M3]
│       │   │   ├── discovery/
│       │   │   │   ├── components/
│       │   │   │   │   ├── feasibility/
│       │   │   │   │   │   ├── DecisionCard.tsx  [M2]
│       │   │   │   │   │   ├── MetricsTable.tsx  [M2]
│       │   │   │   │   │   ├── ModelComparisonChart.tsx  [M2]
│       │   │   │   │   │   ├── NextSteps.tsx  [M2]
│       │   │   │   │   │   ├── ReadinessChecklist.tsx  [M2]
│       │   │   │   │   │   ├── RuleAlternativeCard.tsx  [M2]
│       │   │   │   │   │   └── ScenarioSwitch.tsx  [M2]
│       │   │   │   │   ├── interview/
│       │   │   │   │   │   ├── ChatPanel.tsx  [M2]
│       │   │   │   │   │   ├── InterviewProgress.tsx  [M2]
│       │   │   │   │   │   ├── LiveProblemPanel.tsx  [M2]
│       │   │   │   │   │   ├── MissingInfoList.tsx  [M2]
│       │   │   │   │   │   └── SuggestedAnswers.tsx  [M2]
│       │   │   │   │   ├── new-project/
│       │   │   │   │   │   ├── DemoPrefillButton.tsx  [M2]
│       │   │   │   │   │   └── NewProjectForm.tsx  [M2]
│       │   │   │   │   ├── problem/
│       │   │   │   │   │   ├── EditableField.tsx  [M2]
│       │   │   │   │   │   ├── ListEditor.tsx  [M2]
│       │   │   │   │   │   ├── ProblemApprovalGate.tsx  [M2]
│       │   │   │   │   │   ├── ProblemStatementEditor.tsx  [M2]
│       │   │   │   │   │   └── VersionBadge.tsx  [M2]
│       │   │   │   │   └── report/
│       │   │   │   │       ├── EvidenceRef.tsx  [M2]
│       │   │   │   │       ├── report-print.css  [M2]
│       │   │   │   │       ├── ReportApproveBar.tsx  [M2]
│       │   │   │   │       ├── ReportContents.tsx  [M2]
│       │   │   │   │       ├── ReportExportButton.tsx  [M2]
│       │   │   │   │       ├── ReportLangToggle.tsx  [M2]
│       │   │   │   │       └── ReportSection.tsx  [M2]
│       │   │   │   ├── hooks/
│       │   │   │   │   ├── useFeasibility.ts  [M2]
│       │   │   │   │   ├── useInterview.ts  [M2]
│       │   │   │   │   ├── useProblemStatement.ts  [M2]
│       │   │   │   │   └── useReport.ts  [M2]
│       │   │   │   ├── messages/
│       │   │   │   │   ├── ar.json  [M2]
│       │   │   │   │   ├── en.json  [M2]
│       │   │   │   │   └── README.md  [M2]
│       │   │   │   ├── mocks/
│       │   │   │   │   └── README.md  [M2]
│       │   │   │   ├── services/
│       │   │   │   │   ├── discovery.api.ts  [M2]
│       │   │   │   │   ├── discovery.mock.ts  [M2]
│       │   │   │   │   └── discovery.service.ts  [M2]
│       │   │   │   ├── store/
│       │   │   │   │   └── interview.store.ts  [M2]
│       │   │   │   ├── tests/
│       │   │   │   │   ├── discovery-services.test.ts  [M2]
│       │   │   │   │   ├── discovery-states.test.tsx  [M2]
│       │   │   │   │   ├── feasibility.test.tsx  [M2]
│       │   │   │   │   ├── interview.test.tsx  [M2]
│       │   │   │   │   ├── new-project.test.tsx  [M2]
│       │   │   │   │   ├── problem.test.tsx  [M2]
│       │   │   │   │   └── report.test.tsx  [M2]
│       │   │   │   ├── index.ts  [M2]
│       │   │   │   └── README.md  [M2]
│       │   │   ├── platform/
│       │   │   │   ├── components/
│       │   │   │   │   ├── dashboard/
│       │   │   │   │   │   ├── DashboardMetrics.tsx  [M1]
│       │   │   │   │   │   ├── PendingReviews.tsx  [M1]
│       │   │   │   │   │   ├── ProjectList.tsx  [M1]
│       │   │   │   │   │   ├── RecentActivity.tsx  [M1]
│       │   │   │   │   │   └── WorkflowsTile.tsx  [M1]
│       │   │   │   │   ├── landing/
│       │   │   │   │   │   ├── FeatureBlocks.tsx  [M1]
│       │   │   │   │   │   ├── Footer.tsx  [M1]
│       │   │   │   │   │   ├── Hero.tsx  [M1]
│       │   │   │   │   │   ├── HowItWorks.tsx  [M1]
│       │   │   │   │   │   ├── LandingCta.tsx  [M1]
│       │   │   │   │   │   ├── Navbar.tsx  [M1]
│       │   │   │   │   │   ├── ProductPreview.tsx  [M1]
│       │   │   │   │   │   └── SaudiDataSection.tsx  [M1]
│       │   │   │   │   ├── projects/
│       │   │   │   │   │   ├── ProjectCard.tsx  [M1]
│       │   │   │   │   │   ├── ProjectsTable.tsx  [M1]
│       │   │   │   │   │   ├── ProjectsToolbar.tsx  [M1]
│       │   │   │   │   │   └── RowActions.tsx  [M1]
│       │   │   │   │   └── settings/
│       │   │   │   │       ├── ResetLocalData.tsx  [M1]
│       │   │   │   │       └── ThemeSelect.tsx  [M1]
│       │   │   │   ├── hooks/
│       │   │   │   │   ├── useModuleSummaries.ts  [M1]
│       │   │   │   │   ├── usePendingApprovals.ts  [M1]
│       │   │   │   │   └── useProjects.ts  [M1]
│       │   │   │   ├── messages/
│       │   │   │   │   ├── ar.json  [M1]
│       │   │   │   │   ├── en.json  [M1]
│       │   │   │   │   └── README.md  [M1]
│       │   │   │   ├── mocks/
│       │   │   │   │   └── README.md  [M1]
│       │   │   │   ├── services/
│       │   │   │   │   ├── projects.service.ts  [M1]
│       │   │   │   │   └── summaries.service.ts  [M1]
│       │   │   │   ├── store/
│       │   │   │   │   └── preferences.store.ts  [M1]
│       │   │   │   ├── tests/
│       │   │   │   │   ├── api-client.test.ts  [M1]
│       │   │   │   │   ├── dashboard.test.tsx  [M1]
│       │   │   │   │   ├── drawer.test.tsx  [M1]
│       │   │   │   │   ├── landing.test.tsx  [M1]
│       │   │   │   │   ├── projects.test.tsx  [M1]
│       │   │   │   │   ├── shared-components.test.tsx  [M1]
│       │   │   │   │   └── shell.test.tsx  [M1]
│       │   │   │   ├── index.ts  [M1]
│       │   │   │   ├── navigation.ts  [M1]
│       │   │   │   └── README.md  [M1]
│       │   │   └── watch-me-work/
│       │   │       ├── components/
│       │   │       │   ├── analysis/
│       │   │       │   │   ├── ClarificationQuestions.tsx  [M4]
│       │   │       │   │   ├── ConflictWarning.tsx  [M4]
│       │   │       │   │   ├── EvidencePanel.tsx  [M4]
│       │   │       │   │   ├── KeyframeStrip.tsx  [M4]
│       │   │       │   │   ├── ScreenshotSequence.tsx  [M4]
│       │   │       │   │   ├── VideoPlayer.tsx  [M4]
│       │   │       │   │   ├── VideoTimeline.tsx  [M4]
│       │   │       │   │   └── WorkflowEditor.tsx  [M4]
│       │   │       │   ├── input/
│       │   │       │   │   ├── AnnotationLayer.tsx  [M4]
│       │   │       │   │   ├── InputSummary.tsx  [M4]
│       │   │       │   │   ├── ModeSelector.tsx  [M4]
│       │   │       │   │   ├── PrivacyNotice.tsx  [M4]
│       │   │       │   │   ├── ScreenshotGallery.tsx  [M4]
│       │   │       │   │   ├── ScreenshotUploader.tsx  [M4]
│       │   │       │   │   ├── SupportingFiles.tsx  [M4]
│       │   │       │   │   ├── TextDescriptionInput.tsx  [M4]
│       │   │       │   │   └── VideoInput.tsx  [M4]
│       │   │       │   ├── lab/
│       │   │       │   │   ├── CodeViewer.tsx  [M4]
│       │   │       │   │   ├── ComparisonTable.tsx  [M4]
│       │   │       │   │   ├── InputFilePicker.tsx  [M4]
│       │   │       │   │   ├── LibraryList.tsx  [M4]
│       │   │       │   │   ├── LogConsole.tsx  [M4]
│       │   │       │   │   ├── RunButton.tsx  [M4]
│       │   │       │   │   └── SandboxBanner.tsx  [M4]
│       │   │       │   ├── new/
│       │   │       │   │   ├── DemoPrefill.tsx  [M4]
│       │   │       │   │   ├── NewWorkflowForm.tsx  [M4]
│       │   │       │   │   └── TagInput.tsx  [M4]
│       │   │       │   ├── opportunities/
│       │   │       │   │   ├── OpportunityCard.tsx  [M4]
│       │   │       │   │   ├── RiskList.tsx  [M4]
│       │   │       │   │   ├── SavingsCalculator.tsx  [M4]
│       │   │       │   │   ├── SavingsChart.tsx  [M4]
│       │   │       │   │   └── TechList.tsx  [M4]
│       │   │       │   ├── results/
│       │   │       │   │   ├── ApprovalHistory.tsx  [M4]
│       │   │       │   │   ├── BeforeAfterWorkflow.tsx  [M4]
│       │   │       │   │   ├── Downloads.tsx  [M4]
│       │   │       │   │   ├── DurationCompare.tsx  [M4]
│       │   │       │   │   ├── ResultsSummary.tsx  [M4]
│       │   │       │   │   ├── SavingsCompare.tsx  [M4]
│       │   │       │   │   └── ValidationTable.tsx  [M4]
│       │   │       │   └── workspace/
│       │   │       │       ├── SavingsChip.tsx  [M4]
│       │   │       │       ├── StatusFilter.tsx  [M4]
│       │   │       │       ├── WorkflowTable.tsx  [M4]
│       │   │       │       └── WorkspaceKpis.tsx  [M4]
│       │   │       ├── hooks/
│       │   │       │   ├── useAutomationLab.ts  [M4]
│       │   │       │   ├── useOpportunities.ts  [M4]
│       │   │       │   ├── useWorkflowAnalysis.ts  [M4]
│       │   │       │   ├── useWorkflowInput.ts  [M4]
│       │   │       │   └── useWorkflows.ts  [M4]
│       │   │       ├── messages/
│       │   │       │   ├── ar.json  [M4]
│       │   │       │   ├── en.json  [M4]
│       │   │       │   └── README.md  [M4]
│       │   │       ├── mocks/
│       │   │       │   └── README.md  [M4]
│       │   │       ├── services/
│       │   │       │   ├── savings.ts  [M4]
│       │   │       │   ├── wmw.api.ts  [M4]
│       │   │       │   ├── wmw.mock.ts  [M4]
│       │   │       │   └── wmw.service.ts  [M4]
│       │   │       ├── store/
│       │   │       │   └── input-studio.store.ts  [M4]
│       │   │       ├── tests/
│       │   │       │   ├── analysis.test.tsx  [M4]
│       │   │       │   ├── input-combos.test.tsx  [M4]
│       │   │       │   ├── lab.test.tsx  [M4]
│       │   │       │   ├── savings.test.ts  [M4]
│       │   │       │   ├── wmw-states.test.tsx  [M4]
│       │   │       │   └── workspace.test.tsx  [M4]
│       │   │       ├── index.ts  [M4]
│       │   │       └── README.md  [M4]
│       │   ├── i18n/
│       │   │   ├── config.ts  [M1]
│       │   │   └── request.ts  [M1]
│       │   ├── lib/
│       │   │   ├── agent-events.ts  [M1]
│       │   │   ├── api.ts  [M1]
│       │   │   ├── format.ts  [M1]
│       │   │   ├── project-repository.ts  [M1]
│       │   │   └── sse.ts  [M1]
│       │   ├── messages/
│       │   │   └── platform/
│       │   │       ├── ar.json  [M1]
│       │   │       ├── en.json  [M1]
│       │   │       └── README.md  [M1]
│       │   └── styles/
│       │       ├── fonts.ts  [M1]
│       │       ├── globals.css  [M1]
│       │       └── tokens.css  [M1]
│       ├── components.json  [M1]
│       ├── eslint.config.mjs  [M1]
│       ├── next.config.ts  [M1]
│       ├── package.json  [M1]
│       ├── README.md  [M1]
│       ├── tailwind.config.ts  [M1]
│       ├── tsconfig.json  [M1]
│       └── vitest.config.ts  [M1]
├── deploy/
│   ├── Caddyfile  [M1]
│   └── README.md  [M1]
├── docs/
│   └── architecture.md  [M1]
├── sandbox/
│   ├── web/
│   │   ├── demo-form/
│   │   │   └── README.md  [M4]
│   │   └── README.md  [M4]
│   ├── allowlist.txt  [M4]
│   ├── Dockerfile  [M4]
│   └── README.md  [M4]
├── .env.example  [M1]
├── .gitignore  [M1]
├── docker-compose.prod.yml  [M1]
├── docker-compose.yml  [M1]
├── package.json  [M1]
├── pnpm-lock.README.md  [M1]
├── pnpm-workspace.yaml  [M1]
└── README.md  [M1]
```

## Module layout rules

- Frontend: every module has `features/<module>/{components,hooks,services,mocks,store,messages,tests}` + `index.ts`; route folders under `src/app` are disjoint per owner.
- Backend: every module has `app/modules/<module>/{router.py,schemas.py,public.py,stubs.py,README.md,services/,agents/,prompts/,fixtures/,tests/}` (+ `ml/`, `rag/` for discovery; `rules/` for data; `vision/` for wmw).
- Nobody edits `package.json` or `pyproject.toml` during the sprint: dependencies are agreed and added by M1 on Day 1.

