"""Shared helpers for the GUI benchmark subsets (WBS 5.4.5). Owner: Member 4.

Datasets are downloaded once into a cache outside the repository (``TALIA_BENCH_CACHE``,
default ``~/.cache/talia-bench``). Only task ids and scores are committed. Everything
downloaded is data (videos, JSON, images, parquet); no dataset code is ever run.
"""

from __future__ import annotations

import json
import os
import shutil
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SUBSETS = HERE / "subsets"
RESULTS = HERE / "results"
HF = "https://huggingface.co/datasets"
USER_AGENT = "talia-bench/1.0"


def cache_dir(*parts: str) -> Path:
    root = Path(os.environ.get("TALIA_BENCH_CACHE") or Path.home() / ".cache" / "talia-bench")
    path = root.joinpath(*parts)
    path.mkdir(parents=True, exist_ok=True)
    return path


def download(url: str, dest: Path, *, timeout: int = 600) -> Path:
    """Download ``url`` to ``dest`` once (atomic rename); returns the cached path."""
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r, tmp.open("wb") as f:  # noqa: S310 (fixed https URLs)
        shutil.copyfileobj(r, f, length=1 << 20)
    tmp.replace(dest)
    return dest


def load_subset(suite: str) -> dict[str, Any]:
    return json.loads((SUBSETS / f"{suite}.json").read_text(encoding="utf-8"))


def save_subset(suite: str, data: dict[str, Any]) -> Path:
    SUBSETS.mkdir(exist_ok=True)
    path = SUBSETS / f"{suite}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def save_result(suite: str, data: dict[str, Any]) -> Path:
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{suite}.json"
    body = {"suite": suite, "ranAt": datetime.now(UTC).isoformat(timespec="seconds"), **data}
    path.write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def llm_live() -> bool:
    """True when the gateway will call a real model (LLM_MODE=live and a key is configured)."""
    from app.modules.wmw import stubs

    return stubs.llm_mode() == "live"
