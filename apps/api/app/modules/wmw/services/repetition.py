"""Repetition detection over extracted workflow steps (WBS 4.4.2).

Owner: Member 4 (feature/watch-me-work).

Each step gets a signature (application + normalised action text). We then look for the
block of signatures that repeats back-to-back the most times (Demo B: a 6-step loop
repeated 11 times in 5 minutes). A trailing partial loop is tolerated. Durations per
repetition come from video timestamps in the step evidence when present.

Steps are plain dicts shaped like the WorkflowStep contract (camelCase keys), so this
module does not depend on the Pydantic schemas being frozen.
"""

# Result dataclasses mirror the camelCase wire format (like the contracts), hence N815.
# ruff: noqa: N815

from __future__ import annotations

import re
from collections.abc import Sequence
from copy import deepcopy
from dataclasses import dataclass, field
from statistics import median
from typing import Any

Step = dict[str, Any]

_NUMBERS = re.compile(r"[0-9٠-٩]+")
_PUNCT = re.compile(r"[^\w\s]")
# Words that change between iterations of the same action and should not break a match.
_STOP = {"the", "a", "an", "next", "this", "current", "new", "into", "to", "from", "of", "and"}


@dataclass
class RepetitionGroup:
    id: str
    startIndex: int
    loopLength: int
    repeatCount: int
    stepIds: list[str]  # step ids of the first iteration
    partialTail: int = 0  # steps of an incomplete final iteration
    secondsPerRepetition: float | None = None
    iterationStartSec: list[float] = field(default_factory=list)


def step_signature(step: Step) -> str:
    app = str(step.get("application") or "").strip().casefold()
    text = str(step.get("description") or "").casefold()
    text = _NUMBERS.sub(" ", _PUNCT.sub(" ", text))
    words = [w for w in text.split() if w not in _STOP]
    return f"{app}|{' '.join(words)}"


def _start_sec(step: Step) -> float | None:
    for ev in step.get("evidence") or []:
        if ev.get("source") == "video" and ev.get("startSec") is not None:
            return float(ev["startSec"])
    return None


def _best_loop(sigs: Sequence[str], min_len: int, min_repeats: int) -> tuple[int, int, int, int] | None:
    """Return (start, length, repeats, partial_tail) covering the most steps."""
    n = len(sigs)
    best: tuple[int, int, int, int] | None = None
    best_cover = 0
    for length in range(min_len, n // min_repeats + 1):
        for start in range(0, n - length * min_repeats + 1):
            block = sigs[start : start + length]
            if len(set(block)) == 1 and length > 1:
                continue  # a run of identical steps is a shorter loop, found at length 1
            repeats = 1
            pos = start + length
            while pos + length <= n and list(sigs[pos : pos + length]) == list(block):
                repeats += 1
                pos += length
            if repeats < min_repeats:
                continue
            tail = 0
            while pos + tail < n and tail < length - 1 and sigs[pos + tail] == block[tail]:
                tail += 1
            cover = repeats * length + tail
            # Prefer more coverage; on ties prefer the shorter loop (the true period).
            if cover > best_cover or (best and cover == best_cover and length < best[1]):
                best, best_cover = (start, length, repeats, tail), cover
    return best


def detect_repetitions(
    steps: Sequence[Step], *, min_loop_length: int = 1, min_repeats: int = 2, max_groups: int = 3
) -> tuple[list[Step], list[RepetitionGroup]]:
    """Find repeated step sequences.

    Returns (steps, groups). The returned steps are a copy with ``repeated`` and
    ``repetitionGroup`` set; the input is never mutated.
    """
    ordered = sorted((deepcopy(s) for s in steps), key=lambda s: s.get("order", 0))
    for s in ordered:
        s.setdefault("repeated", False)
    sigs = [step_signature(s) for s in ordered]
    taken = [False] * len(ordered)
    groups: list[RepetitionGroup] = []

    while len(groups) < max_groups:
        # Search only in stretches not already assigned to a group.
        masked = [sig if not taken[i] else f"<taken:{i}>" for i, sig in enumerate(sigs)]
        found = _best_loop(masked, min_loop_length, min_repeats)
        if not found:
            break
        start, length, repeats, tail = found
        gid = f"rep-{len(groups) + 1}"
        end = start + length * repeats + tail
        for i in range(start, end):
            taken[i] = True
            ordered[i]["repeated"] = True
            ordered[i]["repetitionGroup"] = gid

        starts = [_start_sec(ordered[start + k * length]) for k in range(repeats)]
        known = [t for t in starts if t is not None]
        per_rep = None
        if len(known) >= 2:
            gaps = [b - a for a, b in zip(known, known[1:], strict=False) if b > a]
            per_rep = round(median(gaps), 1) if gaps else None

        groups.append(
            RepetitionGroup(
                id=gid,
                startIndex=start,
                loopLength=length,
                repeatCount=repeats,
                stepIds=[str(ordered[start + k].get("id")) for k in range(length)],
                partialTail=tail,
                secondsPerRepetition=per_rep,
                iterationStartSec=known,
            )
        )

    return ordered, groups
