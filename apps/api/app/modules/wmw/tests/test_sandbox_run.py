"""WBS 4.6.1 — sandbox runs: the Demo B script on the 10 invoices, errors, Docker missing.

Real-container tests need Docker and the image (``docker build -t talia-sandbox:dev sandbox``);
they skip otherwise, so CI without Docker stays green. Isolation is in test_sandbox_security.py.
"""

import json
from pathlib import Path

import pytest

from app.modules.wmw.schemas import AutomationScript
from app.modules.wmw.services import sandbox

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
DEMO_B = Path(__file__).resolve().parents[4] / "data" / "demo_b"

needs_docker = pytest.mark.skipif(
    not sandbox.docker_available(), reason="Docker or talia-sandbox image missing"
)


def demo_script(**over) -> AutomationScript:
    data = json.loads((FIXTURES / "script.demo_b.json").read_text(encoding="utf-8"))
    data.update(over)
    return AutomationScript.model_validate(data)


# ------------------------------------------------------------------ no Docker needed


def test_rejected_script_gives_failed_result(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError()))
    res = sandbox.test_script(demo_script(code="import socket"), tmp_path, None)
    assert res.status == "failed" and res.simulated is False
    assert "allow-list" in res.error


def test_docker_missing_is_sandbox_failed(tmp_path):
    cfg = sandbox.SandboxConfig(docker="definitely-not-docker-binary")
    with pytest.raises(sandbox.stubs.AppError) as e:
        sandbox.execute("print('hi')", tmp_path, config=cfg)
    assert e.value.code == "SANDBOX_FAILED"


# ------------------------------------------------------------------ real containers


# ------------------------------------------------------------------ real containers


@needs_docker
def test_demo_b_script_matches_expected_excel():
    """Acceptance: the Demo B script processes the 10 invoices with ≥ 9/10 rows matching."""
    pytest.importorskip("pandas")
    res = sandbox.test_script(
        demo_script(),
        DEMO_B / "invoices",
        DEMO_B / "expected.xlsx",
        key="invoice_number",
        manual_duration_sec=250,
    )
    messages = [line.message for line in res.logs]
    assert res.rows_compared == 10, messages
    assert res.rows_compared - res.mismatches >= 9, messages
    assert res.status == "passed" and res.simulated is False
    assert res.automated_duration_sec < 30


@needs_docker
def test_script_error_is_reported(tmp_path):
    r = sandbox.execute("raise ValueError('bad invoice')\n", tmp_path)
    assert r.status == "failed" and r.exit_code == 1
    assert "ValueError: bad invoice" in r.logs[-1].message
