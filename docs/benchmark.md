# Benchmark

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 3 — Data Intelligence | `feature/data-intelligence` | 3.6.1, 3.6.2 | Skeleton documentation — implementation not started |

> **Not run yet.** Results are filled in after the benchmark runs on Day 6 (Sun 6 Dec). Report weak results honestly.

## Method

Inject known Saudi-style errors (calendars, digits, spellings, total rows, missing-as-text, duplicates, PII) into clean data with ground truth (Demo A clean set + Raha/Baran hospital and flights), run detection + repair + matching, and score. Reproducible with one command and a fixed seed: `uv run python -m bench.cli run --seed <N>`.

| What | Method | Metric |
|---|---|---|
| Saudi error detection | Injected errors | Precision / recall per error type |
| Repair | Compare repaired cells with ground truth | % cells repaired correctly |
| Matching | Split a directory into two sources with different spellings, rejoin | Match F1 |
| Baselines | Same pipeline without the Saudi rules library; ydata-profiling alerts; Raha / Baran (P1) | Δ recall and Δ repair vs Tali'a |

## Results

| Error type | Precision | Recall | Baseline (no rules) recall | ydata-profiling |
|---|---|---|---|---|
| _pending_ | | | | |

| Repair accuracy | Match F1 | Seed | Commit |
|---|---|---|---|
| _pending_ | | | |

