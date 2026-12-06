# Benchmark: Saudi error injection and scoring

WBS 3.6.1 · Member 3 (Data Intelligence). Code in `apps/api/bench/`, results in `apps/api/bench/results.json`,
shown as a table at the bottom of the quality page (`/projects/[id]/quality`).

## How to run

```bash
cd apps/api
python -m bench.cli                    # seeds 1445, 2024, 7 (about 1.5 minutes)
python -m bench.cli --seeds 1445       # one seed (about 30 seconds)
python -m app.modules.data.fixtures.build_fixtures   # copy the results into the API fixture and web mock
```

Same seeds → same numbers. Seed 1445 is exactly the committed Demo A set.

## What is measured

1. **Inject.** The Demo A generator (`data/demo_a/generate_demo_a.py`, now `main(seed, out)`) builds clean
   ER-visit data, then a messy copy with ten Saudi-style error types, and logs every injected error
   (`row_id, column, error_type, raw_value, clean_value`): the ground truth.
2. **Run our pipeline** on the messy copy: profiler (detection), cleaning engine with every operation
   approved (repair), matching service (hospital spellings → directory).
3. **Score, per error type.**
   - Detection precision / recall: rows the profiler flags for that type vs rows that really have it.
   - Repair: share of injected cells whose cleaned value equals the clean value (row-level types:
     the row is removed).
   - False repairs: cells with no injected error that the pipeline changed to a wrong value.
   - Matching: precision / recall / F1 of automatic links over distinct hospital spellings, and how many
     matches sent for review were right.
4. **Baseline "no rules".** The same steps without the Saudi rules library: generic pandas
   (`to_numeric`, `to_datetime`, `drop_duplicates`, empty-cell checks). A generic check cannot name a
   Saudi error type, so its detection is the recall of "any flag" on the rows of that type.
   Dates are parsed cell by cell (`format="mixed"`, `dayfirst=True`): without `format="mixed"` pandas
   guesses one format from the first cell, and the result changed with the seed and the pandas version.
5. **Held-out variants.** The same scoring on variants the rules were never written for: typos in region
   and hospital names, Hijri dates as `1445-12-09`, `09/12/1445هـ` or `9 ذو الحجة 1445`, Persian digits
   and the Arabic thousands separator, other words for "missing". This is the honest part: Demo A's
   own errors come from the same generator the rules were developed against.

## Results (seeds 1445, 2024, 7)

| Error type | Injected | Precision | Recall | Repair | No-rules recall | No-rules repair |
|---|---:|---:|---:|---:|---:|---:|
| `mixed_calendar` | 1076 | 100.0% | 100.0% | 100.0% | 100.0% | 31.8% |
| `arabic_indic_digits` | 465 | 100.0% | 100.0% | 100.0% | 100.0% | 17.7% |
| `region_name_variant` | 1244 | 100.0% | 100.0% | 100.0% | 48.4% | 0.0% |
| `hospital_name_variant` | 1177 | 100.0% | 100.0% | 100.0% | 48.0% | 0.0% |
| `arabic_normalization` | 341 | 100.0% | 100.0% | 100.0% | 48.6% | 0.0% |
| `aggregate_row` | 10 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |
| `missing_as_text` | 308 | 100.0% | 100.0% | 100.0% | 93.7% | 88.2% |
| `pii` | 6720 | 100.0% | 100.0% | 100.0% | 48.3% | 0.0% |
| `duplicate` | 42 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| `type_mismatch` | 89 | 100.0% | 100.0% | 100.0% | 100.0% | 0.0% |

- **Matching** (automatic links): precision 1.000 · recall 0.814 · F1 0.897. The 16 short codes per run
  (`KAH - Makkah`) are sent for review instead of linked, and 100% of them point to the right hospital.
- **False repairs:** ours 0 · no rules 769 (of 18,820 cells with no injected error; 749 to 783 across
  the seeds). The generic pipeline reads correct ISO dates day-first and swaps day and month
  (`2020-07-05` → `2020-05-07`). This count depends on the pandas version: the CI's pandas reads
  ISO dates correctly and the generic pipeline makes 0 false repairs there. Ours is 0 on both.

### Held-out variants

| Error type | Injected | Recall | Repair |
|---|---:|---:|---:|
| `mixed_calendar` | 281 | 0.0% | 0.0% |
| `arabic_indic_digits` | 267 | 100.0% | 100.0% |
| `region_name_variant` | 276 | 100.0% | 100.0% |
| `hospital_name_variant` | 270 | 56.3% | 91.2% |
| `missing_as_text` | 6 | 62.7% | 62.7% |

## Reading the results honestly

- **100% on Demo A is in-distribution.** The rules were written while looking at Demo A's generator, so
  those numbers show the rules do what they were built for; they do not show how they generalize.
- **Hijri dates in other formats are missed (0%).** Two different causes:
  - `1445-12-09` has the shape of an ISO date, so the profiler treats it as already clean and never
    sends it to the converter (the converter itself handles it). The check must look at the year
    (1300–1500 = Hijri), not only at the shape.
  - `09/12/1445هـ` and `9 ذو الحجة 1445` are not recognized by `split_date` (suffix, month names).
  This is the first fix to make.
- **Hospital typos:** the profiler flags only about half of them as variants (it looks for spellings that
  differ from the usual form, and a one-letter typo of a rare name can look like its own value), but the
  matcher still links 91% to the right hospital. The rest fall below the 0.70 threshold.
- **Missing words:** `#N/A`, `غ/م` and `(blank)` are not in `MISSING_TOKENS`.
- **Region typos and Persian digits** are handled although they were never tested before.
- The numbers do not change across seeds because the generator's error mix and the rules are both
  deterministic; the seeds change which rows and values are affected.

## Not run

| Baseline | Why |
|---|---|
| ydata-profiling alerts | Tried on 6 Dec on a Windows laptop with `uv run --with ydata-profiling --with hijridate --with rapidfuzz --with "setuptools<81" python -m bench.cli`. It installed, but Windows Smart App Control blocked Pillow's `_imaging` DLL, so the profile could not run for every seed. The code is in `bench/run.py::run_ydata`; it runs automatically where the library loads (Linux, Docker, CI) and a failure no longer stops the benchmark. |
| Raha hospital / flights datasets | Downloaded from the Raha GitHub repository; the benchmark machine has no network access. To add: download `hospital/` and `flights/` (`clean.csv`, `dirty.csv`), score detection cell by cell as above. |
| Raha / Baran (WBS 3.6.2, P1) | Same reason; see the 3.6.2 note when it is attempted. |
