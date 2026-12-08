# Go / No-Go decision accuracy eval (WBS 5.2.5)

Runs the feasibility step on 10 cases with a known right answer and writes `docs/eval-feasibility.md`.

| File | What it holds |
|---|---|
| `cases.json` | The 10 cases: dataset, approved problem statement, expected decision and why. |
| `datasets.py` | Generators for the datasets (fixed seeds), plus the Demo A and Demo C files. |
| `run.py` | Runs every case through `feasibility.assess` and writes `results/<mode>.json` and the doc. |
| `explanations.json` | One explanation per wrong decision, by mode (`mock` or `live`). |
| `results/` | The recorded runs. `mock.json` is checked by `tests/test_eval_feasibility.py`. |

From `apps/api`:

```
uv run python -m app.modules.discovery.tests.eval_feasibility.run
uv run python -m app.modules.discovery.tests.eval_feasibility.run --live
uv run python -m app.modules.discovery.tests.eval_feasibility.run --doc-only
```

- `--live` uses Claude for the business-fit and simple-rule checks, as the product does in live mode.
- `--cases=id1,id2` runs only some cases.
- `--all-models` also trains AutoGluon, LSTM and Prophet (much slower).

When a decision is wrong, write why in `explanations.json` under the mode, then run `--doc-only`. The test fails while a wrong decision has no explanation.
