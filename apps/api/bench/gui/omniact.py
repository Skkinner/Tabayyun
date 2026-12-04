"""OmniACT subset: pyautogui script generation for desktop tasks (WBS 5.4.5). Owner: Member 4.

Dataset: Writer/omniact on Hugging Face (MIT). Each task is a screenshot plus a request
("Navigate to see the upcoming titles") with the gold pyautogui script
(``pyautogui.click(1881.5,1116.0)``). Subset: 20 desktop tasks from the test split.

What is measured (needs LLM_MODE=live): the model gets the screenshot and the request (prompt
wmw/gui_action.v1) and writes the pyautogui calls. They are parsed with ``ast`` and never run,
then scored in the OmniACT style (simplified, not the official evaluation script):

* sequence match: the predicted function names equal the gold ones, in order;
* action score: with the sequence matched, the share of actions whose arguments are right.
  A click or move is right within ``CLICK_TOLERANCE_PX`` of the gold point (the official
  metric uses the element's box). Typed text and keys must match, ignoring case.

In mock mode only the task ids are recorded. ``score_script`` is unit-tested on the gold scripts.
"""

from __future__ import annotations

import ast
import random
import re
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field

from .common import HF, cache_dir, download, llm_live, load_subset, save_subset

REPO = f"{HF}/Writer/omniact/resolve/main"
SIZE = 20
SEED = 545
CLICK_TOLERANCE_PX = 40.0
POINTER = {"click", "doubleclick", "rightclick", "moveto", "dragto", "tripleclick", "middleclick"}
KEYS = {"write", "typewrite", "press", "hotkey", "keydown", "keyup"}


class GeneratedActions(BaseModel):
    code: str = Field(min_length=1, max_length=4000)


@dataclass(frozen=True)
class Action:
    name: str
    args: tuple[Any, ...]


def parse_actions(code: str) -> list[Action]:
    """``pyautogui.<fn>(...)`` calls in source order, literal arguments only. Never executes code."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    calls = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "pyautogui"
    ]
    calls.sort(key=lambda n: (n.lineno, n.col_offset))
    actions = []
    for n in calls:
        args = []
        for a in n.args:
            try:
                args.append(ast.literal_eval(a))
            except ValueError:
                args.append(None)
        actions.append(Action(n.func.attr.lower(), tuple(args)))
    return actions


def _norm(v: Any) -> str:
    return re.sub(r"\s+", " ", str(v)).strip().lower()


def _action_ok(p: Action, g: Action) -> bool:
    if g.name in POINTER:
        if len(g.args) < 2:
            return True  # no coordinates in the gold action (click at the current position)
        if len(p.args) < 2 or not all(isinstance(x, int | float) for x in (*p.args[:2], *g.args[:2])):
            return False
        return ((p.args[0] - g.args[0]) ** 2 + (p.args[1] - g.args[1]) ** 2) ** 0.5 <= CLICK_TOLERANCE_PX
    if g.name in KEYS:
        return [_norm(x) for x in p.args] == [_norm(x) for x in g.args]
    return True  # scroll amounts and the like are not scored


def score_script(predicted: str, gold: str) -> dict[str, float]:
    p, g = parse_actions(predicted), parse_actions(gold)
    sequence = bool(g) and [a.name for a in p] == [a.name for a in g]
    action = sum(_action_ok(a, b) for a, b in zip(p, g, strict=False)) / len(g) if sequence else 0.0
    return {"sequence": float(sequence), "action": round(action, 3)}


# ------------------------------------------------------------------ data


def _zip() -> zipfile.ZipFile:
    return zipfile.ZipFile(download(f"{REPO}/data.zip", cache_dir("omniact") / "data.zip", timeout=3600))


def _split_ids(split: str) -> dict[str, dict[str, str]]:
    import json

    path = download(f"{REPO}/{split}.json", cache_dir("omniact") / f"{split}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _member(z: zipfile.ZipFile, path: str) -> str:
    """Dataset paths are relative to the zip's top folder (``data/...``)."""
    names = set(z.namelist())
    for candidate in (path, path.removeprefix("data/")):
        if candidate in names:
            return candidate
    hit = next((n for n in names if n.endswith(path.removeprefix("data/"))), None)
    if hit is None:
        raise KeyError(path)
    return hit


_SCRIPT = re.compile(r"output\s+script\s*:", re.IGNORECASE)


def task_text(raw: str) -> tuple[str, str]:
    """``Task: …\nOutput Script:\n…`` → (request, gold script); the label's case varies."""
    parts = _SCRIPT.split(raw, maxsplit=1)
    head, script = (parts[0], parts[1]) if len(parts) == 2 else (raw, "")
    return re.sub(r"^\s*task\s*:", "", head, flags=re.IGNORECASE).strip(), script.strip()


def make_subset() -> dict[str, Any]:
    test = _split_ids("test")
    with _zip() as z:
        desktop = sorted((k for k, v in test.items() if "/desktop/" in v["task"]), key=int)
        picked = sorted(random.Random(SEED).sample(desktop, SIZE), key=int)
        tasks = []
        for k in picked:
            request, gold = task_text(z.read(_member(z, test[k]["task"])).decode("utf-8"))
            tasks.append(
                {
                    "id": k,
                    "task": test[k]["task"],
                    "image": test[k]["image"],
                    "request": request,
                    "goldActions": len(parse_actions(gold)),
                }
            )
    data = {
        "dataset": "Writer/omniact",
        "split": "test (desktop)",
        "selection": f"desktop tasks, random.Random({SEED}).sample(·, {SIZE})",
        "tasks": tasks,
    }
    save_subset("omniact", data)
    return data


def gold_scripts(tasks: Sequence[dict[str, Any]]) -> dict[str, str]:
    with _zip() as z:
        return {t["id"]: task_text(z.read(_member(z, t["task"])).decode("utf-8"))[1] for t in tasks}


def run(limit: int | None = None, llm=None) -> dict[str, Any]:
    subset = load_subset("omniact")
    tasks = subset["tasks"][:limit] if limit else subset["tasks"]
    gold = gold_scripts(tasks)
    # Check the scorer on the gold scripts themselves: must be 1.0 everywhere.
    self_check = all(
        score_script(gold[t["id"]], gold[t["id"]]) == {"sequence": 1.0, "action": 1.0} for t in tasks
    )
    base = {
        "dataset": subset["dataset"],
        "taskIds": [t["id"] for t in tasks],
        "metric": "sequence match and action score (simplified OmniACT)",
        "scorerSelfCheck": self_check,
    }
    if llm is None and not llm_live():
        return {**base, "status": "pending", "reason": "Needs LLM_MODE=live with the gateway key."}

    from app.core.llm import complete_structured
    from app.core.prompts.registry import get_prompt

    results = []
    with _zip() as z:
        for t in tasks:
            image = z.read(_member(z, t["image"]))
            out = (llm or complete_structured)(
                GeneratedActions,
                get_prompt("wmw", "gui_action", version=1),
                [image],
                module="wmw",
                route="gui_action",
                effort="medium",
                user=f"Task: {t['request']}",
            ).output
            results.append({"id": t["id"], **score_script(out.code, gold[t["id"]])})
    mean = {k: round(sum(x[k] for x in results) / len(results), 3) for k in ("sequence", "action")}
    return {**base, "status": "measured", "rows": results, "mean": mean}
