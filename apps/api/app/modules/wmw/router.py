"""Watch Me Work HTTP API (WBS 4.1.2, 4.2.1; later endpoints start on fixtures).

Owner: Member 4 (feature/watch-me-work). M1 mounts ``router`` in app/main.py.

Every response is the ApiResponse envelope from section 16:
    {"ok": true,  "data": ..., "origin": "simulated|computed|user|ai", "requestId": "..."}
    {"ok": false, "error": {"code": ErrorCode, "message": ..., "details": ...}, "requestId": "..."}

Endpoint status on Day 1:
    workflows CRUD + status ................. live (DB)
    POST /workflows/{id}/inputs ............. multipart upload (files) or JSON metadata
    POST /workflows/{id}/analyze ............ agent (MOCK fixtures until the gateway lands)
    GET  /workflows/{id}/opportunities ...... calculator numbers + agent advice
    POST /workflows/{id}/script ............. Automation Agent (MOCK fixtures until the gateway lands)
    POST /scripts/{id}/test ................. Docker sandbox + one repair (fixtures without Docker)
    GET  /workflows/{id}/keyframes .......... key moments of the recording (thumbnails)
    GET  /workflows/{id}/lab ................ latest script, last run, samples, decisions
    GET  /scripts/{id} ...................... one script version
    POST /scripts/{id}/decision ............. approve (needs a passed run) or reject
    GET  /wmw/summary ....................... live (DB)
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.routing import APIRoute
from pydantic import ValidationError
from sqlmodel import Session

from app.core.errors import AppError as CoreAppError

from . import public, stubs
from .agents import analysis as analysis_agent
from .agents import desktopgen as desktopgen_agent
from .agents import opportunities as opportunities_agent
from .agents import scriptgen as scriptgen_agent
from .schemas import (
    AutomationOpportunity,
    AutomationTestResult,
    NewWorkflowInput,
    WorkflowInput,
    WorkflowPatch,
    WorkflowStatus,
)
from .services import analyses as analyses_service
from .services import inputs as inputs_service
from .services import keyframes as keyframes_service
from .services import lab as lab_service
from .services import scripts as scripts_service
from .services import workflows as wf
from .services.opportunities import compute_savings, is_worth_automating
from .stubs import AppError, new_id


def _envelope_ok(data: Any, origin: str) -> dict:
    return {"ok": True, "data": data, "origin": origin, "requestId": new_id("req")}


def _envelope_err(code: str, message: str, details: dict | None = None) -> dict:
    err: dict[str, Any] = {"code": code, "message": message}
    if details:
        err["details"] = details
    return {"ok": False, "error": err, "requestId": new_id("req")}


class EnvelopeRoute(APIRoute):
    """Turns AppError / validation errors into the error envelope for this router only."""

    def get_route_handler(self) -> Callable:
        handler = super().get_route_handler()

        async def wrapped(request: Request):
            try:
                return await handler(request)
            except AppError as e:
                return JSONResponse(_envelope_err(e.code, e.message, e.details), status_code=e.status)
            except CoreAppError as e:  # raised by app.core (LLM gateway, prompt registry)
                return JSONResponse(_envelope_err(e.code, e.message, e.details), status_code=e.status_code)
            except RequestValidationError as e:
                details = {"errors": [{"loc": list(x["loc"]), "msg": x["msg"]} for x in e.errors()]}
                return JSONResponse(
                    _envelope_err("VALIDATION", "Some fields are invalid.", details), status_code=422
                )

        return wrapped


router = APIRouter(prefix="/api", tags=["wmw"], route_class=EnvelopeRoute)
SessionDep = Depends(stubs.get_session)


def _mock_origin() -> str:
    return "simulated" if stubs.llm_mode() == "mock" else "ai"


# ------------------------------------------------------------------ workflows


@router.get("/workflows")
def list_workflows(status: WorkflowStatus | None = None, session: Session = SessionDep):
    return _envelope_ok([w.dump() for w in wf.list_workflows(session, status)], "computed")


@router.post("/workflows", status_code=201)
def create_workflow(body: NewWorkflowInput, session: Session = SessionDep):
    return _envelope_ok(wf.create(session, body).dump(), "user")


@router.get("/workflows/{workflow_id}")
def get_workflow(workflow_id: str, session: Session = SessionDep):
    return _envelope_ok(wf.get(session, workflow_id).dump(), "computed")


@router.patch("/workflows/{workflow_id}")
def patch_workflow(workflow_id: str, body: WorkflowPatch, session: Session = SessionDep):
    return _envelope_ok(wf.patch(session, workflow_id, body).dump(), "user")


@router.delete("/workflows/{workflow_id}")
def delete_workflow(workflow_id: str, session: Session = SessionDep):
    wf.delete(session, workflow_id)
    analyses_service.delete(session, workflow_id)
    opportunities_agent.delete(session, workflow_id)
    lab_service.delete_for_workflow(session, workflow_id)
    keyframes_service.delete_for_workflow(session, workflow_id)
    return _envelope_ok({"id": workflow_id, "deleted": True}, "user")


# ------------------------------------------------------------------ inputs and analysis


_UPLOAD_DOC = {
    "requestBody": {
        "content": {
            "multipart/form-data": {
                "schema": {
                    "type": "object",
                    "required": ["meta"],
                    "properties": {
                        "meta": {"type": "string", "description": "UploadMeta as JSON"},
                        "screenshots": {"type": "array", "items": {"type": "string", "format": "binary"}},
                        "video": {"type": "string", "format": "binary"},
                        "supportingFiles": {"type": "array", "items": {"type": "string", "format": "binary"}},
                    },
                }
            },
            "application/json": {"schema": {"$ref": "#/components/schemas/WorkflowInput"}},
        }
    }
}


async def _read_capped(file: Any, limit: int) -> inputs_service.Upload:
    """Read at most ``limit`` + 1 bytes so an oversized upload never fills memory."""
    data = await file.read(limit + 1)
    await file.close()
    return inputs_service.Upload(name=file.filename or "file", data=data[:limit], truncated=len(data) > limit)


@router.post("/workflows/{workflow_id}/inputs", openapi_extra=_UPLOAD_DOC)
async def save_inputs(workflow_id: str, request: Request, session: Session = SessionDep):
    """multipart/form-data (real files, WBS 4.3.2) or application/json (metadata only, mock mode)."""
    w = wf.get(session, workflow_id)
    # Check before saving anything, so a refused request leaves the stored inputs untouched.
    if w.status != "input_ready" and "input_ready" not in wf.TRANSITIONS[w.status]:
        raise AppError(
            "VALIDATION",
            "This automation is already approved, so its inputs can't change. "
            "Create a new workflow to show the task again.",
            {"status": w.status},
        )
    ctype = request.headers.get("content-type", "")
    if ctype.startswith(("multipart/form-data", "application/x-www-form-urlencoded")):
        try:
            form = await request.form(
                max_files=inputs_service.MAX_SCREENSHOTS + inputs_service.MAX_SUPPORTING_FILES + 1
            )
        except Exception as e:  # malformed body or too many parts
            raise AppError("VALIDATION", "The upload could not be read.") from e
        raw_meta = form.get("meta")
        if not isinstance(raw_meta, str):
            raise AppError("VALIDATION", "The meta field is missing.")
        try:
            meta = inputs_service.UploadMeta.model_validate_json(raw_meta)
        except ValidationError as e:
            details = {"errors": [{"loc": list(x["loc"]), "msg": x["msg"]} for x in e.errors()]}
            raise AppError("VALIDATION", "Some fields are invalid.", details) from e

        def _files(key: str) -> list:
            return [f for f in form.getlist(key) if not isinstance(f, str)]

        if len(_files("screenshots")) > inputs_service.MAX_SCREENSHOTS:
            raise AppError("VALIDATION", f"At most {inputs_service.MAX_SCREENSHOTS} screenshots.")
        shots = [await _read_capped(f, inputs_service.MAX_IMAGE_BYTES) for f in _files("screenshots")]
        videos = _files("video")
        if len(videos) > 1:
            raise AppError("VALIDATION", "Upload one recording only.")
        video = await _read_capped(videos[0], inputs_service.MAX_VIDEO_BYTES) if videos else None
        support = [
            await _read_capped(f, inputs_service.MAX_SUPPORTING_BYTES) for f in _files("supportingFiles")
        ]
        saved = inputs_service.save_upload(
            session, workflow_id, meta, screenshots=shots, video=video, supporting=support
        )
    elif ctype.startswith("application/json"):
        try:
            body = WorkflowInput.model_validate_json(await request.body())
        except ValidationError as e:
            details = {"errors": [{"loc": list(x["loc"]), "msg": x["msg"]} for x in e.errors()]}
            raise AppError("VALIDATION", "Some fields are invalid.", details) from e
        if body.workflow_id != workflow_id:
            raise AppError("VALIDATION", "workflowId in the body does not match the URL.")
        saved = inputs_service.save_metadata(session, body)
    else:
        raise AppError("UNSUPPORTED_FILE", "Send multipart/form-data or JSON.", status=415)
    if w.status != "input_ready":
        wf.set_status(session, workflow_id, "input_ready")
    return _envelope_ok(saved.dump(), "user")


@router.get("/workflows/{workflow_id}/inputs")
def get_inputs(workflow_id: str, session: Session = SessionDep):
    wf.get(session, workflow_id)
    inp = inputs_service.get(session, workflow_id)
    if not inp:
        raise AppError("NOT_FOUND", "No inputs saved for this workflow yet.", status=404)
    return _envelope_ok(inp.dump(), "user")


@router.post("/workflows/{workflow_id}/analyze")
def analyze_workflow(workflow_id: str, session: Session = SessionDep):
    w = wf.get(session, workflow_id)
    inp = inputs_service.get(session, workflow_id)
    if not inp:
        raise AppError("INSUFFICIENT_DATA", "Add a description, screenshots or a recording first.")
    wf.set_status(session, workflow_id, "analyzing")
    load_video = inputs_service.video_loader(session, workflow_id)
    # Keep the recording's key moments as thumbnails before the recording is deleted (WBS 4.4.3).
    # Once deleted, a re-analysis keeps the thumbnails it already has.
    if "video" in inp.modes:
        path = load_video()
        if path:
            keyframes_service.save_from_recording(session, workflow_id, path)
    else:
        keyframes_service.delete_for_workflow(session, workflow_id)
    try:
        result = analysis_agent.analyze(
            workflow_id,
            inp,
            name=w.name,
            load_image=inputs_service.image_loader(session, workflow_id),
            load_video=load_video,
        )
    except (AppError, CoreAppError):
        wf.set_status(session, workflow_id, "input_ready")
        raise
    if result.status == "analyzed":
        wf.update_steps(session, workflow_id, result.steps, by_user=False)
        # Privacy: the recording is removed once its steps are extracted (WBS 4.3.2).
        inputs_service.delete_recording(session, workflow_id)
    wf.set_status(session, workflow_id, result.status)
    analyses_service.save(session, result)
    return _envelope_ok(result.dump(), result.origin)


@router.get("/workflows/{workflow_id}/analysis")
def last_analysis(workflow_id: str, session: Session = SessionDep):
    """The latest analysis result (WBS 4.4.3). Steps come from the workflow, so user edits show."""
    w = wf.get(session, workflow_id)
    result = analyses_service.get(session, workflow_id)
    if not result:
        raise AppError("NOT_FOUND", "This workflow has not been analysed yet.", status=404)
    if result.status == "analyzed" and w.steps:
        result.steps = w.steps
    return _envelope_ok(result.dump(), result.origin)


@router.get("/workflows/{workflow_id}/screenshots/{screenshot_id}")
def screenshot_image(workflow_id: str, screenshot_id: str, session: Session = SessionDep):
    """One uploaded screenshot of this workflow, for the evidence panel (WBS 4.4.3)."""
    wf.get(session, workflow_id)
    inp = inputs_service.get(session, workflow_id)
    shot = next((s for s in (inp.screenshots or []) if s.id == screenshot_id), None) if inp else None
    if not shot:
        raise AppError("NOT_FOUND", "Screenshot not found.", status=404)
    data = inputs_service.image_loader(session, workflow_id)(screenshot_id)
    return Response(
        data,
        media_type=shot.mime_type,
        headers={"Cache-Control": "private, max-age=3600", "X-Content-Type-Options": "nosniff"},
    )


# ------------------------------------------------------------------ opportunities, script, test


@router.get("/workflows/{workflow_id}/keyframes")
def list_keyframes(workflow_id: str, session: Session = SessionDep):
    """Key moments of the recording (≤ 30), kept as thumbnails after it is deleted (WBS 4.4.3)."""
    wf.get(session, workflow_id)
    return _envelope_ok([k.dump() for k in keyframes_service.list_for(session, workflow_id)], "computed")


@router.get("/workflows/{workflow_id}/keyframes/{index}")
def keyframe_image(workflow_id: str, index: int, session: Session = SessionDep):
    wf.get(session, workflow_id)
    return Response(
        keyframes_service.image(session, workflow_id, index),
        media_type="image/jpeg",
        # Index-based URLs: a new recording reuses them, so the browser must not keep old pictures.
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.get("/workflows/{workflow_id}/opportunities")
def opportunities(workflow_id: str, reduction_pct: float | None = None, session: Session = SessionDep):
    """Calculator numbers (fixed formula) + the Automation Agent's advice (WBS 4.5.1).

    The advice is cached until the steps change. Savings under half an hour a week, or advice
    that says not_feasible, give a not-feasible opportunity. An analysed workflow moves to
    automation_proposed or not_feasible here.
    """
    w = wf.get(session, workflow_id)
    if not w.steps:
        raise AppError("INSUFFICIENT_DATA", "Analyse the workflow before estimating savings.")
    if reduction_pct is not None and not 0 <= reduction_pct <= 100:
        raise AppError("VALIDATION", "reduction_pct must be between 0 and 100.")
    inp = inputs_service.get(session, workflow_id)
    seconds = (inp.manual_seconds_per_run if inp and inp.manual_seconds_per_run else None) or sum(
        s.estimated_seconds or 0 for s in w.steps
    )
    if seconds <= 0:
        raise AppError("INSUFFICIENT_DATA", "Add the seconds each step takes before estimating savings.")
    advice, origin = opportunities_agent.cached_advice(session, w, seconds)
    pct = advice.reduction_pct if reduction_pct is None else reduction_pct
    est = compute_savings(seconds, w.frequency.per_day, w.frequency.working_days_per_week, pct)
    feasible = advice.feasibility != "not_feasible" and is_worth_automating(est)
    risks = advice.risks
    if not feasible and advice.reason:
        risks = [advice.reason, *risks]
    opp = AutomationOpportunity.model_validate(
        {
            "id": f"opp_{workflow_id}",
            "workflowId": workflow_id,
            "title": advice.title,
            "stepIds": advice.step_ids,
            "feasibility": advice.feasibility if feasible else "not_feasible",
            "secondsPerTransaction": seconds,
            "transactionsPerDay": w.frequency.per_day,
            "workingDaysPerWeek": w.frequency.working_days_per_week,
            "reductionPct": pct,
            "weeklyManualHours": est.weeklyManualHours,
            "weeklySavingsHours": est.weeklySavingsHours,
            "technology": advice.technology,
            "requiredInputs": advice.required_inputs,
            "expectedOutputs": advice.expected_outputs,
            "risks": risks,
        }
    )
    target = "automation_proposed" if feasible else "not_feasible"
    if w.status == "analyzed" or (w.status == "not_feasible" and feasible):
        if w.status == "not_feasible":
            wf.set_status(session, workflow_id, "analyzed")
        wf.set_status(session, workflow_id, target)
    return _envelope_ok([opp.dump()], origin)


@router.post("/workflows/{workflow_id}/script")
def generate_script(workflow_id: str, session: Session = SessionDep):
    """Automation Agent writes script v1 from the confirmed steps (WBS 4.6.1)."""
    w = wf.get(session, workflow_id)
    if w.status in lab_service.BEFORE_ANALYSIS:
        raise AppError(
            "VALIDATION",
            "The inputs changed after the last analysis. Analyze the workflow again first.",
            {"stale": "inputs_changed"},
        )
    inp = inputs_service.get(session, workflow_id)
    script = scriptgen_agent.generate_script(
        w,
        f"opp_{workflow_id}",
        samples=scripts_service.sample_names(session, workflow_id),
        expected_output=inp.text.expected_output if inp and inp.text else None,
    )
    scripts_service.save(session, script, workflow_id)
    return _envelope_ok(script.dump(), _mock_origin())


@router.post("/workflows/{workflow_id}/desktop-script")
def generate_desktop_script(workflow_id: str, session: Session = SessionDep):
    """pyautogui script for desktop-only apps (WBS 4.6.5): returned for download only.

    It is not saved as the lab script and is never run here: the employee reads it and runs it
    on their own computer.
    """
    script = desktopgen_agent.generate_desktop_script(wf.get(session, workflow_id), f"opp_{workflow_id}")
    return _envelope_ok(script.dump(), _mock_origin())


_RUNS: dict[str, int] = {}


@router.post("/scripts/{script_id}/test")
def test_script(script_id: str, session: Session = SessionDep):
    """Run the script in the Docker sandbox on the sample files, with one automatic repair.

    Without Docker (or WMW_SANDBOX=off) the fixtures stand in: the first run fails and the
    second passes, labelled origin "simulated".
    """
    lab_service.mark_testing(session, script_id)
    if scripts_service.sandbox_enabled():
        result = scripts_service.run_test(session, script_id)
        return _envelope_ok(result.dump(), "computed")
    n = _RUNS[script_id] = _RUNS.get(script_id, 0) + 1
    fixture = "test-run.failed.json" if n == 1 else "test-run.passed.json"
    result = AutomationTestResult.model_validate(
        {**stubs.load_fixture(fixture), "id": new_id("run"), "scriptId": script_id}
    )
    lab_service.record_run(session, script_id, result)
    return _envelope_ok(result.dump(), "simulated")


@router.get("/workflows/{workflow_id}/lab")
def lab_state(workflow_id: str, session: Session = SessionDep):
    """Latest script, its last run, the sample files and the decision history (WBS 4.6.2).

    origin "simulated" when the sandbox is off, so the page doesn't promise a locked container
    before the first run.
    """
    origin = "computed" if scripts_service.sandbox_enabled() else "simulated"
    return _envelope_ok(lab_service.state(session, workflow_id).dump(), origin)


@router.get("/scripts/{script_id}")
def get_script(script_id: str, session: Session = SessionDep):
    return _envelope_ok(scripts_service.get(session, script_id).dump(), "computed")


@router.post("/scripts/{script_id}/decision")
def decide_script(script_id: str, body: lab_service.DecisionInput, session: Session = SessionDep):
    """The user approves (needs a passed run on this exact version) or rejects the automation."""
    return _envelope_ok(lab_service.decide(session, script_id, body).dump(), "user")


# ------------------------------------------------------------------ dashboard


@router.get("/wmw/summary")
def summary(session: Session = SessionDep):
    return _envelope_ok(public.get_module_summary(session).dump(), "computed")
