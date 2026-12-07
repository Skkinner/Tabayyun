import re

from app.modules.discovery import core_bridge, data_bridge
from app.modules.discovery.rag import ingest
from app.modules.discovery.rag import retrieve as rag_retrieve
from app.modules.discovery.services import data_profile
from app.modules.discovery.services import feasibility as feasibility_service
from app.modules.discovery.services import fields as field_rules
from app.modules.discovery.services import problem as problem_service
from app.modules.discovery.services.fields import mask_personal_data
from app.modules.discovery.services.report_text import say

PROBLEM_FIELDS = [
    "businessObjective",
    "decisionToImprove",
    "decisionMaker",
    "currentProcess",
    "decisionFrequency",
    "targetVariable",
    "potentialAiTask",
    "painPoints",
    "successCriteria",
    "constraints",
    "stakeholders",
    "businessImpact",
]
GOVERNANCE_QUERIES = [
    "sharing personal health data outside the organization",
    "data quality dimensions completeness accuracy consistency",
]
EXCERPT_LENGTH = 280
TASK_KEYS = ["forecasting", "classification", "regression", "clustering", "rule_based", "automation"]


def pick(item, *names):
    if item is None:
        return None
    for name in names:
        if isinstance(item, dict):
            if name in item and item[name] is not None:
                return item[name]
        else:
            value = getattr(item, name, None)
            if value is not None:
                return value
    return None


def whole(number):
    return f"{int(round(float(number))):,}"


def decimal(number):
    return f"{float(number):.2f}"


def signed(number):
    return f"{float(number):+.2f}"


def text_of(value):
    if value is None:
        return ""
    if isinstance(value, list):
        parts = []
        for part in value:
            if str(part).strip():
                parts.append(str(part).strip())
        return "; ".join(parts)
    return str(value).strip()


def excerpt(text):
    flat = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(flat) <= EXCERPT_LENGTH:
        return flat
    cut = flat[:EXCERPT_LENGTH]
    if " " in cut:
        cut = cut[: cut.rindex(" ")]
    return cut + "…"


class Bundle:
    def __init__(self, project_id, locale):
        self.project_id = project_id
        self.locale = locale
        self.items = []
        self.lists = {}
        self.decision = None
        self.suggested_task = "unknown"
        self.criteria = []
        self.models = []
        self.primary_metric = None
        self.best_model = None
        self.limitations = []
        self.next_steps = []
        self.governance = []
        self.data_source = None
        self.quality = False
        self.cleaning = False
        self.integration = None
        self.feasibility_origin = "simulated"

    def add(self, item_id, kind, label, value, source):
        text = text_of(value)
        if not text:
            return None
        self.items.append(
            {
                "id": item_id,
                "kind": kind,
                "label": label,
                "value": mask_personal_data(text),
                "source": source,
            }
        )
        return item_id

    def has(self, item_id):
        for item in self.items:
            if item["id"] == item_id:
                return True
        return False

    def value(self, item_id):
        for item in self.items:
            if item["id"] == item_id:
                return item["value"]
        return ""

    def item(self, item_id):
        for item in self.items:
            if item["id"] == item_id:
                return item
        return None

    def as_dict(self):
        return {"projectId": self.project_id, "locale": self.locale, "items": self.items}


def add_project(bundle, project, problem):
    source = say(bundle.locale, "source.project")
    bundle.add(
        "project.organization",
        "problem",
        say(bundle.locale, "label.organization"),
        project.get("organization"),
        source,
    )
    bundle.add("project.name", "problem", say(bundle.locale, "label.project"), project.get("name"), source)
    version = problem.get("version") or 1
    problem_source = say(bundle.locale, "source.problem", version=version)
    bundle.add(
        "problem.version", "problem", say(bundle.locale, "label.problemVersion"), str(version), problem_source
    )
    approved = str(problem.get("approvedAt") or "")[:10]
    bundle.add(
        "problem.approvedAt", "problem", say(bundle.locale, "label.approvedAt"), approved, problem_source
    )
    for name in PROBLEM_FIELDS:
        value = problem.get(name)
        label = say(bundle.locale, "field." + name)
        if name == "potentialAiTask" and str(value or "").strip().lower() in TASK_KEYS:
            value = say(bundle.locale, "task." + str(value).strip().lower())
        if name in field_rules.LIST_FIELDS:
            entries = []
            for entry in value or []:
                if str(entry).strip():
                    entries.append(mask_personal_data(str(entry).strip()))
            bundle.lists[name] = entries
        bundle.add("problem." + name, "problem", label, value, problem_source)


def add_profile(bundle, dataset, prof):
    if dataset is None:
        return
    bundle.data_source = dataset.source
    source = say(bundle.locale, "source.profile")
    if dataset.source == "stand_in":
        described = say(bundle.locale, "value.standIn")
    else:
        described = say(bundle.locale, "value.dataModule")
    bundle.add("data.source", "data", say(bundle.locale, "label.dataSource"), described, source)
    bundle.add("data.rows", "data", say(bundle.locale, "label.rows"), whole(prof.rows), source)
    bundle.add("data.columns", "data", say(bundle.locale, "label.columns"), whole(len(prof.columns)), source)
    bundle.add(
        "data.missing", "data", say(bundle.locale, "label.missing"), str(prof.missing_percent) + "%", source
    )
    if prof.first_date and prof.last_date:
        span = prof.first_date + " – " + prof.last_date
        bundle.add("data.dateRange", "data", say(bundle.locale, "label.dateRange"), span, source)
        bundle.add("data.span", "data", say(bundle.locale, "label.span"), whole(prof.span_days), source)
    if prof.seasons:
        seasons = ", ".join(str(year) for year in prof.seasons)
        bundle.add("data.seasons", "data", say(bundle.locale, "label.seasons"), seasons, source)
    if prof.target_col:
        bundle.add("data.target", "data", say(bundle.locale, "label.target"), prof.target_col, source)
    bundle.add("data.horizon", "data", say(bundle.locale, "label.horizon"), str(prof.horizon), source)


def add_feasibility(bundle, result):
    source = say(bundle.locale, "source.feasibility")
    bundle.decision = result["decision"]
    bundle.suggested_task = result.get("suggestedTask") or "unknown"
    bundle.feasibility_origin = result.get("origin") or "simulated"
    decision = say(bundle.locale, "decision." + result["decision"])
    bundle.add("feasibility.decision", "feasibility", say(bundle.locale, "label.decision"), decision, source)
    task = say(bundle.locale, "task." + bundle.suggested_task)
    bundle.add("feasibility.task", "feasibility", say(bundle.locale, "label.task"), task, source)
    bundle.add(
        "feasibility.recommended",
        "feasibility",
        say(bundle.locale, "label.recommended"),
        result.get("recommendedBaseline"),
        source,
    )
    bundle.add(
        "feasibility.ruleAlternative",
        "feasibility",
        say(bundle.locale, "label.ruleAlternative"),
        result.get("ruleAlternative"),
        source,
    )
    for criterion in result.get("criteria") or []:
        item_id = "criterion." + criterion["key"]
        label = say(bundle.locale, "criterion." + criterion["key"])
        status = say(bundle.locale, "status." + criterion["status"])
        bundle.add(item_id, "feasibility", label, status + ". " + criterion.get("note", ""), source)
        bundle.criteria.append({"key": criterion["key"], "status": criterion["status"], "id": item_id})
    number = 0
    for text in result.get("limitations") or []:
        number = number + 1
        item_id = bundle.add(
            "limitation." + str(number), "feasibility", say(bundle.locale, "label.limitation"), text, source
        )
        if item_id:
            bundle.limitations.append(item_id)
    number = 0
    for text in result.get("nextSteps") or []:
        number = number + 1
        item_id = bundle.add(
            "nextStep." + str(number), "feasibility", say(bundle.locale, "label.nextStep"), text, source
        )
        if item_id:
            bundle.next_steps.append(item_id)
    add_models(bundle, result.get("evaluations") or [])


def metric_text(evaluation):
    value = decimal(evaluation["value"])
    if evaluation["metric"] == "MAPE":
        value = value + "%"
    return evaluation["metric"] + " " + value


def add_models(bundle, evaluations):
    source = say(bundle.locale, "source.evaluation")
    metrics = []
    for evaluation in evaluations:
        if evaluation["metric"] not in metrics:
            metrics.append(evaluation["metric"])
    if not metrics:
        return
    bundle.primary_metric = "F1" if "F1" in metrics and "MAE" not in metrics else metrics[0]
    naive = None
    best = None
    for evaluation in evaluations:
        model = evaluation["model"]
        item_id = "model." + model + "." + evaluation["metric"].lower()
        text = metric_text(evaluation)
        if evaluation.get("deltaVsNaive") is not None:
            text = text + " (" + signed(evaluation["deltaVsNaive"]) + ")"
        bundle.add(item_id, "model", say(bundle.locale, "model." + model), text, source)
        bundle.models.append(
            {"model": model, "metric": evaluation["metric"], "id": item_id, "evaluation": evaluation}
        )
        if evaluation["metric"] != bundle.primary_metric:
            continue
        if model in ("naive_seasonal", "rule_based"):
            naive = evaluation
        elif best is None:
            best = evaluation
        elif bundle.primary_metric == "F1" and evaluation["value"] > best["value"]:
            best = evaluation
        elif bundle.primary_metric != "F1" and evaluation["value"] < best["value"]:
            best = evaluation
    if naive is None or best is None:
        return
    if bundle.primary_metric == "F1":
        percent = round((best["value"] - naive["value"]) * 100)
    elif naive["value"]:
        percent = round((1 - best["value"] / naive["value"]) * 100)
    else:
        return
    bundle.best_model = best["model"]
    text = say(bundle.locale, "model." + best["model"]) + ": " + str(percent) + "%"
    bundle.add("model.improvement", "model", say(bundle.locale, "label.improvement"), text, source)


def add_data_module(bundle, summary):
    if summary is None:
        return
    locale = bundle.locale
    quality = pick(summary, "quality", "qualityReport", "quality_report")
    flat_score = pick(summary, "qualityScore", "quality_score")
    if quality is None and flat_score is not None:
        bundle.quality = True
        source = say(locale, "source.quality")
        bundle.add("quality.score", "quality", say(locale, "label.qualityScore"), whole(flat_score), source)
        rows = pick(summary, "rows")
        if rows is not None:
            bundle.add("quality.rows", "quality", say(locale, "label.qualityRows"), whole(rows), source)
    computed = pick(summary, "origin") == "computed"
    pending = pick(summary, "operationsPending", "operations_pending")
    full_cleaning = pick(summary, "cleaning", "cleaningResult", "cleaning_result")
    if computed and full_cleaning is None and pending is not None:
        bundle.cleaning = "summary" if pending > 0 else "summary_done"
        source = say(locale, "source.cleaning")
        label = say(locale, "label.pendingOperations")
        bundle.add("cleaning.pending", "cleaning", label, whole(pending), source)
    matched = pick(summary, "matchedCount", "matched_count")
    full_integration = pick(summary, "integration", "integrationResult", "integration_result")
    if computed and full_integration is None and matched is not None:
        bundle.integration = "summary" if matched > 0 else "summary_none"
        source = say(locale, "source.integration")
        bundle.add("integration.matched", "integration", say(locale, "label.matched"), whole(matched), source)
    if quality is not None and pick(quality, "score") is not None:
        bundle.quality = True
        source = say(locale, "source.quality")
        bundle.add(
            "quality.score",
            "quality",
            say(locale, "label.qualityScore"),
            whole(pick(quality, "score")),
            source,
        )
        dimensions = pick(quality, "dimensionScores", "dimension_scores")
        if dimensions:
            parts = []
            for name in dimensions:
                parts.append(name + " " + whole(pick(dimensions, name)))
            bundle.add(
                "quality.dimensions",
                "quality",
                say(locale, "label.qualityDimensions"),
                ", ".join(parts),
                source,
            )
        for key, label in [
            ("rows", "label.qualityRows"),
            ("columns", "label.qualityColumns"),
            ("missingCells", "label.missingCells"),
            ("duplicateRows", "label.duplicateRows"),
            ("invalidValues", "label.invalidValues"),
        ]:
            value = pick(quality, key)
            if value is not None:
                bundle.add("quality." + key, "quality", say(locale, label), whole(value), source)
        issues = pick(quality, "issues")
        if issues is not None:
            serious = 0
            for issue in issues:
                if pick(issue, "severity") in ("high", "critical"):
                    serious = serious + 1
            bundle.add("quality.issues", "quality", say(locale, "label.issues"), whole(len(issues)), source)
            bundle.add(
                "quality.serious", "quality", say(locale, "label.seriousIssues"), whole(serious), source
            )
    cleaning = pick(summary, "cleaning", "cleaningResult", "cleaning_result")
    if cleaning is not None and pick(cleaning, "qualityAfter", "quality_after") is not None:
        bundle.cleaning = True
        source = say(locale, "source.cleaning")
        before = pick(cleaning, "qualityBefore", "quality_before")
        after = pick(cleaning, "qualityAfter", "quality_after")
        approved = 0
        for operation in pick(cleaning, "operations") or []:
            if pick(operation, "decision") == "approved":
                approved = approved + 1
        changes = pick(cleaning, "changes") or []
        bundle.add("cleaning.before", "cleaning", say(locale, "label.qualityBefore"), whole(before), source)
        bundle.add("cleaning.after", "cleaning", say(locale, "label.qualityAfter"), whole(after), source)
        bundle.add(
            "cleaning.operations", "cleaning", say(locale, "label.operations"), whole(approved), source
        )
        bundle.add(
            "cleaning.cells", "cleaning", say(locale, "label.changedCells"), whole(len(changes)), source
        )
    integration = pick(summary, "integration", "integrationResult", "integration_result")
    if integration is not None:
        source = say(locale, "source.integration")
        if pick(integration, "skipped"):
            bundle.integration = "skipped"
            bundle.add(
                "integration.status",
                "integration",
                say(locale, "label.integrationSkipped"),
                say(locale, "value.skipped"),
                source,
            )
        else:
            bundle.integration = "done"
            keys = []
            for pair in pick(integration, "joinKeys", "join_keys") or []:
                keys.append(str(pick(pair, "left")) + " = " + str(pick(pair, "right")))
            bundle.add(
                "integration.matched",
                "integration",
                say(locale, "label.matched"),
                whole(pick(integration, "matchedCount", "matched_count") or 0),
                source,
            )
            bundle.add(
                "integration.unmatched",
                "integration",
                say(locale, "label.unmatched"),
                whole(pick(integration, "unmatchedCount", "unmatched_count") or 0),
                source,
            )
            bundle.add(
                "integration.keys", "integration", say(locale, "label.joinKeys"), ", ".join(keys), source
            )


def add_governance(bundle):
    if not ingest.document_files():
        return
    seen = []
    snippets = []
    for query in GOVERNANCE_QUERIES:
        for snippet in rag_retrieve.retrieve(query, k=2):
            if snippet.chunk_id not in seen:
                seen.append(snippet.chunk_id)
                snippets.append(snippet)
    number = 0
    for snippet in snippets[:3]:
        number = number + 1
        source = say(bundle.locale, "source.governance", file=snippet.source, page=snippet.page)
        item_id = bundle.add(
            "governance." + str(number),
            "governance",
            say(bundle.locale, "label.governance"),
            excerpt(snippet.text),
            source,
        )
        if item_id:
            bundle.governance.append(item_id)


def feasibility_for(project_id, locale):
    try:
        return feasibility_service.assess(project_id, locale=locale)
    except core_bridge.AppError:
        return feasibility_service.latest(project_id, locale)


def build(project_id, locale):
    problem = problem_service.get_approved(project_id)
    if problem is None:
        return None
    project = core_bridge.get_project(project_id) or {}
    bundle = Bundle(project_id, locale)
    add_project(bundle, project, problem)
    dataset = data_bridge.load_dataset(project_id, project.get("demo"))
    if dataset is not None:
        add_profile(bundle, dataset, data_profile.profile(dataset.frame, problem))
    result = feasibility_for(project_id, locale)
    if result is not None:
        add_feasibility(bundle, result)
    add_data_module(bundle, data_bridge.get_data_summary(project_id, project.get("demo")))
    add_governance(bundle)
    return bundle
