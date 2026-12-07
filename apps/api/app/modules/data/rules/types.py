"""Shared rule types for the Saudi data rules library (WBS 3.2.1 · Member 3).

Every rule is a pure function on (df, column). It never mutates its input and returns
Change records (row, column, before, after, rule_id). Detection functions return Findings.
No LLM is used anywhere in the rules (plan section 13.3), so every result is testable.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


ROW = "*"  # Change.column for row-level operations (drop a total or duplicate row)


@dataclass(frozen=True)
class Change:
    """One changed cell. `row` is the DataFrame index label of the row.

    Row-level operations use column == ROW ("*") and after = None: the whole row is dropped.
    """

    row: int
    column: str
    before: str | None
    after: str | None
    rule_id: str


@dataclass(frozen=True)
class Finding:
    """A cell a rule recognised (detection), or could not fix safely (reason)."""

    row: int
    column: str
    value: str
    reason: str
    suggestion: str | None = None  # best guess shown to the user when the rule asks instead of changing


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
    drop: list[int] = []
    for c in changes:
        if c.column == ROW:
            if c.row not in drop:
                drop.append(c.row)
        else:
            out.at[c.row, c.column] = c.after
    return out.drop(index=drop) if drop else out
