# Data Intelligence module (Member 3 · Razan)

Takes the messy files a government body sends (Excel, CSV, PDF) and turns them into a clean,
trusted table the rest of Tali'a can build on. Final version: Mon 7 Dec (WBS 5.3.3).

```
upload ─► quality ─► cleaning (a person approves) ─► integration (a person decides) ─► clean data for Member 2
          profiling     rules library + engine          matching service
```

## Run it

From `apps/api`:

| What | Command |
|---|---|
| Module tests | `uv run pytest app/modules/data` |
| One end-to-end test (quality → export → integration → hand-over) | `uv run pytest app/modules/data/tests/test_flow.py` |
| Against a real database (core tables, one project): uploads, approvals, events | `uv run pytest app/modules/data/tests/test_with_database.py` |
| Benchmark (3 seeds, writes `bench/results.json`) | `uv run python -m bench.cli` · see `docs/benchmark.md` |
| Rebuild the fixtures and the web mocks after a change | `uv run python -m app.modules.data.fixtures.build_fixtures` |
| Optional engines (PaddleOCR, Splink, ydata-profiling) | `uv sync --extra ml` (Linux / Docker; blocked by Smart App Control on Windows) |

The router is mounted by Member 1 under `/api`. Every response uses the shared envelope
`{ ok, data | error, origin, requestId }`: `origin: "computed"` when a service produced it,
`"simulated"` when it is a fixture.

## Endpoints

| Method | Path | Returns | Notes |
|---|---|---|---|
| POST | `/api/projects/{id}/datasets` | `Dataset` | multipart upload; CSV, XLSX, PDF; a PDF's table (text layer or OCR) becomes the dataset |
| GET | `/api/projects/{id}/datasets` | `Dataset[]` | |
| GET | `/api/datasets/{id}/quality[?projectId=]` | `QualityReport` | computed for Demo A and uploaded CSV / XLSX; Profiling events go to that project |
| GET | `/api/datasets/{id}/quality/eda` | missing, numbers, top values | quality page charts |
| GET | `/api/datasets/{id}/quality/schema[?cleaned=true&projectId=]` | schema checks | pandera when installed; cleaned = that project's approved fixes |
| GET | `/api/datasets/{id}/quality/report[?engine=ydata]` | HTML download | |
| GET | `/api/datasets/{id}/cleaning?projectId=` | `CleaningResult` | one session per project; every operation starts `pending` |
| POST | `/api/datasets/{id}/cleaning/decisions?projectId=` | `CleaningResult` | `[{operationId, decision}]`; `"pending"` = undo |
| GET | `/api/datasets/{id}/cleaning/export?projectId=` | CSV (UTF-8 BOM) | approved operations only |
| POST | `/api/projects/{id}/integration` | `IntegrationResult` | `{leftDatasetId, rightDatasetId, skip?, resume?, leftColumn?, rightColumn?}`; runs on the cleaned table; a skip is kept until `resume` or new columns; 404 for a pair with no reference list; 422 for a bad or personal-data column |
| POST | `/api/projects/{id}/integration/decisions` | `IntegrationResult` | `{leftDatasetId, rightDatasetId, decisions: [{matchId, decision}]}` |
| GET | `/api/bench/results` | benchmark JSON | `bench/results.json` |
| GET | `/api/data/summary` | module summary | |

## Folder map

| Path | What |
|---|---|
| `rules/` | Saudi data rules library (digits, Hijri dates, regions, hospitals, Arabic spelling, totals, missing text, personal data, duplicates). See `rules/README.md`. |
| `services/profiling.py`, `quality_score.py` | column types, issues, quality score |
| `services/validation.py`, `report_html.py` | schema checks, HTML report |
| `services/cleaning.py` | cleaning engine: approved-only, generated pandas script, export |
| `services/matching.py` | matching service, column mapping, skip and undo |
| `services/approvals_bridge.py` | decisions made in the approvals API applied back to cleaning and matching |
| `services/pdf_tables.py`, `ocr.py` | PDF tables: text layer, then OCR for scanned pages |
| `router.py`, `schemas.py` | endpoints and Pydantic models (camelCase on the wire) |
| `public.py` | the only import for other modules: `get_clean_dataset` (the project's own cleaned table, linked when integration ran, personal data masked; Demo A for a project with no cleaning yet), `get_summary` (computed from the project), `get_module_summary` |
| `stubs.py` | adapter to Member 1's core events, approvals and storage; in-memory fallback without a database (module tests) |
| `fixtures/` | Demo A fixtures, built from the services (single source for the web mocks) |
| `tests/` | pytest; `test_flow.py` is the end-to-end test |
| `../../../bench/` | benchmark (3.6.1) |

## Limits (said plainly)

- Uploaded CSV / XLSX files go to core storage and are profiled from their own rows. An uploaded
  PDF's table (text layer, or OCR of scanned pages) is kept next to the file and used the same way;
  a scanned PDF waits (`pending`, 404 on quality) until an OCR engine reads it. Matching has a
  reference list for the hospital directory only.
- PaddleOCR and Splink run only where they install (`uv sync --extra ml`); without them OCR reports
  `pending` and matching uses blocked fuzzy scoring. Both are said in the response.
- Benchmark baselines: Raha/Baran need a download (no network where the benchmark ran); ydata-profiling
  was blocked by Windows Smart App Control. Reasons are in `bench/results.json` (`notRun`).
- The quality score is a prototype formula, not NDMO certification.
- Cleaning and matching sessions live in memory: after a restart they are planned again from the
  file (decisions made before are not replayed). Once core has a decision, changing it on the data
  page is logged but core keeps the first one (core answers 409).

## The 8 Saudi issue types (open question Q09, decided by M3)

`IssueType` has 10 values. The 8 Saudi-specific types are:
`mixed_calendar`, `arabic_indic_digits`, `region_name_variant`, `hospital_name_variant`,
`arabic_normalization`, `aggregate_row`, `missing_as_text`, `pii`.
`duplicate` and `type_mismatch` are generic; they are still detected and reported.

## Profiling and quality score (WBS 3.2.2)

`services/profiling.py` turns a table into a `QualityReport`: column types, the rules library's
detectors, affected rows per issue, and the score from `services/quality_score.py`
(prototype formula, not NDMO certification; weights are in the report). On Demo A every issue count
equals the answer key (`tests/test_profiling.py`). `GET /datasets/ds_er_visits/quality` is now
computed (`origin: "computed"`), and so are uploaded files; the other demo ids return the fixture and
unknown ids answer 404.
`fixtures/build_fixtures.py` takes the quality fixture from the profiler, so mock and API agree.

## Cleaning engine (WBS 3.4.1)

`services/cleaning.py` turns the profiler's issues into `CleaningOperation`s and applies only the approved ones.

- **Order** (`PIPELINE`): total rows → duplicates → missing tokens → digits → Hijri dates → regions → hospitals → Arabic spelling → personal data.
- **deterministic**: the rule is sure; the step calls the rule again on the current table.
- **ambiguous**: the rule is not sure (0 that may mean missing, a city in a region column, a hospital code). The suggested cell edits are frozen, a question is shown, and an approval request is opened.
- Every operation starts `pending`. Only `approved` ones are applied, always to a copy: the original file is never changed.
- `generate_script()` writes the same steps as a pandas script. Running it on the original file gives the same bytes as the export (test).
- Export: CSV in UTF-8 with BOM.
- On Demo A with everything approved: 3,412 → 3,360 rows, identical to `er_visits_model_ready.csv` on the 9 shared columns; quality 91.0 → 99.8.

## Schema checks and HTML report (WBS 3.2.2)

- `services/validation.py`: a schema per column, built from the profiler's column types (number → plain number, not negative; dates → ISO; region column → 13 official names; hospital column → directory id; personal data → masked; every column → no "missing" text). Checked with pandera when installed, otherwise the same checks in pandas.
  - Demo A raw: fails where the answer key says. Demo A cleaned (all approved): passes every check.
- `services/report_html.py`: one self-contained HTML file (Arabic + English, no scripts): score, dimensions, issues, schema checks, missing values, numeric stats, top values. `engine=ydata` gives the ydata-profiling report when installed.
- Endpoints: `GET /api/datasets/{id}/quality/schema[?cleaned=true]` (JSON) and `GET /api/datasets/{id}/quality/report[?engine=ydata]` (HTML download).
- To ask Member 1: add `pandera` and `ydata-profiling` to `apps/api/pyproject.toml` (shared file).

## Matching service (WBS 3.5.1)

`services/matching.py` links one column of a dataset to a reference table and returns an `IntegrationResult`.

- **Small reference list** (≤ 1,000 rows, e.g. the 46-hospital directory): the rules library's hospital matcher, so cleaning and integration agree: exact name / id / alias → short code + city (`KAH - Makkah`) → RapidFuzz token ratio, all after `normalize_arabic`.
- **Larger tables**: Splink probabilistic linkage when installed (`uv sync --extra ml`), otherwise blocked fuzzy scoring. `engine` says which ran.
- **Bands**: ≥ 0.90 auto · 0.70–0.90 needs_review (an approval request is opened) · < 0.70 unmatched.
- Decisions: `POST /api/projects/{id}/integration/decisions` with `{leftDatasetId, rightDatasetId, decisions: [{matchId, decision}]}` (module endpoint, not in Contracts v1).
- Merged preview: auto + accepted matches only, directory columns prefixed `ref_`, personal data masked.
- Demo A: 86 distinct hospital spellings → 70 auto, 16 short codes to review, 0 wrong (tested against the answer key).

## Cleaning studio (WBS 3.4.2)

Page `/projects/[id]/cleaning`, components in `apps/web/src/features/data-intelligence/components/cleaning/`.

- Operations list: ambiguous ones first with their question; "Approve all sure fixes" for deterministic ones; approve / reject / undo per operation.
- Changed cells: side by side, original, or cleaned. The cleaned view shows approved operations only.
- Generated script (copy / download .py), history (approved, rejected, undone), quality before → after, cleaned CSV download.
- Undo = decision `"pending"` on `POST /datasets/{id}/cleaning/decisions`; the history records `"undone"`.
- Personal data never reaches the browser: `before` of `mask_pii` changes is `•••`.
- The cleaning fixture / web mock is now the engine's own output (`build_fixtures.cleaning_fixture`): 10 operations, 2 ambiguous.

## OCR of scanned PDF pages (WBS 3.7.1, part 2)

`services/ocr.py`. Part 1 (`pdf_tables.py`) reads text-layer PDFs; scanned pages go here.

- Pages rendered with pypdfium2 (144 dpi), text boxes read by PaddleOCR (Arabic model) when installed (`uv sync --extra ml`). Any `image → list[OcrBox]` function can be passed instead (tests use one).
- Table rebuilt from the boxes: lines by vertical position, columns from the horizontal extents of the boxes (two words of one cell stay together), right to left when most words are Arabic.
- Every cell keeps its confidence; cells under 0.80 are listed in `low_cells` for review. `confidence` = mean of the cells.
- `read_pdf(file)`: text-layer table → `ocrStatus = not_required`; OCR table → `done`; no engine → `pending` (with a note); nothing found → `failed`. The upload endpoint now sets `ocrStatus` this way for PDFs.

## Integration page (WBS 3.5.2)

Page `/projects/[id]/integration`, components in `apps/web/src/features/data-intelligence/components/integration/`.

- Source selection (file + reference list), suggested keys (the matcher's key first, then similar column names; personal data never), SVG relationship diagram.
- Matches to decide (accept / reject, or all at once), your decisions, not-linked list, automatic list, merged preview (`ref_*` columns from the reference list, personal data masked).
- **Continue** is enabled only when no match is left `needs_review`, or after **Skip**.
- The integration fixture / web mock is now the matching service's own output (86 spellings, 70 automatic, 16 short codes to review).

## Page states and Arabic pass (WBS 5.3.1)

- Every data page has loading, error (with **Try again** when it can help) and empty states; NOT_FOUND says so plainly.
- Integration: files with no reference list or shared column answer NOT_FOUND (API 404, mock the same) instead of showing the hospital matches; **Skip** still works.
- All visible text is in `messages/ar.json` and `messages/en.json`; diagram labels readable in dark mode.
- Frontend tests cover rejected operations (cleaning) and uncertain matches (integration).

## Column mapping and unmatched list (WBS 3.5.2, completed Mon 7 Dec)

- **Column mapping** (`ColumnMapping.tsx`): pick the file column to match and the reference column to
  show and join, with sample values; **Match again** re-runs the matching on that pair. Earlier
  decisions are dropped (the page warns). Personal-data columns are never offered; the API refuses
  them with 422 `VALIDATION`.
- Demo A: `region` ↔ `name_en` links nothing (region names are not hospital names); `hospital` ↔
  `name_ar` gives the same 70 automatic and 16 to decide, shown with the Arabic names.
- **Unmatched list** (`UnmatchedList.tsx`): values with no reference record, closest first, with the
  best score; when most values land here the page suggests another mapping.

## After merging main (WBS 5.3.2)

- `main` (Member 1: dashboard, projects, landing page) merged into `feature/data-intelligence` with
  no conflict and no change to this module's files.
- Links use Member 1's `stageRoute` (`lib/routes.ts`): **Continue** on the integration page opens the
  next stage, `feasibility`; the **Project** breadcrumb opens the `problem` stage (there is no
  `/projects/[id]` page).

## Final tests (WBS 5.3.3)

- `tests/test_flow.py`: the whole flow on Demo A through the services: quality below 100 → approve
  every cleaning operation → export (fewer rows, personal data `[MASKED]`) → schema checks fail on
  the raw file and pass on the cleaned one → decide every uncertain match (all values linked,
  preview masked) → `public.py` answers → the original file is unchanged.
- Web: `tests/messages.test.ts` checks the Arabic pass: same keys in `ar.json` and `en.json`, no empty
  text, same `{placeholders}`, Arabic text in Arabic.

## Review fixes (PR #10, Member 1) and follow-up (Mon 7 Dec)

From Member 1's review, merged into this branch: personal data hidden in every preview and example;
cleaning sessions per project (`?projectId=`); uploads profiled from the real file and kept in core
storage; core events, approvals and storage through `stubs.py`; integration on the cleaned table;
stale answers dropped in `useIntegration`; Skip kept on reload; streamed 25 MB check; safe project
ids and export names.

Follow-up in this module:
- **Undo Skip**: `resume: true` (or picking columns) brings the matches and earlier decisions back;
  the page shows **Link the files after all** when the step was skipped.
- **Real database test** (`tests/test_with_database.py`): core tables in a SQLite file, one project:
  upload → core storage → found again after a restart; cleaning and matching approvals created in
  core, decided both ways; skip and undo; the project's events, none marked simulated.
- **Approval handlers** (`services/approvals_bridge.py`): requests carry `on_decide`
  (`data.cleaning`, `data.matching`), so a decision from the approvals API or the drawer updates
  the cleaning or matching session.
- **Events**: Profiling events go to the project (not the dataset id); events are `simulated: false`
  by default because every result is computed.
- **Uploads**: personal-data columns carry their kind (`pii: "phone"` …), so the page badges them and
  never offers them for column mapping.
- **Uploaded PDFs** (item 6): the table read from the PDF is kept next to the stored file
  (`<name>.table.csv`, or `.ocr.csv` after OCR) and used by quality, cleaning, export and
  integration like a CSV; it is found again after a restart. Tests: `tests/test_pdf_upload.py`.
- **Hand-over to Member 2** (`public.py`): `get_clean_dataset(project_id)` writes the project's own
  cleaned table (approved fixes; `hospital_id` and `ref_*` columns when integration ran and was not
  skipped; personal data always masked) instead of the Demo A file; `get_summary` is computed from
  the project's sessions. A project with no cleaning session yet still gets Demo A. Tests:
  `tests/test_public.py`.
- Cleaned schema checks use the project's session.
- Unused placeholder files deleted.

## Final fixes (Mon 7 Dec, Member 1's review of the real API)

- **Hand-over per demo** (`public.py`): a project with no cleaning session gets the Demo A file and
  summary only when it is a Demo A project (`ProjectRow.demo == "A"`); any other project, or one
  that is not found, gets `None` from both `get_clean_dataset` and `get_summary` (Demo C no longer
  gets the hospital file).
- **Dataset list per demo**: the Demo A fixture files are listed only for Demo A projects.
- **Data sources page** loads the project's files when it opens (`useDatasets` → `listDatasets`),
  so Demo A shows its files and uploads are still there after a refresh.
- **No stale approvals**: planning cleaning or running matching again first closes that session's
  pending requests in core (status `answered`, "Superseded …", handler not run); the handlers ignore
  a request that is not the session's current one. 16 questions → 16 pending requests.
- **Project stages** (`services/project_link.py`): upload → `data` done; quality → `quality` done;
  cleaning → `needs_review` / `in_progress` / `done`; integration → `needs_review` / `done` /
  `skipped`. A done stage is never moved back, and the project's current stage moves on.
- **Decisions survive a restart** (`services/session_store.py`): cleaning decisions and history, and
  matching columns, skip and decisions (by the file's spelling), are saved as small JSON files in
  `STORAGE_DIR/data-sessions/` and replayed when the session is planned again. No personal data is
  saved. `TALIA_DATA_STATE=off` disables it (the module tests do).
- **Cleaning questions in Arabic**: the page builds the question from the operation (columns, a
  sample of changes, the count) with `cleaning.questions.*` messages, instead of the API's English text.
- Tests: `tests/test_final_fixes.py`, `tests/test_public.py` (real database through the `core_db`
  fixture in `tests/conftest.py`), and web `cleaning.test.ts`, `sources.test.tsx`.

## After an API restart (Mon 7 Dec, after PR #11)

- **Hand-over without opening a page**: `public.get_clean_dataset` / `get_summary` look for the
  project's saved cleaning session (newest first) when nothing is in memory, plan it again with its
  saved decisions, and the saved integration (unless skipped) too. Report and feasibility see the
  project's own cleaned data right after a restart.
- **Answers given in the approvals list survive**: a session planned again reuses its live approval
  requests (same operation, or same file value and reference record for matching) instead of
  opening new ones, and applies an answer given while it was not in memory (unless the page decided
  that operation itself). So the answer is kept and the question does not come back. Requests of
  operations or values that no longer exist are still closed as superseded.
- Saved state is read from `STORAGE_DIR/data-sessions` each time (the setting is honoured in tests).
- Tests: `tests/test_restart.py` (memory and real core).
