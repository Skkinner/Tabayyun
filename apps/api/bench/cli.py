"""Run the benchmark (WBS 3.6.1). One command, fixed seeds, same numbers every time:

    cd apps/api
    python -m bench.cli                      # seeds 1445 2024 7 → bench/results.json
    python -m bench.cli --seeds 1445         # one seed (≈ 20 s)

Writes bench/results.json, then rebuilds the fixtures so GET /api/bench/results and the web mock
show the same table (`python -m app.modules.data.fixtures.build_fixtures`).
"""
from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

from bench import run as bench

RESULTS = Path(__file__).resolve().parent / "results.json"


def pct(d: dict) -> str:
    return f"{d['mean'] * 100:.1f}%"


def table(results: dict) -> str:
    """The results as a Markdown table (docs/benchmark.md)."""
    lines = ["| Error type | Injected | Precision | Recall | Repair | No-rules recall | No-rules repair |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for r in results["rows"]:
        lines.append(f"| `{r['errorType']}` | {r['injected']} | {pct(r['precision'])} | {pct(r['recall'])} | "
                     f"{pct(r['repair'])} | {pct(r['noRulesRecall'])} | {pct(r['noRulesRepair'])} |")
    lines += ["", "Held-out variants (never used to write the rules):", "",
              "| Error type | Injected | Recall | Repair |", "|---|---:|---:|---:|"]
    for r in results["unseen"]:
        lines.append(f"| `{r['errorType']}` | {r['injected']} | {pct(r['recall'])} | {pct(r['repair'])} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> dict:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seeds", type=int, nargs="+", default=list(bench.DEFAULT_SEEDS))
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args(argv)
    results = bench.run(tuple(args.seeds))
    results["generatedAt"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    results["origin"] = "computed"
    args.out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(table(results))
    m = results["matching"]
    print(f"\nmatching (automatic): precision {m['precision']['mean']:.3f} · "
          f"recall {m['recall']['mean']:.3f} · F1 {m['f1']['mean']:.3f} · "
          f"review correct {m['reviewCorrect']['mean']:.3f}")
    f = results["falseRepairs"]
    print(f"false repairs: ours {f['ours']['mean']:.0f} · no rules {f['noRules']['mean']:.0f} "
          f"(of {f['cellsChecked']} untouched cells)")
    if "ydata_alerts" in results["baselines"]:
        print("\nydata-profiling alerts (recall of 'any alert' on the column):")
        for r in results["rows"]:
            y = r.get("ydataRecall")
            print(f"  {r['errorType']:<24} ours {pct(r['recall']):>7} · ydata {pct(y) if y else '-':>7}")
    for n in results["notRun"]:
        print(f"not run: {n['name']}: {n['reason']}")
    print(f"\nwritten to {args.out}")
    return results


if __name__ == "__main__":
    main()
