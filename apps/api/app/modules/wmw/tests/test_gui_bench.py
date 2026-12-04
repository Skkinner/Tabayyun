"""WBS 5.4.5 — GUI benchmark subsets: scorers, parsers and recorded task ids (no network)."""

import json

import pytest

from bench.gui import guiworld, mind2web, omniact, run_gui, videogui
from bench.gui.common import RESULTS, SUBSETS

# ------------------------------------------------------------------ GUI-World (video scan)


def test_action_matching_window_is_one_to_one():
    # actions at 2 s and 5 s; a change 1.5 s after the first counts, one 2.5 s after does not
    assert guiworld.match_actions([3.5], [2.0]) == 1
    assert guiworld.match_actions([4.5], [2.0]) == 0
    assert guiworld.match_actions([1.0], [2.0]) == 1  # within 1 s before
    assert guiworld.match_actions([3.0], [2.0, 2.5]) == 1  # one change cannot match two actions
    assert guiworld.match_actions([3.0, 6.0], [2.0, 5.0]) == 2


def test_summary_is_micro_averaged():
    rows = [
        {"actions": 4, "changes": 2, "matched": 2, "segments": 3},
        {"actions": 6, "changes": 6, "matched": 3, "segments": 7},
    ]
    s = guiworld.summarise(rows)
    assert s["recall"] == 0.5 and s["precision"] == 0.625 and s["f1"] == 0.556
    assert s["stepCountRatio"] == round(10 / 12, 2)


# ------------------------------------------------------------------ VideoGUI / Mind2Web scorers


def test_videogui_actions_and_plan_score():
    gold = videogui.actions_of(
        "1. Click on Models\n2. Click on Search box\n3. Key board Type natural scene\n"
    )
    assert gold == ["Click on Models", "Click on Search box", "Key board Type natural scene"]
    assert videogui.score_plan(gold, gold) == {"precision": 1.0, "recall": 1.0, "f1": 1.0}
    out_of_order = videogui.score_plan(["Key board Type natural scene", "Click on Models"], gold)
    assert out_of_order["precision"] == 0.5  # matching keeps the labelled order
    assert videogui.score_plan(["Open the settings"], gold)["f1"] == 0.0


def test_mind2web_parse_and_flow_score():
    assert mind2web.parse_action("[searchbox]  Find a location -> TYPE: Boston") == (
        "TYPE",
        "find a location boston",
    )
    assert mind2web.parse_action("[svg]   -> CLICK") == ("CLICK", "")
    gold = [
        "[combobox]  Reservation type -> SELECT: Pickup",
        "[searchbox]  Find a location -> TYPE: Boston",
        "[button]  Update search -> CLICK",
    ]
    assert mind2web.score_flow(gold, gold)["f1"] == 1.0
    wrong_op = mind2web.score_flow(["[searchbox]  Find a location -> CLICK"], gold)
    assert wrong_op["precision"] == 0.0
    assert mind2web.is_form_flow([*gold, "[button]  Next -> CLICK"])
    assert not mind2web.is_form_flow(gold)  # fewer than 4 actions


def test_mind2web_header_regex_reads_task_headers_only():
    text = (
        '[{"website": "exploretock", "domain": "Travel", "subdomain": "Restaurant", '
        '"annotation_id": "a-1", "confirmed_task": "Book a \\"table\\" for 2", '
        '"action_reprs": ["[button]  18 -> CLICK"], "actions": [{"raw_html": "<html>{...}</html>"}]}]'
    )
    m = mind2web.HEADER.search(text)
    assert m and m.group(4) == "a-1" and json.loads(m.group(6)) == ["[button]  18 -> CLICK"]
    assert json.loads(f'"{m.group(5)}"') == 'Book a "table" for 2'


# ------------------------------------------------------------------ OmniACT scorer (never executes)


GOLD = 'pyautogui.click(1881.5,1116.0)\npyautogui.write("hello")\npyautogui.hotkey("cmd", "s")'


def test_omniact_parser_reads_calls_in_order_without_running():
    acts = omniact.parse_actions(GOLD)
    assert [a.name for a in acts] == ["click", "write", "hotkey"]
    assert acts[0].args == (1881.5, 1116.0)
    hostile = "import os\nos.system('echo pwned')\npyautogui.click(__import__('os').getpid(), 3)"
    acts = omniact.parse_actions(hostile)  # parsed only: nothing runs, non-literals become None
    assert [a.name for a in acts] == ["click"] and acts[0].args == (None, 3)
    assert omniact.parse_actions("not python (") == []


def test_omniact_score():
    assert omniact.score_script(GOLD, GOLD) == {"sequence": 1.0, "action": 1.0}
    near = GOLD.replace("1881.5,1116.0", "1900,1130")  # 23 px away: inside the tolerance
    assert omniact.score_script(near, GOLD)["action"] == 1.0
    far = GOLD.replace("1881.5,1116.0", "100,100")
    assert omniact.score_script(far, GOLD) == {"sequence": 1.0, "action": round(2 / 3, 3)}
    typo = GOLD.replace('"hello"', '"Hello "')  # case and spaces ignored
    assert omniact.score_script(typo, GOLD)["action"] == 1.0
    missing = "pyautogui.click(1881.5,1116.0)"
    assert omniact.score_script(missing, GOLD) == {"sequence": 0.0, "action": 0.0}


def test_omniact_task_text():
    assert omniact.task_text(
        "Task: Navigate to see the upcoming titles\nOutput Script:\npyautogui.moveTo(1,2)"
    ) == (
        "Navigate to see the upcoming titles",
        "pyautogui.moveTo(1,2)",
    )


# ------------------------------------------------------------------ recorded subsets and results


@pytest.mark.parametrize(
    ("suite", "size"), [("guiworld", 20), ("videogui", 10), ("omniact", 20), ("mind2web", 10)]
)
def test_subsets_recorded_with_unique_task_ids(suite, size):
    data = json.loads((SUBSETS / f"{suite}.json").read_text(encoding="utf-8"))
    ids = [t["id"] for t in data["tasks"]]
    assert len(ids) == size == len(set(ids)) and data["dataset"] and data["selection"]


def test_results_have_task_ids_and_guiworld_scores():
    for suite in run_gui.SUITES:
        r = json.loads((RESULTS / f"{suite}.json").read_text(encoding="utf-8"))
        subset = json.loads((SUBSETS / f"{suite}.json").read_text(encoding="utf-8"))
        assert r["taskIds"] == [t["id"] for t in subset["tasks"]]
        assert r.get("status") in (None, "pending", "measured")
    gw = json.loads((RESULTS / "guiworld.json").read_text(encoding="utf-8"))
    for c in gw["configs"]:
        assert len(c["rows"]) == 20 and 0 <= c["recall"] <= 1 and 0 <= c["precision"] <= 1
    assert run_gui.summary_rows()[0][0].startswith("GUI-World")


@pytest.mark.parametrize("suite", [videogui, mind2web])
def test_model_suites_pending_without_a_key(suite, monkeypatch):
    monkeypatch.setattr(suite, "llm_live", lambda: False)
    r = suite.run()
    assert r["status"] == "pending" and "LLM_MODE=live" in r["reason"] and r["taskIds"]
