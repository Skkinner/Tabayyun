"""Benchmark (WBS 3.6.1): one seed, end to end. The benchmark is the test."""
from __future__ import annotations

import json

import pytest

from bench import cli
from bench import run as bench


@pytest.fixture(scope="module")
def results(tmp_path_factory):
    out = tmp_path_factory.mktemp("bench") / "results.json"
    cli.main(["--seeds", "1445", "--out", str(out)])
    return json.loads(out.read_text(encoding="utf-8"))


def test_every_error_type_is_scored(results):
    assert [r["errorType"] for r in results["rows"]] == bench.TYPES
    assert results["status"] == "ok" and results["seeds"] == [1445]


def test_saudi_rules_beat_the_generic_pipeline(results):
    for r in results["rows"]:
        assert r["recall"]["mean"] >= r["noRulesRecall"]["mean"]
        assert r["repair"]["mean"] >= r["noRulesRepair"]["mean"]
    # Ours must change nothing it should not. The generic count depends on how the installed pandas
    # reads dates (769 with pandas 3, 0 on CI), so only "not worse" is checked for it.
    assert results["falseRepairs"]["ours"]["mean"] == 0
    assert results["falseRepairs"]["ours"]["mean"] <= results["falseRepairs"]["noRules"]["mean"]


def test_seed_1445_reproduces_demo_a(results):
    injected = {r["errorType"]: r["injected"] for r in results["rows"]}
    assert injected["duplicate"] == 42 and injected["aggregate_row"] == 10
    assert injected["mixed_calendar"] == 1111


def test_matching_scores_are_reported(results):
    m = results["matching"]
    assert m["precision"]["mean"] == 1.0 and 0 < m["recall"]["mean"] <= 1.0


def test_held_out_variants_are_reported_honestly(results):
    unseen = {r["errorType"]: r for r in results["unseen"]}
    assert set(unseen) == set(bench.UNSEEN)
    assert all(r["injected"] > 0 for r in unseen.values())
    assert any(r["repair"]["mean"] < 1.0 for r in unseen.values())   # the benchmark shows real failures


def test_not_run_baselines_say_why(results):
    for item in results["notRun"]:
        assert item["reason"]


def test_typo_changes_one_letter():
    import random

    rng = random.Random(1)
    for word in ("Makkah", "King Fahd Hospital"):
        typo = bench._typo(word, rng)
        assert typo != word and abs(len(typo) - len(word)) <= 1
