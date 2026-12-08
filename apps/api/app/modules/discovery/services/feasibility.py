import hashlib
import json

import pandas as pd

from app.modules.discovery import core_bridge, data_bridge, repository
from app.modules.discovery.core_bridge import AppError, LlmError
from app.modules.discovery.ml import runner, timeseries
from app.modules.discovery.ml.split import InsufficientDataError
from app.modules.discovery.schemas import FeasibilityJudgment, FeasibilityResult
from app.modules.discovery.services import data_profile
from app.modules.discovery.services import problem as problem_service
from app.modules.discovery.services.feasibility_text import say
from app.modules.discovery.services.fields import mask_personal_data

PROMPT = ("feasibility", 1)
MARGIN = 0.10
F1_MARGIN = 0.10
DATA_KEYS = ["data_available", "target_defined", "history_sufficient", "features_relevant"]
MODEL_CACHE = {}
STAFFING_WORDS = ["staff", "nurse", "doctor", "roster", "shift", "موظف", "ممرض", "طبيب", "مناوب", "كادر"]


def project_locale(project_id, locale):
    if locale in ("en", "ar"):
        return locale
    interview = repository.get_interview(project_id)
    if interview is not None and interview.get("locale") in ("en", "ar"):
        return interview["locale"]
    return "en"


def criterion(key, status, note):
    return {"key": key, "status": status, "note": note}


def choose_task(problem, prof):
    if prof.target_col and prof.target_numeric and prof.date_col:
        return "forecasting"
    if prof.target_col:
        return "classification"
    task = problem.get("potentialAiTask")
    if task in ("forecasting", "regression", "classification"):
        return task
    return "unknown"


def data_criteria(dataset, prof, problem, task, locale):
    result = {}
    if dataset is None:
        result["data_available"] = criterion("data_available", "fail", say(locale, "data_none"))
    elif prof.rows < 100:
        result["data_available"] = criterion(
            "data_available", "fail", say(locale, "data_fail", rows=f"{prof.rows:,}")
        )
    elif prof.rows < 500:
        result["data_available"] = criterion(
            "data_available",
            "warn",
            say(locale, "data_warn", rows=f"{prof.rows:,}", columns=len(prof.columns)),
        )
    else:
        result["data_available"] = criterion(
            "data_available",
            "pass",
            say(locale, "data_pass", rows=f"{prof.rows:,}", columns=len(prof.columns)),
        )
    target_text = (problem.get("targetVariable") or "").strip()
    if prof is not None and prof.target_col:
        result["target_defined"] = criterion(
            "target_defined", "pass", say(locale, "target_pass", column=prof.target_col)
        )
    elif not target_text:
        result["target_defined"] = criterion("target_defined", "fail", say(locale, "target_empty"))
    else:
        result["target_defined"] = criterion(
            "target_defined", "fail", say(locale, "target_fail", target=target_text)
        )
    result["history_sufficient"] = history_criterion(prof, task, locale)
    result["features_relevant"] = features_criterion(prof, task, locale)
    return result


def history_criterion(prof, task, locale):
    if prof is None or not prof.date_col:
        return criterion("history_sufficient", "fail", say(locale, "history_no_date"))
    days = prof.span_days
    if task == "forecasting":
        seasons = len(prof.seasons)
        if days >= 708 and seasons >= 2:
            note = say(
                locale,
                "history_forecast_pass",
                days=f"{days:,}",
                start=prof.first_date,
                end=prof.last_date,
                seasons=seasons,
            )
            return criterion("history_sufficient", "pass", note)
        if days >= 354:
            return criterion(
                "history_sufficient",
                "warn",
                say(locale, "history_forecast_warn", days=f"{days:,}", seasons=seasons),
            )
        return criterion("history_sufficient", "fail", say(locale, "history_forecast_fail", days=f"{days:,}"))
    if days >= 365:
        note = say(locale, "history_class_pass", days=f"{days:,}", start=prof.first_date, end=prof.last_date)
        return criterion("history_sufficient", "pass", note)
    if days >= 180:
        return criterion("history_sufficient", "warn", say(locale, "history_class_warn", days=f"{days:,}"))
    return criterion("history_sufficient", "fail", say(locale, "history_class_fail", days=f"{days:,}"))


def features_criterion(prof, task, locale):
    if prof is None or not prof.feature_columns:
        return criterion("features_relevant", "fail", say(locale, "features_none"))
    names = ", ".join(prof.feature_columns[:5])
    if len(prof.feature_columns) > 5:
        names = names + ", …"
    note = say(
        locale, "features_note", count=len(prof.feature_columns), names=names, missing=prof.missing_percent
    )
    if task == "forecasting":
        note = note + " " + say(locale, "features_calendar")
    if prof.missing_percent > 30:
        return criterion("features_relevant", "fail", note + " " + say(locale, "features_high_missing"))
    if prof.missing_percent > 10:
        return criterion("features_relevant", "warn", note)
    return criterion("features_relevant", "pass", note)


def judge_scripted(prof, problem, task, locale):
    filled = 0
    for key in ("decisionToImprove", "decisionMaker", "decisionFrequency"):
        if str(problem.get(key) or "").strip():
            filled = filled + 1
    if filled == 3:
        fit_status = "pass"
        fit_note = say(locale, "fit_pass")
    else:
        fit_status = "warn"
        fit_note = say(locale, "fit_warn")
    hints = []
    if prof is not None:
        hints = prof.hints
    if hints:
        hint = hints[0]
        rule_status = "fail"
        rule_note = say(locale, "rule_hint", **hint)
        rule_text = say(locale, "rule_hint_text", cause=hint["cause"], value=hint["value"])
    elif task == "forecasting":
        rule_status = "warn"
        rule_note = say(locale, "rule_forecast")
        rule_text = say(locale, "rule_forecast_text")
    elif task in ("classification", "regression"):
        rule_status = "warn"
        rule_note = say(locale, "rule_class")
        rule_text = say(locale, "rule_class_text")
    else:
        rule_status = "pass"
        rule_note = say(locale, "rule_none")
        rule_text = say(locale, "rule_class_text")
    return FeasibilityJudgment(
        business_fit_status=fit_status,
        business_fit_note=fit_note,
        rule_alternative_status=rule_status,
        rule_alternative_note=rule_note,
        rule_alternative=rule_text,
        next_steps=[],
        limitations=[],
    )


def problem_lines(problem):
    lines = []
    for key in (
        "businessObjective",
        "decisionToImprove",
        "decisionMaker",
        "decisionFrequency",
        "currentProcess",
        "targetVariable",
        "potentialAiTask",
        "painPoints",
        "constraints",
        "successCriteria",
    ):
        value = problem.get(key)
        if isinstance(value, list):
            value = "; ".join(str(item) for item in value)
        lines.append("- " + key + ": " + mask_personal_data(str(value or "")))
    return lines


def model_lines(report):
    if report is None:
        return ["- No models were run."]
    lines = []
    for item in report.evaluations:
        delta = ""
        if item.delta_vs_naive is not None:
            delta = " (difference from the naive baseline: " + str(item.delta_vs_naive) + ")"
        lines.append("- " + item.label + ": " + item.metric + " " + str(item.value) + delta)
    for note in report.notes:
        lines.append("- Note: " + note)
    return lines


def judge_live(prof, problem, criteria, report, task, locale, project_id=None):
    prompt = core_bridge.load_prompt(PROMPT[0], PROMPT[1])
    lines = ["WRITE IN: " + ("Arabic" if locale == "ar" else "English"), "", "PROBLEM STATEMENT"]
    lines = lines + problem_lines(problem)
    lines = lines + ["", "SUGGESTED TASK: " + task, "", "DATA SUMMARY (no rows are shared)"]
    if prof is None:
        lines.append("No dataset is connected.")
    else:
        lines.append(prof.summary())
    lines = lines + ["", "DETERMINISTIC CHECKS"]
    for key in DATA_KEYS:
        lines.append("- " + key + ": " + criteria[key]["status"] + ". " + criteria[key]["note"])
    lines = lines + ["", "MODEL RESULTS (measured on a time-ordered holdout)"] + model_lines(report)
    user = "\n".join(lines)
    answer = core_bridge.complete_structured(
        FeasibilityJudgment, prompt, user, route="feasibility", effort="low", project_id=project_id
    )
    return answer.output, answer.prompt_version


def clearly_better(report):
    if report is None or report.best is None or report.naive is None:
        return False
    if report.metric == "F1":
        return report.best.value >= report.naive.value + F1_MARGIN
    return report.best.value <= report.naive.value * (1 - MARGIN)


def decide(criteria, report):
    if criteria["rule_alternative"]["status"] == "fail":
        return "no_go", "rule"
    if criteria["business_fit"]["status"] == "fail":
        return "no_go", "fit"
    for key in DATA_KEYS:
        if criteria[key]["status"] == "fail":
            return "needs_more_data", key
    if report is None or report.best is None:
        return "needs_more_data", "models"
    if clearly_better(report):
        return "go", "models"
    return "no_go", "weak"


def recommended_baseline(decision, reason, report, locale):
    if decision == "go":
        if report.metric == "F1":
            return say(
                locale,
                "baseline_go_f1",
                label=report.best.label,
                value=report.best.value,
                naive=report.naive.value,
            )
        percent = round((1 - report.best.value / report.naive.value) * 100)
        return say(
            locale,
            "baseline_go",
            label=report.best.label,
            value=report.best.value,
            naive=report.naive.value,
            percent=percent,
        )
    if decision == "no_go" and reason == "weak" and report is not None and report.naive is not None:
        return say(locale, "baseline_weak", naive=report.naive.value)
    if decision == "no_go":
        return say(locale, "baseline_rule")
    return say(locale, "baseline_more_data")


def mentions_staffing(problem):
    text = (
        str(problem.get("decisionToImprove") or "") + " " + str(problem.get("targetVariable") or "")
    ).lower()
    for word in STAFFING_WORDS:
        if word in text:
            return True
    return False


def asks_per_shift(problem):
    text = str(problem.get("targetVariable") or "").lower()
    return "shift" in text or "مناوب" in text or "وردي" in text


def shift_column(dataset):
    for column in dataset.frame.columns:
        name = str(column).lower()
        if name in ("shift", "shift_name", "المناوبة") and not pd.api.types.is_numeric_dtype(
            dataset.frame[column]
        ):
            return column
    return None


def has_shift_column(dataset):
    return shift_column(dataset) is not None


def build_limitations(dataset, prof, problem, report, task, locale, insufficient):
    items = []
    if dataset is not None and dataset.source == "stand_in":
        items.append(say(locale, "lim_stand_in"))
    if task == "forecasting" and mentions_staffing(problem):
        items.append(say(locale, "lim_staffing"))
        if prof is not None and prof.group_col and asks_per_shift(problem) and not has_shift_column(dataset):
            items.append(say(locale, "lim_per_day", group=prof.group_col))
    if report is not None and report.season:
        items.append(say(locale, "lim_season"))
    if report is not None and report.test_rows:
        if report.metric == "F1":
            items.append(
                say(
                    locale,
                    "lim_holdout_class",
                    rows=f"{report.test_rows:,}",
                    start=report.holdout_start,
                    end=report.holdout_end,
                )
            )
        else:
            items.append(
                say(
                    locale,
                    "lim_holdout",
                    start=report.holdout_start,
                    end=report.holdout_end,
                    rows=f"{report.test_rows:,}",
                    horizon=prof.horizon,
                )
            )
            if report.evaluations and any(item.model == "prophet" for item in report.evaluations):
                items.append(say(locale, "lim_prophet", block=timeseries.block_days(), horizon=prof.horizon))
        for note in report.notes:
            items.append(say(locale, "lim_model", reason=note))
    if insufficient:
        items.append(say(locale, "lim_insufficient", reason=insufficient))
    return items


def build_next_steps(decision, reason, dataset, problem, task, criteria, locale):
    items = []
    target = (problem.get("targetVariable") or "").strip()
    if decision == "go":
        if task == "forecasting" and mentions_staffing(problem):
            items.append(say(locale, "next_staffing"))
        items.append(say(locale, "next_review"))
    if reason == "rule":
        items.append(say(locale, "next_rule"))
    if reason == "weak":
        items.append(say(locale, "next_weak"))
    if dataset is None:
        items.append(say(locale, "next_data"))
    if criteria["target_defined"]["status"] == "fail" and target:
        items.append(say(locale, "next_target", target=target))
    if criteria["history_sufficient"]["status"] == "fail" and dataset is not None:
        items.append(say(locale, "next_history"))
    if dataset is not None and dataset.source == "stand_in":
        items.append(say(locale, "next_real_data"))
    return items


def unique(items):
    result = []
    for item in items:
        if item and item not in result:
            result.append(item)
    return result


def data_fingerprint(dataset):
    """Changes only when the data does. The data module rewrites its file on every call, so the
    file's time would make every result look out of date."""
    return hashlib.sha256(dataset.frame.to_csv(index=False).encode("utf-8")).hexdigest()


def cache_key(problem, dataset, locale, models):
    parts = [
        str(problem.get("version")),
        str(problem.get("approvedAt")),
        locale,
        ",".join(models),
        core_bridge.llm_mode(),
    ]
    if dataset is None:
        parts.append("no-data")
    else:
        parts.append(dataset.source)
        parts.append(str(dataset.path))
        parts.append(data_fingerprint(dataset))
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:24]


def emit(project_id, action, status, progress=None, simulated=True):
    core_bridge.emit_event(project_id, action, status, progress=progress, simulated=simulated)


def model_cache_key(dataset, prof, task, models):
    parts = [str(dataset.path), data_fingerprint(dataset), task, ",".join(models)]
    parts = parts + [str(prof.date_col), str(prof.target_col), str(prof.group_col), str(prof.horizon)]
    return "|".join(parts)


def run_models(dataset, prof, task, models, progress, refresh=False):
    key = model_cache_key(dataset, prof, task, models)
    if not refresh and key in MODEL_CACHE:
        return MODEL_CACHE[key]
    report = train_models(dataset, prof, task, models, progress)
    MODEL_CACHE[key] = report
    return report


def per_shift_frame(dataset, group_col):
    shift = shift_column(dataset)
    if shift is None:
        return dataset.frame, group_col
    frame = dataset.frame.copy()
    if group_col:
        frame["_series"] = frame[group_col].astype(str) + " · " + frame[shift].astype(str)
    else:
        frame["_series"] = frame[shift].astype(str)
    return frame, "_series"


def train_models(dataset, prof, task, models, progress):
    if task == "forecasting":
        frame, group_col = per_shift_frame(dataset, prof.group_col)
        spec = runner.DatasetSpec(prof.date_col, prof.target_col, group_col, prof.region_col, prof.horizon)
        return runner.run_forecasting(frame, spec, models, progress)
    spec = runner.DatasetSpec(prof.date_col, prof.target_col, task="classification")
    return runner.run_classification(dataset.frame, spec, progress)


def assess(project_id, locale=None, refresh=False, models=None):
    problem = problem_service.get_approved(project_id)
    if problem is None:
        raise AppError(
            "VALIDATION",
            "Approve the problem statement before assessing feasibility.",
            {"needsApproval": True},
        )
    locale = project_locale(project_id, locale)
    models = models or runner.wanted_models()
    project = core_bridge.get_project(project_id) or {}
    dataset = data_bridge.load_dataset(project_id, project.get("demo"))
    key = cache_key(problem, dataset, locale, models)
    if not refresh:
        cached = repository.get_feasibility(project_id, locale)
        if cached is not None and cached["cache_key"] == key:
            return cached["data"]
    simulated = dataset is None or dataset.source == "stand_in" or not core_bridge.has_real_gateway()
    emit(project_id, "Checking data readiness", "running", 0.1, simulated)
    prof = None
    if dataset is not None:
        prof = data_profile.profile(dataset.frame, problem)
    else:
        prof = data_profile.DataProfile()
    task = choose_task(problem, prof)
    criteria = data_criteria(dataset, prof, problem, task, locale)
    report = None
    insufficient = None
    data_ok = all(criteria[key]["status"] != "fail" for key in DATA_KEYS)
    if dataset is not None and data_ok:

        def progress(message, fraction):
            emit(project_id, message, "running", fraction, simulated)

        try:
            report = run_models(dataset, prof, task, models, progress, refresh)
        except InsufficientDataError as error:
            insufficient = str(error)
    judged_by_llm = False
    if core_bridge.is_live():
        emit(project_id, "Asking Claude about business fit and simpler rules", "running", 0.9, simulated)
        try:
            judgment, _version = judge_live(prof, problem, criteria, report, task, locale, project_id)
            judged_by_llm = True
        except LlmError:
            judgment = judge_scripted(prof, problem, task, locale)
            judgment.business_fit_status = "warn"
            judgment.business_fit_note = say(locale, "llm_failed") + " " + judgment.business_fit_note
    else:
        judgment = judge_scripted(prof, problem, task, locale)
    criteria["business_fit"] = criterion(
        "business_fit", judgment.business_fit_status, judgment.business_fit_note
    )
    criteria["rule_alternative"] = criterion(
        "rule_alternative", judgment.rule_alternative_status, judgment.rule_alternative_note
    )
    decision, reason = decide(criteria, report)
    suggested = task if task in ("forecasting", "classification", "regression") else "unknown"
    if reason == "rule":
        suggested = "rule_based"
    if dataset is not None and dataset.source == "stand_in":
        origin = "simulated"
    elif judged_by_llm:
        origin = core_bridge.live_origin()
    else:
        origin = "computed"
    limitations = (
        build_limitations(dataset, prof, problem, report, task, locale, insufficient) + judgment.limitations
    )
    next_steps = judgment.next_steps + build_next_steps(
        decision, reason, dataset, problem, task, criteria, locale
    )
    result = {
        "projectId": project_id,
        "decision": decision,
        "criteria": [
            criteria["data_available"],
            criteria["target_defined"],
            criteria["history_sufficient"],
            criteria["features_relevant"],
            criteria["business_fit"],
            criteria["rule_alternative"],
        ],
        "suggestedTask": suggested,
        "recommendedBaseline": recommended_baseline(decision, reason, report, locale),
        "ruleAlternative": judgment.rule_alternative,
        "evaluations": [item.model_dump(by_alias=True) for item in (report.evaluations if report else [])],
        "limitations": unique(limitations),
        "nextSteps": unique(next_steps),
        "origin": origin,
    }
    clean = FeasibilityResult.model_validate(result).model_dump(by_alias=True)
    repository.save_feasibility(project_id, locale, key, clean, core_bridge.now_iso())
    emit(project_id, "Feasibility decision: " + decision, "succeeded", 1.0, simulated)
    return clean


def latest(project_id, locale="en"):
    cached = repository.get_feasibility(project_id, locale)
    if cached is None:
        return None
    return cached["data"]


def summary_for_prompt(result):
    return json.dumps(
        {
            "decision": result["decision"],
            "criteria": result["criteria"],
            "evaluations": result["evaluations"],
        },
        ensure_ascii=False,
    )
