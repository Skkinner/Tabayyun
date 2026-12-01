"""Shared rule types for the Saudi data rules library (WBS 3.2.1 · Member 3).

Every rule is a pure function on (df, column). It never mutates its input and returns
Change records (row, column, before, after, rule_id). Detection functions return Findings.
No LLM is used anywhere in the rules (plan section 13.3), so every result is testable.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass(frozen=True)
class Change:
    """One changed cell. `row` is the DataFrame index label of the row."""

    row: int
    column: str
    before: str
    after: str | None
    rule_id: str


@dataclass(frozen=True)
class Finding:
    """A cell a rule recognised (detection), or could not fix safely (reason)."""

    row: int
    column: str
    value: str
    reason: str


@dataclass
class RuleResult:
    """Changes plus the cells the rule left alone on purpose (never guessed)."""

    changes: list[Change] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)


def is_blank(value: object) -> bool:
    """True for None, NaN and empty or whitespace-only strings."""
    if value is None:
        return True
    if isinstance(value, float) and pd.isna(value):
        return True
    return isinstance(value, str) and value.strip() == ""


def apply_changes(df: pd.DataFrame, changes: list[Change]) -> pd.DataFrame:
    """Return a COPY of df with the changes applied. The input is never modified."""
    out = df.copy()
    for c in changes:
        out.at[c.row, c.column] = c.after
    return out
