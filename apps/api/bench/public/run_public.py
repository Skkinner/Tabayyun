import argparse
import json
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from bench.public import tabular

PUBLIC_DIR = Path(__file__).resolve().parent
RESULTS_DIR = PUBLIC_DIR / "results"
DOC_PATH = PUBLIC_DIR.parents[3] / "docs" / "public-benchmarks.md"
LITE_SIZE = 22
COMPETITIONS = {
    "nomad2018-predict-transparent-conductors": {
        "task": "regression",
        "id_column": "id",
        "targets": ["formation_energy_ev_natom", "bandgap_energy_ev"],
        "metric": "mean column-wise RMSLE",
    },
    "tabular-playground-series-may-2022": {
        "task": "binary",
        "id_column": "id",
        "targets": ["target"],
        "metric": "AUC-ROC",
    },
}
PUBLISHED = [
    "MLE-bench paper (Chan et al., 2024), AIDE with o1-preview: 34.3% any medal on Lite",
    "MLE-bench leaderboard (github.com/openai/mle-bench), top Lite entries: about 77% to 80% any medal",
]
AGENT_SUITES = {
    "dabstep": "DABstep (20 easy tasks)",
    "dacode": "DA-Code (20 cleaning and EDA tasks)",
}
GRADE_SCRIPT = (
    "import json, sys\n"
    "from pathlib import Path\n"
    "from mlebench.grade import grade_csv\n"
    "from mlebench.registry import registry\n"
    "competition = registry.set_data_dir(Path(sys.argv[3])).get_competition(sys.argv[2])\n"
    "print('REPORT ' + json.dumps(grade_csv(Path(sys.argv[1]), competition).to_dict(), default=str))\n"
)


def prepared_dir(data_dir, competition):
    return Path(data_dir).expanduser() / competition / "prepared" / "public"


def grade(python, submission, competition, data_dir):
    command = [
        str(Path(python).expanduser()),
        "-c",
        GRADE_SCRIPT,
        str(submission),
        competition,
        str(data_dir),
    ]
    finished = subprocess.run(command, capture_output=True, text=True, check=False)
    for line in finished.stdout.splitlines():
        if line.startswith("REPORT "):
            return json.loads(line[len("REPORT ") :])
    raise RuntimeError("mlebench grading failed:\n" + finished.stderr[-2000:])


def run_competition(competition, data_dir, python):
    spec = COMPETITIONS[competition]
    folder = prepared_dir(data_dir, competition)
    if not (folder / "train.csv").exists():
        raise FileNotFoundError(
            "Prepared data not found in "
            + str(folder)
            + ". Run: mlebench prepare -c "
            + competition
            + " --data-dir "
            + str(data_dir)
        )
    started = time.time()
    train = pd.read_csv(folder / "train.csv")
    test = pd.read_csv(folder / "test.csv")
    print(competition + ": " + str(len(train)) + " train rows, " + str(len(test)) + " test rows")
    submission, details = tabular.solve(spec, train, test)
    path = Path(tempfile.mkdtemp()) / (competition + ".submission.csv")
    submission.to_csv(path, index=False)
    print("  validation", details["validationScores"], "chosen:", details["chosenModel"])
    report = grade(python, path, competition, data_dir)
    print("  test score", report.get("score"), "any medal:", report.get("any_medal"))
    return dict(
        details,
        competition=competition,
        seconds=round(time.time() - started),
        report=report,
    )


def number(value, digits=4):
    if value is None:
        return "—"
    return ("{:." + str(digits) + "f}").format(float(value))


def medal_of(report):
    for name in ["gold", "silver", "bronze"]:
        if report.get(name + "_medal"):
            return name
    return "none"


def build_doc(results):
    rows = results.get("mlebench", [])
    lines = [
        "# Public agent benchmarks (P1)",
        "",
        "| Owner | Branch | WBS | Status |",
        "|---|---|---|---|",
        "| Member 2 — AI Discovery & Feasibility | `feature/ai-discovery` | 5.2.7 | "
        + ("MLE-bench Lite subset recorded" if rows else "Runner ready; not run yet")
        + " |",
        "",
        "Tali'a's analysis tools are run on small subsets of public benchmarks. Scores are reported next"
        " to the"
        " published references with the subset size stated; a subset score is not comparable to a"
        " full-benchmark"
        " score.",
        "",
        "| Suite | Task ids | Subset size | Score | Published reference |",
        "|---|---|---|---|---|",
    ]
    if rows:
        medals = len([row for row in rows if row["report"].get("any_medal")])
        median = len([row for row in rows if row["report"].get("above_median")])
        ids = ", ".join("`" + row["competition"] + "`" for row in rows)
        score = (
            str(medals)
            + " of "
            + str(len(rows))
            + " with a medal; "
            + str(median)
            + " of "
            + str(len(rows))
            + " above the leaderboard median"
        )
        lines.append(
            "| MLE-bench Lite | "
            + ids
            + " | "
            + str(len(rows))
            + " of "
            + str(LITE_SIZE)
            + " competitions | "
            + score
            + " | "
            + "; ".join(PUBLISHED)
            + " |"
        )
    else:
        lines.append(
            "| MLE-bench Lite | "
            + ", ".join("`" + name + "`" for name in COMPETITIONS)
            + " | 2 of 22 competitions | not run yet | "
            + "; ".join(PUBLISHED)
            + " |"
        )
    for label in AGENT_SUITES.values():
        lines.append(
            "| "
            + label
            + " | — | — | not run: needs a code-execution sandbox for the agent (see below) | — |"
        )
    if rows:
        lines += [
            "",
            "## MLE-bench Lite detail",
            "",
            "Run on "
            + results["runAt"][:10]
            + ". Data prepared with `mlebench prepare` (the benchmark's own train/test"
            " split of Kaggle's training data) and graded with the official `mlebench` grader against the"
            " Kaggle"
            " leaderboard.",
            "",
            "| Competition | Metric | Model chosen on validation | Test score | Median | Bronze | Gold |"
            " Medal |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for row in rows:
            report = row["report"]
            lines.append(
                "| `"
                + row["competition"]
                + "` | "
                + row["validationMetric"]
                + " | "
                + row["chosenModel"]
                + " | "
                + number(report.get("score"))
                + " | "
                + number(report.get("median_threshold"))
                + " | "
                + number(report.get("bronze_threshold"))
                + " | "
                + number(report.get("gold_threshold"))
                + " | "
                + medal_of(report)
                + " |"
            )
        lines += ["", "Validation scores per model (20% held out from the training split):", ""]
        for row in rows:
            scores = ", ".join(name + " " + number(value) for name, value in row["validationScores"].items())
            lines.append("- `" + row["competition"] + "`: " + scores + ".")
    lines += [
        "",
        "## How the subset was chosen",
        "",
        "- MLE-bench Lite is the benchmark's low-complexity split of 22 Kaggle competitions. The two"
        " tabular ones that"
        " match what Tali'a's feasibility models do (gradient boosting and XGBoost compared against a simple"
        " baseline on a held-out split) were picked: `nomad2018-predict-transparent-conductors`"
        " (regression) and"
        " `tabular-playground-series-may-2022` (binary classification), the two smallest tabular"
        " competitions in"
        " Lite. Most other Lite competitions are image, audio or text tasks outside Tali'a's scope; the two"
        " remaining tabular ones (`tabular-playground-series-dec-2021`, `new-york-city-taxi-fare-prediction`)"
        " are much larger and can be added to `COMPETITIONS` later.",
        "- DABstep (450 tasks, 72 easy) and DA-Code (500 tasks) are agent benchmarks: each task needs an"
        " agent that"
        " writes and runs code. DABstep test answers are withheld and scored by its online leaderboard."
        " Running"
        " them needs a code-execution sandbox (Member 1's sandbox, Docker) and a Claude budget, so they"
        " are not run"
        " yet.",
        "",
        "## How to run",
        "",
        "```",
        "git clone https://github.com/openai/mle-bench.git ~/mle-bench",
        "cd ~/mle-bench && git lfs fetch --all && git lfs pull",
        "python3 -m venv ~/mlebench-venv && ~/mlebench-venv/bin/pip install -e ~/mle-bench",
        "~/mlebench-venv/bin/mlebench prepare -c nomad2018-predict-transparent-conductors --data-dir"
        " ~/mlebench-data",
        "~/mlebench-venv/bin/mlebench prepare -c tabular-playground-series-may-2022 --data-dir"
        " ~/mlebench-data",
        "cd <talia>/apps/api",
        "uv run python -m bench.public.run_public --suite mlebench --data-dir ~/mlebench-data"
        " --mlebench-python ~/mlebench-venv/bin/python",
        "```",
        "",
        "`mlebench prepare` needs a Kaggle account: put `kaggle.json` in `~/.kaggle/` and accept each"
        " competition's"
        " rules on kaggle.com first. Results are saved in `apps/api/bench/public/results/` and this page"
        " is rewritten.",
        "",
    ]
    return "\n".join(lines)


def main(argv):
    parser = argparse.ArgumentParser(prog="run_public")
    parser.add_argument("--suite", choices=["mlebench", "dabstep", "dacode"], required=True)
    parser.add_argument("--data-dir", default="~/mlebench-data")
    parser.add_argument("--mlebench-python", default="~/mlebench-venv/bin/python")
    parser.add_argument("--competitions", default=",".join(COMPETITIONS))
    parser.add_argument("--doc-only", action="store_true")
    args = parser.parse_args(argv)
    results_path = RESULTS_DIR / "results.json"
    results = {"runAt": datetime.now(UTC).isoformat(), "mlebench": []}
    if results_path.exists():
        with open(results_path, encoding="utf-8") as file:
            results = json.load(file)
    if args.suite in AGENT_SUITES:
        print(
            AGENT_SUITES[args.suite]
            + " needs an agent with a code-execution sandbox; it is not available yet."
        )
        return 2
    if not args.doc_only:
        rows = []
        for competition in args.competitions.split(","):
            rows.append(
                run_competition(competition.strip(), Path(args.data_dir).expanduser(), args.mlebench_python)
            )
        results = {"runAt": datetime.now(UTC).isoformat(), "mlebench": rows}
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        with open(results_path, "w", encoding="utf-8") as file:
            json.dump(results, file, ensure_ascii=False, indent=2)
            file.write("\n")
    DOC_PATH.write_text(build_doc(results), encoding="utf-8")
    print("wrote", DOC_PATH)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
