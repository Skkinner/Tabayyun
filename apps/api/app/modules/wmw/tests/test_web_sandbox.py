"""WBS 4.6.3 — web-form automation: Playwright script, demo form, dry run, unexpected page.

Real-container tests need Docker and the web image
(``docker build -t talia-sandbox-web:dev -f sandbox/web/Dockerfile sandbox``); they skip
otherwise, so CI without Docker stays green.
"""

import json
from pathlib import Path

import pytest

from app.core.llm import complete_structured
from app.modules.wmw import stubs
from app.modules.wmw.agents import webgen
from app.modules.wmw.schemas import AutomationScript
from app.modules.wmw.services import sandbox
from app.modules.wmw.services import workflows as wf
from app.modules.wmw.services.static_checks import check_script, url_allowed

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "llm" / "webgen.json"
WEB_DEMO = Path(__file__).resolve().parents[4] / "data" / "demo_b" / "web"
COLUMNS = ["customer", "email", "product", "quantity", "delivery_date", "notes"]

needs_web_docker = pytest.mark.skipif(
    not sandbox.docker_available(sandbox.web_config()), reason="Docker or talia-sandbox-web image missing"
)


def web_script(code: str | None = None) -> AutomationScript:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return AutomationScript(
        id="scr_web",
        opportunity_id="opp_web",
        code=code if code is not None else data["code"],
        libraries=data["libraries"],
        entry_point=data["entryPoint"],
        inputs=data["inputs"],
        outputs=data["outputs"],
        version=1,
    )


@pytest.fixture(autouse=True)
def _clean():
    stubs.EVENTS.clear()
    yield


@pytest.fixture
def demo(session):
    wf.seed_demo(session)
    return wf.get(session, "wf_demo_b")


# ------------------------------------------------------------------ static checks (no Docker)


def test_reference_script_passes_web_profile_only():
    code = web_script().code
    assert check_script(code, "web") == []
    assert any(v.rule == "import" and "playwright" in v.message for v in check_script(code, "files"))


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/form",
        "http://127.0.0.1:9000/",
        "http://localhost:8080/form",
        "http://127.0.0.1:8080.evil.com/",
        "file:///etc/passwd",
        "javascript:alert(1)",
        "ws://127.0.0.1:8080/",
        "about:blank",
    ],
)
def test_external_urls_rejected(url):
    assert not url_allowed(url)
    violations = check_script(f'page.goto("{url}")', "web")
    assert [v.rule for v in violations] == ["url"]


@pytest.mark.parametrize(
    "text", ["http://127.0.0.1:8080", "http://127.0.0.1:8080/form", "data: loaded", "Row 1: filled", ""]
)
def test_demo_form_and_plain_text_allowed(text):
    assert url_allowed(text)


def test_url_rule_applies_to_web_profile_only():
    assert check_script('print("see https://example.com")', "files") == []


def test_external_url_never_reaches_docker(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("container started for a rejected script")

    monkeypatch.setattr(sandbox.subprocess, "run", boom)
    res = sandbox.test_web_script(
        web_script('from playwright.sync_api import sync_playwright\nURL = "https://example.com"'),
        tmp_path,
        "orders.csv",
    )
    assert res.status == "failed" and "allow-list" in res.error


# ------------------------------------------------------------------ container command (no Docker)


def test_web_command_keeps_isolation_and_dry_run(tmp_path):
    cfg = sandbox.web_config()
    cmd = " ".join(sandbox.build_command("n", tmp_path, tmp_path, tmp_path, cfg))
    for flag in [
        "--network none",
        "--memory 1g",
        "--memory-swap 1g",
        "--pids-limit 256",
        "--read-only",
        "--cap-drop ALL",
        "--security-opt no-new-privileges",
        "--pull never",
        "--env WMW_SUBMIT=0",
        "--env WMW_FORM_VARIANT=normal",
        f"talia-sandbox-web:dev -s KILL {sandbox.WEB_TIMEOUT_SEC} python -I /opt/harness.py /work/script.py",
    ]:
        assert flag in cmd, flag
    assert "target=/in,readonly" in cmd and "target=/work,readonly" in cmd


def test_submit_and_variant_flags(tmp_path):
    cfg = sandbox.web_config(variant="unexpected", submit=True)
    cmd = " ".join(sandbox.build_command("n", tmp_path, tmp_path, tmp_path, cfg))
    assert "--env WMW_SUBMIT=1" in cmd and "--env WMW_FORM_VARIANT=unexpected" in cmd


def test_files_command_unchanged(tmp_path):
    cfg = sandbox.SandboxConfig(image="img")
    cmd = " ".join(sandbox.build_command("n", tmp_path, tmp_path, tmp_path, cfg))
    assert "--pids-limit 128" in cmd and "--env" not in cmd
    assert cmd.endswith("img -s KILL 30 python -I /work/script.py")


# ------------------------------------------------------------------ agent (mock LLM)


def test_generate_web_script_prompt_and_output(demo):
    seen: dict[str, str] = {}

    def llm(schema, prompt, images=(), **kw):
        assert kw["route"] == "webgen" and kw["effort"] == "high" and kw["module"] == "wmw"
        seen["prompt"] = prompt.render(**kw["variables"]) + "\n" + kw["user"]
        res = complete_structured(schema, prompt, images, **kw)
        assert res.prompt_version == "wmw/webgen.v1"
        return res

    s = webgen.generate_web_script(
        demo, "opp_web", csv_name="orders.csv", csv_columns=COLUMNS, form_fields=["Customer name"], llm=llm
    )
    assert s.version == 1 and s.id.startswith("scr_") and s.outputs == ["/out/filled.csv"]
    assert check_script(s.code, "web") == []
    p = seen["prompt"]
    assert "{{" not in p and "http://127.0.0.1:8080/form" in p and "playwright" in p
    assert "/in/orders.csv" in p and "delivery_date" in p and "Customer name" in p
    assert "DRY RUN" in p and "unexpected.png" in p
    assert stubs.EVENTS[-1]["action"].endswith("dry run)")


def test_generate_needs_csv_columns(demo):
    with pytest.raises(stubs.AppError) as e:
        webgen.generate_web_script(demo, "opp_web", csv_name="orders.csv", csv_columns=[" ", ""])
    assert e.value.code == "INSUFFICIENT_DATA"


def test_demo_csv_matches_form_options():
    form = (Path(__file__).resolve().parents[6] / "sandbox" / "web" / "demo-form" / "form.html").read_text(
        encoding="utf-8"
    )
    rows = sandbox._read_csv(WEB_DEMO / "orders.csv")
    assert len(rows) == 8 and list(rows[0]) == COLUMNS
    assert all(f"<option>{r['product']}</option>" in form for r in rows)


# ------------------------------------------------------------------ real container


@needs_web_docker
def test_dry_run_fills_every_csv_row(tmp_path):
    res = sandbox.test_web_script(web_script(), WEB_DEMO, "orders.csv", out_dir=tmp_path)
    assert res.status == "passed", res.error
    assert res.rows_compared == 8 and res.mismatches == 0
    assert not (tmp_path / sandbox.UNEXPECTED_SCREENSHOT).exists()
    filled = sandbox._read_csv(tmp_path / "filled.csv")
    assert filled == sandbox._read_csv(WEB_DEMO / "orders.csv")  # Arabic values included
    messages = [line.message for line in res.logs]
    assert any("(dry run)" in m for m in messages) and any("8 of 8 rows" in m for m in messages)


@needs_web_docker
def test_unexpected_page_stops_with_screenshot(tmp_path):
    res = sandbox.test_web_script(
        web_script(), WEB_DEMO, "orders.csv", variant="unexpected", out_dir=tmp_path
    )
    assert res.status == "failed" and "unexpected page after 2 row(s)" in res.error
    shot = tmp_path / sandbox.UNEXPECTED_SCREENSHOT
    assert shot.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(sandbox._read_csv(tmp_path / "filled.csv")) == 2  # stopped at row 3, nothing after
    assert any("Session expired" in line.message for line in res.logs)


SUBMITTING = """
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("http://127.0.0.1:8080/form")
    page.get_by_label("Customer name").fill("Test")
    page.evaluate("document.querySelector('form').noValidate = true")
    page.get_by_role("button", name="Submit order").click()
    page.wait_for_load_state()
    print("after submit:", page.locator("h1").inner_text())
    browser.close()
"""


@needs_web_docker
def test_submit_is_blocked_in_dry_run(tmp_path):
    res = sandbox.test_web_script(web_script(SUBMITTING), WEB_DEMO, "orders.csv", out_dir=tmp_path)
    assert res.status == "failed" and "submit" in res.error.lower()
    messages = " ".join(line.message for line in res.logs)
    assert "Blocked: dry run" in messages and "SUBMIT BLOCKED" in messages


@needs_web_docker
def test_submit_allowed_only_after_approval(tmp_path):
    run = sandbox.execute(SUBMITTING, WEB_DEMO, profile="web", config=sandbox.web_config(submit=True))
    assert run.ok, run.stderr
    assert "Order saved" in run.stdout and "Submitted 1 form(s) (approved)" in run.stdout


@needs_web_docker
def test_no_network_inside_web_sandbox():
    code = """
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto("https://example.com", timeout=5000)
    print("REACHED THE INTERNET")
"""
    # bypass the static URL rule to prove the container itself blocks the network
    run = sandbox.run_container(code, WEB_DEMO, config=sandbox.web_config())
    assert run.status == "failed"
    assert "REACHED THE INTERNET" not in run.stdout
    assert "ERR_NAME_NOT_RESOLVED" in run.stderr or "net::" in run.stderr
