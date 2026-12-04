"""Scoring for the Watch Me Work evaluation (WBS 5.4.2). Owner: Member 4.

* Step boundaries (video pipeline): a predicted screen change matches a labelled step start
  when it is within ``tolerance`` seconds; one-to-one greedy matching → precision, recall, F1.
* Loop detection: loop length exact, full repetitions exact, seconds per repetition error.
* Step accuracy (analysis agent): predicted steps are matched to labelled steps in order when
  the application matches and the descriptions share enough words (Jaccard ≥ 0.3);
  precision, recall, F1 and the share of matched pairs in the right order.
* Script success: share of scripts whose sandbox run passed, before and after the one repair.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

STOP = {"the", "a", "an", "into", "to", "of", "and", "from", "in", "on", "next", "it", "its", "with", "for"}


def f1(p: float, r: float) -> float:
    return round(2 * p * r / (p + r), 3) if p + r else 0.0


@dataclass
class PRF:
    tp: int
    fp: int
    fn: int

    @property
    def precision(self) -> float:
        return round(self.tp / (self.tp + self.fp), 3) if self.tp + self.fp else 0.0

    @property
    def recall(self) -> float:
        return round(self.tp / (self.tp + self.fn), 3) if self.tp + self.fn else 0.0

    @property
    def f1(self) -> float:
        return f1(self.precision, self.recall)


def boundary_prf(predicted: Sequence[float], truth: Sequence[float], tolerance: float = 1.0) -> PRF:
    """Greedy one-to-one matching of boundary times within ``tolerance`` seconds."""
    used: set[int] = set()
    tp = 0
    for p in sorted(predicted):
        best, best_d = None, tolerance + 1e-9
        for i, t in enumerate(truth):
            d = abs(p - t)
            if i not in used and d <= best_d:
                best, best_d = i, d
        if best is not None:
            used.add(best)
            tp += 1
    return PRF(tp=tp, fp=len(predicted) - tp, fn=len(truth) - tp)


def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9؀-ۿ]+", text.lower()) if w not in STOP and len(w) > 1}


def jaccard(a: str, b: str) -> float:
    wa, wb = words(a), words(b)
    return len(wa & wb) / len(wa | wb) if wa | wb else 0.0


def same_app(a: str, b: str) -> bool:
    norm = lambda s: re.sub(r"[^a-z]", "", s.lower())  # noqa: E731
    x, y = norm(a), norm(b)
    return bool(x) and (x == y or x in y or y in x)


@dataclass
class StepScore:
    prf: PRF
    in_order: float


def step_accuracy(
    predicted: Sequence[tuple[str, str]], truth: Sequence[tuple[str, str]], min_jaccard: float = 0.3
) -> StepScore:
    """(application, description) pairs. Greedy best match per predicted step."""
    used: set[int] = set()
    pairs: list[tuple[int, int]] = []
    for pi, (papp, pdesc) in enumerate(predicted):
        best, best_s = None, min_jaccard
        for ti, (tapp, tdesc) in enumerate(truth):
            if ti in used or not same_app(papp, tapp):
                continue
            s = jaccard(pdesc, tdesc)
            if s >= best_s:
                best, best_s = ti, s
        if best is not None:
            used.add(best)
            pairs.append((pi, best))
    ordered = sum(1 for a, b in zip(pairs, pairs[1:], strict=False) if b[1] > a[1])
    in_order = round(ordered / (len(pairs) - 1), 3) if len(pairs) > 1 else (1.0 if pairs else 0.0)
    return StepScore(PRF(tp=len(pairs), fp=len(predicted) - len(pairs), fn=len(truth) - len(pairs)), in_order)
