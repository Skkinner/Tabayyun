# data-intelligence (frontend · Member 3 · Razan)

The four data pages of a project. Final version: Mon 7 Dec (WBS 5.3.3).
Backend, endpoints and limits: `apps/api/app/modules/data/README.md`.

## Pages

| Page | Route | What a person does there | Main components |
|---|---|---|---|
| Data sources | `/projects/[id]/data` | upload CSV / XLSX / PDF, see columns, types, personal data, OCR status | `components/sources/*` |
| Data quality | `/projects/[id]/quality` | score, dimensions, issues by severity, EDA charts, schema checks, HTML report, benchmark table | `components/quality/*` |
| Cleaning studio | `/projects/[id]/cleaning` | approve / reject / undo each fix (uncertain ones first), see changed cells, copy the script, download the clean CSV | `components/cleaning/*` |
| Data integration | `/projects/[id]/integration` | pick the file and the reference list, map columns, decide uncertain matches, see unmatched values and the merged preview, then continue, or skip (and undo the skip) | `components/integration/*` |

The route files in `src/app/projects/[id]/…` are thin: everything else lives in this folder, and other
code imports only from `index.ts`. Every page has loading, error (with **Try again**), empty and ready
states, and all text comes from `messages/` (Arabic and English).

Flow between pages: data → quality → cleaning → integration → **Continue** opens the next project
stage, `feasibility`, through Member 1's `stageRoute` (`lib/routes.ts`). The **Project** breadcrumb
opens the `problem` stage.

## Mock or API

`services/data.service.ts` returns `data.mock.ts` or `data.api.ts` from Member 1's switch:

| Env | Effect |
|---|---|
| `NEXT_PUBLIC_DATA_SOURCE_DATA=api` | this module calls the API (`apiFetch` / `apiUpload` from `lib/api.ts`) |
| `NEXT_PUBLIC_API_BASE_URL` | API base URL |
| neither | mock mode: the Demo A fixtures, `origin: "simulated"` |

Cleaning, quality and export calls send `?projectId=`: cleaning sessions are per project and the
Profiling events go to that project's drawer.

The mocks in `mocks/` are copies of the backend fixtures, which are built from the real services
(`build_fixtures.py`), so mock and API show the same numbers. The mock keeps cleaning and matching
decisions in memory like the API (`resetMockCleaning`, `resetMockIntegration` in tests).

## Run the tests

From `apps/web`: `pnpm test` (Vitest), `pnpm typecheck`, `pnpm lint`. CI runs all three plus the build.

| Test file | Covers |
|---|---|
| `tests/sources.test.tsx` | upload checks (type, size), when analysis can start, upload events, OCR badge |
| `tests/quality.test.ts` | score, severity filter, EDA bars, benchmark table |
| `tests/cleaning.test.ts` | decisions, bulk approve, undo, script and cleaned view use approved fixes only, quality before → after |
| `tests/integration.test.ts` | uncertain matches block Continue, skip kept on reload and undone, column mapping, unmatched list |
| `tests/integration-race.test.ts` | a slow answer for an earlier pair never replaces the current one |
| `tests/data-services.test.ts`, `tests/data-api.test.ts` | mock and API services, the shared API client |
| `tests/messages.test.ts` | Arabic pass: same keys in ar and en, no empty text, same placeholders |

## Folder map

- `components/<page>/` one folder per page; `*-utils.ts` hold the pure logic (unit-tested).
- `components/shell/DataPageShell.tsx` Member 1's `ModuleShell` with the data breadcrumbs.
- `hooks/` `useDatasets`, `useQuality`, `useCleaning`, `useIntegration` (each has `reload` / `retry`).
- `services/` mock, API and the interface; `messages/` the `data` namespace in ar and en.
- `index.ts` the public surface of the feature.

## Privacy

Personal-data columns are badged on upload, never offered as join keys, and never reach the browser in
the cleaning view (`•••`) or the merged preview (`[MASKED]`).
