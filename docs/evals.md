# AI evaluations (index)

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 5.2.2, 5.2.5, 5.2.6, 5.4.2 | Skeleton documentation — implementation not started |

All evaluations from section 13.4. Each owner records results in the linked document. Same evals run on both LLM providers (Claude and Ollama) where applicable (risk R17).

| What | Owner | Method | Metric | Results |
|---|---|---|---|---|
| Problem discovery | M2 | 5 role-play clients with a hidden real need | Rubric score (human + LLM judge) | [eval-discovery.md](eval-discovery.md) |
| Report grounding | M2 | Extract numbers from report, check each exists in inputs | % grounded numbers (target 100%) | [eval-discovery.md](eval-discovery.md) |
| Forecast quality | M2 | Time-ordered holdout | MAE / MAPE vs naive seasonal | [eval-discovery.md](eval-discovery.md) |
| Go / No-Go decisions | M2 | 10 mixed cases | % correct decisions | [eval-feasibility.md](eval-feasibility.md) |
| Time saved | M2 | Demo A task with and without Tali'a | Hours to first report; issues found | [time-saved.md](time-saved.md) |
| Public agent benchmarks (P1) | M2 | DABstep, DA-Code, MLE-bench lite subsets | Subset score with task ids | [public-benchmarks.md](public-benchmarks.md) |
| Saudi error detection / repair / matching | M3 | Benchmark | P/R, repair %, F1 | [benchmark.md](benchmark.md) |
| Workflow extraction | M4 | 10 recorded routine tasks with hand-labeled steps | Step accuracy; loop detected | [eval-wmw.md](eval-wmw.md) |
| Automation | M4 | Generated scripts on held-out files | % tasks fully automated; rows matching | [eval-wmw.md](eval-wmw.md) |
| GUI benchmarks (P1) | M4 | GUI-World, VideoGUI, OmniACT, Mind2Web subsets; OSWorld documented (P2) | Step accuracy, script success | [gui-benchmarks.md](gui-benchmarks.md) |

