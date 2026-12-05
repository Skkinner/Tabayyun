# Public agent benchmarks (P1)

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 2 — AI Discovery & Feasibility | `feature/ai-discovery` | 5.2.7 | Runner ready; not run yet |

Tali'a's analysis tools are run on small subsets of public benchmarks. Scores are reported next to the published references with the subset size stated; a subset score is not comparable to a full-benchmark score.

| Suite | Task ids | Subset size | Score | Published reference |
|---|---|---|---|---|
| MLE-bench Lite | `nomad2018-predict-transparent-conductors`, `tabular-playground-series-may-2022` | 2 of 22 competitions | not run yet | MLE-bench paper (Chan et al., 2024), AIDE with o1-preview: 34.3% any medal on Lite; MLE-bench leaderboard (github.com/openai/mle-bench), top Lite entries: about 77% to 80% any medal |
| DABstep (20 easy tasks) | — | — | not run: needs a code-execution sandbox for the agent (see below) | — |
| DA-Code (20 cleaning and EDA tasks) | — | — | not run: needs a code-execution sandbox for the agent (see below) | — |

## How the subset was chosen

- MLE-bench Lite is the benchmark's low-complexity split of 22 Kaggle competitions. The two tabular ones that match what Tali'a's feasibility models do (gradient boosting and XGBoost compared against a simple baseline on a held-out split) were picked: `nomad2018-predict-transparent-conductors` (regression) and `tabular-playground-series-may-2022` (binary classification), the two smallest tabular competitions in Lite. Most other Lite competitions are image, audio or text tasks outside Tali'a's scope; the two remaining tabular ones (`tabular-playground-series-dec-2021`, `new-york-city-taxi-fare-prediction`) are much larger and can be added to `COMPETITIONS` later.
- DABstep (450 tasks, 72 easy) and DA-Code (500 tasks) are agent benchmarks: each task needs an agent that writes and runs code. DABstep test answers are withheld and scored by its online leaderboard. Running them needs a code-execution sandbox (Member 1's sandbox, Docker) and a Claude budget, so they are not run yet.

## How to run

```
git clone https://github.com/openai/mle-bench.git ~/mle-bench
cd ~/mle-bench && git lfs fetch --all && git lfs pull
python3 -m venv ~/mlebench-venv && ~/mlebench-venv/bin/pip install -e ~/mle-bench
~/mlebench-venv/bin/mlebench prepare -c nomad2018-predict-transparent-conductors --data-dir ~/mlebench-data
~/mlebench-venv/bin/mlebench prepare -c tabular-playground-series-may-2022 --data-dir ~/mlebench-data
cd <talia>/apps/api
uv run python -m bench.public.run_public --suite mlebench --data-dir ~/mlebench-data --mlebench-python ~/mlebench-venv/bin/python
```

`mlebench prepare` needs a Kaggle account: put `kaggle.json` in `~/.kaggle/` and accept each competition's rules on kaggle.com first. Results are saved in `apps/api/bench/public/results/` and this page is rewritten.
