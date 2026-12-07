"""GUI-World subset: step extraction from real screen recordings (WBS 5.4.5). Owner: Member 4.

Dataset: ONE-Lab/GUI-World on Hugging Face (benchmark split, ``software`` = desktop apps on
Windows and macOS). Each video has human-labelled keyframes: the frame of each user action
with its sub-goal ("Enter the new project name.").

What is measured: the Watch Me Work video scan (services/video.scan_video, no model involved)
on the real recordings. A labelled action counts as found when a predicted screen change falls
from ``BEFORE`` s before to ``AFTER`` s after it (one-to-one, greedy). An action shows on the
screen after it happens, and the scan samples once per second, hence the uneven window.
Reported: recall (labelled actions found), precision (predicted changes that match an action),
F1 and the predicted/labelled step-count ratio. This is the upper bound for the analysis: a step
the scan misses can only come from the model reading the other frames.

Diagnostic settings (``DIAGNOSTIC``) are recorded next to the product setting to show where
misses come from. They are NOT used to change the product: picking a setting on these 20
videos would be tuning on the test set.

Not measured without a model key: whether the analysis agent's step descriptions match the
sub-goals (the runner records that as pending).
"""

from __future__ import annotations

import json
import random
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .common import HF, cache_dir, download, load_subset, save_subset

REPO = f"{HF}/ONE-Lab/GUI-World/resolve/main"
ANNOTATIONS = "Annotation/benchmark/software.jsonl"
SIZE = 20
SEED = 545  # fixed: the WBS id
BEFORE, AFTER = 1.0, 2.0
# (sample fps, shortest screen kept in s, label); the first one is the product setting.
CONFIGS = (
    (1.0, 1.0, "product"),
    (2.0, 1.0, "diagnostic"),
    (2.0, 0.5, "diagnostic"),
    (2.0, 0.0, "diagnostic"),
)


def _annotations() -> list[dict[str, Any]]:
    path = download(f"{REPO}/{ANNOTATIONS}", cache_dir("guiworld") / "software.jsonl")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def make_subset() -> dict[str, Any]:
    """Pick 20 single-app recordings with 3–12 labelled actions (fixed seed)."""
    rows = [r for r in _annotations() if not r.get("multi") and 3 <= len(r.get("keyframes") or []) <= 12]
    picked = sorted(random.Random(SEED).sample(rows, SIZE), key=lambda r: int(Path(r["video_path"]).stem))
    data = {
        "dataset": "ONE-Lab/GUI-World",
        "split": f"benchmark / {ANNOTATIONS}",
        "selection": f"single-app, 3-12 keyframes, random.Random({SEED}).sample(·, {SIZE})",
        "tasks": [
            {
                "id": r["video_path"],
                "system": r["system"],
                "app": r["app"],
                "goal": r["goal"],
                "keyframes": [{"frame": k["frame"], "subGoal": k["sub_goal"]} for k in r["keyframes"]],
            }
            for r in picked
        ],
    }
    save_subset("guiworld", data)
    return data


def match_actions(predicted: Sequence[float], actions: Sequence[float]) -> int:
    """One-to-one greedy: each action takes the closest unused change in [t - BEFORE, t + AFTER]."""
    used: set[int] = set()
    hits = 0
    for t in sorted(actions):
        best, best_d = None, None
        for i, p in enumerate(predicted):
            if i in used or not (t - BEFORE <= p <= t + AFTER):
                continue
            d = abs(p - t)
            if best_d is None or d < best_d:
                best, best_d = i, d
        if best is not None:
            used.add(best)
            hits += 1
    return hits


def _fps(path: Path) -> float:
    import cv2

    cap = cv2.VideoCapture(str(path))
    try:
        return float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    finally:
        cap.release()


def score_video(
    task: dict[str, Any], path: Path, sample_fps: float, min_segment_sec: float = 1.0
) -> dict[str, Any]:
    from app.modules.wmw.services.video import scan_video

    fps = _fps(path)
    actions = [k["frame"] / fps for k in task["keyframes"]]
    scan = scan_video(path, sample_fps=sample_fps, min_segment_sec=min_segment_sec)
    predicted = [s.start_sec for s in scan.segments[1:]]
    hits = match_actions(predicted, actions)
    return {
        "id": task["id"],
        "app": ", ".join(task["app"]),
        "durationSec": round(scan.duration_sec, 1),
        "actions": len(actions),
        "segments": len(scan.segments),
        "changes": len(predicted),
        "matched": hits,
        "recall": round(hits / len(actions), 3) if actions else 0.0,
        "precision": round(hits / len(predicted), 3) if predicted else 0.0,
        "runtimeSec": scan.runtime_sec,
    }


def run(limit: int | None = None, configs: Sequence[tuple[float, float, str]] = CONFIGS) -> dict[str, Any]:
    subset = load_subset("guiworld")
    tasks = subset["tasks"][:limit] if limit else subset["tasks"]
    videos = cache_dir("guiworld", "videos")
    out = []
    for fps, min_seg, label in configs:
        rows = []
        for task in tasks:
            path = download(f"{REPO}/{task['id']}", videos / task["id"].replace("/", "_"))
            rows.append(score_video(task, path, fps, min_seg))
        out.append(
            {"sampleFps": fps, "minSegmentSec": min_seg, "use": label, "rows": rows, **summarise(rows)}
        )
    return {
        "dataset": subset["dataset"],
        "metric": f"labelled actions matched by a screen change within -{BEFORE}/+{AFTER} s",
        "taskIds": [t["id"] for t in tasks],
        "configs": out,
        "pending": "Step-description accuracy of the analysis agent: needs LLM_MODE=live.",
    }


def summarise(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    actions = sum(r["actions"] for r in rows)
    changes = sum(r["changes"] for r in rows)
    hits = sum(r["matched"] for r in rows)
    recall = hits / actions if actions else 0.0
    precision = hits / changes if changes else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "videos": len(rows),
        "actions": actions,
        "changes": changes,
        "matched": hits,
        "recall": round(recall, 3),
        "precision": round(precision, 3),
        "f1": round(f1, 3),
        "stepCountRatio": round(sum(r["segments"] for r in rows) / (actions + len(rows)), 2) if rows else 0.0,
    }
