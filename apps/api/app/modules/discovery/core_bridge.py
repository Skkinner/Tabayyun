import os
import uuid

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from sqlmodel import Session

from app.core.llm import complete_structured as core_complete_structured
from app.core.prompts.registry import get_prompt as core_get_prompt
from app.modules.discovery import stubs

try:
    from app.core.events import emit as core_emit
except ImportError:
    core_emit = None

try:
    from app.schemas.common import AgentEvent as CoreAgentEvent
except ImportError:
    CoreAgentEvent = None

try:
    from app.core.approvals import create_request as core_create_request
    from app.core.approvals import decide as core_decide
    from app.core.approvals import register_handler as core_register_handler
except ImportError:
    core_create_request = None
    core_decide = None
    core_register_handler = None

try:
    from app.core.db import get_engine as core_get_engine
except ImportError:
    core_get_engine = None

try:
    from app.core.db import ProjectRow as CoreProjectRow
except ImportError:
    CoreProjectRow = None

try:
    from app.core.config import get_settings as core_get_settings
except ImportError:
    core_get_settings = None

try:
    from app.core.errors import AppError
except ImportError:
    AppError = stubs.AppError

try:
    from app.schemas.common import CamelModel
except ImportError:

    class CamelModel(BaseModel):
        model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


_engine = {"value": None}


class LlmError(Exception):
    pass


def read(item, key):
    if item is None:
        return None
    if isinstance(item, dict):
        return item.get(key)
    return getattr(item, key, None)


def setting(name):
    if core_get_settings is None:
        return None
    try:
        settings = core_get_settings()
    except Exception:
        return None
    value = getattr(settings, name.lower(), None)
    if value is None:
        value = getattr(settings, name, None)
    return getattr(value, "value", value)


def llm_mode():
    value = os.getenv("LLM_MODE") or setting("LLM_MODE") or "mock"
    return str(value).strip().lower()


def gateway_mode():
    value = setting("LLM_MODE")
    if value is None:
        return None
    return str(value).strip().lower()


def is_live():
    if llm_mode() != "live":
        return False
    return gateway_mode() in (None, "live")


def has_real_gateway():
    return core_complete_structured is not None


def live_origin():
    if has_real_gateway():
        return "ai"
    return "simulated"


def load_prompt(name, version):
    return core_get_prompt("discovery", name, version)


def complete_structured(schema, prompt, user, route, effort="medium", project_id=None):
    if core_complete_structured is None:
        raise LlmError("The LLM gateway is not available.")
    try:
        return core_complete_structured(
            schema,
            prompt,
            user=user,
            module="discovery",
            route=route,
            effort=effort,
            project_id=project_id,
        )
    except Exception as error:
        raise LlmError(str(error)) from error


def emit_event(
    project_id, action, status, message="", progress=None, simulated=True, approval_request_id=None
):
    event = {
        "id": "evt_" + uuid.uuid4().hex[:10],
        "agent": "discovery",
        "scope": {"projectId": project_id},
        "action": action,
        "status": status,
        "message": message,
        "progress": progress,
        "approvalRequestId": approval_request_id,
        "at": stubs.now_iso(),
        "simulated": simulated,
    }
    if core_emit is None:
        stubs.emit(event)
        return
    try:
        if CoreAgentEvent is not None:
            core_emit(CoreAgentEvent.model_validate(event))
        else:
            core_emit(event)
    except Exception:
        stubs.emit(event)


def request_approval(project_id, title, question, options, on_decide):
    context = {"projectId": project_id}
    if core_create_request is not None:
        try:
            request = core_create_request(
                agent="discovery",
                title=title,
                question=question,
                options=options,
                project_id=project_id,
                on_decide=on_decide,
                context=context,
            )
            return read(request, "id")
        except Exception:
            pass
    scope = {"projectId": project_id}
    request = stubs.create_request("discovery", scope, title, question, options, on_decide, context)
    return read(request, "id")


def decide_approval(request_id, status):
    if request_id is None:
        return None
    try:
        if request_id in stubs.APPROVALS or core_decide is None:
            return stubs.decide(request_id, status)
        return core_decide(request_id, status)
    except Exception:
        return None


def register_approval_handler(key, fn):
    stubs.register_handler(key, fn)
    if core_register_handler is not None:
        core_register_handler(key, fn)


def get_engine():
    if _engine["value"] is None:
        if core_get_engine is not None:
            _engine["value"] = core_get_engine()
        else:
            _engine["value"] = stubs.make_engine()
    return _engine["value"]


def use_engine(engine):
    _engine["value"] = engine


def project_from_row(row):
    return {
        "id": row.id,
        "name": row.name,
        "organization": row.organization,
        "industry": row.industry,
        "initialProblem": row.initial_problem,
        "desiredOutcome": row.desired_outcome,
        "notes": row.notes,
        "status": row.status,
        "currentStage": row.current_stage,
        "stages": row.stages,
        "demo": row.demo,
    }


def stored_project(project_id):
    if CoreProjectRow is None:
        return None
    try:
        with Session(get_engine()) as session:
            row = session.get(CoreProjectRow, project_id)
            if row is None:
                return None
            return project_from_row(row)
    except Exception:
        return None


def get_project(project_id):
    remembered = stubs.get_project(project_id)
    stored = stored_project(project_id)
    if stored is None:
        return remembered
    project = dict(remembered or {})
    project.update(stored)
    return project


def remember_project(project):
    stubs.save_project(project)


def update_project(project_id, patch):
    return stubs.update_project(project_id, patch)


def now_iso():
    return stubs.now_iso()
