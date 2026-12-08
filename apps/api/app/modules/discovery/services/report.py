import threading
from concurrent.futures import Future

from app.modules.discovery import core_bridge, repository
from app.modules.discovery.agents import report as report_agent
from app.modules.discovery.core_bridge import AppError
from app.modules.discovery.schemas import DiagnosticReport, ReportEvidence
from app.modules.discovery.services import feasibility as feasibility_service
from app.modules.discovery.services import grounding, report_evidence
from app.modules.discovery.services import problem as problem_service

LOCALES = ["en", "ar"]
RUNNING = {}
RUNNING_LOCK = threading.Lock()


def emit(project_id, action, status, progress=None, simulated=True):
    core_bridge.emit_event(project_id, action, status, progress=progress, simulated=simulated)


def need_report():
    return AppError("VALIDATION", "No report has been generated for this project yet.", {"needsReport": True})


def get_report(project_id, locale):
    row = repository.get_report(project_id, locale)
    if row is None:
        raise need_report()
    return DiagnosticReport.model_validate(row["report"]).model_dump(by_alias=True)


def get_evidence(project_id, locale):
    row = repository.get_report(project_id, locale)
    if row is None:
        raise need_report()
    data = {
        "projectId": project_id,
        "locale": locale,
        "items": row["evidence"],
        "grounding": row["grounding"],
    }
    return ReportEvidence.model_validate(data).model_dump(by_alias=True)


def check_ready(project_id):
    problem = problem_service.get_approved(project_id)
    if problem is None:
        raise AppError(
            "VALIDATION",
            "Approve the problem statement before writing the report.",
            {"needsApproval": True},
        )
    assessed = False
    for locale in LOCALES:
        if feasibility_service.latest(project_id, locale) is not None:
            assessed = True
    if not assessed:
        raise AppError(
            "VALIDATION",
            "Run the feasibility assessment before writing the report.",
            {"needsFeasibility": True},
        )
    return problem


def generate(project_id, locale="en"):
    """Write both reports. A second request for the same project (another click, a reload) waits for
    the one already running instead of paying for another."""
    with RUNNING_LOCK:
        running = RUNNING.get(project_id)
        if running is None:
            mine = RUNNING[project_id] = Future()
    if running is not None:
        return running.result()[locale]
    try:
        results = write_reports(project_id)
        mine.set_result(results)
    except BaseException as error:
        mine.set_exception(error)
        raise
    finally:
        with RUNNING_LOCK:
            del RUNNING[project_id]
    return results[locale]


def write_reports(project_id):
    problem = check_ready(project_id)
    live = core_bridge.is_live()
    simulated = not live
    emit(project_id, "Collecting the evidence", "running", 0.1, simulated)
    results = {}
    step = 0
    for each in LOCALES:
        step = step + 1
        bundle = report_evidence.build(project_id, each)
        emit(
            project_id,
            "Writing the " + each.upper() + " report",
            "running",
            0.2 + 0.35 * (step - 1),
            simulated,
        )
        try:
            report = report_agent.generate_report(bundle, live)
        except core_bridge.LlmError as error:
            emit(project_id, "Report writing failed", "failed", None, simulated)
            raise AppError(
                "UNKNOWN", "The AI service did not answer. Please try again.", {"retry": True, "ai": True}
            ) from error
        clean = DiagnosticReport.model_validate(report).model_dump(by_alias=True)
        result = grounding.check_grounding(clean["sections"], bundle.items)
        repository.save_report(
            project_id,
            each,
            clean,
            bundle.items,
            result,
            problem.get("version") or 1,
            clean["generatedAt"],
        )
        results[each] = clean
    emit(project_id, "Checked every number against the evidence", "succeeded", 1.0, simulated)
    core_bridge.update_project(project_id, {"status": "reporting", "currentStage": "report"})
    return results


def approve(project_id, locale="en"):
    rows = {}
    for each in LOCALES:
        row = repository.get_report(project_id, each)
        if row is None:
            raise need_report()
        rows[each] = row
    failed = []
    for each in LOCALES:
        if not rows[each]["grounding"]["passed"]:
            failed.append(each)
    if failed:
        ungrounded = []
        for each in failed:
            for number in rows[each]["grounding"]["ungrounded"]:
                if number not in ungrounded:
                    ungrounded.append(number)
        raise AppError(
            "VALIDATION",
            "The report has numbers or evidence links that are not in the inputs, so it cannot be approved.",
            {"groundingFailed": True, "locales": failed, "ungrounded": ungrounded},
        )
    stamp = core_bridge.now_iso()
    approved = {}
    for each in LOCALES:
        row = rows[each]
        report = dict(row["report"])
        report["status"] = "approved"
        report["approvedAt"] = stamp
        repository.save_report(
            project_id,
            each,
            report,
            row["evidence"],
            row["grounding"],
            row["problem_version"],
            row["created_at"],
        )
        approved[each] = DiagnosticReport.model_validate(report).model_dump(by_alias=True)
    core_bridge.update_project(project_id, {"status": "completed", "currentStage": "report"})
    emit(project_id, "Report approved", "succeeded", 1.0, False)
    return approved[locale]
