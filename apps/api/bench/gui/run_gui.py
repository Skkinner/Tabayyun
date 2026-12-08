"""GUI benchmark subsets runner (WBS 5.4.5, P1). Owner: Member 4 (feature/watch-me-work).

    cd apps/api
    python -m bench.gui.run_gui --suite guiworld            # video scan on 20 real recordings
    python -m bench.gui.run_gui --suite all                 # + VideoGUI, OmniACT, Mind2Web
    LLM_MODE=live python -m bench.gui.run_gui --suite all   # with the gateway key
    python -m bench.gui.run_gui --suite omniact --make-subset   # re-pick the task ids (fixed seed)

Results (task ids and scores) go to ``bench/gui/results/<suite>.json``; the summary table in
docs/gui-benchmarks.md is written from them. Datasets are cached outside the repository
(``TALIA_BENCH_CACHE``, default ``~/.cache/talia-bench``): about 180 MB of GUI-World videos,
180 MB VideoGUI parquet, 260 MB OmniACT zip, 616 MB Mind2Web train file. OSWorld needs virtual
machines and is future work (P2).
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from . import guiworld, mind2web, omniact, videogui
from .common import RESULTS, save_result

SUITES = {"guiworld": guiworld, "videogui": videogui, "omniact": omniact, "mind2web": mind2web}


def summary_rows() -> list[tuple[str, str, str, str]]:
    """(suite, tasks, metric, score) for every saved result."""
    rows = []
    for name in SUITES:
        path = RESULTS / f"{name}.json"
        if not path.exists():
            continue
        r: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        n = len(r.get("taskIds", []))
        if name == "guiworld":
            for c in r["configs"]:
                rows.append(
                    (
                        f"GUI-World (software) video scan, {c['sampleFps']:g} fps, screens >= "
                        f"{c['minSegmentSec']:g} s ({c['use']})",
                        f"{n} videos, {c['actions']} actions",
                        "actions found (recall) / changes that are actions (precision) / F1",
                        f"{c['recall']:.2f} / {c['precision']:.2f} / {c['f1']:.2f}",
                    )
                )
            rows.append(
                ("GUI-World step descriptions", f"{n} videos", "sub-goal match", "pending (model key)")
            )
        elif r.get("status") == "measured":
            score = " / ".join(f"{k} {v:.2f}" for k, v in r["mean"].items())
            rows.append((r["dataset"], f"{n} tasks", r["metric"], score))
        else:
            rows.append((r["dataset"], f"{n} tasks", r["metric"], "pending (model key)"))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="run_gui", description=__doc__.split("\n\n")[0])
    ap.add_argument("--suite", choices=[*SUITES, "all"], required=True)
    ap.add_argument("--limit", type=int, default=None, help="first N tasks only (smoke run)")
    ap.add_argument("--make-subset", action="store_true", help="re-pick task ids with the fixed seed")
    args = ap.parse_args(argv)

    for name in SUITES if args.suite == "all" else [args.suite]:
        suite = SUITES[name]
        if args.make_subset:
            data = suite.make_subset()
            print(f"{name}: {len(data['tasks'])} task ids saved")
        result = suite.run(limit=args.limit)
        path = save_result(name, result)
        print(f"{name}: {result.get('status', 'measured')} -> {path.name}")

    print()
    print("| Suite | Tasks | Metric | Score |")
    print("|---|---|---|---|")
    for row in summary_rows():
        print("| " + " | ".join(row) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
