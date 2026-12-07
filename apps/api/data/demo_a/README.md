# Demo A fixtures · Hajj emergency departments

WBS 3.1.1 · Member 3 (Data Intelligence). All data is synthetic: no real patient, employee or phone data.

Regenerate with a fixed seed (same output every time):

```bash
cd apps/api
python data/demo_a/generate_demo_a.py                  # CSVs in this folder
python -m app.modules.data.fixtures.build_fixtures     # JSON fixtures (backend + frontend mocks)
python -m pytest app/modules/data/tests/test_demo_a_fixtures.py
```

## Files

| File | Rows | What it is |
|---|---|---|
| `er_visits_raw.csv` | 3,412 × 9 | The messy file a ministry would send. Input for profiling and cleaning. |
| `er_visits_clean.csv` | 3,412 | Ground truth, aligned row by row with the raw file (`row_id` = raw row number, 1-based). `expected_action` is `keep`, `drop_duplicate` or `drop_aggregate`. |
| `er_visits_errors.csv` | one line per injected error | `row_id, column, error_type, raw_value, clean_value`. Used by the benchmark (task 3.6.1). `column = *` means the whole row. |
| `hospital_directory.csv` | 46 | Reference list: `hospital_id`, English and Arabic name, `region_code`, beds. Right-hand side for matching (task 3.5.1). |
| `hajj_stats.csv` | 5 | Seasons 1441–1445: start date (1 Dhu al-Hijjah), domestic and foreign pilgrims. Approximations; verify against GASTAT before quoting. |
| `staff_shifts.csv` | 3,360 | Clean staff count per hospital, date and shift. |
| `er_visits_model_ready.csv` | 3,360 | Clean rows only (`keep`), PII masked. What `public.get_clean_dataset()` returns to Member 2. |

Raw columns: `visit_date, region, hospital, shift, er_visits, admitted, staff_on_shift, supervisor_name, supervisor_mobile`.

## Injected Saudi-style errors

| `error_type` (= `IssueType` in contracts) | Example in raw | Clean value |
|---|---|---|
| `mixed_calendar` | `1445/12/09`, `15/6/2024` | `2024-06-15` |
| `arabic_indic_digits` | `١٣٠٢`, `٢٠٢٤-٠٦-١٥` | `1302`, `2024-06-15` |
| `region_name_variant` | `Makka`, `مكه المكرمه`, `Medina` | `Makkah` / `Madinah` + code `02` / `03` |
| `hospital_name_variant` | `KAH - Makkah`, `مستشفى الملك عبدالعزيز` | `H-0117` |
| `arabic_normalization` | `مستشفي الملك فيصل` (ى→ي, ة→ه, أ→ا) | `H-0134` |
| `missing_as_text` | `-`, `لا يوجد`, `N/A`, ambiguous `0` in `staff_on_shift` | empty (null) |
| `type_mismatch` | `1,240` | `1240` |
| `aggregate_row` | `المجموع`, `Total`, `الإجمالي` | row dropped |
| `duplicate` | exact copy of the previous row | row dropped |
| `pii` | supervisor name and `+9665…` mobile | `[MASKED]` |

The ambiguous `0` in `staff_on_shift` is logged as `missing_as_text`, but the cleaning engine must not decide it alone: it becomes a human approval request ("Does 0 mean zero staff or missing?").

## For Member 2 (feasibility)

Use `public.get_clean_dataset(project_id)`; on Day 1 it returns `er_visits_model_ready.csv`. ER visits scale with pilgrims per season (1441–1442 were small, COVID years) and peak on 9–12 Dhu al-Hijjah, so a seasonal model should clearly beat a naive baseline.
