# Public agent benchmarks (subsets) — WBS 5.2.7, P1

Runs Tali'a's analysis tools on small subsets of public benchmarks and records the scores with exact task ids in `docs/public-benchmarks.md`.

| File | What it does |
|---|---|
| `run_public.py` | CLI: `--suite mlebench\|dabstep\|dacode`. Runs the subset, grades it, writes `results/results.json` and rewrites the doc. `--doc-only` rebuilds the doc from the saved results. |
| `tabular.py` | Generic table pipeline: numeric columns as they are, fixed-length code strings split into characters, other text as category codes; a constant baseline, a linear model, gradient boosting and XGBoost compared on a 20% held-out split (the same idea as the feasibility models); the best one is refit on all training rows. |

## MLE-bench Lite (2 of 22 competitions)

Task ids: `nomad2018-predict-transparent-conductors` (regression, mean column-wise RMSLE) and `tabular-playground-series-may-2022` (binary classification, AUC-ROC). Data comes from `mlebench prepare` (MLE-bench's own split of Kaggle's training data); grading uses the official grader, which also gives the leaderboard median and medal thresholds.

```
git clone https://github.com/openai/mle-bench.git ~/mle-bench
cd ~/mle-bench && git lfs fetch --all && git lfs pull
python3 -m venv ~/mlebench-venv && ~/mlebench-venv/bin/pip install -e ~/mle-bench
~/mlebench-venv/bin/mlebench prepare -c nomad2018-predict-transparent-conductors --data-dir ~/mlebench-data
~/mlebench-venv/bin/mlebench prepare -c tabular-playground-series-may-2022 --data-dir ~/mlebench-data
cd <talia>/apps/api
uv run python -m bench.public.run_public --suite mlebench --data-dir ~/mlebench-data --mlebench-python ~/mlebench-venv/bin/python
```

`mlebench prepare` needs a Kaggle account: `kaggle.json` in `~/.kaggle/`, and each competition's rules accepted on kaggle.com. The benchmark data and submissions stay outside the repository; only `results/results.json` and the doc change. No LLM is called.

## DABstep and DA-Code

Both are agent benchmarks: every task needs an agent that writes and runs code against the task files, and DABstep's test answers are scored by its online leaderboard. They need a code-execution sandbox (Member 1's sandbox) and a Claude budget, so `--suite dabstep` and `--suite dacode` stop with a message for now.

This folder lives under `bench/` (owned by Member 3) as the documented ownership exception for WBS 5.2.7.
