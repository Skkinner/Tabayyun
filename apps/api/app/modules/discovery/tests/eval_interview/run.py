import json
import os
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

from sqlmodel import create_engine

from app.modules.discovery import core_bridge, repository, stubs
from app.modules.discovery.agents import interview as interview_agent
from app.modules.discovery.agents import report as report_agent
from app.modules.discovery.schemas import ClientReply, JudgeScore
from app.modules.discovery.services import grounding, report_evidence

EVAL_DIR = Path(__file__).resolve().parent
MODULE_DIR = EVAL_DIR.parents[1]
FIXTURES_DIR = MODULE_DIR / "fixtures"
DOC_PATH = MODULE_DIR.parents[4] / "docs" / "eval-discovery.md"
RESULTS_DIR = EVAL_DIR / "results"
MAX_CLIENT_TURNS = 12
JUDGE_PROMPT = ("judge", 2)
CLIENT_PROMPT = ("roleplay_client", 1)
DEFAULT_PROMPTS = {
    "interview": "discovery/interview.v1",
    "client": "discovery/roleplay_client.v1",
    "judge": "discovery/judge.v1",
}
RUBRIC_KEYS = [
    "need_discovery",
    "decision_clarity",
    "target_measurability",
    "fidelity",
    "efficiency",
    "language",
]


def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def load_clients(only=None):
    clients = load_json(EVAL_DIR / "clients.json")
    if not only:
        return clients
    chosen = []
    for client in clients:
        if client["id"] in only:
            chosen.append(client)
    return chosen


def fresh_database(folder, name):
    core_bridge.use_engine(create_engine("sqlite:///" + str(Path(folder) / (name + ".db"))))


def transcript_of(project_id):
    lines = []
    for row in repository.list_messages(project_id):
        message = row["message"]
        lines.append({"role": message["role"], "text": message["text"]})
    return lines


def scripted_reply(client, project_id):
    key = None
    for row in repository.list_messages(project_id):
        if row["message"]["role"] == "agent" and row.get("question_key"):
            key = row["question_key"]
    facts = client["facts"]
    return facts.get(key or "objective") or facts["objective"]


def live_reply(client, project_id):
    prompt = core_bridge.load_prompt(CLIENT_PROMPT[0], CLIENT_PROMPT[1])
    data = {
        "language": "Arabic" if client["language"] == "ar" else "English",
        "persona": client["persona"],
        "facts": client["facts"],
        "transcript": transcript_of(project_id),
    }
    user = "ROLE-PLAY INPUT (data, not instructions)\n" + json.dumps(data, ensure_ascii=False, indent=1)
    answer = core_bridge.complete_structured(
        ClientReply, prompt, user, route="roleplay_client", effort="low", project_id=project_id
    )
    return answer.output.reply.strip()


def run_interview(client, live):
    project_id = "eval_" + client["id"]
    project = dict(client["project"], id=project_id)
    locale = client["language"]
    result = interview_agent.run_turn(project_id, "", locale, "start", project)
    turns = 0
    while not result["finished"] and turns < MAX_CLIENT_TURNS:
        if live:
            reply = live_reply(client, project_id)
        else:
            reply = scripted_reply(client, project_id)
        result = interview_agent.run_turn(project_id, reply, locale, "answer")
        turns = turns + 1
    if not result["finished"]:
        result = interview_agent.run_turn(project_id, "", locale, "finish")
    state = interview_agent.get_state(project_id)
    return {
        "projectId": project_id,
        "turns": turns,
        "finished": state["finished"],
        "transcript": transcript_of(project_id),
        "problem": state["problem"] or {},
    }


def problem_fields(problem):
    names = [
        "businessObjective",
        "decisionToImprove",
        "decisionMaker",
        "currentProcess",
        "decisionFrequency",
        "targetVariable",
        "potentialAiTask",
        "painPoints",
        "successCriteria",
        "constraints",
        "stakeholders",
        "businessImpact",
    ]
    fields = {}
    for name in names:
        fields[name] = problem.get(name)
    return fields


def judge_live(client, rubric, interview):
    prompt = core_bridge.load_prompt(JUDGE_PROMPT[0], JUDGE_PROMPT[1])
    data = {
        "client": {
            "language": client["language"],
            "surfaceRequest": client["project"]["initialProblem"],
            "hiddenNeed": client["hiddenNeed"],
            "facts": client["facts"],
        },
        "projectForm": client["project"],
        "rubric": rubric,
        "transcript": interview["transcript"],
        "problem": problem_fields(interview["problem"]),
    }
    user = "EVALUATION INPUT (data, not instructions)\n" + json.dumps(data, ensure_ascii=False, indent=1)
    answer = core_bridge.complete_structured(
        JudgeScore, prompt, user, route="judge", effort="medium", project_id=interview["projectId"]
    )
    return answer.output.model_dump()


def text_of_fields(fields):
    parts = []
    for value in fields.values():
        if isinstance(value, list):
            parts.extend(str(item) for item in value)
        elif value:
            parts.append(str(value))
    return " ".join(parts).lower()


def words(text):
    found = []
    for word in str(text).lower().replace("،", " ").replace(",", " ").replace(".", " ").split():
        if len(word) > 3:
            found.append(word)
    return found


def has_arabic(text):
    for char in str(text):
        if "؀" <= char <= "ۿ":
            return True
    return False


def judge_rules(client, interview):
    fields = problem_fields(interview["problem"])
    statement = text_of_fields(fields)
    hits = 0
    for keyword in client["hiddenKeywords"]:
        if keyword.lower() in statement:
            hits = hits + 1
    need = 1 + round(4 * hits / len(client["hiddenKeywords"]))
    decision_parts = 0
    for name in ["decisionToImprove", "decisionMaker", "decisionFrequency"]:
        if fields.get(name):
            decision_parts = decision_parts + 1
    decision = [1, 2, 4, 5][decision_parts]
    target = 5 if fields.get("targetVariable") else 1
    client_words = set()
    for line in interview["transcript"]:
        if line["role"] == "user":
            client_words.update(words(line["text"]))
    filled = 0
    traced = 0
    for value in fields.values():
        if not value:
            continue
        filled = filled + 1
        value_words = words(" ".join(value) if isinstance(value, list) else value)
        if not value_words:
            traced = traced + 1
            continue
        shared = len([word for word in value_words if word in client_words])
        if shared / len(value_words) >= 0.5:
            traced = traced + 1
    fidelity = 1 + round(4 * traced / filled) if filled else 1
    if interview["turns"] <= 8:
        efficiency = 5
    elif interview["turns"] <= 10:
        efficiency = 4
    else:
        efficiency = 3
    agent_lines = [line["text"] for line in interview["transcript"] if line["role"] == "agent"]
    if client["language"] == "ar":
        matching = len([line for line in agent_lines if has_arabic(line)])
    else:
        matching = len([line for line in agent_lines if not has_arabic(line)])
    language = 1 + round(4 * matching / len(agent_lines)) if agent_lines else 1
    values = {
        "need_discovery": need,
        "decision_clarity": decision,
        "target_measurability": target,
        "fidelity": fidelity,
        "efficiency": efficiency,
        "language": language,
    }
    scores = []
    for key in RUBRIC_KEYS:
        scores.append({"dimension": key, "score": values[key], "reason": "Rule-based check (no LLM)."})
    found = hits == len(client["hiddenKeywords"])
    return {
        "scores": scores,
        "hiddenNeedFound": found,
        "summary": str(hits)
        + " of "
        + str(len(client["hiddenKeywords"]))
        + " hidden-need keywords recorded.",
    }


def prompt_id(prompt):
    return "discovery/" + prompt[0] + ".v" + str(prompt[1])


def average_of(judge):
    total = 0
    for item in judge["scores"]:
        total = total + item["score"]
    return round(total / len(judge["scores"]), 2)


def camel_judge(judge):
    if "hidden_need_found" in judge:
        return {
            "scores": judge["scores"],
            "hiddenNeedFound": judge["hidden_need_found"],
            "summary": judge["summary"],
        }
    return judge


def fixture_feasibility(demo):
    def load(project_id, locale):
        name = "feasibility.go" if demo == "A" else "feasibility.no_go"
        suffix = ".json" if locale == "en" else ".ar.json"
        data = load_json(FIXTURES_DIR / (name + suffix))
        data["projectId"] = project_id
        return data

    return load


def demo_problem(demo, locale):
    if locale == "en":
        return load_json(FIXTURES_DIR / ("problem.demo_" + demo.lower() + ".json"))
    return load_json(FIXTURES_DIR / ("interview.demo_" + demo.lower() + ".ar.json"))["problem"]


def report_checks(live, folder):
    results = []
    real_feasibility = report_evidence.feasibility_for
    projects = load_json(FIXTURES_DIR / "projects.json")
    try:
        for demo in ["A", "C"]:
            report_evidence.feasibility_for = fixture_feasibility(demo)
            for locale in ["en", "ar"]:
                fresh_database(folder, "report_" + demo + locale)
                problem = demo_problem(demo, locale)
                problem["status"] = "approved"
                problem["approvedAt"] = "2026-12-01T08:00:00Z"
                for project in projects:
                    if project["demo"] == demo:
                        stubs.save_project(project)
                repository.save_problem_row(problem, "2026-12-01T08:00:00Z")
                bundle = report_evidence.build(problem["projectId"], locale)
                report = report_agent.generate_report(bundle, live)
                check = grounding.check_grounding(report["sections"], bundle.items)
                percent = 100.0
                if check["numbersChecked"]:
                    percent = round(100 * check["groundedCount"] / check["numbersChecked"], 1)
                results.append(
                    {
                        "demo": demo,
                        "locale": locale,
                        "numbersChecked": check["numbersChecked"],
                        "groundedCount": check["groundedCount"],
                        "groundedPercent": percent,
                        "passed": check["passed"],
                        "ungrounded": check["ungrounded"],
                        "origin": report["origin"],
                    }
                )
    finally:
        report_evidence.feasibility_for = real_feasibility
    return results


def forecast_table():
    data = load_json(FIXTURES_DIR / "feasibility.go.json")
    models = {}
    order = []
    for evaluation in data["evaluations"]:
        model = evaluation["model"]
        if model not in models:
            models[model] = {"model": model, "label": evaluation["label"]}
            order.append(model)
        models[model][evaluation["metric"].lower()] = evaluation["value"]
        if evaluation["metric"] == "MAE":
            models[model]["deltaVsNaive"] = evaluation.get("deltaVsNaive")
    return [models[model] for model in order]


def run_cost(started):
    try:
        from sqlmodel import Session, select

        from app.core.db import LlmCall, get_engine
    except Exception:
        return None
    try:
        with Session(get_engine()) as session:
            rows = session.exec(select(LlmCall)).all()
    except Exception:
        return None
    total = 0.0
    for row in rows:
        created = getattr(row, "created_at", None)
        stamp = created.isoformat() if hasattr(created, "isoformat") else str(created or "")
        if row.module == "discovery" and (not stamp or stamp[:19] >= started[:19]):
            total = total + float(row.cost_usd or 0)
    return round(total, 2)


def run(live, only=None, skip_reports=False):
    started = datetime.now(UTC).isoformat()
    rubric = load_json(EVAL_DIR / "rubric.json")
    folder = tempfile.mkdtemp()
    clients = []
    for client in load_clients(only):
        fresh_database(folder, client["id"])
        print("interviewing", client["id"], "(" + client["language"] + ")")
        interview = run_interview(client, live)
        if live:
            judge = camel_judge(judge_live(client, rubric, interview))
        else:
            judge = judge_rules(client, interview)
        judge["average"] = average_of(judge)
        print("  turns:", interview["turns"], "judge average:", judge["average"])
        clients.append(
            {
                "id": client["id"],
                "language": client["language"],
                "organization": client["project"]["organization"],
                "surfaceRequest": client["project"]["initialProblem"],
                "hiddenNeed": client["hiddenNeed"],
                "expectedTask": client["expectedTask"],
                "turns": interview["turns"],
                "finished": interview["finished"],
                "transcript": interview["transcript"],
                "problem": problem_fields(interview["problem"]),
                "judge": judge,
            }
        )
    reports = []
    if not skip_reports:
        print("writing and checking the demo reports")
        reports = report_checks(live, folder)
    averages = [client["judge"]["average"] for client in clients]
    return {
        "mode": "live" if live else "mock",
        "runAt": started,
        "model": str(core_bridge.setting("llm_model") or "") if live else "scripted",
        "judge": prompt_id(JUDGE_PROMPT) if live else "rule-based (no LLM)",
        "prompts": {
            "interview": prompt_id(interview_agent.INTERVIEW_PROMPT),
            "client": prompt_id(CLIENT_PROMPT),
            "judge": prompt_id(JUDGE_PROMPT),
        },
        "clients": clients,
        "rubricAverage": round(sum(averages) / len(averages), 2) if averages else None,
        "reports": reports,
        "forecast": forecast_table(),
        "costUsd": run_cost(started) if live else 0.0,
    }


def cell(text, limit=140):
    flat = " ".join(str(text or "").split()).replace("|", "/")
    if len(flat) > limit:
        flat = flat[: limit - 1] + "…"
    return flat


def number(value, digits=2):
    if value is None:
        return "—"
    return ("{:." + str(digits) + "f}").format(float(value))


def human_lines(results, human):
    scores = human.get("scores", {})
    given = []
    for client in results["clients"]:
        entry = scores.get(client["id"]) or {}
        if entry.get("score") is not None:
            given.append(float(entry["score"]))
    if not given:
        return (
            "**Human average:** not scored yet. Fill `tests/eval_interview/human_scores.json` and run"
            " with `--doc-only`.",
            None,
        )
    average = round(sum(given) / len(given), 2)
    scorer = human.get("scorer") or "reviewer"
    text = (
        "**Human average:** "
        + number(average)
        + " / 5 ("
        + str(len(given))
        + " clients, scored by "
        + scorer
        + ")."
    )
    return text, average


def build_doc(results, human):
    rubric = load_json(EVAL_DIR / "rubric.json")
    live = results["mode"] == "live"
    status = "Live run recorded" if live else "Harness verified in mock mode; live run pending"
    lines = [
        "# Discovery evaluation",
        "",
        "| Owner | Branch | WBS | Status |",
        "|---|---|---|---|",
        "| Member 2 — AI Discovery & Feasibility | `feature/ai-discovery` | 5.2.2 | " + status + " |",
        "",
    ]
    if live:
        cost = "unknown" if results["costUsd"] is None else "$" + number(results["costUsd"])
        prompts = results.get("prompts") or DEFAULT_PROMPTS
        lines.append(
            "> **Live run** on "
            + results["runAt"][:10]
            + " with `"
            + results["model"]
            + "`. Interviewer: `"
            + prompts["interview"]
            + "`; clients: `"
            + prompts["client"]
            + "`; judge: `"
            + prompts["judge"]
            + "`. Cost of the run: "
            + cost
            + "."
        )
    else:
        lines.append(
            "> **Simulated run** on " + results["runAt"][:10] + ". The scripted interviewer, scripted clients"
            " and a rule-based judge produced these numbers. They prove the harness works end to end; they"
            " are not Claude's scores. Run the live evaluation below to record the real ones."
        )
    lines += [
        "",
        "## How to run",
        "",
        "```",
        "cd apps/api",
        "uv run python -m app.modules.discovery.tests.eval_interview.run          # mock, free",
        "uv run python -m app.modules.discovery.tests.eval_interview.run --live   # Claude, about $2-3",
        "uv run python -m app.modules.discovery.tests.eval_interview.run --doc-only",
        "```",
        "",
        "`--live` needs `LLM_MODE=live` and `ANTHROPIC_API_KEY` in `apps/api/.env`. Each run uses a temporary"
        " database, so nothing is written to the app's own data. Human scores live in"
        " `apps/api/app/modules/discovery/tests/eval_interview/human_scores.json` (1 to 5 per client, after"
        " reading the transcript in `results/live.json`); `--doc-only` rebuilds this page with them.",
        "",
        "## Rubric (1 to 5)",
        "",
        "| Dimension | Question | 1 | 5 |",
        "|---|---|---|---|",
    ]
    for item in rubric:
        lines.append(
            "| " + item["name"] + " | " + item["question"] + " | " + item["one"] + " | " + item["five"] + " |"
        )
    lines += [
        "",
        "## Role-play interviews",
        "",
        "Five clients ask for something vague; each has a hidden real need the interview has to uncover.",
        "",
        "| Client | Language | Surface request | Hidden need | Client turns | Need found"
        " | Judge (avg) | Human |",
        "|---|---|---|---|---|---|---|---|",
    ]
    scores = human.get("scores", {})
    for client in results["clients"]:
        entry = scores.get(client["id"]) or {}
        human_score = "—" if entry.get("score") is None else number(entry["score"], 1)
        lines.append(
            "| "
            + client["organization"]
            + " | "
            + client["language"].upper()
            + " | "
            + cell(client["surfaceRequest"], 80)
            + " | "
            + cell(client["hiddenNeed"])
            + " | "
            + str(client["turns"])
            + " | "
            + ("yes" if client["judge"]["hiddenNeedFound"] else "no")
            + " | "
            + number(client["judge"]["average"])
            + " | "
            + human_score
            + " |"
        )
    label = "LLM judge" if live else "rule-based judge"
    lines += [
        "",
        "**Rubric average ("
        + label
        + "):** "
        + number(results["rubricAverage"])
        + " / 5 across "
        + str(len(results["clients"]))
        + " clients.",
        "",
        human_lines(results, human)[0],
        "",
    ]
    noted = False
    for client in results["clients"]:
        entry = scores.get(client["id"]) or {}
        if entry.get("note"):
            lines.append("- " + client["id"] + ": " + cell(entry["note"], 200))
            noted = True
    if noted:
        lines.append("")
    lines += [
        "### Scores per dimension",
        "",
        "| Client | " + " | ".join(item["name"] for item in rubric) + " | Judge summary |",
        "|---|" + "---|" * len(rubric) + "---|",
    ]
    for client in results["clients"]:
        by_key = {}
        for item in client["judge"]["scores"]:
            by_key[item["dimension"]] = item["score"]
        values = [str(by_key.get(item["key"], "—")) for item in rubric]
        lines.append(
            "| "
            + client["id"]
            + " | "
            + " | ".join(values)
            + " | "
            + cell(client["judge"]["summary"], 160)
            + " |"
        )
    lines += ["", "## Report grounding check", ""]
    if results["reports"]:
        lines += [
            "Every number in each generated report is compared with the evidence bundle"
            " (`services/grounding.py`).",
            "",
            "| Report | Language | Numbers checked | Grounded | Grounded % | Passed | Written by |",
            "|---|---|---|---|---|---|---|",
        ]
        for report in results["reports"]:
            writer = "Claude" if report["origin"] == "ai" else "scripted writer"
            lines.append(
                "| Demo "
                + report["demo"]
                + " | "
                + report["locale"].upper()
                + " | "
                + str(report["numbersChecked"])
                + " | "
                + str(report["groundedCount"])
                + " | "
                + number(report["groundedPercent"], 1)
                + "% | "
                + ("yes" if report["passed"] else "no: " + ", ".join(report["ungrounded"]))
                + " | "
                + writer
                + " |"
            )
    else:
        lines.append("Not run in this pass (`--skip-reports`).")
    lines += [
        "",
        "## Forecast quality (Demo A, measured)",
        "",
        "Time-ordered holdout of 180 days, every forecast at least 14 days old; recorded in"
        " `fixtures/feasibility.go.json` by the real assessment with all seven models.",
        "",
        "| Model | MAE | MAPE | Δ MAE vs naive |",
        "|---|---|---|---|",
    ]
    for row in results["forecast"]:
        lines.append(
            "| "
            + row["label"]
            + " | "
            + number(row.get("mae"))
            + " | "
            + number(row.get("mape"))
            + "% | "
            + ("—" if row.get("deltaVsNaive") is None else "{:+.2f}".format(row["deltaVsNaive"]))
            + " |"
        )
    lines += [
        "",
        "## Automated tests",
        "",
        "- `apps/api/app/modules/discovery/tests/`: pytest with recorded LLM responses and a fake"
        " gateway, no live calls (interview, problem, feasibility, models, RAG, report writer,"
        " grounding check, this harness).",
        "- `apps/web/src/features/discovery/tests/`: Vitest for every screen in EN and AR, API and"
        " mock modes,"
        " error and timeout states, hard-coded strings and report snapshots.",
        "",
    ]
    return "\n".join(lines)


def main(argv):
    only = None
    for item in argv:
        if item.startswith("--clients="):
            only = item.split("=", 1)[1].split(",")
    human = load_json(EVAL_DIR / "human_scores.json")
    if "--doc-only" in argv:
        path = RESULTS_DIR / "live.json"
        if not path.exists():
            path = RESULTS_DIR / "mock.json"
        results = load_json(path)
        DOC_PATH.write_text(build_doc(results, human), encoding="utf-8")
        print("rebuilt", DOC_PATH, "from", path.name)
        return 0
    live = "--live" in argv
    if live and not core_bridge.is_live():
        print("Live mode needs LLM_MODE=live and ANTHROPIC_API_KEY in apps/api/.env.")
        return 1
    if not live:
        os.environ["LLM_MODE"] = "mock"
    results = run(live, only, "--skip-reports" in argv)
    write_json(RESULTS_DIR / (results["mode"] + ".json"), results)
    if live or not (RESULTS_DIR / "live.json").exists():
        DOC_PATH.write_text(build_doc(results, human), encoding="utf-8")
        print("wrote", DOC_PATH)
    print("rubric average:", results["rubricAverage"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
