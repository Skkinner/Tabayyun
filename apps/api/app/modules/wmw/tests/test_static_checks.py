"""WBS 4.6.1 — forbidden code is rejected before it reaches the sandbox."""

import pytest

from app.modules.wmw.services.static_checks import check_script, load_allowlist

DEMO_B_SCRIPT = """
from pathlib import Path
import pdfplumber
import pandas as pd

rows = []
for pdf in sorted(Path("/in").glob("*.pdf")):
    with pdfplumber.open(pdf) as doc:
        text = doc.pages[0].extract_text()
    rows.append({"file": pdf.name, "text": text})
pd.DataFrame(rows).to_excel(Path("/out") / "invoices.xlsx", index=False)
"""


def rules(code, profile="files"):
    return [v.rule for v in check_script(code, profile)]


def test_allowlist_profiles():
    al = load_allowlist()
    assert {"pdfplumber", "openpyxl", "pandas", "pathlib"} <= al["files"]
    assert "playwright" not in al["files"]
    assert "playwright" in al["web"]
    assert "pyautogui" not in al["web"]


def test_demo_b_style_script_passes():
    assert check_script(DEMO_B_SCRIPT) == []


@pytest.mark.parametrize(
    "code",
    [
        "import os",
        "import subprocess",
        "import socket",
        "import urllib.request",
        "from os import system",
        "import importlib",
        "import pyautogui",
        "from . import x",
        "import sys",
    ],
)
def test_forbidden_imports(code):
    assert "import" in rules(code)


def test_playwright_only_in_web_profile():
    code = "from playwright.sync_api import sync_playwright"
    assert "import" in rules(code, "files")
    assert check_script(code, "web") == []


@pytest.mark.parametrize(
    "code",
    [
        "eval('1+1')",
        "exec('x=1')",
        "__import__('os')",
        "compile('x', 'f', 'exec')",
        "getattr(object, 'x')",
        "globals()",
    ],
)
def test_forbidden_calls(code):
    assert "call" in rules(code)


@pytest.mark.parametrize(
    "code",
    [
        "().__class__.__bases__[0].__subclasses__()",
        "f = lambda: 0\nf.__globals__",
        "__builtins__",
    ],
)
def test_escape_attributes(code):
    assert "attribute" in rules(code)


@pytest.mark.parametrize(
    "path,ok",
    [
        ("/in/a.pdf", True),
        ("/out/result.xlsx", True),
        ("result.xlsx", True),
        ("/etc/passwd", False),
        ("/in/../etc/passwd", False),
        ("../secret", False),
        ("/input/x", False),
    ],
)
def test_literal_paths(path, ok):
    for call in (f"open({path!r})", f"from pathlib import Path\nPath({path!r})"):
        assert ("path" not in rules(call)) is ok, call


def test_syntax_error_reported():
    v = check_script("def broken(:\n  pass")
    assert len(v) == 1 and v[0].rule == "syntax"
