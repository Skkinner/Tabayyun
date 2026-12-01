import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from sqlmodel import create_engine

from app.modules.discovery import core_bridge
from app.modules.discovery.agents import interview as interview_agent
from app.modules.discovery.agents import scripted

MODULE_DIR = Path(__file__).resolve().parent
FIXTURES_DIR = MODULE_DIR / "fixtures"
WEB_FIXTURES_DIR = MODULE_DIR.parents[3] / "web" / "src" / "features" / "discovery" / "mocks" / "fixtures"
FIXED_TIME = "2026-12-01T07:{minute:02d}:00Z"


def demo_project(demo):
    with open(FIXTURES_DIR / "projects.json", encoding="utf-8") as file:
        projects = json.load(file)
    for project in projects:
        if project["demo"] == demo:
            return project
    return None


def demo_answers(demo, locale):
    answers = []
    for question in scripted.load_script()["questions"]:
        answers.append(question["suggestions"][demo][locale][0])
    return answers


def normalize_transcript(messages, prefix):
    counter = 0
    for message in messages:
        counter = counter + 1
        message["id"] = prefix + "_" + str(counter).zfill(2)
        message["createdAt"] = FIXED_TIME.format(minute=counter)
    return messages


def record_demo(demo, locale):
    project = demo_project(demo)
    project_id = project["id"]
    interview_agent.run_turn(project_id, "", locale, "start", project)
    for answer in demo_answers(demo, locale):
        interview_agent.run_turn(project_id, answer, locale, "answer")
    state = interview_agent.get_state(project_id)
    prefix = "msg_" + demo.lower() + "_" + locale
    normalize_transcript(state["messages"], prefix)
    problem = state["problem"]
    problem["id"] = "prob_demo_" + demo.lower()
    return {
        "project": project,
        "locale": locale,
        "answers": demo_answers(demo, locale),
        "messages": state["messages"],
        "problem": problem,
        "progress": state["progress"],
        "finished": state["finished"],
    }


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def build_interview_fixtures():
    os.environ["LLM_MODE"] = "mock"
    folder = tempfile.mkdtemp()
    for demo in ["A", "C"]:
        for locale in ["en", "ar"]:
            core_bridge.use_engine(create_engine("sqlite:///" + folder + "/" + demo + locale + ".db"))
            data = record_demo(demo, locale)
            suffix = ".json" if locale == "en" else ".ar.json"
            write_json(FIXTURES_DIR / ("interview.demo_" + demo.lower() + suffix), data)
            if locale == "en":
                write_json(FIXTURES_DIR / ("problem.demo_" + demo.lower() + ".json"), data["problem"])
            print("recorded demo", demo, locale, "turns:", data["progress"]["userTurns"], "finished:", data["finished"])
    shutil.rmtree(folder)


def copy_to_web():
    if not WEB_FIXTURES_DIR.parent.exists():
        print("web feature folder not found, skipped copy:", WEB_FIXTURES_DIR)
        return
    WEB_FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted(FIXTURES_DIR.glob("*.json")):
        shutil.copyfile(path, WEB_FIXTURES_DIR / path.name)
        print("copied", path.name)


if __name__ == "__main__":
    if "--copy-only" not in sys.argv:
        build_interview_fixtures()
    copy_to_web()
