# Frontend mocks (data-intelligence)

Generated, not hand-written: run `python -m app.modules.data.fixtures.build_fixtures` from `apps/api`.
Same JSON as `apps/api/app/modules/data/fixtures/` (single source). Synthetic Demo A data only; all
fixtures carry `origin: "simulated"`. Imported only by `services/data.mock.ts`.

`datasets.demo_a.json` (4 files + 1 failed upload) · `quality.demo_a.json` (8 Saudi issue types) ·
`cleaning.demo_a.json` (8 operations, 2 ambiguous) · `integration.demo_a.json` (12 match candidates) ·
`bench.results.json` · `summary.json`.
