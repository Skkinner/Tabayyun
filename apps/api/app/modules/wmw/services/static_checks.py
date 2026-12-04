"""Static checks on generated automation scripts (WBS 4.6.1).

Owner: Member 4 (feature/watch-me-work).

Runs before any script is sent to the sandbox container. It is a first line of defence
only: the container (no network, read-only inputs, limits, timeout) is what actually
contains a script. Rules:

* every import must be a top-level module in sandbox/allowlist.txt for the profile;
* no dynamic code or import: eval, exec, compile, __import__, globals, vars, breakpoint…;
* no dunder attribute access used for sandbox escapes (__subclasses__, __globals__…);
* literal file paths passed to open()/Path() must live under /in or /out;
* web profile (WBS 4.6.3): every URL literal must point at the local demo form
  (http://127.0.0.1:8080, served inside the container) — never an external site.
"""

from __future__ import annotations

import ast
import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path, PurePosixPath
from typing import Literal

Profile = Literal["files", "web"]

ALLOWED_ROOTS = ("/in", "/out")
DEMO_FORM_ORIGIN = "http://127.0.0.1:8080"
# First line of every desktop script (agents/desktopgen.py, WBS 4.6.5): never run by the server.
DESKTOP_MARKER = "# TALI'A DESKTOP SCRIPT - RUN ON YOUR OWN COMPUTER ONLY"
URL_SCHEMES = ("file:", "javascript:", "data:text/html", "about:")

FORBIDDEN_CALLS = frozenset(
    {
        "eval",
        "exec",
        "compile",
        "__import__",
        "globals",
        "locals",
        "vars",
        "breakpoint",
        "input",
        "getattr",
        "setattr",
        "delattr",
    }
)

FORBIDDEN_ATTRS = frozenset(
    {
        "__subclasses__",
        "__globals__",
        "__builtins__",
        "__code__",
        "__closure__",
        "__mro__",
        "__bases__",
        "__class__",
        "__dict__",
        "__getattribute__",
        "__loader__",
        "__spec__",
        "f_globals",
        "f_locals",
        "gi_frame",
    }
)

# Calls whose first argument is a file path.
PATH_CALLS = frozenset({"open", "Path", "PurePath", "PosixPath"})


@dataclass(frozen=True)
class Violation:
    rule: Literal["syntax", "import", "call", "attribute", "path", "url"]
    message: str
    line: int


def _allowlist_path() -> Path:
    env = os.environ.get("SANDBOX_ALLOWLIST")
    if env:
        return Path(env)
    # services -> wmw -> modules -> app -> api -> apps -> <repo root>
    return Path(__file__).resolve().parents[6] / "sandbox" / "allowlist.txt"


@lru_cache(maxsize=4)
def load_allowlist(path: str | None = None) -> dict[str, frozenset[str]]:
    """Return {"files": {...}, "web": {...}} from the allow-list file."""
    p = Path(path) if path else _allowlist_path()
    common: set[str] = set()
    web_only: set[str] = set()
    for raw in p.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        module = parts[0]
        profile = parts[1] if len(parts) > 1 else None
        if profile == "web":
            web_only.add(module)
        elif profile is None:
            common.add(module)
        else:
            raise ValueError(f"Unknown profile {profile!r} in {p}")
    return {"files": frozenset(common), "web": frozenset(common | web_only)}


def _call_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def _path_allowed(value: str) -> bool:
    if not value.startswith("/"):
        # Relative paths resolve against the container working dir, which is /out.
        return ".." not in PurePosixPath(value).parts
    norm = PurePosixPath(os.path.normpath(value).replace("\\", "/"))
    return any(norm == PurePosixPath(r) or PurePosixPath(r) in norm.parents for r in ALLOWED_ROOTS)


def url_allowed(value: str) -> bool:
    """Web profile: a string that looks like a URL must stay on the local demo form."""
    text = value.strip().lower()
    if "://" not in text and not text.startswith(URL_SCHEMES):
        return True
    return text == DEMO_FORM_ORIGIN or text.startswith(DEMO_FORM_ORIGIN + "/")


def check_script(code: str, profile: Profile = "files", allowlist_path: str | None = None) -> list[Violation]:
    """Return every rule violation in ``code``; an empty list means the script may run."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [Violation("syntax", f"Script does not parse: {exc.msg}", exc.lineno or 0)]

    allowed = load_allowlist(allowlist_path)[profile]
    out: list[Violation] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root not in allowed:
                    out.append(Violation("import", f"Import of '{alias.name}' is not allowed", node.lineno))
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                out.append(Violation("import", "Relative imports are not allowed", node.lineno))
            elif (node.module or "").split(".")[0] not in allowed:
                out.append(Violation("import", f"Import from '{node.module}' is not allowed", node.lineno))
        elif isinstance(node, ast.Call):
            name = _call_name(node)
            if isinstance(node.func, ast.Name) and name in FORBIDDEN_CALLS:
                out.append(Violation("call", f"Call to '{name}()' is not allowed", node.lineno))
            if name in PATH_CALLS and node.args:
                arg = node.args[0]
                if (
                    isinstance(arg, ast.Constant)
                    and isinstance(arg.value, str)
                    and not _path_allowed(arg.value)
                ):
                    out.append(Violation("path", f"Path '{arg.value}' is outside /in and /out", node.lineno))
        elif isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRS:
            out.append(Violation("attribute", f"Access to '{node.attr}' is not allowed", node.lineno))
        elif isinstance(node, ast.Name) and node.id in {"__builtins__", "__loader__", "__spec__"}:
            out.append(Violation("attribute", f"Access to '{node.id}' is not allowed", node.lineno))
        elif (
            profile == "web"
            and isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and not url_allowed(node.value)
        ):
            shown = node.value if len(node.value) <= 60 else node.value[:57] + "..."
            message = f"URL '{shown}' is not the local demo form ({DEMO_FORM_ORIGIN})"
            out.append(Violation("url", message, node.lineno))

    return sorted(out, key=lambda v: (v.line, v.rule))
