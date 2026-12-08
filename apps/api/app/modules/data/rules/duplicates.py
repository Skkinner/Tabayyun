"""Rule drop_duplicate (WBS 3.2.1 · Member 3).

Exact and normalized duplicate rows. Before comparing, every cell is normalized the same way the
other rules do, so these count as the same row:
  "1445/12/09" = "2024-06-15"      "١٣٠٢" = "1302" = "1,302"      "مكه المكرمه" = "مكة المكرمة"
The first row of each group is kept; the others become row-level Changes (column "*").

Possible duplicates are different: same key columns (e.g. same hospital, same day, same shift)
but different counts (1240 vs 1302). They are only reported, never dropped: the client decides.
Rows that repeat on purpose (two shifts with the same numbers) are kept apart by `key_columns`.
"""
from __future__ import annotations

from collections import defaultdict

import pandas as pd

from .arabic_normalization import normalize_arabic
from .digits import parse_number
from .hijri import to_iso
from .types import ROW, Change, is_blank

RULE_ID = "drop_duplicate"


def normalize_cell(value: object) -> str:
    """Comparison form of one cell."""
    if is_blank(value):
        return ""
    text = str(value)
    iso, status = to_iso(text)
    if status == "ok":
        return iso
    n = parse_number(text)
    if n is not None:
        return repr(float(n))
    return normalize_arabic(text)


def _keys(df: pd.DataFrame, columns: list[str]) -> dict[int, tuple[str, ...]]:
    return {int(i): tuple(normalize_cell(row[c]) for c in columns) for i, row in df.iterrows()}


def detect_duplicates(df: pd.DataFrame, key_columns: list[str] | None = None) -> list[list[int]]:
    """Groups of row labels that are the same row after normalization (first = the one kept)."""
    columns = key_columns or list(df.columns)
    groups: dict[tuple[str, ...], list[int]] = defaultdict(list)
    for i, key in _keys(df, columns).items():
        if any(key):
            groups[key].append(i)
    return [g for g in groups.values() if len(g) > 1]


def possible_duplicates(df: pd.DataFrame, key_columns: list[str]) -> list[list[int]]:
    """Groups that share `key_columns` but differ in another column (to ask the client about)."""
    exact = {i for g in detect_duplicates(df) for i in g[1:]}
    others = [c for c in df.columns if c not in key_columns]
    out = []
    for group in detect_duplicates(df.drop(index=list(exact)), key_columns):
        full = _keys(df.loc[group], others)
        if len(set(full.values())) > 1:
            out.append(group)
    return out


def drop_duplicate(df: pd.DataFrame, column: str | None = None, key_columns: list[str] | None = None) -> list[Change]:
    """Row-level Changes for every repeated row (the first of each group stays). `df` is not modified.

    `column` is accepted for the common rule signature and ignored: duplicates are whole rows.
    """
    changes = []
    for group in detect_duplicates(df, key_columns):
        first = group[0]
        for i in group[1:]:
            changes.append(Change(i, ROW, f"duplicate of row {first}", None, RULE_ID))
    return sorted(changes, key=lambda c: c.row)
