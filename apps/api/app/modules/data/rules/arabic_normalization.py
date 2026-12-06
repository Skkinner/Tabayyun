"""Rule normalize_arabic (WBS 3.2.1 · Member 3).

Two levels, on purpose:

1. `normalize_arabic(text)` builds a MATCHING KEY. It folds the letters people write
   interchangeably, so different spellings of one name compare equal:
     أ إ آ ٱ → ا      ى → ي      ة → ه      diacritics (تشكيل) and tatweel (ـ) removed
     Arabic-Indic digits → Western, extra spaces collapsed, Latin text lower-cased.
   These are the same foldings as CAMeL Tools' normalize_alef_ar / normalize_alef_maksura_ar /
   normalize_teh_marbuta_ar / dediac_ar, written out here so the rule has no heavy dependency.
   The key is never written back to the data: "مكة" and "مكه" share a key, but "مكه" is not
   the correct display spelling.

2. `normalize_column(df, column)` fixes the DISPLAY value. Values that share a key are spelling
   variants of one value; every variant is changed to one spelling: the one with hamza / taa marbuta
   ("احد رفيده" → "أحد رفيدة"), else the most frequent ("مستشفي" (9×) → "مستشفى" (50×)).
   Trailing spaces, tatweel and diacritics are cleaned as part of the same change.
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

import pandas as pd

from .digits import to_western_digits
from .types import Change, is_blank

RULE_ID = "normalize_arabic"

_DIACRITICS = re.compile("[ً-ْٰ۟-ۨ]")
_TATWEEL = "ـ"
_KEY_TABLE = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه"})
_SPACES = re.compile(r"\s+")


def clean_display(text: str) -> str:
    """Safe display clean-up: no diacritics, no tatweel, single spaces, trimmed. Letters are kept."""
    t = _DIACRITICS.sub("", text).replace(_TATWEEL, "")
    return _SPACES.sub(" ", t).strip()


def normalize_arabic(text: str) -> str:
    """Matching key for a value (never shown to the user)."""
    return to_western_digits(clean_display(text)).translate(_KEY_TABLE).lower()


def same_text(a: str, b: str) -> bool:
    """True when two values are spelling variants of each other."""
    return normalize_arabic(a) == normalize_arabic(b)


def _preferred(spellings: Counter) -> str:
    # Prefer the spelling with hamza and taa marbuta (أ إ آ ة): "أحد رفيدة" over "احد رفيده", even when
    # the plain one is more frequent (real MEWA dams file). ى/ي is not ranked: both occur in correct
    # names ("الزلفي", "مستشفى"), so frequency decides; on a tie the ي spelling wins (official place
    # names: "الزلفي", "الدوادمي", "بني"). Then alphabetical, so the result is stable.
    def rank(s: str) -> tuple[int, int, int, str]:
        marked = sum(s.count(ch) for ch in "ةأإآ")
        return (-marked, -spellings[s], s.count("ى"), s)
    return sorted(spellings, key=rank)[0]


def normalize_column(df: pd.DataFrame, column: str) -> list[Change]:
    """Change every spelling variant in `column` to the column's preferred spelling. `df` is not modified."""
    groups: dict[str, Counter] = defaultdict(Counter)
    cells: list[tuple[int, str]] = []
    for idx, value in df[column].items():
        if is_blank(value) or not isinstance(value, str):
            continue
        cells.append((int(idx), value))
        groups[normalize_arabic(value)][clean_display(value)] += 1
    preferred = {key: _preferred(c) for key, c in groups.items()}
    changes: list[Change] = []
    for idx, value in cells:
        target = preferred[normalize_arabic(value)]
        if value != target:
            changes.append(Change(row=idx, column=column, before=value, after=target, rule_id=RULE_ID))
    return changes
