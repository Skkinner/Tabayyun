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
