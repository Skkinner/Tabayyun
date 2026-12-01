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
