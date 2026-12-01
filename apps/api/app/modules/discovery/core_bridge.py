import os
import uuid
from pathlib import Path

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from app.modules.discovery import stubs

try:
    from app.core.llm import complete_structured as core_complete_structured
except ImportError:
    core_complete_structured = None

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
    from app.core.db import engine as core_engine
except ImportError:
    core_engine = None

try:
    from app.core.config import get_settings as core_get_settings
except ImportError:
    core_get_settings = None

try:
    from app.core.prompts.registry import get_prompt as core_get_prompt
except ImportError:
    core_get_prompt = None

try:
    from app.core.errors import AppError
except ImportError:
    AppError = stubs.AppError

try:
    from app.schemas.common import CamelModel
except ImportError:

    class CamelModel(BaseModel):
        model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"
_engine = {"value": None}


class LlmFailure(Exception):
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


def is_live():
    return llm_mode() == "live"


def has_real_gateway():
    return core_complete_structured is not None


def live_origin():
    if has_real_gateway():
        return "ai"
    return "simulated"


def complete_structured(schema, prompt, route, effort="medium"):
    try:
        if core_complete_structured is not None:
            return core_complete_structured(schema, prompt, route=route, effort=effort, module="discovery")
        return stubs.complete_structured(schema, prompt, route=route, effort=effort, module="discovery")
    except Exception as error:
        raise LlmFailure(str(error)) from error


def get_prompt(name, version):
    if core_get_prompt is not None:
        return core_get_prompt("discovery", name, version)
    path = PROMPTS_DIR / (name + ".v" + str(version) + ".md")
    with open(path, encoding="utf-8") as file:
        return file.read(), "discovery/" + name + ".v" + str(version)


def emit_event(project_id, action, status, message="", progress=None, simulated=True, approval_request_id=None):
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
    scope = {"projectId": project_id}
    if core_create_request is not None:
        request = core_create_request(
            agent="discovery", scope=scope, title=title, question=question, options=options, on_decide=on_decide
        )
    else:
        request = stubs.create_request("discovery", scope, title, question, options, on_decide)
    return read(request, "id")


def decide_approval(request_id, status):
    if request_id is None:
        return None
    try:
        if core_decide is not None:
            return core_decide(request_id, status)
        return stubs.decide(request_id, status)
    except Exception:
        return None


def register_approval_handler(key, fn):
    if core_register_handler is not None:
        core_register_handler(key, fn)
    else:
        stubs.register_handler(key, fn)


def get_engine():
    if _engine["value"] is None:
        if core_engine is not None:
            _engine["value"] = core_engine
        else:
            _engine["value"] = stubs.make_engine()
    return _engine["value"]


def use_engine(engine):
    _engine["value"] = engine


def get_project(project_id):
    return stubs.get_project(project_id)


def remember_project(project):
    stubs.save_project(project)


def update_project(project_id, patch):
    return stubs.update_project(project_id, patch)


def now_iso():
    return stubs.now_iso()
