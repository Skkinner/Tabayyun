"""WBS 4.6.5 — desktop script (pyautogui): local-run warning, safety checks, never run here."""

import dataclasses
import json
from pathlib import Path

import pytest

from app.core.llm import complete_structured
from app.modules.wmw import stubs
from app.modules.wmw.agents import desktopgen
from app.modules.wmw.services import sandbox
from app.modules.wmw.services import workflows as wf

from .test_lab_api import _proposed

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "llm" / "desktopgen.json"
SAFE = json.loads(FIXTURE.read_text(encoding="utf-8"))["code"]


@pytest.fixture(autouse=True)
def _clean():
    stubs.EVENTS.clear()
    yield


@pytest.fixture
def demo(session):
    wf.seed_demo(session)
    return wf.get(session, "wf_demo_b")


def fake_llm(code: str):
    def llm(schema, prompt, images=(), **kw):
        res = complete_structured(schema, prompt, images, **kw)
        return dataclasses.replace(res, output=res.output.model_copy(update={"code": code}))

    return llm


def test_script_starts_with_local_run_warning(demo):
    seen = {}

    def llm(schema, prompt, images=(), **kw):
        assert kw["route"] == "desktopgen" and kw["module"] == "wmw"
        seen["prompt"] = prompt.render(**kw["variables"]) + "\n" + kw["user"]
        res = complete_structured(schema, prompt, images, **kw)
        assert res.prompt_version == "wmw/desktopgen.v1"
        return res

    s = desktopgen.generate_desktop_script(demo, "opp_wf_demo_b", llm=llm)
    first = s.code.splitlines()[:9]
    assert first[0] == desktopgen.DESKTOP_MARKER
    header = "\n".join(first)
    for words in ["moves your mouse", "did NOT run or test it", "never run on the server", "fail-safe"]:
        assert words in header
    assert s.code.count(desktopgen.DESKTOP_MARKER) == 1
    assert "pyautogui" in s.libraries and s.version == 1
    assert desktopgen.check_desktop_script(s.code) == []
    p = seen["prompt"]
    assert "{{" not in p and "pyautogui" in p and demo.steps[0].description in p
    assert stubs.EVENTS[-1]["action"].startswith("Wrote a desktop script")


def test_model_written_header_is_replaced_not_doubled(demo):
    fake_header = desktopgen.DESKTOP_MARKER + "\n# safe to run anywhere\n"
    s = desktopgen.generate_desktop_script(demo, "opp", llm=fake_llm(fake_header + SAFE))
    assert s.code.count(desktopgen.DESKTOP_MARKER) == 1 and "safe to run anywhere" not in s.code


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        (lambda c: "import subprocess\n" + c, "subprocess"),
        (lambda c: "import os\n" + c, "'os'"),
        (lambda c: c.replace("pyautogui.FAILSAFE = True", "pyautogui.FAILSAFE = False"), "fail-safe"),
        (lambda c: c.replace("pyautogui.confirm(", "pyautogui.alert("), "confirmation"),
        (lambda c: c + "\neval('1')\n", "eval"),
        (lambda c: c.replace("import pyautogui\n", "").replace("pyautogui.", "gui."), "must use pyautogui"),
    ],
)
def test_unsafe_scripts_refused(demo, change, problem):
    assert any(problem in p for p in desktopgen.check_desktop_script(change(SAFE)))
    with pytest.raises(stubs.AppError) as e:
        desktopgen.generate_desktop_script(demo, "opp", llm=fake_llm(change(SAFE)))
    assert e.value.code == "VALIDATION" and e.value.status == 422


def test_needs_confirmed_steps(session):
    from app.modules.wmw.schemas import NewWorkflowInput

    w = wf.create(
        session,
        NewWorkflowInput(
            name="Empty", category="data_entry", frequency={"perDay": 1, "workingDaysPerWeek": 5}
        ),
    )
    with pytest.raises(stubs.AppError) as e:
        desktopgen.generate_desktop_script(w, "opp")
    assert e.value.code == "INSUFFICIENT_DATA"


def test_sandbox_never_runs_a_desktop_script(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("container started for a desktop script")

    monkeypatch.setattr(sandbox.subprocess, "run", boom)
    code = desktopgen.LOCAL_RUN_HEADER + "\nprint('hi')\n"
    for profile in ("files", "web"):
        run = sandbox.execute(code, tmp_path, profile=profile)
        assert run.status == "rejected"
        assert "never run on the server" in run.logs[-1].message


def test_endpoint_returns_download_only(client):
    wid = _proposed(client)
    body = client.post(f"/api/workflows/{wid}/desktop-script").json()
    assert body["ok"] and body["origin"] in ("simulated", "model")
    script = body["data"]
    assert script["code"].startswith(desktopgen.DESKTOP_MARKER) and "pyautogui" in script["libraries"]
    # not stored as the lab script, so it can never be sent to the sandbox from the lab
    assert client.get(f"/api/workflows/{wid}/lab").json()["data"].get("script") is None
    assert client.get(f"/api/scripts/{script['id']}").json()["error"]["code"] == "NOT_FOUND"
    assert client.post("/api/workflows/wf_nope/desktop-script").json()["error"]["code"] == "NOT_FOUND"
