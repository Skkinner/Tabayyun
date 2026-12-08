"""Automation opportunities and time-saving calculator (WBS 4.5.1).

Owner: Member 4 (feature/watch-me-work).

Numbers come only from the deterministic formula below; the LLM (prompt
wmw/opportunities.v1, added once the gateway lands on Day 2) only suggests approach,
risks and required inputs. Every figure is an estimate until a sandbox run measures it.

    weekly manual hours = seconds per transaction × transactions per day × days per week ÷ 3600
    weekly savings      = weekly manual hours × reduction %

Demo B: 25 s × 120 × 5 ÷ 3600 = 4.17 h/week.
"""

# Result dataclasses mirror the camelCase wire format (like the contracts), hence N815.
# ruff: noqa: N815

from __future__ import annotations

from dataclasses import asdict, dataclass

WEEKS_PER_YEAR = 52
WEEKS_PER_MONTH = WEEKS_PER_YEAR / 12

# Text and video disagree when their per-run duration differs by more than this share.
DURATION_CONFLICT_TOLERANCE = 0.25


@dataclass(frozen=True)
class SavingsEstimate:
    secondsPerTransaction: float
    transactionsPerDay: float
    workingDaysPerWeek: float
    reductionPct: float
    dailyManualHours: float
    weeklyManualHours: float
    monthlyManualHours: float
    annualManualHours: float
    dailySavingsHours: float
    weeklySavingsHours: float
    monthlySavingsHours: float
    annualSavingsHours: float
    isEstimate: bool = True

    def to_dict(self) -> dict:
        return asdict(self)


def compute_savings(
    seconds_per_transaction: float,
    transactions_per_day: float,
    working_days_per_week: float = 5,
    reduction_pct: float = 100,
    *,
    ndigits: int = 2,
) -> SavingsEstimate:
    """Apply the WBS formula. ``reduction_pct`` is 0–100."""
    if seconds_per_transaction <= 0:
        raise ValueError("seconds_per_transaction must be > 0")
    if transactions_per_day <= 0:
        raise ValueError("transactions_per_day must be > 0")
    if not 0 < working_days_per_week <= 7:
        raise ValueError("working_days_per_week must be in (0, 7]")
    if not 0 <= reduction_pct <= 100:
        raise ValueError("reduction_pct must be between 0 and 100")

    daily = seconds_per_transaction * transactions_per_day / 3600
    weekly = daily * working_days_per_week
    share = reduction_pct / 100

    def r(x: float) -> float:
        return round(x, ndigits)

    return SavingsEstimate(
        secondsPerTransaction=seconds_per_transaction,
        transactionsPerDay=transactions_per_day,
        workingDaysPerWeek=working_days_per_week,
        reductionPct=reduction_pct,
        dailyManualHours=r(daily),
        weeklyManualHours=r(weekly),
        monthlyManualHours=r(weekly * WEEKS_PER_MONTH),
        annualManualHours=r(weekly * WEEKS_PER_YEAR),
        dailySavingsHours=r(daily * share),
        weeklySavingsHours=r(weekly * share),
        monthlySavingsHours=r(weekly * WEEKS_PER_MONTH * share),
        annualSavingsHours=r(weekly * WEEKS_PER_YEAR * share),
    )


@dataclass(frozen=True)
class InputConflict:
    field: str
    textValue: float
    observedValue: float
    message: str


def detect_input_conflicts(
    *,
    text_seconds_per_run: float | None,
    observed_seconds_per_repetition: float | None,
    text_frequency_per_day: float | None = None,
    observed_repeats: int | None = None,
    recording_minutes: float | None = None,
    tolerance: float = DURATION_CONFLICT_TOLERANCE,
) -> list[InputConflict]:
    """Compare what the employee wrote with what the recording shows.

    Every item returned must be confirmed by the user before the calculator runs (edge
    case in the WBS brief).

    * Duration: compared directly; flagged when they differ by more than ``tolerance``.
    * Frequency: a short recording cannot prove a daily volume, so when both a stated
      daily number and a repeat count from the recording exist, the user is always asked
      to confirm the daily number (Demo B C7: "120/day" vs "11 in 5 min").
    """
    conflicts: list[InputConflict] = []
    if text_frequency_per_day and observed_repeats and recording_minutes:
        conflicts.append(
            InputConflict(
                field="frequencyPerDay",
                textValue=text_frequency_per_day,
                observedValue=observed_repeats,
                message=(
                    f"The description says {text_frequency_per_day:g} per day; the "
                    f"{recording_minutes:g}-minute recording shows {observed_repeats}. "
                    "Confirm the daily number before estimating savings."
                ),
            )
        )
    if text_seconds_per_run and observed_seconds_per_repetition:
        diff = abs(text_seconds_per_run - observed_seconds_per_repetition) / text_seconds_per_run
        if diff > tolerance:
            conflicts.append(
                InputConflict(
                    field="manualSecondsPerRun",
                    textValue=text_seconds_per_run,
                    observedValue=round(observed_seconds_per_repetition, 1),
                    message=(
                        f"The description says {text_seconds_per_run:g} s per run but the recording "
                        f"shows about {observed_seconds_per_repetition:.0f} s. Confirm which to use."
                    ),
                )
            )
    return conflicts


def is_worth_automating(estimate: SavingsEstimate, min_weekly_hours: float = 0.5) -> bool:
    """Below this saving the opportunity is shown as not feasible (status not_feasible)."""
    return estimate.weeklySavingsHours >= min_weekly_hours


# propose_opportunities(workflow_id) -> list[AutomationOpportunity] is added on Day 2 once
# core.llm.complete_structured() (or the wmw stub) is available; it calls compute_savings()
# for every number it returns.
