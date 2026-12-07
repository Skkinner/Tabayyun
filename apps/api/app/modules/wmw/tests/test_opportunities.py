"""WBS 4.5.1 — time-saving calculator (Demo B = 4.17 h/week)."""

import pytest

from app.modules.wmw.services.opportunities import (
    compute_savings,
    detect_input_conflicts,
    is_worth_automating,
)


def test_demo_b_weekly_hours():
    est = compute_savings(25, 120, 5, 100)
    assert est.weeklyManualHours == 4.17
    assert est.dailyManualHours == 0.83
    assert est.annualManualHours == round(25 * 120 * 5 / 3600 * 52, 2)
    assert est.isEstimate is True


def test_reduction_pct_applies_to_savings_only():
    est = compute_savings(25, 120, 5, 80)
    assert est.weeklyManualHours == 4.17
    assert est.weeklySavingsHours == round(25 * 120 * 5 / 3600 * 0.8, 2)


@pytest.mark.parametrize(
    "args",
    [(0, 120, 5, 100), (25, 0, 5, 100), (25, 120, 0, 100), (25, 120, 8, 100), (25, 120, 5, 120)],
)
def test_invalid_inputs(args):
    with pytest.raises(ValueError):
        compute_savings(*args)


def test_conflict_when_video_duration_differs():
    # Text says 25 s per invoice; recording shows one loop every ~45 s.
    c = detect_input_conflicts(text_seconds_per_run=25, observed_seconds_per_repetition=45)
    assert len(c) == 1 and c[0].field == "manualSecondsPerRun"


def test_no_conflict_within_tolerance():
    # Demo B: 11 loops in 5 min ≈ 27 s, close to the stated 25 s.
    assert detect_input_conflicts(text_seconds_per_run=25, observed_seconds_per_repetition=300 / 11) == []
    assert detect_input_conflicts(text_seconds_per_run=None, observed_seconds_per_repetition=27) == []


def test_c7_frequency_needs_confirmation():
    c = detect_input_conflicts(
        text_seconds_per_run=25,
        observed_seconds_per_repetition=27.5,
        text_frequency_per_day=120,
        observed_repeats=11,
        recording_minutes=5,
    )
    assert [x.field for x in c] == ["frequencyPerDay"]
    assert "120" in c[0].message and "11" in c[0].message


def test_not_feasible_when_saving_is_tiny():
    assert is_worth_automating(compute_savings(25, 120, 5, 100))
    assert not is_worth_automating(compute_savings(10, 2, 5, 100))
