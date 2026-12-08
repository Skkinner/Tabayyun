from app.modules.discovery.tests.eval_feasibility import run


def test_ten_cases_cover_every_kind_and_decision():
    cases = run.load_cases()
    assert len(cases) == 10
    kinds = set()
    expected = set()
    for case in cases:
        kinds.add(case["category"])
        expected.add(case["expected"])
        assert case["whyExpected"].strip()
    assert kinds == {"ml_helps", "rule_wins", "missing_target", "short_history"}
    assert expected == {"go", "no_go", "needs_more_data"}


def test_recorded_accuracy_and_every_wrong_case_is_explained():
    explanations = run.load_json(run.EVAL_DIR / "explanations.json")
    for mode in ["mock", "live"]:
        path = run.RESULTS_DIR / (mode + ".json")
        if not path.exists():
            continue
        results = run.load_json(path)
        assert len(results["cases"]) == 10
        assert results["accuracy"] is not None
        for row in results["cases"]:
            if not row["correct"]:
                assert explanations.get(mode, {}).get(row["id"], "").strip(), row["id"]
    doc = run.DOC_PATH.read_text(encoding="utf-8")
    assert "Accuracy:" in doc
    assert "NOT EXPLAINED YET" not in doc


def test_the_eval_still_gives_the_recorded_decisions():
    recorded = run.load_json(run.RESULTS_DIR / "mock.json")
    results = run.run(False)
    assert results["accuracy"] == recorded["accuracy"]
    assert len(results["cases"]) == len(recorded["cases"])
    for index in range(len(results["cases"])):
        assert results["cases"][index]["id"] == recorded["cases"][index]["id"]
        assert results["cases"][index]["decision"] == recorded["cases"][index]["decision"]
