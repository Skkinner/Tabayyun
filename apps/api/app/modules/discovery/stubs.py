import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path

from sqlmodel import create_engine

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

EVENTS = []
APPROVALS = {}
HANDLERS = {}
PROJECTS = {}
REPLAY = {}


class AppError(Exception):
    def __init__(self, code, message, details=None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details


def now_iso():
    return datetime.now(UTC).isoformat()


def complete_structured(schema, prompt, images=None, *, route, effort="medium", module="discovery"):
    path = FIXTURES_DIR / "llm" / (route + ".json")
    if not path.exists():
        raise AppError("UNKNOWN", "No recorded response for route " + route, {"retry": True})
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    responses = data["responses"]
    index = REPLAY.get(route, 0)
    REPLAY[route] = index + 1
    return schema.model_validate(responses[index % len(responses)])


def reset_replay():
    REPLAY.clear()


def emit(event):
    if isinstance(event, dict):
        if "id" not in event:
            event["id"] = "evt_" + uuid.uuid4().hex[:10]
        if "at" not in event:
            event["at"] = now_iso()
        EVENTS.append(event)
        print("[agent-event]", event.get("agent"), event.get("action"), event.get("status"))
    else:
        EVENTS.append(event)
    return event


def create_request(agent, scope, title, question, options, on_decide=None, context=None):
    request = {
        "id": "apr_" + uuid.uuid4().hex[:10],
        "agent": agent,
        "scope": scope,
        "title": title,
        "question": question,
        "options": options,
        "status": "pending",
        "answer": None,
        "decidedAt": None,
        "onDecide": on_decide,
        "context": context or {},
    }
    APPROVALS[request["id"]] = request
    emit(
        {
            "agent": agent,
            "scope": scope,
            "action": title,
            "status": "awaiting_approval",
            "approvalRequestId": request["id"],
            "simulated": True,
        }
    )
    return request


def decide(request_id, status, answer=None):
    request = APPROVALS.get(request_id)
    if request is None:
        raise AppError("NOT_FOUND", "Approval request not found")
    if request["status"] != "pending":
        return request
    request["status"] = status
    request["answer"] = answer
    request["decidedAt"] = now_iso()
    key = request.get("onDecide")
    if key in HANDLERS:
        HANDLERS[key](request, request["context"])
    return request


def register_handler(key, fn):
    HANDLERS[key] = fn


def make_engine():
    url = os.getenv("DISCOVERY_DEV_DB", "sqlite:///./discovery-dev.db")
    if url.startswith("sqlite"):
        return create_engine(url, connect_args={"check_same_thread": False})
    return create_engine(url)


def save_project(project):
    PROJECTS[project["id"]] = project


def get_project(project_id):
    return PROJECTS.get(project_id)


def update_project(project_id, patch):
    project = PROJECTS.get(project_id)
    if project is None:
        project = {"id": project_id}
    project.update(patch)
    PROJECTS[project_id] = project
    return project
