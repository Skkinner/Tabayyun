# GUI benchmarks (subsets) — WBS 5.4.5 (P1)

Owner: Member 4 (Watch Me Work), branch `feature/watch-me-work`. Results and discussion:
[docs/gui-benchmarks.md](../../../../docs/gui-benchmarks.md).

```bash
cd apps/api
python -m bench.gui.run_gui --suite guiworld|videogui|omniact|mind2web|all [--limit N] [--make-subset]
```

| File | Purpose |
|---|---|
| `run_gui.py` | CLI; writes `results/<suite>.json` and prints the summary table |
| `guiworld.py` | GUI-World `software`: Watch Me Work video scan vs labelled action keyframes (no model) |
| `videogui.py` | VideoGUI Mid-Plan: action planning from before/after screenshots (model) |
| `omniact.py` | OmniACT desktop: pyautogui generation, parsed and scored, never run (model) |
| `mind2web.py` | Mind2Web form flows: action planning from the task (model) |
| `common.py` | cache folder, downloads, subset/result files |
| `subsets/*.json` | fixed task ids (seed 545) |
| `results/*.json` | scores per task, with the task ids |

- **Cache:** datasets are cached in `TALIA_BENCH_CACHE` (default `~/.cache/talia-bench`),
  about 1.2 GB in total, never in the repository.
- **Without a model key:** the model suites record `status: "pending"` with their task ids.
  They never record mock fixtures as scores.
- **Needs `pyarrow`:** `videogui.py` cannot run without it. It is not a project dependency yet
  (integration request to Member 1).
