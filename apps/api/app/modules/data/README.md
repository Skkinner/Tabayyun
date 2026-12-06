# Data Intelligence module (Member 3)

Final version on Mon 7 Dec (WBS 5.3.3). Decisions recorded so far:

## The 8 Saudi issue types (open question Q09, decided by M3)

`IssueType` has 10 values. The 8 Saudi-specific types are:
`mixed_calendar`, `arabic_indic_digits`, `region_name_variant`, `hospital_name_variant`,
`arabic_normalization`, `aggregate_row`, `missing_as_text`, `pii`.
`duplicate` and `type_mismatch` are generic; they are still detected and reported.

## Endpoints

See the docstring of `router.py`. Day 1: fixtures with `origin: "simulated"`.

## Public API for other modules

`public.py`: `get_clean_dataset(project_id) -> Path | None`, `get_summary(project_id) -> DataSummary`,
`get_module_summary()`.

## Profiling and quality score (WBS 3.2.2)

`services/profiling.py` turns a table into a `QualityReport`: column types, the rules library's
detectors, affected rows per issue, and the score from `services/quality_score.py`
(prototype formula, not NDMO certification; weights are in the report). On Demo A every issue count
equals the answer key (`tests/test_profiling.py`). `GET /datasets/ds_er_visits/quality` is now
computed (`origin: "computed"`); other dataset ids still return the fixture.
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
- Integration: files with no reference list or shared column answer NOT_FOUND (API 404, mock the same) instead of showing the hospital matches; **Skip** still works. **Continue** goes to the dashboard.
- All visible text is in `messages/ar.json` and `messages/en.json`; diagram labels readable in dark mode.
- Frontend tests cover rejected operations (cleaning) and uncertain matches (integration).
