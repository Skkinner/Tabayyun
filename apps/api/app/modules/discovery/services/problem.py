import uuid

from app.modules.discovery import core_bridge, repository
from app.modules.discovery.core_bridge import AppError
from app.modules.discovery.schemas import (
    ProblemPatch,
    ProblemStatement,
    ProblemStatementFields,
    ProblemVersion,
)
from app.modules.discovery.services import fields as field_rules

FIELD_KEYS = list(field_rules.empty_fields().keys())
CONTENT_KEYS = FIELD_KEYS + ["summary", "assumptions", "missingInformation", "initialRecommendation"]
APPROVAL_HANDLER_KEY = "discovery.problem.approve"


def latest_row(project_id):
    rows = repository.list_problem_rows(project_id)
    if len(rows) == 0:
        return None
    return rows[-1]


def get_latest(project_id):
    row = latest_row(project_id)
    if row is None:
        return None
    return row["data"]


def get_problem(project_id):
    latest = get_latest(project_id)
    if latest is None:
        raise AppError(
            "NOT_FOUND", "No problem statement exists for this project yet. Finish the interview first."
        )
    return latest


def get_approved(project_id):
    approved = None
    for row in repository.list_problem_rows(project_id):
        if row["data"]["status"] == "approved":
            approved = row["data"]
    return approved


def fields_of(problem):
    result = {}
    for key in FIELD_KEYS:
        result[key] = problem.get(key)
    return ProblemStatementFields.model_validate(result).model_dump(by_alias=True)


def content_of(problem):
    result = {}
    for key in CONTENT_KEYS:
        result[key] = problem.get(key)
    return result


def validate(problem):
    return ProblemStatement.model_validate(problem).model_dump(by_alias=True)


def store(problem):
    clean = validate(problem)
    repository.save_problem_row(clean, core_bridge.now_iso())
    return clean


def ensure_approval_request(project_id):
    row = latest_row(project_id)
    if row is None or row["approval_request_id"] or row["data"]["status"] == "approved":
        return None
    problem = row["data"]
    request_id = core_bridge.request_approval(
        project_id,
        "Approve problem statement (version " + str(problem["version"]) + ")",
        "Is this the right problem to solve? Approving unlocks the data stage.",
        [{"value": "approved", "label": "Approve"}, {"value": "rejected", "label": "Needs changes"}],
        APPROVAL_HANDLER_KEY,
    )
    repository.set_approval_request(project_id, problem["version"], request_id)
    return request_id


def start_new_version(latest, problem):
    problem["version"] = latest["version"] + 1
    problem["status"] = "needs_review"
    problem["approvedAt"] = None
    return problem


def save_from_interview(project_id, fields, summary, origin, locale):
    latest = get_latest(project_id)
    new_content = {}
    for key in FIELD_KEYS:
        new_content[key] = fields.get(key)
    new_content["missingInformation"] = field_rules.missing_labels(fields, locale)
    if summary is not None:
        new_content["summary"] = summary["summary"]
        new_content["assumptions"] = summary["assumptions"]
        new_content["initialRecommendation"] = summary["initial_recommendation"]
    if latest is None:
        problem = {
            "id": "prob_" + uuid.uuid4().hex[:10],
            "projectId": project_id,
            "version": 1,
            "summary": "",
            "assumptions": [],
            "initialRecommendation": "",
            "status": "draft",
            "approvedAt": None,
            "origin": origin,
        }
        problem.update(new_content)
        return store(problem)
    changed = False
    for key in new_content:
        if latest.get(key) != new_content[key]:
            changed = True
    if not changed:
        return latest
    problem = dict(latest)
    problem.update(new_content)
    problem["origin"] = origin
    if latest["status"] == "approved":
        problem = start_new_version(latest, problem)
    saved = store(problem)
    if latest["status"] == "approved":
        mark_later_stages_for_review(project_id, saved["version"])
        ensure_approval_request(project_id)
    return saved


def update_problem(project_id, patch: ProblemPatch):
    latest = get_problem(project_id)
    if patch.version is not None and patch.version != latest["version"]:
        raise AppError(
            "VALIDATION",
            "This problem statement changed since you opened it. Reload to see version "
            + str(latest["version"])
            + ".",
            {"conflict": True, "latestVersion": latest["version"]},
        )
    changes = patch.model_dump(by_alias=True, exclude_unset=True)
    changes.pop("version", None)
    merged = dict(latest)
    merged.update(changes)
    if content_of(latest) == content_of(merged):
        return latest
    merged["origin"] = "user"
    if latest["status"] == "approved":
        merged = start_new_version(latest, merged)
    saved = store(merged)
    if latest["status"] == "approved":
        mark_later_stages_for_review(project_id, saved["version"])
        ensure_approval_request(project_id)
    return saved


def missing_for_approval(problem):
    missing = []
    for name in field_rules.MANDATORY_FOR_APPROVAL:
        if not field_rules.is_filled(problem, name):
            missing.append(name)
    return missing


def approve_problem(project_id):
    row = latest_row(project_id)
    if row is None:
        raise AppError(
            "NOT_FOUND", "No problem statement exists for this project yet. Finish the interview first."
        )
    latest = row["data"]
    if latest["status"] == "approved":
        return latest
    missing = missing_for_approval(latest)
    if len(missing) > 0:
        raise AppError(
            "VALIDATION",
            "Fill the mandatory fields before approving: " + ", ".join(missing) + ".",
            {"missing": missing},
        )
    problem = dict(latest)
    problem["status"] = "approved"
    problem["approvedAt"] = core_bridge.now_iso()
    saved = store(problem)
    core_bridge.decide_approval(row["approval_request_id"], "approved")
    core_bridge.update_project(project_id, {"status": "problem_approved", "currentStage": "data"})
    core_bridge.emit_event(
        project_id,
        "Problem statement approved (version " + str(saved["version"]) + ")",
        "succeeded",
        simulated=False,
    )
    return saved


def mark_later_stages_for_review(project_id, version):
    core_bridge.update_project(project_id, {"problemNeedsReview": True, "currentStage": "problem"})
    core_bridge.emit_event(
        project_id,
        "Problem statement changed after approval: version " + str(version) + " needs review",
        "warning",
        simulated=False,
    )


def on_approval_decided(request, context):
    scope = core_bridge.read(request, "scope")
    project_id = core_bridge.read(context, "projectId")
    if project_id is None:
        project_id = core_bridge.read(scope, "projectId") or core_bridge.read(scope, "project_id")
    if project_id is None or core_bridge.read(request, "status") != "approved":
        return
    try:
        approve_problem(project_id)
    except AppError as error:
        core_bridge.emit_event(
            project_id, "Approval could not be applied", "failed", str(error), simulated=False
        )


def list_versions(project_id):
    result = []
    for row in repository.list_problem_rows(project_id):
        data = row["data"]
        version = ProblemVersion(
            version=data["version"],
            status=data["status"],
            approved_at=data.get("approvedAt"),
            updated_at=row["updated_at"],
            origin=data["origin"],
        )
        result.append(version.model_dump(by_alias=True))
    return result
