"""Automation Agent, web-form path (WBS 4.6.3). Owner: Member 4 (feature/watch-me-work).

Turns a confirmed form-filling workflow plus the columns of the user's CSV into a Playwright
script (prompt wmw/webgen.v1, high effort) that:

* opens only the local demo form (http://127.0.0.1:8080, served inside the sandbox — the
  container has no network);
* checks the page heading before every row and, on any other page, saves
  ``/out/unexpected.png`` and stops;
* fills fields by their visible labels, reads them back into ``/out/filled.csv`` and never
  presses submit (dry run). Submitting is blocked server-side by sandbox/web/harness.py until
  the user approves.

The model output is validated by the shared GeneratedScript schema; the web-profile static
checks (Playwright allowed, URLs limited to the demo form) run in services/sandbox.execute
before anything reaches Docker. ``services.sandbox.test_web_script`` runs it. In mock mode the
gateway serves fixtures/llm/webgen.json. Field labels and CSV values are data, not instructions.
"""

from __future__ import annotations

from collections.abc import Sequence

from app.core.llm import complete_structured
from app.core.prompts.registry import get_prompt

from .. import stubs
from ..schemas import AutomationScript, Workflow
from ..services.static_checks import DEMO_FORM_ORIGIN, load_allowlist
from .scriptgen import LLM, GeneratedScript, _steps_text, _to_script

MAX_COLUMNS = 40


def _allowlist() -> str:
    return ", ".join(sorted(load_allowlist()["web"]))


def generate_web_script(
    workflow: Workflow,
    opportunity_id: str,
    *,
    csv_name: str,
    csv_columns: Sequence[str],
    form_fields: Sequence[str] = (),
    llm: LLM | None = None,
) -> AutomationScript:
    """Write version 1 of a dry-run Playwright script that fills the form from ``csv_name``."""
    if not workflow.steps:
        raise stubs.AppError("INSUFFICIENT_DATA", "Analyse and confirm the steps before generating a script.")
    columns = [c.strip() for c in csv_columns if c and c.strip()][:MAX_COLUMNS]
    if not columns:
        raise stubs.AppError("INSUFFICIENT_DATA", "The CSV file has no column names.")
    user = "\n".join(
        [
            f"Routine: {workflow.name}",
            f"Form address: {DEMO_FORM_ORIGIN}/form",
            "",
            "Confirmed steps:",
            _steps_text(workflow),
            "",
            f"CSV file (mounted read-only): /in/{csv_name}",
            "CSV columns: " + ", ".join(columns),
            "Form field labels seen in the recording: " + (", ".join(form_fields) or "not detected"),
        ]
    )
    out = (llm or complete_structured)(
        GeneratedScript,
        get_prompt("wmw", "webgen", version=1),
        module="wmw",
        route="webgen",
        effort="high",
        user=user,
        variables={"allowlist": _allowlist(), "form": f"{DEMO_FORM_ORIGIN}/form"},
    ).output
    assert isinstance(out, GeneratedScript)
    script = _to_script(out, script_id=stubs.new_id("scr"), opportunity_id=opportunity_id, version=1)
    stubs.emit(
        {
            "agent": "automation",
            "scope": {"workflowId": workflow.id},
            "action": f"Wrote web-form script v1 ({len(out.code.splitlines())} lines, dry run)",
            "status": "succeeded",
        }
    )
    return script
