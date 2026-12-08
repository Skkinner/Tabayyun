from typing import Literal

from fastapi import APIRouter, Request

from app.modules.discovery import core_bridge, fixtures_store, public, responses
from app.modules.discovery.agents import interview as interview_agent
from app.modules.discovery.core_bridge import AppError
from app.modules.discovery.schemas import (
    FeasibilityResult,
    InterviewRequest,
    InterviewState,
    InterviewTurnResult,
    ModuleSummary,
    ProblemPatch,
    ProblemStatement,
    ProblemVersion,
)
from app.modules.discovery.services import feasibility as feasibility_service
from app.modules.discovery.services import problem as problem_service
from app.modules.discovery.services import report as report_service

router = APIRouter(prefix="/api", tags=["discovery"])

core_bridge.register_approval_handler(
    problem_service.APPROVAL_HANDLER_KEY, problem_service.on_approval_decided
)


def project_demo(project_id):
    project = core_bridge.get_project(project_id)
    if project is None:
        return None
    return project.get("demo")


def run(request, work, origin):
    try:
        data = work()
    except AppError as error:
        return responses.failure(request, error)
    if callable(origin):
        origin = origin(data)
    return responses.success(request, data, origin)


def origin_of(data):
    if data is None:
        return "simulated"
    if "origin" in data:
        return data["origin"]
    if "reply" in data:
        return data["reply"]["origin"]
    return "simulated"


@router.get("/projects/{project_id}/interview", response_model=None, summary="Interview history for resume")
def get_interview(project_id: str, request: Request):
    def work():
        return InterviewState.model_validate(interview_agent.get_state(project_id)).model_dump(by_alias=True)

    return run(request, work, lambda data: origin_of(data["problem"]))


@router.post(
    "/projects/{project_id}/interview/messages",
    response_model=None,
    summary="Start, answer or finish the interview",
)
def post_interview_message(project_id: str, body: InterviewRequest, request: Request):
    def work():
        result = interview_agent.run_turn(project_id, body.text, body.locale, body.action, body.project)
        return InterviewTurnResult.model_validate(result).model_dump(by_alias=True)

    return run(request, work, origin_of)


@router.get("/projects/{project_id}/problem", response_model=None, summary="Latest problem statement")
def get_problem(project_id: str, request: Request):
    def work():
        return ProblemStatement.model_validate(problem_service.get_problem(project_id)).model_dump(
            by_alias=True
        )

    return run(request, work, origin_of)


@router.put(
    "/projects/{project_id}/problem",
    response_model=None,
    summary="Edit fields of the problem statement (a new version after approval)",
)
def put_problem(project_id: str, body: ProblemPatch, request: Request):
    def work():
        return problem_service.update_problem(project_id, body)

    return run(request, work, origin_of)


@router.post(
    "/projects/{project_id}/problem/approve",
    response_model=None,
    summary="Approve the latest problem statement",
)
def approve_problem(project_id: str, request: Request):
    def work():
        return problem_service.approve_problem(project_id)

    return run(request, work, origin_of)


@router.get("/projects/{project_id}/problem/versions", response_model=None, summary="All stored versions")
def get_problem_versions(project_id: str, request: Request):
    def work():
        items = problem_service.list_versions(project_id)
        for item in items:
            ProblemVersion.model_validate(item)
        return items

    return run(request, work, "computed")


@router.get("/projects/{project_id}/feasibility", response_model=None, summary="Assess AI feasibility")
def get_feasibility(
    project_id: str,
    request: Request,
    scenario: Literal["go", "no_go", "needs_more_data"] | None = None,
    locale: Literal["en", "ar"] | None = None,
    refresh: bool = False,
):
    if scenario is not None:

        def fixture():
            data = fixtures_store.feasibility_for(
                project_id, scenario, project_demo(project_id), locale or "en"
            )
            return FeasibilityResult.model_validate(data).model_dump(by_alias=True)

        return run(request, fixture, "simulated")

    def work():
        return feasibility_service.assess(project_id, locale=locale, refresh=refresh)

    return run(request, work, lambda data: data["origin"])


@router.get("/projects/{project_id}/report", response_model=None, summary="Diagnostic report")
def get_report(project_id: str, request: Request, locale: Literal["en", "ar"] = "en"):
    def work():
        return report_service.get_report(project_id, locale)

    return run(request, work, origin_of)


@router.post("/projects/{project_id}/report", response_model=None, summary="Write the report in EN and AR")
def post_report(project_id: str, request: Request, locale: Literal["en", "ar"] = "en"):
    def work():
        return report_service.generate(project_id, locale)

    return run(request, work, origin_of)


@router.get(
    "/projects/{project_id}/report/evidence",
    response_model=None,
    summary="Evidence behind every report number and the grounding check",
)
def get_report_evidence(project_id: str, request: Request, locale: Literal["en", "ar"] = "en"):
    def work():
        return report_service.get_evidence(project_id, locale)

    return run(request, work, "computed")


@router.post(
    "/projects/{project_id}/report/approve",
    response_model=None,
    summary="Approve the report (blocked if the grounding check failed)",
)
def approve_report(project_id: str, request: Request, locale: Literal["en", "ar"] = "en"):
    def work():
        return report_service.approve(project_id, locale)

    return run(request, work, origin_of)


@router.get("/discovery/summary", response_model=None, summary="Module summary for the dashboard")
def get_summary(request: Request):
    def work():
        return ModuleSummary.model_validate(public.get_module_summary()).model_dump(by_alias=True)

    return run(request, work, "computed")
