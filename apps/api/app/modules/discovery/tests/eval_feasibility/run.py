import os
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

from app.modules.discovery import core_bridge, data_bridge, repository, stubs
from app.modules.discovery.services import feasibility
from app.modules.discovery.tests.eval_feasibility import datasets
from app.modules.discovery.tests.eval_interview.run import (
    cell,
    fresh_database,
    load_json,
    number,
    prompt_id,
    run_cost,
    write_json,
)

EVAL_DIR = Path(__file__).resolve().parent
MODULE_DIR = EVAL_DIR.parents[1]
FIXTURES_DIR = MODULE_DIR / "fixtures"
DOC_PATH = MODULE_DIR.parents[4] / "docs" / "eval-feasibility.md"
RESULTS_DIR = EVAL_DIR / "results"
EVAL_MODELS = "naive_seasonal,linear_regression,gradient_boosting,xgboost"
APPROVED_AT = "2026-12-06T08:00:00Z"
DECISIONS = ["go", "no_go", "needs_more_data"]
CATEGORY_NAMES = {
    "ml_helps": "ML helps",
    "rule_wins": "A simple rule wins",
    "missing_target": "Missing target",
    "short_history": "Too little history",
}
REASON_NAMES = {
    "rule_alternative": "a simple rule explains the outcome",
    "business_fit": "no clear business decision",
    "data_available": "not enough rows",
    "target_defined": "target missing from the data or the problem statement",
    "history_sufficient": "history too short",
    "features_relevant": "no usable features",
}


def load_cases():
    return load_json(EVAL_DIR / "cases.json")["cases"]


def blank_problem():
    return {
        "businessObjective": "",
        "decisionMaker": "",
        "decisionToImprove": "",
        "currentProcess": "",
        "constraints": [],
        "decisionFrequency": "",
        "successCriteria": [],
        "potentialAiTask": "",
        "targetVariable": "",
        "stakeholders": [],
        "painPoints": [],
        "businessImpact": "",
        "summary": "",
        "assumptions": [],
        "missingInformation": [],
        "initialRecommendation": "",
        "origin": "simulated",
    }


def base_problem(name, cases):
    if name in ("demo_a", "demo_c"):
        return load_json(FIXTURES_DIR / ("problem." + name + ".json"))
    problem = blank_problem()
    for case in cases:
        if case["id"] == name:
            problem.update(case["problem"])
    return problem


def approved_problem(case, cases, project_id):
    problem = base_problem(case["problemFrom"], cases)
    problem.update(case["problem"])
    problem["id"] = "prob_" + project_id
    problem["projectId"] = project_id
    problem["version"] = 1
    problem["status"] = "approved"
    problem["approvedAt"] = APPROVED_AT
    if not problem.get("summary"):
        problem["summary"] = problem.get("businessObjective", "")
    return problem


def make_frame(case):
    data = case["data"]
    return datasets.make(data["maker"], data.get("dateColumn"), data.get("lastDays"))


def reason_of(result):
    statuses = {}
    for item in result["criteria"]:
        statuses[item["key"]] = item["status"]
    for key in ["rule_alternative", "business_fit"]:
        if statuses.get(key) == "fail":
            return key
    for key in ["data_available", "target_defined", "history_sufficient", "features_relevant"]:
        if statuses.get(key) == "fail":
            return key
    if not result["evaluations"]:
        return "no_models"
    if result["decision"] == "go":
        return "models_beat_naive"
    return "models_not_better"


def model_numbers(result):
    naive = None
    best = None
    for item in result["evaluations"]:
        if item["metric"] not in ("MAE", "F1"):
            continue
        if item["model"] in ("naive_seasonal", "rule_based"):
            naive = item
            continue
        if item.get("value") is None:
            continue
        if best is None:
            best = item
        elif item["metric"] == "MAE" and item["value"] < best["value"]:
            best = item
        elif item["metric"] == "F1" and item["value"] > best["value"]:
            best = item
    if naive is None or best is None:
        return None
    return {
        "metric": naive["metric"],
        "naive": naive["value"],
        "naiveLabel": naive["label"],
        "best": best["value"],
        "bestLabel": best["label"],
    }


def statuses_of(result):
    statuses = {}
    for item in result["criteria"]:
        statuses[item["key"]] = item["status"]
    return statuses


def run_case(case, cases, folder):
    project_id = "eval_" + case["id"]
    frame = make_frame(case)
    path = Path(folder) / (case["id"] + ".csv")
    frame.to_csv(path, index=False)
    stubs.save_project({"id": project_id, "name": case["title"], "demo": None})
    repository.save_problem_row(approved_problem(case, cases, project_id), APPROVED_AT)

    def loader(wanted_id, demo=None):
        return data_bridge.LoadedDataset(frame, "eval", path)

    original = data_bridge.load_dataset
    data_bridge.load_dataset = loader
    started = time.time()
    try:
        result = feasibility.assess(project_id, "en", refresh=True)
    finally:
        data_bridge.load_dataset = original
    seconds = round(time.time() - started, 1)
    reason = reason_of(result)
    return {
        "id": case["id"],
        "category": case["category"],
        "title": case["title"],
        "rows": int(len(frame)),
        "expected": case["expected"],
        "decision": result["decision"],
        "correct": result["decision"] == case["expected"],
        "reason": reason,
        "criteria": statuses_of(result),
        "models": model_numbers(result),
        "ruleAlternative": result["ruleAlternative"],
        "seconds": seconds,
    }


def accuracy_of(rows):
    if not rows:
        return None
    correct = 0
    for row in rows:
        if row["correct"]:
            correct = correct + 1
    return round(correct / len(rows), 2)


def run(live, only=None):
    started = datetime.now(UTC).isoformat()
    folder = tempfile.mkdtemp()
    fresh_database(folder, "feasibility_eval")
    cases = load_cases()
    rows = []
    for case in cases:
        if only and case["id"] not in only:
            continue
        print("assessing", case["id"])
        row = run_case(case, cases, folder)
        print("  expected", row["expected"], "got", row["decision"], "(" + row["reason"] + ")")
        rows.append(row)
    return {
        "mode": "live" if live else "mock",
        "runAt": started,
        "judge": prompt_id(feasibility.PROMPT) if live else "fixed rules (no LLM)",
        "model": str(core_bridge.setting("llm_model") or "") if live else "none",
        "trainedModels": os.environ.get("DISCOVERY_MODELS", EVAL_MODELS).split(","),
        "cases": rows,
        "accuracy": accuracy_of(rows),
        "costUsd": run_cost(started) if live else 0.0,
    }


def decision_name(value):
    return {"go": "Go", "no_go": "No-Go", "needs_more_data": "Needs more data"}.get(value, str(value))


def reason_text(row):
    if row["reason"] in REASON_NAMES:
        return REASON_NAMES[row["reason"]]
    models = row.get("models")
    if models is None:
        return "no model results"
    text = (
        models["bestLabel"]
        + " "
        + models["metric"]
        + " "
        + number(models["best"])
        + " vs "
        + models["naiveLabel"]
        + " "
        + number(models["naive"])
    )
    if row["reason"] == "models_beat_naive":
        return "models clearly better: " + text
    return "models not clearly better: " + text


def category_lines(rows):
    lines = ["| Kind of case | Cases | Correct |", "|---|---|---|"]
    for key in CATEGORY_NAMES:
        total = 0
        correct = 0
        for row in rows:
            if row["category"] == key:
                total = total + 1
                if row["correct"]:
                    correct = correct + 1
        if total:
            lines.append("| " + CATEGORY_NAMES[key] + " | " + str(total) + " | " + str(correct) + " |")
    return lines


def confusion_lines(rows):
    lines = [
        "| Expected ↓ / Got → | Go | No-Go | Needs more data |",
        "|---|---|---|---|",
    ]
    for expected in DECISIONS:
        cells = []
        for got in DECISIONS:
            count = 0
            for row in rows:
                if row["expected"] == expected and row["decision"] == got:
                    count = count + 1
            cells.append(str(count))
        lines.append("| " + decision_name(expected) + " | " + " | ".join(cells) + " |")
    return lines


def results_section(results, explanations, cases):
    rows = results["cases"]
    why = {}
    for case in cases:
        why[case["id"]] = case["whyExpected"]
    correct = 0
    for row in rows:
        if row["correct"]:
            correct = correct + 1
    lines = [
        "Run: " + results["runAt"][:16].replace("T", " ") + " UTC · mode: " + results["mode"],
        "",
        "Business fit and simple-rule check: " + results["judge"] + ".",
        "",
        "Models trained: " + ", ".join(results["trainedModels"]) + ".",
        "",
        "**Accuracy: "
        + str(correct)
        + " of "
        + str(len(rows))
        + " correct ("
        + str(round((results["accuracy"] or 0) * 100))
        + "%)**",
        "",
    ]
    if results["mode"] == "live":
        lines.append("Cost of the run: $" + number(results.get("costUsd")) + ".")
        lines.append("")
    lines = lines + [
        "| Case | Kind | Rows | Expected | Got | Correct | Main reason |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            "| "
            + cell(row["title"], 80)
            + " | "
            + CATEGORY_NAMES.get(row["category"], row["category"])
            + " | "
            + "{:,}".format(row["rows"])
            + " | "
            + decision_name(row["expected"])
            + " | "
            + decision_name(row["decision"])
            + " | "
            + ("yes" if row["correct"] else "**no**")
            + " | "
            + cell(reason_text(row), 160)
            + " |"
        )
    lines = lines + ["", "By kind of case:", ""] + category_lines(rows)
    lines = lines + ["", "Expected against actual decision:", ""] + confusion_lines(rows)
    lines = lines + ["", "### Wrong decisions", ""]
    wrong = [row for row in rows if not row["correct"]]
    if not wrong:
        lines.append("None. Every case got the expected decision.")
    for row in wrong:
        note = explanations.get(results["mode"], {}).get(row["id"], "")
        lines.append("**" + row["title"] + "**: expected " + decision_name(row["expected"]))
        lines.append("and got " + decision_name(row["decision"]) + ".")
        lines.append("")
        lines.append("- Why we expected it: " + why.get(row["id"], ""))
        lines.append("- What happened: " + reason_text(row) + ".")
        lines.append("- Explanation: " + (note or "NOT EXPLAINED YET"))
        lines.append("")
    return lines


def build_doc(mock, live, explanations, cases):
    lines = [
        "# Go / No-Go decision accuracy (WBS 5.2.5)",
        "",
        "This file is written by `apps/api/app/modules/discovery/tests/eval_feasibility/run.py`."
        " Do not edit the tables by hand.",
        "",
        "## What is measured",
        "",
        "The feasibility step (WBS 2.5.1) ends with one of three decisions: **Go**, **No-Go** or"
        " **Needs more data**. This eval runs it on 10 cases where the right answer is known in advance"
        " and counts how often it agrees.",
        "",
        "- 3 cases where machine learning should help (expected Go).",
        "- 3 cases where a simple rule or copying last year is enough (expected No-Go).",
        "- 2 cases where the target is missing (expected Needs more data).",
        "- 2 cases with too little history (expected Needs more data).",
        "",
        "Demo A uses the Data module's model-ready file (`apps/api/data/demo_a`) and Demo C the permits demo"
        " file. The other datasets are generated by `datasets.py` with fixed"
        " seeds, so every run sees the same data. Each case gets an approved problem statement"
        " (`cases.json`) and goes through the same `assess` function the product uses.",
        "",
        "The expected decisions and the reasons for them were written before the first run. On 6 December"
        " the Demo A cases were switched to the Data module's file (14 days around Hajj in each season, per"
        " hospital and shift); their expected decisions were kept and the reasons were reworded for that"
        " file.",
        "",
        "## Setup",
        "",
        "- The time split, the naive baseline and the 10% rule are the product's own"
        " (see `services/feasibility.py`).",
        "- Four models are trained per case: naive seasonal (or majority class), linear or logistic"
        " regression, gradient boosting and XGBoost. AutoGluon, LSTM and Prophet are left out to keep the"
        " run to a few minutes. They could only make the best model better, so they could only change"
        " a No-Go caused by weak models into a Go.",
        "- When a file only covers short windows around Hajj, there is no recent history to use, so the"
        " models learn from earlier seasons and the season's total number of pilgrims (GASTAT). The"
        " pilgrim total of the season being forecast is treated as known in advance. The baseline is"
        " unchanged: the same Hijri day last year.",
        "- In mock mode the business-fit and simple-rule checks use the fixed rules. In live mode Claude"
        " answers them through the LLM gateway, as in the product.",
        "",
        "## Results (mock mode)",
        "",
    ]
    lines = lines + results_section(mock, explanations, cases)
    if live is not None:
        lines = lines + ["", "## Results (live mode, Claude judge)", ""]
        lines = lines + results_section(live, explanations, cases)
    lines = lines + [
        "",
        "## Limits",
        "",
        "- 10 cases is a small set. The result shows the decision logic behaves as designed on clear cases;"
        " it is not an accuracy estimate for every client.",
        "- The cases were written by the module author, who knows the rules. In mock mode the same fixed"
        " rules make the business-fit and simple-rule calls, so mock mode mainly checks that the rules and"
        " the 10% margin work end to end. The live run is the stronger test, because Claude makes those"
        " calls without seeing the expected answers.",
        "- Generated datasets are cleaner than real client files. Real files would also go through the"
        " Data Intelligence module first.",
        "",
        "## Run it again",
        "",
        "From `apps/api`:",
        "",
        "```",
        "uv run python -m app.modules.discovery.tests.eval_feasibility.run",
        "uv run python -m app.modules.discovery.tests.eval_feasibility.run --live",
        "uv run python -m app.modules.discovery.tests.eval_feasibility.run --doc-only",
        "```",
        "",
        "`--live` needs `LLM_MODE=live` and the API key in `apps/api/.env`. Explanations for wrong"
        " decisions go in `explanations.json` under the mode, then rebuild the doc with `--doc-only`.",
        "",
    ]
    return "\n".join(lines)


def rebuild_doc():
    mock = load_json(RESULTS_DIR / "mock.json")
    live = None
    if (RESULTS_DIR / "live.json").exists():
        live = load_json(RESULTS_DIR / "live.json")
    explanations = load_json(EVAL_DIR / "explanations.json")
    DOC_PATH.write_text(build_doc(mock, live, explanations, load_cases()), encoding="utf-8")
    print("wrote", DOC_PATH)


def main(argv):
    only = None
    for item in argv:
        if item.startswith("--cases="):
            only = item.split("=", 1)[1].split(",")
    if "--doc-only" in argv:
        rebuild_doc()
        return 0
    live = "--live" in argv
    if live and not core_bridge.is_live():
        print("Live mode needs LLM_MODE=live and ANTHROPIC_API_KEY in apps/api/.env.")
        return 1
    if not live:
        os.environ["LLM_MODE"] = "mock"
    if "--all-models" not in argv:
        os.environ["DISCOVERY_MODELS"] = EVAL_MODELS
    results = run(live, only)
    write_json(RESULTS_DIR / (results["mode"] + ".json"), results)
    print("accuracy:", results["accuracy"])
    rebuild_doc()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
