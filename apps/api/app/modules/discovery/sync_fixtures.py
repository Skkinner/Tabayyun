import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pandas as pd
from sqlmodel import create_engine

from app.modules.discovery import core_bridge, data_bridge, demo_data, repository, stubs
from app.modules.discovery.agents import interview as interview_agent
from app.modules.discovery.agents import report as report_agent
from app.modules.discovery.agents import scripted
from app.modules.discovery.services import feasibility, grounding, report_evidence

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
            print(
                "recorded demo",
                demo,
                locale,
                "turns:",
                data["progress"]["userTurns"],
                "finished:",
                data["finished"],
            )
    shutil.rmtree(folder)


def approve_demo_problem(demo):
    with open(FIXTURES_DIR / ("problem.demo_" + demo.lower() + ".json"), encoding="utf-8") as file:
        problem = json.load(file)
    problem["status"] = "approved"
    problem["approvedAt"] = "2026-12-01T08:00:00Z"
    stubs.save_project(demo_project(demo))
    repository.save_problem_row(problem, "2026-12-01T08:00:00Z")
    return problem["projectId"]


def without_approval_column(project_id, demo=None):
    frame = pd.read_csv(demo_data.DEMO_C_FILE).drop(columns=["civil_defense_approval"])
    return data_bridge.LoadedDataset(frame, "stand_in", demo_data.DEMO_C_FILE)


def build_feasibility_fixtures():
    os.environ["LLM_MODE"] = "mock"
    folder = tempfile.mkdtemp()
    core_bridge.use_engine(create_engine("sqlite:///" + folder + "/feasibility.db"))
    decisions = []
    for locale in ["en", "ar"]:
        suffix = ".json" if locale == "en" else ".ar.json"
        go = feasibility.assess(approve_demo_problem("A"), locale=locale)
        write_json(FIXTURES_DIR / ("feasibility.go" + suffix), go)
        no_go = feasibility.assess(approve_demo_problem("C"), locale=locale, refresh=True)
        write_json(FIXTURES_DIR / ("feasibility.no_go" + suffix), no_go)
        real_loader = data_bridge.load_dataset
        feasibility.data_bridge.load_dataset = without_approval_column
        try:
            more = feasibility.assess(approve_demo_problem("C"), locale=locale, refresh=True)
        finally:
            feasibility.data_bridge.load_dataset = real_loader
        write_json(FIXTURES_DIR / ("feasibility.needs_more_data" + suffix), more)
        decisions.append(locale + ": " + go["decision"] + ", " + no_go["decision"] + ", " + more["decision"])
    print("recorded feasibility", decisions)
    shutil.rmtree(folder)


def demo_problem(demo, locale):
    if locale == "en":
        path = FIXTURES_DIR / ("problem.demo_" + demo.lower() + ".json")
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    with open(FIXTURES_DIR / ("interview.demo_" + demo.lower() + ".ar.json"), encoding="utf-8") as file:
        return json.load(file)["problem"]


def fixture_feasibility(demo):
    def load(project_id, locale):
        name = "feasibility.go" if demo == "A" else "feasibility.no_go"
        suffix = ".json" if locale == "en" else ".ar.json"
        with open(FIXTURES_DIR / (name + suffix), encoding="utf-8") as file:
            data = json.load(file)
        data["projectId"] = project_id
        return data

    return load


def build_report_fixtures():
    os.environ["LLM_MODE"] = "mock"
    folder = tempfile.mkdtemp()
    real_feasibility = report_evidence.feasibility_for
    results = []
    try:
        for demo in ["A", "C"]:
            report_evidence.feasibility_for = fixture_feasibility(demo)
            for locale in ["en", "ar"]:
                core_bridge.use_engine(
                    create_engine("sqlite:///" + folder + "/report" + demo + locale + ".db")
                )
                problem = demo_problem(demo, locale)
                problem["status"] = "approved"
                problem["approvedAt"] = "2026-12-01T08:00:00Z"
                stubs.save_project(demo_project(demo))
                repository.save_problem_row(problem, "2026-12-01T08:00:00Z")
                bundle = report_evidence.build(problem["projectId"], locale)
                report = report_agent.generate_report(bundle, False)
                report["generatedAt"] = "2026-12-01T09:00:00Z"
                check = grounding.check_grounding(report["sections"], bundle.items)
                name = "report." + locale + ".json" if demo == "A" else "report.demo_c." + locale + ".json"
                write_json(FIXTURES_DIR / name, report)
                evidence = {
                    "projectId": problem["projectId"],
                    "locale": locale,
                    "items": bundle.items,
                    "grounding": check,
                }
                write_json(
                    FIXTURES_DIR / ("report_evidence.demo_" + demo.lower() + "." + locale + ".json"), evidence
                )
                results.append(demo + " " + locale + ": grounded " + str(check["passed"]))
    finally:
        report_evidence.feasibility_for = real_feasibility
    print("recorded reports", results)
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
    only = "--copy-only" in sys.argv or "--feasibility-only" in sys.argv or "--report-only" in sys.argv
    if not only:
        demo_data.write_all()
        build_interview_fixtures()
    if not only or "--feasibility-only" in sys.argv:
        build_feasibility_fixtures()
    if "--copy-only" not in sys.argv and "--feasibility-only" not in sys.argv:
        build_report_fixtures()
    copy_to_web()
