import string

import numpy as np
import pandas as pd

from bench.public import run_public, tabular


def binary_frame(rows=1500):
    rng = np.random.default_rng(0)
    letters = list(string.ascii_uppercase[:20])
    codes = ["".join(rng.choice(letters, 10)) for _ in range(rows)]
    frame = pd.DataFrame({"id": np.arange(rows), "f_00": rng.normal(size=rows), "f_27": codes})
    signal = frame["f_00"] + np.array([ord(code[3]) - 70 for code in codes]) * 0.4
    frame["target"] = (signal + rng.normal(scale=0.3, size=rows) > 0).astype(int)
    return frame


def regression_frame(rows=600):
    rng = np.random.default_rng(1)
    frame = pd.DataFrame({"id": np.arange(1, rows + 1), "spacegroup": rng.choice([12, 33, 167, 227], rows)})
    frame["percent_atom_al"] = rng.uniform(0, 1, rows)
    frame["formation_energy_ev_natom"] = 0.1 + 0.2 * frame["percent_atom_al"]
    frame["bandgap_energy_ev"] = 1.0 + 3 * frame["percent_atom_al"]
    return frame


def test_fixed_length_codes_are_split_into_characters():
    features = tabular.build_features(binary_frame(200), ["id", "target"])
    assert "f_27_char0" in features.columns
    assert "f_27_char9" in features.columns
    assert "f_27_unique" in features.columns
    assert "f_27" not in features.columns
    assert "target" not in features.columns


def test_binary_competition_beats_the_baseline_and_writes_probabilities():
    frame = binary_frame()
    train, test = frame.iloc[:1200], frame.iloc[1200:].drop(columns=["target"])
    spec = run_public.COMPETITIONS["tabular-playground-series-may-2022"]
    submission, details = tabular.solve(spec, train, test)
    assert list(submission.columns) == ["id", "target"]
    assert len(submission) == 300
    assert submission["target"].between(0, 1).all()
    assert details["validationScores"]["baseline"] == 0.5
    assert details["validationScores"][details["chosenModel"]] > 0.9


def test_regression_competition_predicts_both_targets_without_negatives():
    frame = regression_frame()
    targets = ["formation_energy_ev_natom", "bandgap_energy_ev"]
    train, test = frame.iloc[:500], frame.iloc[500:].drop(columns=targets)
    spec = run_public.COMPETITIONS["nomad2018-predict-transparent-conductors"]
    submission, details = tabular.solve(spec, train, test)
    assert list(submission.columns) == ["id"] + targets
    assert (submission[targets] >= 0).all().all()
    assert details["lowerIsBetter"] is True
    assert details["validationScores"][details["chosenModel"]] < details["validationScores"]["baseline"]


def test_grading_reads_the_report_printed_by_the_grader(tmp_path, monkeypatch):
    package = tmp_path / "fake" / "mlebench"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("")
    (package / "registry.py").write_text(
        "from pathlib import Path\n"
        "class R:\n"
        "    def set_data_dir(self, path):\n"
        "        return self\n"
        "    def get_competition(self, name):\n"
        "        return name\n"
        "registry = R()\n"
    )
    (package / "grade.py").write_text(
        "class Report:\n"
        "    def __init__(self, name):\n"
        "        self.name = name\n"
        "    def to_dict(self):\n"
        "        return {'competition_id': self.name, 'score': 0.97, 'any_medal': False}\n"
        "def grade_csv(path, competition):\n"
        "    return Report(competition)\n"
    )
    monkeypatch.setenv("PYTHONPATH", str(tmp_path / "fake"))
    submission = tmp_path / "submission.csv"
    submission.write_text("id,target\n1,0.5\n")
    import sys

    report = run_public.grade(sys.executable, submission, "tabular-playground-series-may-2022", tmp_path)
    assert report == {
        "competition_id": "tabular-playground-series-may-2022",
        "score": 0.97,
        "any_medal": False,
    }


def test_doc_lists_exact_task_ids_and_says_when_nothing_has_run():
    doc = run_public.build_doc({"runAt": "2026-12-03T00:00:00", "mlebench": []})
    assert "`nomad2018-predict-transparent-conductors`, `tabular-playground-series-may-2022`" in doc
    assert "2 of 22 competitions | not run yet" in doc
    assert "needs a code-execution sandbox" in doc


def test_doc_reports_medals_next_to_the_published_reference():
    report = {
        "score": 0.0612,
        "median_threshold": 0.0698,
        "bronze_threshold": 0.0658,
        "gold_threshold": 0.0589,
        "any_medal": True,
        "bronze_medal": True,
        "above_median": True,
    }
    row = {
        "competition": "nomad2018-predict-transparent-conductors",
        "validationMetric": "mean column-wise RMSLE",
        "chosenModel": "xgboost",
        "validationScores": {"baseline": 0.2, "xgboost": 0.06},
        "report": report,
    }
    doc = run_public.build_doc({"runAt": "2026-12-03T00:00:00", "mlebench": [row]})
    assert "1 of 1 with a medal; 1 of 1 above the leaderboard median" in doc
    assert "| `nomad2018-predict-transparent-conductors` | mean column-wise RMSLE | xgboost | 0.0612 |" in doc
    assert "34.3% any medal on Lite" in doc


def test_agent_suites_stop_with_a_clear_message(capsys):
    assert run_public.main(["--suite", "dabstep"]) == 2
    assert "code-execution sandbox" in capsys.readouterr().out
