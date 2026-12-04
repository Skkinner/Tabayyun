"""VideoGUI subset: middle-level planning (WBS 5.4.5). Owner: Member 4.

Dataset: VideoGUI/VideoGUI-Mid-Plan on Hugging Face (462 sub-tasks from professional apps).
Each row has a sub-task query, the screenshots before and after it, and the labelled action
sequence ("1. Click on Models / 2. Click on Search box / 3. Key board Type natural scene").

What is measured (needs LLM_MODE=live): the model gets the query and the two screenshots
(prompt wmw/gui_plan.v1) and lists the actions. Predicted and labelled actions are matched in
order when they share enough words (Jaccard ≥ 0.3, the same rule as docs/eval-wmw.md) →
precision, recall, F1. VideoGUI's own score uses a GPT-4 judge, so these numbers are not
comparable with the paper. In mock mode only the task ids are recorded.

Reading the parquet file needs ``pyarrow`` (not a project dependency yet; see README.md).
"""

from __future__ import annotations

import random
import re
from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel, Field

from .common import HF, cache_dir, download, llm_live, load_subset, save_subset

URL = f"{HF}/VideoGUI/VideoGUI-Mid-Plan/resolve/main/data/mid_plan-00000-of-00001.parquet"
SIZE = 10
SEED = 545
MATCH = 0.3
_NUM = re.compile(r"^\s*\d+[.)]\s*")


class PlannedActions(BaseModel):
    actions: list[str] = Field(min_length=1, max_length=40)


def _rows(columns: Sequence[str]) -> list[dict[str, Any]]:
    import pyarrow.parquet as pq

    path = download(URL, cache_dir("videogui") / "mid_plan.parquet", timeout=1800)
    return pq.ParquetFile(path).read(columns=list(columns)).to_pylist()


def actions_of(text: str) -> list[str]:
    return [_NUM.sub("", line).strip() for line in text.splitlines() if line.strip()]


def make_subset() -> dict[str, Any]:
    """10 sub-tasks with 3–10 labelled actions, at most one per task (fixed seed)."""
    rows = _rows(["app", "subtask_query", "action_sequence", "task_id", "subtask_id"])
    by_task: dict[str, dict[str, Any]] = {}
    for r in rows:
        if 3 <= len(actions_of(r["action_sequence"])) <= 10:
            by_task.setdefault(r["task_id"], r)
    picked = random.Random(SEED).sample(sorted(by_task.values(), key=lambda r: r["task_id"]), SIZE)
    data = {
        "dataset": "VideoGUI/VideoGUI-Mid-Plan",
        "selection": f"3-10 actions, first sub-task per task, random.Random({SEED}).sample(·, {SIZE})",
        "tasks": [
            # ids and app only: the dataset card states no licence, so no task text is copied here
            {"id": f"{r['task_id']}#{r['subtask_id']}", "app": r["app"]}
            for r in sorted(picked, key=lambda r: r["task_id"])
        ],
    }
    save_subset("videogui", data)
    return data


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in {"on", "the", "a", "of", "to"}}


def score_plan(predicted: Sequence[str], truth: Sequence[str]) -> dict[str, float]:
    """In-order greedy matching by word overlap → precision, recall, F1."""
    j = 0
    hits = 0
    for p in predicted:
        pw = _words(p)
        for k in range(j, len(truth)):
            tw = _words(truth[k])
            if pw and tw and len(pw & tw) / len(pw | tw) >= MATCH:
                hits += 1
                j = k + 1
                break
    precision = hits / len(predicted) if predicted else 0.0
    recall = hits / len(truth) if truth else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}


def run(limit: int | None = None, llm=None) -> dict[str, Any]:
    subset = load_subset("videogui")
    tasks = subset["tasks"][:limit] if limit else subset["tasks"]
    base = {"dataset": subset["dataset"], "taskIds": [t["id"] for t in tasks], "metric": "action-list F1"}
    if llm is None and not llm_live():
        return {**base, "status": "pending", "reason": "Needs LLM_MODE=live with the gateway key."}

    from app.core.llm import complete_structured
    from app.core.prompts.registry import get_prompt

    wanted = {t["id"] for t in tasks}
    rows = {
        f"{r['task_id']}#{r['subtask_id']}": r
        for r in _rows(
            [
                "app",
                "subtask_query",
                "action_sequence",
                "task_id",
                "subtask_id",
                "screenshot_start",
                "screenshot_end",
            ]
        )
        if f"{r['task_id']}#{r['subtask_id']}" in wanted
    }
    results = []
    for t in tasks:
        r = rows[t["id"]]
        images = [r["screenshot_start"]["bytes"], r["screenshot_end"]["bytes"]]
        out = (llm or complete_structured)(
            PlannedActions,
            get_prompt("wmw", "gui_plan", version=1),
            images,
            module="wmw",
            route="gui_plan",
            effort="medium",
            user=f"Application: {r['app']}\nSub-task: {r['subtask_query'].strip()}",
        ).output
        results.append({"id": t["id"], **score_plan(out.actions, actions_of(r["action_sequence"]))})
    mean = {k: round(sum(x[k] for x in results) / len(results), 3) for k in ("precision", "recall", "f1")}
    return {**base, "status": "measured", "rows": results, "mean": mean}
