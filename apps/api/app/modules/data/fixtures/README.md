# Data fixtures (MOCK mode and tests)

WBS 3.1.1 · Member 3. Synthetic data only, built from `apps/api/data/demo_a` so the JSON agrees with the CSVs.

```bash
cd apps/api
python -m app.modules.data.fixtures.build_fixtures
```

The script validates every file against `schemas.py` and writes the same JSON to
`apps/web/src/features/data-intelligence/mocks/` (single source for backend MOCK mode and frontend mocks).

| File | Contract type | Content |
|---|---|---|
| `datasets.demo_a.json` | `Dataset[]` | 4 Demo A files (ER visits, hospital directory, Hajj stats, staff shifts) + 1 failed upload |
| `quality.demo_a.json` | `QualityReport` | Score 87.2 (prototype formula), the 8 Saudi issue types + duplicate and type_mismatch |
| `cleaning.demo_a.json` | `CleaningResult` | 8 operations, 2 ambiguous (hospital matches, the zero in staff_on_shift), sample cell changes |
| `integration.demo_a.json` | `IntegrationResult` | 12 match candidates: exact, Arabic name, code-style (needs review), unmatched |
| `bench.results.json` | `GET /api/bench/results` | Empty until the benchmark runs (WBS 3.6.1) |
| `summary.json` | `DataSummary` | What `public.get_summary()` returns |

All fixtures carry `origin: "simulated"`. Labeled match pairs for `test_matching.py` are added with WBS 3.5.1.
