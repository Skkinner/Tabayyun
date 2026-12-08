"""Build the Watch Me Work JSON fixtures (WBS 4.1.1). Owner: Member 4.

    python app/modules/wmw/fixtures/build_fixtures.py      (from apps/api)

Writes every fixture here AND copies it to apps/web/src/features/watch-me-work/mocks so the
backend MOCK mode and the frontend mocks read the same JSON (test_schemas.py checks both
copies are identical and valid against the Pydantic models).

Demo B expected workflow: 6 steps — open PDF, copy number, paste in column B, copy Hijri
date, copy/paste total in column D, save & close. Which steps are observed or inferred
depends on the evidence available in each input combination C1–C7.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

HERE = Path(__file__).parent
WEB_MOCKS = HERE.parents[4] / "web" / "src" / "features" / "watch-me-work" / "mocks"
WF = "wf_demo_b"
T0 = "2026-12-01T09:00:00Z"
PROMPT = "wmw/analysis.v1"

# (application, description, input, output, seconds per step in the recording)
STEPS = [
    (
        "Outlook",
        "Open next invoice PDF attachment",
        "Email with PDF invoice",
        "Invoice open in Adobe Reader",
        4.0,
    ),
    ("Adobe Reader", "Copy invoice number", "Invoice PDF", "Invoice number on clipboard", 4.5),
    ("Excel", "Paste invoice number into column B", "Invoice number", "Column B filled", 4.0),
    ("Adobe Reader", "Copy invoice date (Hijri)", "Invoice PDF", "Invoice date on clipboard", 5.0),
    ("Excel", "Copy total and paste into column D", "Invoice total", "Column D filled", 6.0),
    ("Adobe Reader", "Save and close the PDF", "Invoice PDF", "PDF closed", 4.0),
]
LOOP_SEC = sum(s[4] for s in STEPS)  # 27.5
STARTS = [sum(s[4] for s in STEPS[:i]) for i in range(6)]

# Evidence available per source for each step (None = that source does not show it).
TEXT_REFS = ["span-2", "span-1", None, "span-1", "span-1", None]
TEXT_EXCERPT = "manually copies the invoice date, invoice number, and total amount into Excel"
SHOT_REFS = ["shot-01", "shot-03", "shot-04", None, "shot-05", None]
VIDEO = [True] * 6

QUESTIONS_TEXT = [
    "Which Excel columns receive the invoice number, date and total?",
    "Are invoice dates written in Hijri, Gregorian or both?",
    "Do you save the PDF somewhere after copying the values?",
]
QUESTIONS_SCREENS = [
    "How do you copy the invoice date? No screenshot shows that step.",
    "What do you do with the PDF after copying the total?",
]


def step(i: int, sources: set[str]) -> dict:
    app, desc, inp, out, secs = STEPS[i]
    ev: list[dict] = []
    if "text" in sources and TEXT_REFS[i]:
        ev.append({"source": "text", "ref": TEXT_REFS[i], "excerpt": TEXT_EXCERPT})
    if "screenshots" in sources and SHOT_REFS[i]:
        ev.append({"source": "screenshots", "ref": SHOT_REFS[i]})
    if "video" in sources and VIDEO[i]:
        ev.append(
            {
                "source": "video",
                "ref": f"t=00:{int(STARTS[i]):02d}",
                "startSec": STARTS[i],
                "endSec": STARTS[i] + secs,
            }
        )
    observed = any(e["source"] in ("screenshots", "video") for e in ev) or (
        sources == {"text"} and TEXT_REFS[i] is not None
    )
    if not ev:
        # Nothing shows it: inferred from the steps around it, must be confirmed.
        ev.append(
            {
                "source": sorted(sources)[0],
                "ref": "inferred",
                "excerpt": "Inferred from the surrounding steps",
            }
        )
    conf = 0.9 if observed and "video" in sources else 0.8 if observed else 0.55
    s = {
        "id": f"step-{i + 1}",
        "order": i + 1,
        "description": desc,
        "application": app,
        "input": inp,
        "output": out,
        "evidence": ev,
        "confidence": conf,
        "certainty": "observed" if observed else "inferred",
        "repeated": "video" in sources,
        "estimatedSeconds": secs if "video" in sources else round(25 / 6, 1),
    }
    if "video" in sources:
        s["repetitionGroup"] = "rep-1"
    return s


def analysis(combo: str, sources: set[str]) -> dict:
    steps = [step(i, sources) for i in range(6)]
    questions: list[str] = []
    if sources == {"text"}:
        questions = QUESTIONS_TEXT
    elif sources == {"screenshots"}:
        questions = QUESTIONS_SCREENS
    conflicts = []
    if combo == "C7":
        conflicts.append(
            {
                "field": "frequencyPerDay",
                "textValue": 120,
                "observedValue": 11,
                "message": "The description says 120 per day; the 5-minute recording shows 11. "
                "Confirm the daily number before estimating savings.",
            }
        )
    reps = []
    if "video" in sources:
        reps.append(
            {
                "id": "rep-1",
                "loopLength": 6,
                "repeatCount": 11,
                "stepIds": [s["id"] for s in steps],
                "secondsPerRepetition": LOOP_SEC,
            }
        )
    return {
        "workflowId": WF,
        "combination": combo,
        "status": "analyzed",
        "steps": steps,
        "clarificationQuestions": questions,
        "conflicts": conflicts,
        "repetitions": reps,
        "promptVersion": PROMPT,
        "origin": "simulated",
    }


COMBOS = {
    "text": ("C1", {"text"}),
    "screens": ("C2", {"screenshots"}),
    "video": ("C3", {"video"}),
    "text-screens": ("C4", {"text", "screenshots"}),
    "text-video": ("C5", {"text", "video"}),
    "screens-video": ("C6", {"screenshots", "video"}),
    "all": ("C7", {"text", "screenshots", "video"}),
}

INSUFFICIENT = {
    "workflowId": WF,
    "combination": "C2",
    "status": "needs_info",
    "steps": [],
    "clarificationQuestions": [
        "One screenshot is not enough to see the routine. What happens before and after this screen?",
        "Which application do you open first?",
        "How many times a day do you repeat this task?",
    ],
    "conflicts": [],
    "repetitions": [],
    "promptVersion": PROMPT,
    "origin": "simulated",
}


def workflow(
    id_: str,
    name: str,
    category: str,
    apps: list[str],
    per_day: float,
    status: str,
    steps: list[dict],
    demo: bool = False,
) -> dict:
    w = {
        "id": id_,
        "name": name,
        "category": category,
        "applications": apps,
        "frequency": {"perDay": per_day, "workingDaysPerWeek": 5},
        "steps": steps,
        "status": status,
        "createdAt": T0,
        "updatedAt": T0,
    }
    if demo:
        w["demo"] = "B"
    return w


WORKFLOWS = [
    workflow(
        WF,
        "Invoice data entry",
        "data_entry",
        ["Outlook", "Adobe Reader", "Excel"],
        120,
        "analyzed",
        analysis("C7", {"text", "screenshots", "video"})["steps"],
        demo=True,
    ),
    workflow(
        "wf_weekly_report",
        "Weekly attendance report",
        "reporting",
        ["Excel", "Outlook"],
        1,
        "input_ready",
        [],
    ),
    workflow(
        "wf_permit_forms", "Permit request form filling", "form_filling", ["Chrome", "Excel"], 35, "draft", []
    ),
    workflow(
        "wf_branch_merge", "Merge branch sales sheets", "consolidation", ["Excel"], 2, "not_feasible", []
    ),
]

OPPORTUNITY = {
    "id": "opp_demo_b",
    "workflowId": WF,
    "title": "Extract invoice number, date and total from PDFs into the Excel register",
    "stepIds": [f"step-{i}" for i in range(1, 7)],
    "feasibility": "high",
    "secondsPerTransaction": 25,
    "transactionsPerDay": 120,
    "workingDaysPerWeek": 5,
    "reductionPct": 90,
    "weeklyManualHours": 4.17,
    "weeklySavingsHours": 3.75,
    "technology": ["Python", "pdfplumber", "openpyxl"],
    "requiredInputs": ["Folder of invoice PDFs", "Excel register (invoices_register.xlsx)"],
    "expectedOutputs": ["Excel rows with invoice_number, invoice_date (Gregorian), total"],
    "risks": [
        "Invoices with a different layout may not be read; they are listed for manual entry.",
        "Hijri dates are converted with the Umm al-Qura calendar; check the first run.",
    ],
    "isEstimate": True,
}

SCRIPT = {
    "id": "scr_demo_b_v1",
    "opportunityId": "opp_demo_b",
    "language": "python",
    "libraries": ["pdfplumber", "openpyxl", "pathlib", "re", "datetime"],
    "entryPoint": "invoice_to_excel.py",
    "inputs": ["/in/*.pdf"],
    "outputs": ["/out/invoices.xlsx"],
    "version": 1,
    "code": '''"""Copy invoice number, date and total from PDF invoices into Excel (generated, v1)."""
import re
from pathlib import Path

import pdfplumber
from openpyxl import Workbook

NUMBER = re.compile(r"Invoice Number:\\s*(\\S+)")
DATE = re.compile(r"Invoice Date:\\s*([0-9/]+)")
TOTAL = re.compile(r"^Total \\(SAR\\)\\s*([0-9,.]+)", re.M)

wb = Workbook()
ws = wb.active
ws.append(["invoice_number", "invoice_date", "total"])
for pdf_path in sorted(Path("/in").glob("*.pdf")):
    with pdfplumber.open(pdf_path) as pdf:
        text = "\\n".join(page.extract_text() or "" for page in pdf.pages)
    number, date, total = NUMBER.search(text), DATE.search(text), TOTAL.search(text)
    if not (number and date and total):
        print(f"SKIPPED {pdf_path.name}: fields not found")
        continue
    ws.append([number.group(1), date.group(1), float(total.group(1).replace(",", ""))])
wb.save(Path("/out") / "invoices.xlsx")
''',
}


def log(at: str, level: str, msg: str) -> dict:
    return {"at": f"2026-12-01T10:{at}Z", "level": level, "message": msg}


RUN_FAILED = {
    "id": "run_1",
    "scriptId": "scr_demo_b_v1",
    "status": "failed",
    "simulated": True,
    "logs": [
        log("00:00", "info", "Static checks passed (6 imports, all allow-listed)"),
        log("00:01", "info", "Container started: no network, 512 MB, 1 CPU, 30 s limit"),
        log("00:04", "warn", "SKIPPED INV-1007.pdf: fields not found"),
        log("00:05", "info", "Wrote /out/invoices.xlsx (9 rows)"),
        log(
            "00:06",
            "error",
            "Comparison: 0 of 10 expected rows match (INV-1007 missing; "
            "the other 9 have Hijri dates, expected Gregorian)",
        ),
    ],
    "error": "Dates were written in Hijri; the expected file uses Gregorian dates.",
    "manualDurationSec": 250,
    "automatedDurationSec": 6,
    "rowsCompared": 10,
    "mismatches": 10,
}

RUN_PASSED = {
    "id": "run_2",
    "scriptId": "scr_demo_b_v2",
    "status": "passed",
    "simulated": True,
    "logs": [
        log("02:00", "info", "Repair attempt 1: convert Hijri dates, accept 'Amount Due' label"),
        log("02:01", "info", "Static checks passed"),
        log("02:02", "info", "Container started: no network, 512 MB, 1 CPU, 30 s limit"),
        log("02:06", "info", "Wrote /out/invoices.xlsx (10 rows)"),
        log("02:07", "info", "Comparison: 10 of 10 expected rows matched"),
    ],
    "manualDurationSec": 250,
    "automatedDurationSec": 5,
    "rowsCompared": 10,
    "mismatches": 0,
}

SUMMARY = {"module": "wmw", "active": 3, "pendingReviews": 1, "lastActivityAt": T0}


def main() -> None:
    files: dict[str, object] = {f"analysis.{k}.json": analysis(c, s) for k, (c, s) in COMBOS.items()}
    files.update(
        {
            "analysis.insufficient.json": INSUFFICIENT,
            "workflows.json": WORKFLOWS,
            "opportunity.demo_b.json": OPPORTUNITY,
            "script.demo_b.json": SCRIPT,
            "test-run.failed.json": RUN_FAILED,
            "test-run.passed.json": RUN_PASSED,
            "summary.json": SUMMARY,
        }
    )
    WEB_MOCKS.mkdir(parents=True, exist_ok=True)
    for name, data in files.items():
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        (HERE / name).write_text(text, encoding="utf-8", newline="\n")
        shutil.copyfile(HERE / name, WEB_MOCKS / name)
    print(f"{len(files)} fixtures written to {HERE} and {WEB_MOCKS}")


if __name__ == "__main__":
    main()
