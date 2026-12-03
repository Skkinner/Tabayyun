"""Automation Agent, files path (WBS 4.6.1). Owner: Member 4 (feature/watch-me-work).

Turns a confirmed workflow into a Python script limited to the sandbox allow-list
(sandbox/allowlist.txt, files profile), and repairs it once from the sandbox logs.

* ``generate_script``  prompt wmw/scriptgen.v1 (high effort) → GeneratedScript → AutomationScript v1
* ``repair_script``    prompt wmw/scriptgen_repair.v1 with the failed run's error and logs →
                       next version. Called at most once per script family (services/scripts.py).

The model output is validated by the GeneratedScript schema; the static checks run in
services/sandbox.execute before anything reaches Docker, so a script with a forbidden import is
rejected (and handed to the single repair) without ever running. Calls go through
app.core.llm.complete_structured (release 0.2); in mock mode the gateway serves
fixtures/llm/scriptgen*.json. The prompt files hold the rules; the workflow, logs and code go in
the user turn (user files are data, not instructions).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from pydantic import Field

from app.core.llm import complete_structured
from app.core.prompts.registry import get_prompt

from .. import stubs
from ..schemas import AutomationScript, CamelModel, LogLine, Workflow
from ..services.static_checks import load_allowlist

LLM = Callable[..., Any]
LOG_LINES_FOR_REPAIR = 30


class GeneratedScript(CamelModel):
    """What the model returns; the server adds id, opportunity id and version."""

    code: str = Field(min_length=1, max_length=60_000)
    libraries: list[str] = Field(default_factory=list, max_length=20)
    entry_point: str = Field(default="automation.py", max_length=80)
    inputs: list[str] = Field(default_factory=lambda: ["/in/*"], max_length=20)
    outputs: list[str] = Field(min_length=1, max_length=10)
    notes: str = Field(default="", max_length=1000)


def _allowlist() -> str:
    return ", ".join(sorted(load_allowlist()["files"]))


def _steps_text(workflow: Workflow) -> str:
    lines = []
    for s in sorted(workflow.steps, key=lambda s: s.order):
        extra = "; ".join(
            x for x in (s.input and f"input: {s.input}", s.output and f"output: {s.output}") if x
        )
        flag = " (inferred)" if s.certainty == "inferred" else ""
        lines.append(f"{s.order}. [{s.application}] {s.description}{flag}" + (f" — {extra}" if extra else ""))
    return "\n".join(lines)


def _to_script(
    out: GeneratedScript, *, script_id: str, opportunity_id: str, version: int
) -> AutomationScript:
    return AutomationScript(
        id=script_id,
        opportunity_id=opportunity_id,
        code=out.code,
        libraries=out.libraries,
        entry_point=out.entry_point,
        inputs=out.inputs,
        outputs=out.outputs,
        version=version,
    )


def generate_script(
    workflow: Workflow,
    opportunity_id: str,
    *,
    samples: Sequence[str] = (),
    expected_output: str | None = None,
    llm: LLM | None = None,
) -> AutomationScript:
    """Write version 1 of the automation script for ``workflow``'s confirmed steps."""
    if not workflow.steps:
        raise stubs.AppError("INSUFFICIENT_DATA", "Analyse and confirm the steps before generating a script.")
    user = "\n".join(
        [
            f"Routine: {workflow.name}",
            f"Expected output: {expected_output or '—'}",
            "",
            "Confirmed steps:",
            _steps_text(workflow),
            "",
            "Sample input files (mounted at /in):",
            "\n".join(f"- {n}" for n in samples) or "none uploaded yet",
        ]
    )
    out = (llm or complete_structured)(
        GeneratedScript,
        get_prompt("wmw", "scriptgen", version=1),
        module="wmw",
        route="scriptgen",
        effort="high",
        user=user,
        variables={"allowlist": _allowlist()},
    ).output
    assert isinstance(out, GeneratedScript)
    script = _to_script(out, script_id=stubs.new_id("scr"), opportunity_id=opportunity_id, version=1)
    stubs.emit(
        {
            "agent": "automation",
            "scope": {"workflowId": workflow.id},
            "action": f"Wrote automation script v1 ({len(out.code.splitlines())} lines)",
            "status": "succeeded",
        }
    )
    return script


def repair_script(
    script: AutomationScript,
    error: str | None,
    logs: Sequence[LogLine],
    *,
    workflow_name: str = "",
    llm: LLM | None = None,
) -> AutomationScript:
    """One repair attempt from the failed run's error and logs → version + 1, new id."""
    tail = "\n".join(f"[{line.level}] {line.message}" for line in list(logs)[-LOG_LINES_FOR_REPAIR:])
    user = "\n".join(
        [
            f"Routine: {workflow_name or '—'}",
            f"Error: {error or '—'}",
            "",
            "Sandbox log (last lines):",
            tail or "(empty)",
            "",
            f"Script (version {script.version}):",
            "```python",
            script.code,
            "```",
        ]
    )
    out = (llm or complete_structured)(
        GeneratedScript,
        get_prompt("wmw", "scriptgen_repair", version=1),
        module="wmw",
        route="scriptgen_repair",
        effort="high",
        user=user,
        variables={"allowlist": _allowlist()},
    ).output
    assert isinstance(out, GeneratedScript)
    return _to_script(
        out,
        script_id=stubs.new_id("scr"),
        opportunity_id=script.opportunity_id,
        version=script.version + 1,
    )
