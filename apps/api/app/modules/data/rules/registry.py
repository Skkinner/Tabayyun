"""Rule registry (WBS 3.2.1 · Member 3).

Maps rule ids (= CleaningOperation.rule in contracts/data.ts) to functions.
Used by profiling, cleaning and script generation; RULES_ENABLED = False is the
"rules off" baseline for bench/baselines/no_rules.py.

Day 1: normalize_digits and convert_hijri. The other seven ids are added on Day 2.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd

from . import digits, hijri
from .types import Change

# The nine values allowed by CleaningOperation.rule in contracts/data.ts.
CONTRACT_RULE_IDS = frozenset({
    "convert_hijri", "normalize_digits", "map_region", "normalize_arabic", "drop_aggregate_row",
    "text_to_null", "map_hospital", "mask_pii", "drop_duplicate",
})

RULES_ENABLED = True

RuleFn = Callable[[pd.DataFrame, str], list[Change]]


@dataclass(frozen=True)
class Rule:
    id: str
    issue_type: str  # IssueType it fixes
    fn: RuleFn
    description: str


_RULES: dict[str, Rule] = {}


def register(rule: Rule) -> None:
    if rule.id not in CONTRACT_RULE_IDS:
        raise ValueError(f"unknown rule id {rule.id!r}: not in CleaningOperation.rule")
    if rule.id in _RULES:
        raise ValueError(f"rule {rule.id!r} registered twice")
    _RULES[rule.id] = rule


def get_rule(rule_id: str) -> Rule:
    try:
        return _RULES[rule_id]
    except KeyError:
        raise KeyError(f"rule {rule_id!r} is not registered") from None


def all_rules() -> list[Rule]:
    """Registered rules, or none when RULES_ENABLED is False (benchmark baseline)."""
    return list(_RULES.values()) if RULES_ENABLED else []


register(Rule(digits.RULE_ID, "arabic_indic_digits", digits.normalize_digits,
              "Arabic-Indic digits and separators → Western digits"))
register(Rule(hijri.RULE_ID, "mixed_calendar", hijri.convert_hijri,
              "Hijri (Umm al-Qura) and day-first dates → ISO Gregorian"))
