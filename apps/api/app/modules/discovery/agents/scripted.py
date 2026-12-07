import json
import re
from pathlib import Path

from app.modules.discovery.services import fields as field_rules

VAGUE_WORD_LIMIT = 12

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "fixtures" / "interview_script.json"
_cache = {}


def load_script():
    if "script" not in _cache:
        with open(SCRIPT_PATH, encoding="utf-8") as file:
            _cache["script"] = json.load(file)
    return _cache["script"]


def max_turns():
    return load_script()["maxTurns"]


def find_question(key):
    for question in load_script()["questions"]:
        if question["key"] == key:
            return question
    return None


def next_question(asked_keys, fields):
    for question in load_script()["questions"]:
        if question["key"] in asked_keys:
            continue
        for name in question["fields"]:
            if not field_rules.is_filled(fields, name):
                return question
    return None


def question_text(question, locale):
    return question[locale]


def suggestions_for(question, demo, locale):
    if question is None or demo is None:
        return []
    demo_suggestions = question["suggestions"].get(demo)
    if demo_suggestions is None:
        return []
    return list(demo_suggestions[locale])


def has_marker(text, marker):
    padded = " " + field_rules.normalize(text) + " "
    return (" " + marker + " ") in padded


def is_vague(text):
    clean = field_rules.normalize(text)
    words = len(clean.split())
    if words < 3:
        return True
    if words >= VAGUE_WORD_LIMIT:
        return False
    for marker in load_script()["vagueMarkers"]:
        if has_marker(text, marker):
            return True
    return False


def detect_ai_task(text):
    for rule in load_script()["aiTaskKeywords"]:
        for word in rule["words"]:
            if has_marker(text, word):
                return rule["task"]
    return "unknown"


def clean_piece(text):
    return re.sub(r"^[\s.?!؟؛]+|[\s.?!؟؛]+$", "", text)


def split_sentences(text):
    marked = text.strip()
    for mark in [". ", "? ", "! ", "؟ ", "؛ ", "\n"]:
        marked = marked.replace(mark, "|")
    parts = []
    for part in marked.split("|"):
        part = clean_piece(part)
        if part != "":
            parts.append(part)
    return parts


def split_items(text):
    marked = text
    for mark in [", and ", " and ", "،", ",", "؛", ";"]:
        marked = marked.replace(mark, "|")
    items = []
    for item in marked.split("|"):
        item = clean_piece(item)
        if item != "":
            items.append(item)
    return items


def updates_for_field(name, text):
    updates = []
    if name in field_rules.LIST_FIELDS:
        for item in split_items(text):
            updates.append({"field": name, "value": item, "quote": item})
    else:
        updates.append({"field": name, "value": text, "quote": text})
    return updates


def extract(question, answer):
    sentences = split_sentences(answer)
    if len(sentences) == 0:
        return []
    names = []
    for name in question["fields"]:
        if name != "potentialAiTask":
            names.append(name)
    updates = []
    if len(names) == 1:
        updates = updates_for_field(names[0], ". ".join(sentences))
    elif len(names) == 2:
        first = sentences[0]
        rest = ". ".join(sentences[1:])
        if rest == "":
            rest = first
        updates = updates_for_field(names[0], first) + updates_for_field(names[1], rest)
    if "potentialAiTask" in question["fields"]:
        task = detect_ai_task(answer)
        if task != "unknown":
            updates.append({"field": "potentialAiTask", "value": task, "quote": answer})
    return updates


def copy_fields(fields):
    result = {}
    for name in fields:
        value = fields[name]
        if isinstance(value, list):
            result[name] = list(value)
        else:
            result[name] = value
    return result


def turn(action, text, fields, asked_keys, last_question_key, previous_was_clarification, locale, demo):
    if action == "start":
        question = next_question(asked_keys, fields)
        return {
            "reply": "" if question is None else question_text(question, locale),
            "kind": "question",
            "answer_was_vague": False,
            "problem_patch": [],
            "missing": field_rules.missing_fields(fields),
            "suggested_answers": suggestions_for(question, demo, locale),
            "reply_language": locale,
            "question_key": None if question is None else question["key"],
        }
    asked = find_question(last_question_key)
    if is_vague(text) and not previous_was_clarification:
        return {
            "reply": load_script()["clarification"][locale],
            "kind": "clarification",
            "answer_was_vague": True,
            "problem_patch": [],
            "missing": field_rules.missing_fields(fields),
            "suggested_answers": suggestions_for(asked, demo, locale),
            "reply_language": locale,
            "question_key": last_question_key,
        }
    updates = []
    if asked is not None and not is_vague(text):
        updates = extract(asked, text)
    preview = copy_fields(fields)
    field_rules.apply_updates(preview, updates, text)
    done_keys = list(asked_keys)
    if last_question_key is not None and last_question_key not in done_keys:
        done_keys.append(last_question_key)
    question = next_question(done_keys, preview)
    return {
        "reply": "" if question is None else question_text(question, locale),
        "kind": "question",
        "answer_was_vague": is_vague(text),
        "problem_patch": updates,
        "missing": field_rules.missing_fields(preview),
        "suggested_answers": suggestions_for(question, demo, locale),
        "reply_language": locale,
        "question_key": None if question is None else question["key"],
    }


def summary(fields, locale):
    script = load_script()
    parts = []
    for name in ["businessObjective", "decisionToImprove", "targetVariable"]:
        value = fields.get(name)
        if value:
            parts.append(field_rules.FIELD_LABELS[name][locale] + ": " + value + ".")
    task = fields.get("potentialAiTask") or "unknown"
    text = " ".join(parts)
    reply = script["summaryReply"][locale].replace("{summary}", text)
    missing = field_rules.missing_labels(fields, locale)
    if len(missing) > 0:
        separator = "، " if locale == "ar" else ", "
        reply = reply + " " + script["missingReply"][locale].replace("{missing}", separator.join(missing))
    return {
        "reply": reply,
        "summary": text,
        "assumptions": list(script["assumptions"][locale]),
        "initial_recommendation": script["recommendations"][task][locale],
        "potential_ai_task": task,
    }
