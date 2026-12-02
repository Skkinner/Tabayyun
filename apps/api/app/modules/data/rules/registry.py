"""Rule registry (WBS 3.2.1 · Member 3).

Maps rule ids (= CleaningOperation.rule in contracts/data.ts) to functions.
Used by profiling, cleaning and script generation; RULES_ENABLED = False is the
"rules off" baseline for bench/baselines/no_rules.py.

Every registered function has the same signature: fn(df, column) -> list[Change].
`scope` says how to call it:
  "column"  call once per column
  "row"     call once per table (column=None); its Changes drop whole rows (column "*")
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd

from . import aggregate_rows, arabic_normalization, digits, duplicates, hijri, hospitals, missing_values, pii, regions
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
    scope: str = "column"  # column | row


_RULES: dict[str, Rule] = {}


def register(rule: Rule) -> None:
    if rule.id not in CONTRACT_RULE_IDS:
        raise ValueError(f"unknown rule id {rule.id!r}: not in CleaningOperation.rule")
    if rule.id in _RULES:
        raise ValueError(f"rule {rule.id!r} registered twice")
    if rule.scope not in ("column", "row"):
        raise ValueError(f"rule {rule.id!r}: scope must be 'column' or 'row'")
    _RULES[rule.id] = rule


def get_rule(rule_id: str) -> Rule:
    try:
        return _RULES[rule_id]
    except KeyError:
        raise KeyError(f"rule {rule_id!r} is not registered") from None


def all_rules() -> list[Rule]:
    """Registered rules, or none when RULES_ENABLED is False (benchmark baseline)."""
    return list(_RULES.values()) if RULES_ENABLED else []


def run_rule(rule: Rule, df: pd.DataFrame, columns: list[str] | None = None) -> list[Change]:
    """All Changes of one rule on a table: per column, or once for row rules."""
    if rule.scope == "row":
        return rule.fn(df, None)
    return [c for col in (columns or list(df.columns)) for c in rule.fn(df, col)]


def _row_label_rule(df: pd.DataFrame, column: str | None) -> list[Change]:
    return aggregate_rows.drop_aggregate_row(df, column)


def _row_duplicate_rule(df: pd.DataFrame, column: str | None) -> list[Change]:
    return duplicates.drop_duplicate(df)


def _mask_rule(df: pd.DataFrame, column: str) -> list[Change]:
    return pii.mask_pii(df, [column])


register(Rule(digits.RULE_ID, "arabic_indic_digits", digits.normalize_numbers,
              "Arabic-Indic digits and separators → Western digits; '1,243' → '1243'"))
register(Rule(hijri.RULE_ID, "mixed_calendar", hijri.convert_hijri,
              "Hijri (Umm al-Qura) and day-first dates → ISO Gregorian"))
register(Rule(regions.RULE_ID, "region_name_variant", regions.map_regions,
              "Region spellings → one of the 13 official regions"))
register(Rule(arabic_normalization.RULE_ID, "arabic_normalization", arabic_normalization.normalize_column,
              "Spelling variants (أ/إ/ا, ى/ي, ة/ه) → the column's most common spelling"))
register(Rule(hospitals.RULE_ID, "hospital_name_variant", hospitals.map_hospitals,
              "Hospital names and codes → hospital_id from the directory"))
register(Rule(missing_values.RULE_ID, "missing_as_text", missing_values.text_to_null,
              "'-', 'لا يوجد', 'N/A' → empty; zeros are asked about, never changed"))
register(Rule(pii.RULE_ID, "pii", _mask_rule,
              "Names, Saudi IDs, mobiles and emails → [MASKED]"))
register(Rule(aggregate_rows.RULE_ID, "aggregate_row", _row_label_rule,
              "Total rows (المجموع / الإجمالي / Total) removed, sums checked", scope="row"))
register(Rule(duplicates.RULE_ID, "duplicate", _row_duplicate_rule,
              "Repeated rows (after normalization) removed, the first kept", scope="row"))
