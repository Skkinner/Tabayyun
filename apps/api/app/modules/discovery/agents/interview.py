import json
import uuid
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.modules.discovery import core_bridge, repository
from app.modules.discovery.agents import scripted
from app.modules.discovery.core_bridge import AppError
from app.modules.discovery.schemas import InterviewMessage, InterviewSummary, InterviewTurn, ProjectContext
from app.modules.discovery.services import fields as field_rules
from app.modules.discovery.services import problem as problem_service

INTERVIEW_PROMPT = ("interview_turn", 1)
SUMMARY_PROMPT = ("interview_summary", 1)


class InterviewGraphState(TypedDict, total=False):
    project_id: str
    project: dict
    history: list
    fields: dict
    action: str
    text: str
    locale: str
    user_turns: int
    asked_keys: list
    last_question_key: str
    previous_was_clarification: bool
    required_complete_before: bool
    live: bool
    turn: dict
    applied: list
    rejected: list
    missing: list
    fallback: dict
    reply: dict
    summary: dict
    prompt_version: str


def project_text(project):
    parts = []
    for key in ["initialProblem", "desiredOutcome", "notes"]:
        value = project.get(key)
        if value:
            parts.append(value)
    return " ".join(parts)


def all_user_text(state):
    parts = [project_text(state.get("project") or {})]
    for item in state.get("history") or []:
        if item["role"] == "user":
            parts.append(item["text"])
    if state.get("action") == "answer":
        parts.append(state.get("text") or "")
    return field_rules.mask_personal_data(" ".join(parts))


def history_text(history):
    lines = []
    for item in history:
        speaker = "Agent" if item["role"] == "agent" else "Client"
        lines.append(speaker + ": " + field_rules.mask_personal_data(item["text"]))
    if len(lines) == 0:
        return "(no messages yet)"
    return "\n".join(lines)


def masked_project(project):
    result = {}
    for key in project:
        value = project[key]
        if isinstance(value, str):
            result[key] = field_rules.mask_personal_data(value)
        else:
            result[key] = value
    return result


def build_turn_context(state):
    if state["action"] == "start":
        latest = "(none: this is the start of the interview)"
    else:
        latest = field_rules.mask_personal_data(state["text"])
    lines = [
        "PROJECT",
        json.dumps(masked_project(state.get("project") or {}), ensure_ascii=False, indent=2),
        "",
        "PROBLEM STATEMENT SO FAR",
        json.dumps(state["fields"], ensure_ascii=False, indent=2),
        "",
        "MISSING FIELDS",
        ", ".join(field_rules.missing_fields(state["fields"])) or "(none)",
        "",
        "CONVERSATION SO FAR",
        history_text(state.get("history") or []),
        "",
        "LATEST CLIENT ANSWER",
        latest,
        "",
        "PREVIOUS AGENT MESSAGE WAS A CLARIFICATION: "
        + ("yes" if state.get("previous_was_clarification") else "no"),
        "INTERFACE LANGUAGE: " + state["locale"],
        "CLIENT ANSWERS USED: " + str(state.get("user_turns", 0)) + " of " + str(scripted.max_turns()),
    ]
    return "\n".join(lines)


def build_summary_context(state):
    lines = [
        "PROJECT",
        json.dumps(masked_project(state.get("project") or {}), ensure_ascii=False, indent=2),
        "",
        "PROBLEM STATEMENT FIELDS",
        json.dumps(state["fields"], ensure_ascii=False, indent=2),
        "",
        "MISSING FIELDS",
        ", ".join(field_rules.missing_labels(state["fields"], state["locale"])) or "(none)",
        "",
        "CONVERSATION",
        history_text(state.get("history") or []),
        "",
        "WRITE IN: " + ("Arabic" if state["locale"] == "ar" else "English"),
    ]
    return "\n".join(lines)


def ask_model(schema, prompt_name, context, route, state):
    prompt = core_bridge.load_prompt(prompt_name[0], prompt_name[1])
    project_id = (state.get("project") or {}).get("id")
    return core_bridge.complete_structured(
        schema, prompt, context, route=route, effort="medium", project_id=project_id
    )


def brain_turn(state):
    if state["live"]:
        answer = ask_model(InterviewTurn, INTERVIEW_PROMPT, build_turn_context(state), "interview", state)
        data = answer.output.model_dump()
        data["question_key"] = None
        return data, answer.prompt_version
    turn = scripted.turn(
        state["action"],
        state.get("text") or "",
        state["fields"],
        state.get("asked_keys") or [],
        state.get("last_question_key"),
        state.get("previous_was_clarification", False),
        state["locale"],
        (state.get("project") or {}).get("demo"),
    )
    return turn, scripted.load_script()["version"]


def brain_summary(state):
    if state["live"]:
        answer = ask_model(
            InterviewSummary, SUMMARY_PROMPT, build_summary_context(state), "interview_summary", state
        )
        return answer.output.model_dump(), answer.prompt_version
    return scripted.summary(state["fields"], state["locale"]), scripted.load_script()["version"]


def progress_value(fields):
    return round(field_rules.filled_count(fields) / len(field_rules.REQUIRED_FIELDS), 2)


def route_start(state):
    if state["action"] == "finish":
        return "summarize"
    return "extract"


def extract_node(state):
    project_id = state["project_id"]
    simulated = not state["live"]
    core_bridge.emit_event(project_id, "Reading the client's answer", "running", simulated=simulated)
    turn, version = brain_turn(state)
    fields = scripted.copy_fields(state["fields"])
    applied, rejected = field_rules.apply_updates(fields, turn["problem_patch"], all_user_text(state))
    locale = state["locale"]
    if state["live"] and turn.get("reply_language") in ["en", "ar"]:
        locale = turn["reply_language"]
    message = "Updated: " + (", ".join(applied) if applied else "nothing")
    if len(rejected) > 0:
        message = message + ". Discarded " + str(len(rejected)) + " update(s) without a matching quote"
    core_bridge.emit_event(
        project_id, "Extracted problem fields", "succeeded", message, progress_value(fields), simulated
    )
    return {
        "turn": turn,
        "fields": fields,
        "applied": applied,
        "rejected": rejected,
        "locale": locale,
        "prompt_version": version,
    }


def check_missing_node(state):
    missing = field_rules.missing_fields(state["fields"])
    asked = list(state.get("asked_keys") or [])
    if state.get("last_question_key"):
        asked.append(state["last_question_key"])
    question = scripted.next_question(asked, state["fields"])
    fallback = None
    if question is not None:
        fallback = {
            "text": scripted.question_text(question, state["locale"]),
            "key": question["key"],
            "suggestions": scripted.suggestions_for(
                question, (state.get("project") or {}).get("demo"), state["locale"]
            ),
        }
    core_bridge.emit_event(
        state["project_id"],
        "Checked missing fields",
        "succeeded",
        str(len(missing)) + " required field(s) still missing",
        progress_value(state["fields"]),
        not state["live"],
    )
    return {"missing": missing, "fallback": fallback}


def word_count(text):
    return len(field_rules.normalize(text or "").split())


def generic_clarification_used(state):
    generic = scripted.load_script()["clarification"]
    for line in state.get("history") or []:
        if line["role"] == "agent" and line["text"] in (generic["en"], generic["ar"]):
            return True
    return False


def route_after_check(state):
    turn = state.get("turn") or {}
    action = state["action"]
    text = state.get("text") or ""
    vague = bool(turn.get("answer_was_vague"))
    if action == "answer" and scripted.is_vague(text) and (not state["live"] or word_count(text) < 3):
        vague = True
    if vague and turn.get("kind") != "clarification" and generic_clarification_used(state):
        vague = False
    if action == "answer" and vague and not state.get("previous_was_clarification", False):
        return "clarify"
    if state.get("user_turns", 0) >= scripted.max_turns():
        return "summarize"
    has_question = turn.get("kind") == "question" and (turn.get("reply") or "").strip() != ""
    if not has_question and state.get("fallback") is None:
        return "summarize"
    if len(state["missing"]) == 0:
        optional_missing = False
        for name in field_rules.OPTIONAL_FIELDS:
            if not field_rules.is_filled(state["fields"], name):
                optional_missing = True
        if state.get("required_complete_before", False) or not optional_missing:
            return "summarize"
    return "ask"


def ask_node(state):
    turn = state["turn"]
    text = (turn.get("reply") or "").strip()
    key = turn.get("question_key")
    suggestions = turn.get("suggested_answers") or []
    if turn.get("kind") != "question" or text == "":
        fallback = state["fallback"]
        text = fallback["text"]
        key = fallback["key"]
        suggestions = fallback["suggestions"]
    core_bridge.emit_event(
        state["project_id"],
        "Asked the next question",
        "succeeded",
        text,
        progress_value(state["fields"]),
        not state["live"],
    )
    return {
        "reply": {"kind": "question", "text": text, "suggestedAnswers": suggestions[:3], "questionKey": key}
    }


def clarify_node(state):
    turn = state["turn"]
    text = (turn.get("reply") or "").strip()
    if turn.get("kind") != "clarification" or text == "":
        text = scripted.load_script()["clarification"][state["locale"]]
    suggestions = turn.get("suggested_answers") or []
    core_bridge.emit_event(
        state["project_id"],
        "Asked for a concrete example",
        "warning",
        "The last answer was vague",
        progress_value(state["fields"]),
        not state["live"],
    )
    return {
        "reply": {
            "kind": "clarification",
            "text": text,
            "suggestedAnswers": suggestions[:3],
            "questionKey": state.get("last_question_key"),
        }
    }


def summarize_node(state):
    project_id = state["project_id"]
    core_bridge.emit_event(
        project_id, "Summarizing the problem statement", "running", simulated=not state["live"]
    )
    summary, version = brain_summary(state)
    fields = scripted.copy_fields(state["fields"])
    applied = list(state.get("applied") or [])
    if fields.get("potentialAiTask") in [None, "unknown"] and summary["potential_ai_task"] != "unknown":
        fields["potentialAiTask"] = summary["potential_ai_task"]
        applied.append("potentialAiTask")
    core_bridge.emit_event(
        project_id,
        "Problem statement ready for review",
        "succeeded",
        summary["summary"],
        progress_value(fields),
        not state["live"],
    )
    return {
        "fields": fields,
        "applied": applied,
        "summary": summary,
        "prompt_version": version,
        "reply": {"kind": "summary", "text": summary["reply"], "suggestedAnswers": [], "questionKey": None},
    }


def build_graph():
    graph = StateGraph(InterviewGraphState)
    graph.add_node("extract", extract_node)
    graph.add_node("check_missing", check_missing_node)
    graph.add_node("ask", ask_node)
    graph.add_node("clarify", clarify_node)
    graph.add_node("summarize", summarize_node)
    graph.add_conditional_edges(START, route_start, {"extract": "extract", "summarize": "summarize"})
    graph.add_edge("extract", "check_missing")
    graph.add_conditional_edges(
        "check_missing", route_after_check, {"ask": "ask", "clarify": "clarify", "summarize": "summarize"}
    )
    graph.add_edge("ask", END)
    graph.add_edge("clarify", END)
    graph.add_edge("summarize", END)
    return graph.compile()


_graph = {}


def get_graph():
    if "compiled" not in _graph:
        _graph["compiled"] = build_graph()
    return _graph["compiled"]


def new_message(project_id, role, kind, text, origin, suggestions=None, fields_updated=None):
    message = InterviewMessage(
        id="msg_" + uuid.uuid4().hex[:10],
        project_id=project_id,
        role=role,
        kind=kind,
        text=text,
        suggested_answers=suggestions,
        fields_updated=fields_updated,
        created_at=core_bridge.now_iso(),
        origin=origin,
    )
    return message.model_dump(by_alias=True)


def detect_language(text, default):
    if field_rules.has_arabic(text):
        return "ar"
    for letter in text:
        if ("a" <= letter <= "z") or ("A" <= letter <= "Z"):
            return "en"
    return default


def progress_for(fields, user_turns):
    missing = field_rules.missing_fields(fields)
    return {
        "filled": len(field_rules.REQUIRED_FIELDS) - len(missing),
        "required": len(field_rules.REQUIRED_FIELDS),
        "missing": missing,
        "userTurns": user_turns,
        "maxTurns": scripted.max_turns(),
    }


def current_fields(project_id):
    latest = problem_service.get_latest(project_id)
    if latest is None:
        return field_rules.empty_fields()
    return problem_service.fields_of(latest)


def resolve_project(project_id, request_project, stored):
    if request_project is not None:
        if isinstance(request_project, ProjectContext):
            project = request_project.model_dump(by_alias=True)
        else:
            project = dict(request_project)
        project["id"] = project_id
        core_bridge.remember_project(project)
        return project
    known = core_bridge.get_project(project_id)
    if known is not None:
        return known
    if stored is not None and stored.get("project"):
        return stored["project"]
    return {"id": project_id}


def get_state(project_id):
    stored = repository.get_interview(project_id)
    messages = []
    for row in repository.list_messages(project_id):
        messages.append(row["message"])
    user_turns = 0
    finished = False
    if stored is not None:
        user_turns = stored["user_turns"]
        finished = stored["finished"]
    return {
        "messages": messages,
        "problem": problem_service.get_latest(project_id),
        "progress": progress_for(current_fields(project_id), user_turns),
        "finished": finished,
    }


def empty_problem(project_id, locale):
    fields = field_rules.empty_fields()
    problem = {
        "id": "prob_pending",
        "projectId": project_id,
        "version": 1,
        "summary": "",
        "assumptions": [],
        "missingInformation": field_rules.missing_labels(fields, locale),
        "initialRecommendation": "",
        "status": "draft",
        "approvedAt": None,
        "origin": "simulated",
    }
    problem.update(fields)
    return problem_service.validate(problem)


def run_turn(project_id, user_text, locale="en", action="answer", project=None):
    stored = repository.get_interview(project_id)
    project_context = resolve_project(project_id, project, stored)
    rows = repository.list_messages(project_id)
    history = []
    asked_keys = []
    last_agent = None
    for row in rows:
        message = row["message"]
        history.append({"role": message["role"], "text": message["text"]})
        if message["role"] == "agent":
            last_agent = row
        elif last_agent is not None:
            key = last_agent["question_key"]
            if key and key not in asked_keys:
                asked_keys.append(key)
    user_turns = 0
    stored_locale = locale
    if stored is not None:
        user_turns = stored["user_turns"]
        stored_locale = stored["locale"]
    fields = current_fields(project_id)
    text = (user_text or "").strip()

    if action == "start" and last_agent is not None:
        problem = problem_service.get_latest(project_id)
        return {
            "reply": last_agent["message"],
            "problem": problem if problem is not None else empty_problem(project_id, locale),
            "userMessage": None,
            "progress": progress_for(fields, user_turns),
            "finished": stored["finished"] if stored is not None else False,
        }
    if action == "answer" and text == "":
        raise AppError("VALIDATION", "The answer is empty.")
    if action == "finish" and last_agent is None:
        raise AppError("VALIDATION", "The interview has not started yet.")

    if action == "answer":
        user_turns = user_turns + 1
        turn_locale = detect_language(text, stored_locale)
    elif action == "finish":
        turn_locale = stored_locale
    else:
        turn_locale = locale

    live = core_bridge.is_live()
    inputs = {
        "project_id": project_id,
        "project": project_context,
        "history": history,
        "fields": fields,
        "action": action,
        "text": text,
        "locale": turn_locale,
        "user_turns": user_turns,
        "asked_keys": asked_keys,
        "last_question_key": None if last_agent is None else last_agent["question_key"],
        "previous_was_clarification": last_agent is not None
        and last_agent["message"]["kind"] == "clarification",
        "required_complete_before": len(field_rules.missing_fields(fields)) == 0,
        "live": live,
        "applied": [],
    }
    try:
        result = get_graph().invoke(inputs)
    except core_bridge.LlmError as error:
        core_bridge.emit_event(project_id, "Interview turn failed", "failed", str(error), simulated=not live)
        raise AppError(
            "UNKNOWN", "The AI service did not answer. Please try again.", {"retry": True, "ai": True}
        ) from error

    origin = core_bridge.live_origin() if live else "simulated"
    reply_locale = result.get("locale", turn_locale)
    reply_data = result["reply"]
    items = []
    user_message = None
    if action == "answer":
        user_message = new_message(project_id, "user", "answer", text, "user")
        items.append({"message": user_message})
    reply = new_message(
        project_id,
        "agent",
        reply_data["kind"],
        reply_data["text"],
        origin,
        reply_data.get("suggestedAnswers") or [],
        result.get("applied") or [],
    )
    items.append(
        {
            "message": reply,
            "question_key": reply_data.get("questionKey"),
            "prompt_version": result.get("prompt_version"),
        }
    )

    finished = reply_data["kind"] == "summary"
    if not finished and stored is not None and stored["finished"] and action != "answer":
        finished = True
    problem = problem_service.save_from_interview(
        project_id, result["fields"], result.get("summary"), origin, reply_locale
    )
    repository.add_messages(project_id, items)
    repository.save_interview(
        project_id, reply_locale, user_turns, finished, project_context, core_bridge.now_iso()
    )
    if reply_data["kind"] == "summary":
        problem_service.ensure_approval_request(project_id)
    return {
        "reply": reply,
        "problem": problem,
        "userMessage": user_message,
        "progress": progress_for(result["fields"], user_turns),
        "finished": finished,
    }
