"""Mind2Web subset: web form flows (WBS 5.4.5). Owner: Member 4.

Dataset: osunlp/Mind2Web on Hugging Face, file ``data/train/train_0.json`` (616 MB). The test
splits are in a password-protected zip so that they stay out of model training data; they are
not opened here. Train tasks may have been seen by a model, so treat scores as optimistic.

Subset: 10 form-filling flows, meaning tasks with at least two TYPE or SELECT operations and
4–12 actions. Labels come from ``action_reprs`` (for example
``"[searchbox]  Find a location -> TYPE: Boston"``).

What is measured (needs LLM_MODE=live): the model gets the website and the task (prompt
wmw/gui_webflow.v1) and lists the actions in the same form. A predicted action matches a
labelled one, in order, when the operation is the same and the element text plus value share
enough words (Jaccard ≥ 0.3) → precision, recall, F1. This is a planning score without the
page HTML. It is not Mind2Web's element accuracy, which needs the candidate elements from each
page. In mock mode only the task ids are recorded.

The 616 MB file is scanned as text for the task headers only; the HTML is never parsed.
"""

from __future__ import annotations

import json
import random
import re
from collections.abc import Iterator, Sequence
from typing import Any

from .common import HF, cache_dir, download, llm_live, load_subset, save_subset
from .videogui import PlannedActions

URL = f"{HF}/osunlp/Mind2Web/resolve/main/data/train/train_0.json"
SIZE = 10
SEED = 545
MATCH = 0.3
HEADER = re.compile(
    r'\{"website": "((?:[^"\\]|\\.)*)", "domain": "((?:[^"\\]|\\.)*)", "subdomain": "((?:[^"\\]|\\.)*)", '
    r'"annotation_id": "((?:[^"\\]|\\.)*)", "confirmed_task": "((?:[^"\\]|\\.)*)", '
    r'"action_reprs": (\[.*?\]), "actions"'
)
REPR = re.compile(
    r"^\[(?P<tag>[^\]]*)\]\s*(?P<text>.*?)\s*->\s*(?P<op>CLICK|TYPE|SELECT|HOVER|ENTER)(?::\s*(?P<value>.*))?$"
)


def _headers() -> Iterator[dict[str, Any]]:
    path = download(URL, cache_dir("mind2web") / "train_0.json", timeout=3600)
    tail = ""
    with path.open(encoding="utf-8") as f:
        while chunk := f.read(8 << 20):
            buf = tail + chunk
            last = 0
            for m in HEADER.finditer(buf):
                website, domain, subdomain, aid, task, reprs = m.groups()
                yield {
                    "id": aid,
                    "website": json.loads(f'"{website}"'),
                    "domain": json.loads(f'"{domain}"'),
                    "subdomain": json.loads(f'"{subdomain}"'),
                    "task": json.loads(f'"{task}"'),
                    "actions": json.loads(reprs),
                }
                last = m.end()
            tail = buf[max(last, len(buf) - 200_000) :]


def parse_action(text: str) -> tuple[str, str]:
    """``"[searchbox]  Find a location -> TYPE: Boston"`` → ("TYPE", "find a location boston")."""
    m = REPR.match(text.strip())
    if not m:
        return "", text.lower()
    return m["op"], f"{m['text']} {m['value'] or ''}".lower().strip()


def is_form_flow(actions: Sequence[str]) -> bool:
    ops = [parse_action(a)[0] for a in actions]
    return 4 <= len(actions) <= 12 and sum(op in ("TYPE", "SELECT") for op in ops) >= 2


def make_subset() -> dict[str, Any]:
    seen: dict[str, dict[str, Any]] = {}
    for h in _headers():
        if is_form_flow(h["actions"]):
            seen.setdefault(h["id"], h)
    picked = random.Random(SEED).sample(sorted(seen.values(), key=lambda h: h["id"]), SIZE)
    data = {
        "dataset": "osunlp/Mind2Web",
        "split": "data/train/train_0.json",
        "selection": f"form flows (>=2 TYPE/SELECT, 4-12 actions), random.Random({SEED}).sample(·, {SIZE})",
        "tasks": [
            {
                "id": h["id"],
                "website": h["website"],
                "domain": h["domain"],
                "task": h["task"],
                "actions": len(h["actions"]),
            }
            for h in sorted(picked, key=lambda h: h["id"])
        ],
    }
    save_subset("mind2web", data)
    return data


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def score_flow(predicted: Sequence[str], truth: Sequence[str]) -> dict[str, float]:
    gold = [parse_action(a) for a in truth]
    j = hits = 0
    for p in predicted:
        op, words = parse_action(p)
        pw = _words(words)
        for k in range(j, len(gold)):
            gop, gwords = gold[k]
            gw = _words(gwords)
            if op == gop and pw and gw and len(pw & gw) / len(pw | gw) >= MATCH:
                hits += 1
                j = k + 1
                break
    precision = hits / len(predicted) if predicted else 0.0
    recall = hits / len(gold) if gold else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3), "f1": round(f1, 3)}


def run(limit: int | None = None, llm=None) -> dict[str, Any]:
    subset = load_subset("mind2web")
    tasks = subset["tasks"][:limit] if limit else subset["tasks"]
    base = {"dataset": subset["dataset"], "taskIds": [t["id"] for t in tasks], "metric": "action-list F1"}
    if llm is None and not llm_live():
        return {**base, "status": "pending", "reason": "Needs LLM_MODE=live with the gateway key."}

    from app.core.llm import complete_structured
    from app.core.prompts.registry import get_prompt

    wanted = {t["id"] for t in tasks}
    gold = {h["id"]: h for h in _headers() if h["id"] in wanted}
    results = []
    for t in tasks:
        h = gold[t["id"]]
        out = (llm or complete_structured)(
            PlannedActions,
            get_prompt("wmw", "gui_webflow", version=1),
            module="wmw",
            route="gui_webflow",
            effort="medium",
            user=f"Website: {h['website']} ({h['domain']})\nTask: {h['task']}",
        ).output
        results.append({"id": t["id"], **score_flow(out.actions, h["actions"])})
    mean = {k: round(sum(x[k] for x in results) / len(results), 3) for k in ("precision", "recall", "f1")}
    return {**base, "status": "measured", "rows": results, "mean": mean}
