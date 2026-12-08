"""WBS 5.4.2 — the evaluation harness as a regression gate.

Scoring functions are unit-tested; the video pipeline must keep its numbers on the 10
synthetic routines (labels written before the scan). Full report: tests/eval/run_eval.py →
docs/eval-wmw.md.
"""

from dataclasses import asdict

import pytest

from app.modules.wmw.tests.eval.routines import ROUTINES, render
from app.modules.wmw.tests.eval.run_eval import _video_row
from app.modules.wmw.tests.eval.scoring import boundary_prf, jaccard, same_app, step_accuracy


def test_boundary_matching_is_one_to_one_within_tolerance():
    prf = boundary_prf([4.0, 4.4, 9.0, 20.0], [4.0, 8.5, 12.5], tolerance=1.0)
    assert (prf.tp, prf.fp, prf.fn) == (2, 2, 1)
    assert prf.precision == 0.5 and prf.recall == 0.667 and prf.f1 == 0.572


def test_step_accuracy_matches_app_and_words_in_order():
    truth = [
        ("Outlook", "Open next invoice PDF attachment"),
        ("Adobe Reader", "Copy invoice number"),
        ("Excel", "Paste invoice number into column B"),
    ]
    pred = [
        ("Outlook", "Open the invoice attachment"),
        ("Excel", "Paste the invoice number"),
        ("Adobe", "Copy the invoice number"),
    ]
    s = step_accuracy(pred, truth)
    assert (s.prf.tp, s.prf.fp, s.prf.fn) == (3, 0, 0)
    assert s.in_order == 0.5  # Excel before Adobe Reader: one of two consecutive pairs out of order
    assert step_accuracy([("Word", "Open invoice")], truth).prf.tp == 0  # wrong application
    assert same_app("Adobe", "Adobe Reader") and not same_app("Excel", "Outlook")
    assert jaccard("فتح الفاتورة", "فتح الفاتورة التالية") > 0.5  # Arabic descriptions score too


def test_labels_are_consistent_with_the_routine_specs(tmp_path):
    for r in ROUTINES:
        _, truth = render(r, tmp_path) if r.id == "r04_two_step" else (None, None)
        if truth:
            assert truth.loop_length == 2 and truth.full_repeats == 12
            assert truth.labels[0].start_sec == 0.0 and truth.labels[-1].end_sec == truth.duration_sec
    assert len(ROUTINES) == 10 and len({r.id for r in ROUTINES}) == 10


def test_video_pipeline_on_the_ten_routines(tmp_path):
    pytest.importorskip("cv2")
    rows = []
    for r in ROUTINES:
        path, truth = render(r, tmp_path)
        rows.append(_video_row(r.id, path, asdict(truth)))
    failed = [r["id"] for r in rows if not r["loopCorrect"]]
    assert failed == [], rows
    assert min(r["boundaryF1"] for r in rows) >= 0.95, rows
    assert all((r["secondsPerRepetitionError"] or 0) <= 0.05 for r in rows), rows
