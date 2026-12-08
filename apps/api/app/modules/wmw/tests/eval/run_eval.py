"""Run the Watch Me Work evaluation and print the numbers for docs/eval-wmw.md (WBS 5.4.2).

    cd apps/api
    .venv/Scripts/python.exe -m app.modules.wmw.tests.eval.run_eval            # mock analysis
    LLM_MODE=live .venv/Scripts/python.exe -m app.modules.wmw.tests.eval.run_eval  # with a model key

Parts:
  1. Video pipeline on the 10 synthetic routines (+ the Demo B recording when present):
     step boundaries P/R/F1 (±1 s) and loop detection. No model involved.
  2. Analysis step accuracy on Demo B for the 7 input combinations against the hand labels.
     In mock mode this scores the fixtures (checks the harness), not a model.
  3. Script success in the Docker sandbox on the 10 Demo B invoices: v1, and after one repair.

Results are also written to ``results.json`` next to this file.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from pathlib import Path

from app.modules.wmw import stubs
from app.modules.wmw.services import sandbox
from app.modules.wmw.services.video import scan_video

from .routines import render_all
from .scoring import boundary_prf, step_accuracy

HERE = Path(__file__).resolve().parent
DEMO_B = HERE.parents[4] / "data" / "demo_b"
TOL = 1.0


def _video_row(rid: str, path: Path, truth: dict) -> dict:
    t0 = time.monotonic()
    scan = scan_video(path)
    predicted = [s.start_sec for s in scan.segments[1:]]
    starts = sorted({lab["start_sec"] for lab in truth["labels"]} - {0.0})
    prf = boundary_prf(predicted, starts, TOL)
    loop = scan.loop
    want_len, want_rep = truth["loop_length"], truth["full_repeats"]
    if want_len is None:
        loop_ok = loop is None
    else:
        loop_ok = bool(loop) and loop.length == want_len and loop.repeats == want_rep
    per_rep_err = None
    if loop and loop.seconds_per_repetition and truth["seconds_per_repetition"]:
        per_rep_err = round(
            abs(loop.seconds_per_repetition - truth["seconds_per_repetition"])
            / truth["seconds_per_repetition"],
            3,
        )
    return {
        "id": rid,
        "labelledSteps": len(starts) + 1,
        "segments": len(scan.segments),
        "boundaryPrecision": prf.precision,
        "boundaryRecall": prf.recall,
        "boundaryF1": prf.f1,
        "loopExpected": None if want_len is None else f"{want_len}×{want_rep}",
        "loopFound": None if not loop else f"{loop.length}×{loop.repeats}",
        "loopCorrect": loop_ok,
        "secondsPerRepetitionError": per_rep_err,
        "runtimeSec": round(time.monotonic() - t0, 2),
    }


def video_eval(work: Path) -> list[dict]:
    rows = []
    for path, truth in render_all(work):
        from dataclasses import asdict

        rows.append(_video_row(truth.id, path, asdict(truth)))
    demo = DEMO_B / "invoice_routine.mp4"
    labels = DEMO_B / "invoice_routine.labels.json"
    if demo.exists() and labels.exists():
        raw = json.loads(labels.read_text(encoding="utf-8"))
        truth = {
            "labels": [{"start_sec": s["startSec"]} for s in raw["steps"]],
            "loop_length": raw["loopLength"],
            "full_repeats": raw["loops"],
            "seconds_per_repetition": round(raw["durationSec"] / raw["loops"], 2),
        }
        rows.append(_video_row("demo_b_recording", demo, truth))
    return rows


COMBOS = {
    "C1": ["text"],
    "C2": ["screenshots"],
    "C3": ["video"],
    "C4": ["text", "screenshots"],
    "C5": ["text", "video"],
    "C6": ["screenshots", "video"],
    "C7": ["text", "screenshots", "video"],
}


def analysis_eval() -> tuple[str, list[dict]]:
    from app.modules.wmw.agents import analysis
    from app.modules.wmw.schemas import WorkflowInput

    raw = json.loads((DEMO_B / "invoice_routine.labels.json").read_text(encoding="utf-8"))
    truth = [(s["application"], s["description"]) for s in raw["steps"] if s["loop"] == 1]
    task = (DEMO_B / "task.txt").read_text(encoding="utf-8")
    shots = sorted((DEMO_B / "screenshots").glob("*.png"))
    video = DEMO_B / "invoice_routine.mp4"
    mode = stubs.llm_mode()
    by_id = {p.stem: p for p in shots}
    rows = []
    for combo, modes in COMBOS.items():
        if "video" in modes and mode == "live" and not video.exists():
            continue
        inp = {"workflowId": "wf_eval", "modes": modes, "privacyAcknowledged": True}
        if "text" in modes:
            inp["text"] = {"description": task, "tools": ["Outlook", "Adobe Reader", "Excel"]}
        if "screenshots" in modes:
            inp["screenshots"] = [
                {
                    "id": p.stem,
                    "fileName": p.name,
                    "mimeType": "image/png",
                    "sizeBytes": p.stat().st_size,
                    "order": i,
                }
                for i, p in enumerate(shots, 1)
            ]
        if "video" in modes:
            inp["video"] = {
                "fileName": video.name,
                "mimeType": "video/mp4",
                "sizeBytes": 1,
                "durationSec": 302,
            }
        result = analysis.analyze(
            "wf_eval",
            WorkflowInput.model_validate(inp),
            name="Invoice data entry",
            load_image=lambda sid: by_id[sid].read_bytes(),
            load_video=lambda: video if video.exists() else None,
            detect=None,
        )
        loop_steps = [s for s in result.steps if not s.repetition_group or s.repetition_group == "rep-1"]
        score = step_accuracy([(s.application, s.description) for s in loop_steps], truth)
        rows.append(
            {
                "combination": combo,
                "status": result.status,
                "predictedSteps": len(loop_steps),
                "labelledSteps": len(truth),
                "precision": score.prf.precision,
                "recall": score.prf.recall,
                "f1": score.prf.f1,
                "inOrder": score.in_order,
                "promptVersion": result.prompt_version,
            }
        )
    return mode, rows


def script_eval() -> dict:
    from app.modules.wmw.schemas import AutomationScript

    if not sandbox.docker_available():
        return {"ran": False, "reason": "Docker or the talia-sandbox image is not available"}
    llm = HERE.parents[1] / "fixtures" / "llm"
    out: dict = {"ran": True, "task": "Demo B: 10 invoice PDFs → Excel", "versions": []}
    for version, name in ((1, "scriptgen.json"), (2, "scriptgen_repair.json")):
        gen = json.loads((llm / name).read_text(encoding="utf-8"))
        script = AutomationScript(
            id=f"scr_eval_v{version}",
            opportunity_id="opp_eval",
            code=gen["code"],
            libraries=gen["libraries"],
            entry_point=gen["entryPoint"],
            inputs=gen["inputs"],
            outputs=gen["outputs"],
            version=version,
        )
        res = sandbox.test_script(
            script,
            DEMO_B / "invoices",
            DEMO_B / "expected.xlsx",
            key="invoice_number",
            manual_duration_sec=250,
        )
        out["versions"].append(
            {
                "version": version,
                "status": res.status,
                "rowsCompared": res.rows_compared,
                "mismatches": res.mismatches,
                "automatedSec": res.automated_duration_sec,
                "error": res.error,
            }
        )
    statuses = [v["status"] for v in out["versions"]]
    out["successFirstTry"] = statuses[0] == "passed"
    out["successAfterRepair"] = "passed" in statuses
    return out


def main() -> int:
    os.environ.setdefault("WMW_UI_DETECTOR", "off")
    with tempfile.TemporaryDirectory(prefix="wmw-eval-") as tmp:
        video = video_eval(Path(tmp))
    mode, steps = analysis_eval()
    script = script_eval()
    results = {"video": video, "analysis": {"mode": mode, "rows": steps}, "script": script}
    (HERE / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    synth = [r for r in video if r["id"].startswith("r")]

    def row(*cells: object) -> None:
        print("| " + " | ".join("—" if c is None else str(c) for c in cells) + " |")

    print("\n## Video pipeline (synthetic routines)")
    row(
        "Routine",
        "Steps",
        "Segments",
        "Boundary P",
        "R",
        "F1",
        "Loop expected",
        "Found",
        "Correct",
        "s/rep err",
    )
    row(*["---"] * 10)
    for r in video:
        row(
            r["id"],
            r["labelledSteps"],
            r["segments"],
            r["boundaryPrecision"],
            r["boundaryRecall"],
            r["boundaryF1"],
            r["loopExpected"] or "none",
            r["loopFound"] or "none",
            "yes" if r["loopCorrect"] else "no",
            r["secondsPerRepetitionError"],
        )
    mean_f1 = round(sum(r["boundaryF1"] for r in synth) / len(synth), 3)
    correct = sum(r["loopCorrect"] for r in synth)
    print(f"\nSynthetic mean boundary F1 {mean_f1} · loops correct {correct}/{len(synth)}")
    print(f"\n## Analysis step accuracy (Demo B, mode={mode})")
    row("Combo", "Status", "Predicted", "Labelled", "P", "R", "F1", "In order")
    row(*["---"] * 8)
    for r in steps:
        row(
            r["combination"],
            r["status"],
            r["predictedSteps"],
            r["labelledSteps"],
            r["precision"],
            r["recall"],
            r["f1"],
            r["inOrder"],
        )
    print("\n## Script success")
    print(json.dumps(script, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
