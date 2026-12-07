"""WBS 4.4.2 — repeated step signatures are detected (Demo B: 6-step loop × 11)."""

from app.modules.wmw.services.repetition import detect_repetitions, step_signature

LOOP = [
    ("Outlook", "Open next invoice PDF"),
    ("Adobe Reader", "Copy invoice number"),
    ("Excel", "Paste into column B"),
    ("Adobe Reader", "Copy invoice date"),
    ("Excel", "Copy total, paste into column D"),
    ("Adobe Reader", "Save and close PDF"),
]


def make_steps(loops=11, seconds_per_loop=27.0, prefix=(), tail=0):
    steps, order, t = [], 0, 0.0
    for app, desc in prefix:
        steps.append(
            {"id": f"s{order}", "order": order, "application": app, "description": desc, "evidence": []}
        )
        order += 1
    for k in range(loops + (1 if tail else 0)):
        for j, (app, desc) in enumerate(LOOP):
            if k == loops and j >= tail:
                break
            steps.append(
                {
                    "id": f"s{order}",
                    "order": order,
                    "application": app,
                    # Iteration-specific detail must not break the signature.
                    "description": f"{desc} #{1000 + k}",
                    "evidence": [{"source": "video", "ref": f"t={t:.0f}", "startSec": t}],
                }
            )
            order += 1
            t += seconds_per_loop / len(LOOP)
    return steps


def test_signature_ignores_numbers_and_case():
    a = {"application": "Excel", "description": "Paste invoice 4411 into column B"}
    b = {"application": "excel", "description": "paste INVOICE 9 into column B."}
    assert step_signature(a) == step_signature(b)


def test_demo_b_loop_found():
    steps, groups = detect_repetitions(make_steps())
    assert len(groups) == 1
    g = groups[0]
    assert g.loopLength == 6
    assert abs(g.repeatCount - 11) <= 1
    assert g.secondsPerRepetition == 27.0
    assert all(s["repeated"] and s["repetitionGroup"] == g.id for s in steps)


def test_partial_last_loop_and_prefix():
    prefix = [("Outlook", "Open inbox"), ("Excel", "Open tracker workbook")]
    steps, groups = detect_repetitions(make_steps(loops=4, prefix=prefix, tail=3))
    g = groups[0]
    assert (g.startIndex, g.loopLength, g.repeatCount, g.partialTail) == (2, 6, 4, 3)
    assert not steps[0]["repeated"] and not steps[1]["repeated"]
    assert steps[-1]["repeated"]


def test_no_repetition():
    steps = make_steps(loops=1)
    out, groups = detect_repetitions(steps)
    assert groups == []
    assert not any(s["repeated"] for s in out)


def test_input_not_mutated():
    steps = make_steps(loops=3)
    detect_repetitions(steps)
    assert "repeated" not in steps[0]
