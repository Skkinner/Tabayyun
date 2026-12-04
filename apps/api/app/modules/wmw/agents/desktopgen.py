"""Automation Agent, desktop path (WBS 4.6.5, P1). Owner: Member 4 (feature/watch-me-work).

For routines in desktop-only applications, writes a pyautogui script (prompt wmw/desktopgen.v1)
that the employee downloads, reads and runs **on their own computer**. The server never runs it:

* the server, not the model, puts ``LOCAL_RUN_HEADER`` at the top of every script (the
  acceptance criterion "clear local-run warning" does not depend on the model);
* ``check_desktop_script`` rejects imports outside ``DESKTOP_ALLOWED``, dynamic code, and
  scripts that turn off the pyautogui fail-safe or skip the start confirmation;
* the script is returned for download only. It is not stored as the lab script, and
  services/sandbox.execute refuses any code that carries ``DESKTOP_MARKER``.

Screen differences: the prompt asks for keyboard shortcuts first and positions as fractions of
``pyautogui.size()``, never fixed pixels. In mock mode the gateway serves
fixtures/llm/desktopgen.json.
"""

from __future__ import annotations

import ast
import re

from app.core.llm import complete_structured
from app.core.prompts.registry import get_prompt

from .. import stubs
from ..schemas import AutomationScript, Workflow
from ..services.static_checks import DESKTOP_MARKER, FORBIDDEN_ATTRS, FORBIDDEN_CALLS
from .scriptgen import LLM, GeneratedScript, _steps_text, _to_script

LOCAL_RUN_HEADER = f"""{DESKTOP_MARKER}
#
# WARNING: this script moves your mouse and types on your keyboard.
# - Tali'a did NOT run or test it: desktop scripts never run on the server or in the sandbox.
# - Read it first. Save your work and close windows the routine does not use.
# - It asks for confirmation before starting.
# - To stop it at any time, move the mouse quickly into a corner of the screen (fail-safe).
# - Needs Python 3 and pyautogui on your computer: pip install pyautogui
# - Screen sizes differ: positions are fractions of your screen, but check the first run.
"""

DESKTOP_ALLOWED = frozenset(
    {
        "pyautogui",
        "pyperclip",
        "time",
        "csv",
        "pathlib",
        "re",
        "datetime",
        "decimal",
        "json",
        "math",
        "typing",
        "dataclasses",
        "collections",
        "itertools",
    }
)
_FAILSAFE_OFF = re.compile(r"FAILSAFE\s*=\s*False")


def _strip_header(code: str) -> str:
    """Drop any copy of the header the model wrote, so the server's header is the only one."""
    lines = code.lstrip("﻿").splitlines()
    if lines and lines[0].strip() == DESKTOP_MARKER:
        while lines and lines[0].startswith("#"):
            lines.pop(0)
    return "\n".join(lines).lstrip("\n")


def check_desktop_script(code: str) -> list[str]:
    """Problems that stop a desktop script from being offered for download (empty = fine)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [f"Script does not parse: {exc.msg} (line {exc.lineno})"]
    problems: list[str] = []
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [a.name.split(".")[0] for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = ["." if node.level else (node.module or "").split(".")[0]]
        else:
            names = []
        for n in names:
            imports.add(n)
            if n not in DESKTOP_ALLOWED:
                problems.append(f"Import of '{n}' is not allowed (line {node.lineno})")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
            problems.append(f"Call to '{node.func.id}()' is not allowed (line {node.lineno})")
        if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRS:
            problems.append(f"Access to '{node.attr}' is not allowed (line {node.lineno})")
    if "pyautogui" not in imports:
        problems.append("A desktop script must use pyautogui")
    if _FAILSAFE_OFF.search(code):
        problems.append("The pyautogui fail-safe must stay on")
    if "pyautogui.confirm(" not in code:
        problems.append("The script must ask for confirmation (pyautogui.confirm) before starting")
    return problems


def is_desktop_script(code: str) -> bool:
    return DESKTOP_MARKER in code


def generate_desktop_script(
    workflow: Workflow, opportunity_id: str, *, llm: LLM | None = None
) -> AutomationScript:
    """Write a downloadable pyautogui script for ``workflow``'s confirmed steps (never run here)."""
    if not workflow.steps:
        raise stubs.AppError("INSUFFICIENT_DATA", "Analyse and confirm the steps before generating a script.")
    user = "\n".join(
        [
            f"Routine: {workflow.name}",
            f"Applications: {', '.join(workflow.applications) or '—'}",
            "",
            "Confirmed steps:",
            _steps_text(workflow),
        ]
    )
    out = (llm or complete_structured)(
        GeneratedScript,
        get_prompt("wmw", "desktopgen", version=1),
        module="wmw",
        route="desktopgen",
        effort="high",
        user=user,
        variables={"allowed": ", ".join(sorted(DESKTOP_ALLOWED))},
    ).output
    assert isinstance(out, GeneratedScript)
    body = _strip_header(out.code)
    problems = check_desktop_script(body)
    if problems:
        raise stubs.AppError(
            "VALIDATION",
            "The desktop script did not pass the safety checks. Try generating it again.",
            {"problems": problems[:10]},
            status=422,
        )
    out = out.model_copy(update={"code": LOCAL_RUN_HEADER + "\n" + body.rstrip() + "\n"})
    if "pyautogui" not in out.libraries:
        out.libraries.insert(0, "pyautogui")
    script = _to_script(out, script_id=stubs.new_id("scr"), opportunity_id=opportunity_id, version=1)
    stubs.emit(
        {
            "agent": "automation",
            "scope": {"workflowId": workflow.id},
            "action": "Wrote a desktop script for local use (not run on the server)",
            "status": "succeeded",
        }
    )
    return script
