"""Fuzzy string similarity for the matching rules (WBS 3.2.1 · Member 3).

Uses RapidFuzz when it is installed (`uv sync --extra modules`). Falls back to the standard
library (difflib) so the rules and their tests still run on a machine without it.
Scores are 0–100 in both cases.
"""
from __future__ import annotations

from difflib import SequenceMatcher

try:  # pragma: no cover - depends on the environment
    from rapidfuzz import fuzz as _fuzz

    BACKEND = "rapidfuzz"
except ImportError:  # pragma: no cover
    _fuzz = None
    BACKEND = "difflib"


def ratio(a: str, b: str) -> float:
    """Similarity of two strings, 0–100."""
    if _fuzz is not None:
        return float(_fuzz.ratio(a, b))
    return 100.0 * SequenceMatcher(None, a, b).ratio()


def token_ratio(a: str, b: str) -> float:
    """Similarity that ignores word order ("Hospital King Fahd" vs "King Fahd Hospital")."""
    if _fuzz is not None:
        return float(_fuzz.token_sort_ratio(a, b))
    return ratio(" ".join(sorted(a.split())), " ".join(sorted(b.split())))


def best_match(query: str, choices: dict[str, str]) -> tuple[str | None, float]:
    """(key, score) of the choice whose text is most similar to `query`.

    `choices` maps a key (e.g. a hospital_id) to the text compared. Ties keep the first key.
    """
    best_key, best_score = None, 0.0
    for key, text in choices.items():
        score = max(ratio(query, text), token_ratio(query, text))
        if score > best_score:
            best_key, best_score = key, score
    return best_key, best_score
