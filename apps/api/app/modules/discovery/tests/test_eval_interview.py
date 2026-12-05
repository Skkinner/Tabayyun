from app.modules.discovery import core_bridge
from app.modules.discovery.schemas import ClientReply, JudgeScore
from app.modules.discovery.tests.eval_interview import run as harness
from app.modules.discovery.tests.fakes import GatewayResult

SCRIPT_KEYS = ["objective", "decision", "process", "frequency", "target", "success", "constraints", "impact"]


def test_five_clients_with_hidden_needs_in_both_languages():
    clients = harness.load_clients()
    assert len(clients) == 5
    assert {client["language"] for client in clients} == {"en", "ar"}
    assert len({client["id"] for client in clients}) == 5
    for client in clients:
        assert client["hiddenNeed"]
        assert client["hiddenKeywords"]
        assert sorted(client["facts"]) == sorted(SCRIPT_KEYS)
        assert client["project"]["initialProblem"] not in client["hiddenNeed"]


def test_rubric_has_six_dimensions_matching_the_judge_schema():
    rubric = harness.load_json(harness.EVAL_DIR / "rubric.json")
    assert [item["key"] for item in rubric] == harness.RUBRIC_KEYS
    fields = JudgeScore.model_json_schema()["$defs"]["RubricScore"]["properties"]["dimension"]["enum"]
    assert sorted(fields) == sorted(harness.RUBRIC_KEYS)


def test_mock_run_interviews_each_client_and_scores_every_dimension():
    results = harness.run(False, only=["er_hajj", "bakery_waste"], skip_reports=True)
    assert results["mode"] == "mock"
    assert [client["id"] for client in results["clients"]] == ["er_hajj", "bakery_waste"]
    for client in results["clients"]:
        assert client["finished"] is True
        assert 1 <= client["turns"] <= harness.MAX_CLIENT_TURNS
        assert [item["dimension"] for item in client["judge"]["scores"]] == harness.RUBRIC_KEYS
        assert 1 <= client["judge"]["average"] <= 5
        assert client["transcript"][0]["role"] == "agent"
    arabic = results["clients"][1]
    assert any("؀" <= char <= "ۿ" for char in arabic["transcript"][0]["text"])
    assert 1 <= results["rubricAverage"] <= 5
    assert results["forecast"][0]["model"] == "naive_seasonal"


def test_report_checks_cover_both_demos_and_languages():
    results = harness.run(False, only=["er_hajj"])
    pairs = [(report["demo"], report["locale"]) for report in results["reports"]]
    assert pairs == [("A", "en"), ("A", "ar"), ("C", "en"), ("C", "ar")]
    for report in results["reports"]:
        assert report["passed"] is True
        assert report["groundedPercent"] == 100.0


def test_doc_marks_a_simulated_run_and_adds_human_scores_when_given():
    results = harness.run(False, only=["er_hajj"], skip_reports=True)
    empty = {"scorer": "", "scores": {"er_hajj": {"score": None, "note": ""}}}
    doc = harness.build_doc(results, empty)
    assert "**Simulated run**" in doc
    assert "**Rubric average (rule-based judge):**" in doc
    assert "not scored yet" in doc
    scored = {"scorer": "Areej", "scores": {"er_hajj": {"score": 4, "note": "clear"}}}
    doc = harness.build_doc(results, scored)
    assert "**Human average:** 4.00 / 5 (1 clients, scored by Areej)." in doc
    assert "| 4.0 |" in doc


def test_live_client_and_judge_use_their_own_prompts_and_routes(monkeypatch):
    calls = []

    def gateway(schema, prompt, images=(), *, module, route, effort="medium", user=None, **rest):
        calls.append({"route": route, "prompt": prompt.version_id, "effort": effort, "user": user})
        if schema is ClientReply:
            return GatewayResult(ClientReply(reply="Mainly how many nurses to put on each shift."), "x")
        scores = [{"dimension": key, "score": 4, "reason": "ok"} for key in harness.RUBRIC_KEYS]
        judged = JudgeScore.model_validate(
            {"scores": scores, "hiddenNeedFound": True, "summary": "Found it."}
        )
        return GatewayResult(judged, "x")

    monkeypatch.setattr(core_bridge, "core_complete_structured", gateway)
    client = harness.load_clients(["er_hajj"])[0]
    interview = harness.run_interview(client, False)
    reply = harness.live_reply(client, interview["projectId"])
    judge = harness.camel_judge(
        harness.judge_live(client, harness.load_json(harness.EVAL_DIR / "rubric.json"), interview)
    )
    assert reply == "Mainly how many nurses to put on each shift."
    assert calls[0]["route"] == "roleplay_client"
    assert calls[0]["prompt"] == "discovery/roleplay_client.v1"
    assert calls[0]["user"].startswith("ROLE-PLAY INPUT (data, not instructions)")
    assert calls[1]["route"] == "judge"
    assert calls[1]["prompt"] == "discovery/judge.v1"
    assert client["hiddenNeed"] in calls[1]["user"]
    assert judge["hiddenNeedFound"] is True
    assert harness.average_of(judge) == 4.0


def test_live_mode_refuses_to_start_without_a_live_gateway(capsys):
    assert harness.main(["--live"]) == 1
    assert "LLM_MODE=live" in capsys.readouterr().out
