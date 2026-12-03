import json
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


def load(name):
    with open(FIXTURES_DIR / name, encoding="utf-8") as file:
        return json.load(file)


def feasibility_for(project_id, scenario, demo, locale="en"):
    if scenario is None:
        if demo == "C":
            scenario = "no_go"
        else:
            scenario = "go"
    names = {
        "go": "feasibility.go.json",
        "no_go": "feasibility.no_go.json",
        "needs_more_data": "feasibility.needs_more_data.json",
    }
    name = names[scenario]
    if locale == "ar":
        name = name.replace(".json", ".ar.json")
    data = load(name)
    data["projectId"] = project_id
    return data


def report_for(project_id, locale, demo):
    if demo == "C":
        data = load("report.demo_c.en.json")
    else:
        data = load("report." + locale + ".json")
    data["projectId"] = project_id
    return data
