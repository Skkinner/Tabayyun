# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_llm_gateway.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.2 (Day 2)
#
# Purpose: Core backend test placeholder: Fake client: validated model, one retry on invalid
#   output, refusal/max_tokens handling, cost log row, mock mode labelled simulated, provider switch
#   by config.
#
# Responsibilities:
#   - Fake client: validated model, one retry on invalid output, refusal/max_tokens handling, cost
#     log row, mock mode labelled simulated, provider switch by config.
#
# Implementation Steps:
#   1. Write pytest tests using the shared fixtures in conftest.py.
#   2. Run in CI with ruff.
#
# Required Technologies:
#   - pytest
#   - FastAPI TestClient
#
# Expected Interfaces:
#   - pytest test functions only.
#
# Dependencies:
#   - [WBS 1.2.2 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - No live LLM calls in CI (mock mode).
#
# Acceptance Criteria:
#   - [WBS 1.2.2] complete_structured(schema, prompt, images=[]) returns a validated model; cost
#     per call logged; with no key, calls return fixtures labeled simulated; the API key is never
#     sent to the browser. The same module code runs on claude and ollama by config only.
#
# Testing Instructions:
#   - [WBS 1.2.2] Unit tests with a fake client; one live smoke call (manual, approved budget).
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""WBS 1.2.2: LLM gateway with fake Claude / Ollama clients (no network, no spend)."""

import base64
import io
import json
from types import SimpleNamespace

import anthropic
import httpx2
import ollama
import pytest
from PIL import Image
from pydantic import BaseModel
from sqlmodel import Session, select

from app.core import llm
from app.core.db import LlmCall, create_all, get_engine
from app.core.errors import AppError
from app.core.prompts import registry


class Verdict(BaseModel):
    decision: str
    confidence: float


class Lookup(BaseModel):
    region: str


VERDICT = {"decision": "go", "confidence": 0.8}


@pytest.fixture(autouse=True)
def _db_and_fixtures(tmp_path, monkeypatch):
    create_all()
    fixtures = tmp_path / "modules"
    (fixtures / "discovery" / "fixtures" / "llm").mkdir(parents=True)
    (fixtures / "discovery" / "fixtures" / "llm" / "verdict.json").write_text(json.dumps(VERDICT))
    (fixtures / "discovery" / "fixtures" / "llm" / "bad.json").write_text(json.dumps({"decision": 1}))
    (fixtures / "discovery" / "fixtures" / "llm" / "with_tools.json").write_text(
        json.dumps({"toolCalls": [{"name": "lookup", "input": {"region": "Makkah"}}], "output": VERDICT})
    )
    monkeypatch.setattr(llm.MockProvider, "fixtures_root", fixtures)
    llm._anthropic_client.cache_clear()
    llm._ollama_client.cache_clear()
    yield


def logged() -> list[LlmCall]:
    with Session(get_engine()) as session:
        return list(session.exec(select(LlmCall)).all())


def call(**overrides):
    kwargs = {
        "prompt": "You assess feasibility.",
        "module": "discovery",
        "route": "verdict",
        "user": "Is this feasible?",
        "effort": "low",
    }
    return llm.complete_structured(Verdict, **{**kwargs, **overrides})


LOOKUP_TOOL = llm.ToolSpec(
    "lookup", "Population of a region.", Lookup, lambda a: {"region": a.region, "pop": 2}
)


# ── Fakes ────────────────────────────────────────────────────────────────────


def claude_response(*, parsed=None, stop="end_turn", content=(), model="claude-opus-5-5", category=None):
    return SimpleNamespace(
        model=model,
        stop_reason=stop,
        stop_details=SimpleNamespace(category=category) if stop == "refusal" else None,
        parsed_output=parsed,
        content=list(content),
        usage=SimpleNamespace(
            input_tokens=1000, output_tokens=500, cache_read_input_tokens=0, cache_creation_input_tokens=0
        ),
        _request_id="req_anthropic_1",
    )


class FakeAnthropic:
    """Stands in for anthropic.Anthropic: records kwargs, replays scripted responses or errors."""

    def __init__(self, *script):
        self.script = list(script)
        self.calls: list[dict] = []
        self.beta = SimpleNamespace(messages=SimpleNamespace(parse=self._next, create=self._next))

    def _next(self, **kwargs):
        self.calls.append(kwargs)
        item = self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


class FakeOllama:
    def __init__(self, *script):
        self.script = list(script)
        self.calls: list[dict] = []

    def chat(self, **kwargs):
        self.calls.append(kwargs)
        item = self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


def ollama_response(content="", tool_calls=None):
    return ollama.ChatResponse(
        model="qwen3:8b",
        message=ollama.Message(role="assistant", content=content, tool_calls=tool_calls),
        prompt_eval_count=120,
        eval_count=30,
    )


@pytest.fixture
def claude(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setenv("LLM_PROVIDER", "claude")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-secret")
    llm.get_settings.cache_clear()
    fake = FakeAnthropic()
    monkeypatch.setattr(llm, "_anthropic_client", lambda *_: fake)
    return fake


@pytest.fixture
def local(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    llm.get_settings.cache_clear()
    fake = FakeOllama()
    monkeypatch.setattr(llm, "_ollama_client", lambda *_: fake)
    return fake


def png(size=(10, 10), color=(255, 0, 0), mode="RGB", fmt="PNG") -> bytes:
    out = io.BytesIO()
    Image.new(mode, size, color).save(out, format=fmt)
    return out.getvalue()


# ── Mock mode ────────────────────────────────────────────────────────────────


def test_mock_mode_returns_fixture_labelled_simulated():
    result = call()
    assert result.output == Verdict(**VERDICT)
    assert result.origin == "simulated"
    assert result.provider == "mock"
    [row] = logged()
    assert (row.module, row.route, row.provider, row.origin, row.status) == (
        "discovery",
        "verdict",
        "mock",
        "simulated",
        "ok",
    )
    assert row.cost_usd == 0


def test_no_api_key_means_mock_even_when_live_is_requested(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "live")
    llm.get_settings.cache_clear()
    assert call().origin == "simulated"


def test_missing_fixture_is_a_clean_error():
    with pytest.raises(AppError) as err:
        call(route="nothing_recorded")
    assert err.value.code == "UNKNOWN"
    assert err.value.details["fixture"] == "discovery/fixtures/llm/nothing_recorded.json"
    assert logged()[0].status == "error"


def test_fixture_that_breaks_the_schema_fails_loudly():
    with pytest.raises(AppError) as err:
        call(route="bad")
    assert err.value.details["reason"] == "invalid_output"


def test_mock_tools_replay_runs_the_real_tools():
    result = llm.complete_with_tools(
        Verdict, "Use tools.", [LOOKUP_TOOL], module="discovery", route="with_tools", user="go?"
    )
    assert result.output.decision == "go"
    assert result.tool_calls == [
        llm.ToolCallRecord("lookup", {"region": "Makkah"}, {"region": "Makkah", "pop": 2})
    ]


# ── Claude ───────────────────────────────────────────────────────────────────


def test_claude_request_shape_and_cost_log(claude):
    claude.script = [claude_response(parsed=Verdict(**VERDICT))]
    result = call(effort="high", images=[png()])

    assert result.output.decision == "go"
    assert result.origin == "ai"
    assert result.model == "claude-opus-5-5"
    [sent] = claude.calls
    assert sent["model"] == "claude-opus-5-5"
    assert sent["output_format"] is Verdict
    assert sent["output_config"] == {"effort": "high"}
    assert sent["fallbacks"] == "default"
    assert sent["betas"] == [llm.REFUSAL_FALLBACK_BETA]
    assert "thinking" not in sent  # always adaptive on Opus 5.5; effort is the control
    assert sent["system"] == "You assess feasibility."
    image, text = sent["messages"][-1]["content"]
    assert image["type"] == "image" and image["source"]["media_type"] == "image/png"
    assert text == {"type": "text", "text": "Is this feasible?"}

    # $4 / $20 per million tokens: 1000 in + 500 out = 0.004 + 0.010
    assert result.cost_usd == pytest.approx(0.014)
    [row] = logged()
    assert (row.provider, row.model, row.input_tokens, row.output_tokens) == (
        "claude",
        "claude-opus-5-5",
        1000,
        500,
    )
    assert row.cost_usd == pytest.approx(0.014)
    assert row.provider_request_id == "req_anthropic_1"


def test_prompt_version_is_rendered_logged_and_returned(claude, tmp_path):
    folder = tmp_path / "reg" / "discovery" / "prompts"
    folder.mkdir(parents=True)
    (folder / "assess.v1.md").write_text("Old")
    (folder / "assess.v2.md").write_text("Assess {{ industry }} projects.")
    prompt = registry.get_prompt("discovery", "assess", root=tmp_path / "reg")
    claude.script = [claude_response(parsed=Verdict(**VERDICT))]

    result = call(prompt=prompt, variables={"industry": "healthcare"})

    assert claude.calls[0]["system"] == "Assess healthcare projects."
    assert result.prompt_version == "discovery/assess.v2"
    assert logged()[0].prompt_version == "discovery/assess.v2"


def test_history_and_cache_breakpoint(claude):
    claude.script = [claude_response(parsed=Verdict(**VERDICT))]
    call(history=[{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}], cache=True)
    sent = claude.calls[0]
    assert [m["role"] for m in sent["messages"]] == ["user", "assistant", "user"]
    assert sent["cache_control"] == {"type": "ephemeral"}


def test_refusal_is_a_clean_non_retryable_error(claude):
    claude.script = [claude_response(stop="refusal", category="cyber")]
    with pytest.raises(AppError) as err:
        call()
    assert err.value.details == {"reason": "refusal", "retryable": False, "category": "cyber"}
    assert logged()[0].status == "refusal"
    assert logged()[0].input_tokens == 1000  # refused calls still cost tokens


def test_max_tokens_is_retryable(claude):
    claude.script = [claude_response(stop="max_tokens")]
    with pytest.raises(AppError) as err:
        call()
    assert err.value.details["reason"] == "max_tokens" and err.value.details["retryable"] is True


def test_invalid_output_is_retried_once(claude):
    from pydantic import ValidationError

    bad = ValidationError.from_exception_data("Verdict", [])
    claude.script = [bad, claude_response(parsed=Verdict(**VERDICT))]
    assert call().output.decision == "go"
    assert len(claude.calls) == 2

    claude.script = [bad, bad]
    with pytest.raises(AppError) as err:
        call()
    assert err.value.details["reason"] == "invalid_output"


def test_api_failures_become_app_errors_without_secrets(claude):
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    claude.script = [anthropic.APIConnectionError(request=request)]
    with pytest.raises(AppError) as err:
        call()
    assert err.value.details["retryable"] is True

    auth = anthropic.AuthenticationError(
        "invalid x-api-key", response=httpx2.Response(401, request=request), body=None
    )
    claude.script = [auth]
    with pytest.raises(AppError) as err:
        call()
    assert err.value.details["retryable"] is False
    assert "sk-ant-test-secret" not in str(err.value.message) + str(err.value.details)


def test_fallback_model_is_priced_by_the_model_that_answered(claude):
    claude.script = [claude_response(parsed=Verdict(**VERDICT), model="claude-opus-5")]
    result = call()
    assert result.model == "claude-opus-5"
    assert result.cost_usd == pytest.approx(1000 * 5 / 1e6 + 500 * 25 / 1e6)


def test_claude_tool_loop(claude):
    tool_use = SimpleNamespace(type="tool_use", id="toolu_1", name="lookup", input={"region": "Riyadh"})
    bad_use = SimpleNamespace(type="tool_use", id="toolu_2", name="lookup", input={"wrong": 1})
    final = SimpleNamespace(type="text", text=json.dumps(VERDICT))
    claude.script = [
        claude_response(stop="tool_use", content=[tool_use, bad_use]),
        claude_response(content=[final]),
    ]
    result = llm.complete_with_tools(
        Verdict, "Use tools.", [LOOKUP_TOOL], module="discovery", route="verdict", user="go?"
    )
    assert result.output.decision == "go"
    assert [t.error for t in result.tool_calls] == [None, "Invalid arguments: region."]

    first, second = claude.calls
    assert first["tools"][0]["name"] == "lookup"
    assert first["output_config"]["format"]["type"] == "json_schema"
    results = second["messages"][-1]["content"]
    assert [r["tool_use_id"] for r in results] == ["toolu_1", "toolu_2"]  # one message, all results
    assert results[1]["is_error"] is True
    assert logged()[0].steps == 2
    assert logged()[0].input_tokens == 2000


# ── Ollama ───────────────────────────────────────────────────────────────────


def test_ollama_uses_json_schema_and_same_validation(local):
    local.script = [ollama_response(json.dumps(VERDICT))]
    result = call(images=[png()])
    assert result.output == Verdict(**VERDICT)
    assert result.origin == "ai"
    assert result.provider == "ollama"
    assert result.model == "qwen2.5vl:7b"  # vision model because an image was sent
    sent = local.calls[0]
    assert sent["format"] == Verdict.model_json_schema()
    assert sent["messages"][0] == {"role": "system", "content": "You assess feasibility."}
    assert sent["messages"][-1]["images"]
    row = logged()[0]
    assert (row.input_tokens, row.output_tokens, row.cost_usd) == (120, 30, 0)


def test_ollama_invalid_then_valid(local):
    local.script = [ollama_response("not json"), ollama_response(json.dumps(VERDICT))]
    assert call().output.decision == "go"
    assert logged()[0].steps == 2


def test_ollama_unreachable_is_retryable(local):
    local.script = [ConnectionError("refused")]
    with pytest.raises(AppError) as err:
        call()
    assert err.value.details == {"reason": "error", "retryable": True}
    assert "not reachable" in err.value.message


def test_ollama_tool_loop(local):
    tc = ollama.Message.ToolCall(
        function=ollama.Message.ToolCall.Function(name="lookup", arguments={"region": "Jeddah"})
    )
    local.script = [
        ollama_response(tool_calls=[tc]),
        ollama_response("done"),
        ollama_response(json.dumps(VERDICT)),
    ]
    result = llm.complete_with_tools(
        Verdict, "Use tools.", [LOOKUP_TOOL], module="discovery", route="verdict", user="go?"
    )
    assert result.tool_calls[0].output == {"region": "Jeddah", "pop": 2}
    assert local.calls[1]["messages"][-1]["role"] == "tool"
    assert "format" in local.calls[2]


# ── Same module code on every provider ───────────────────────────────────────


@pytest.mark.parametrize("provider", ["mock", "claude", "ollama"])
def test_same_call_runs_on_every_provider_by_config_only(provider, request):
    if provider == "claude":
        request.getfixturevalue("claude").script = [claude_response(parsed=Verdict(**VERDICT))]
    elif provider == "ollama":
        request.getfixturevalue("local").script = [ollama_response(json.dumps(VERDICT))]
    result = call()  # identical module code
    assert result.output == Verdict(**VERDICT)
    assert result.provider == provider


# ── Secrets ──────────────────────────────────────────────────────────────────


def test_api_key_is_never_exposed(claude, client):
    settings = llm.get_settings()
    assert "sk-ant-test-secret" not in repr(settings)
    assert "sk-ant-test-secret" not in str(settings.model_dump())
    assert "sk-ant-test-secret" not in client.get("/health").text
    assert "sk-ant-test-secret" not in client.get("/openapi.json").text


# ── Images ───────────────────────────────────────────────────────────────────


def test_large_image_is_resized_to_the_long_edge_limit():
    prepared = llm.prepare_image(png(size=(4000, 1000)))
    assert (prepared.width, prepared.height) == (1568, 392)
    assert prepared.media_type == "image/png"


def test_redacted_region_is_blurred():
    img = Image.new("RGB", (100, 100), (255, 255, 255))
    for x in range(0, 50, 2):  # high-contrast stripes in the region to redact
        for y in range(50):
            img.putpixel((x, y), (0, 0, 0))
    raw = io.BytesIO()
    img.save(raw, format="PNG")

    prepared = llm.prepare_image(llm.ImageInput(raw.getvalue(), redact=[(0, 0, 50, 50)]))
    out = Image.open(io.BytesIO(base64.b64decode(prepared.data_b64))).convert("RGB")
    assert out.getpixel((10, 10)) not in ((0, 0, 0), (255, 255, 255))  # stripes smeared
    assert out.getpixel((80, 80)) == (255, 255, 255)  # outside untouched


@pytest.mark.parametrize(
    ("fmt", "media"), [("JPEG", "image/jpeg"), ("WEBP", "image/webp"), ("GIF", "image/png")]
)
def test_supported_formats(fmt, media):
    mode = "P" if fmt == "GIF" else "RGB"
    color = 1 if fmt == "GIF" else (0, 0, 255)
    assert llm.prepare_image(png(mode=mode, color=color, fmt=fmt)).media_type == media


def test_unreadable_image_is_validation_error():
    with pytest.raises(AppError) as err:
        llm.prepare_image(b"%PDF-1.7 not an image")
    assert err.value.code == "VALIDATION"


def test_bmp_is_rejected():
    with pytest.raises(AppError) as err:
        llm.prepare_image(png(fmt="BMP"))
    assert err.value.code == "VALIDATION"


# ── Prompt registry ──────────────────────────────────────────────────────────


@pytest.fixture
def prompts(tmp_path):
    folder = tmp_path / "data" / "prompts"
    folder.mkdir(parents=True)
    (folder / "clean.v1.md").write_text("Version one")
    (folder / "clean.v2.md").write_text("Clean {{column}} values.\n")
    (folder / "notes.md").write_text("not a prompt")
    registry.clear_cache()
    yield tmp_path
    registry.clear_cache()


def test_latest_and_pinned_versions(prompts):
    latest = registry.get_prompt("data", "clean", root=prompts)
    assert (latest.version, latest.version_id, latest.text) == (
        2,
        "data/clean.v2",
        "Clean {{column}} values.",
    )
    assert registry.get_prompt("data", "clean", 1, root=prompts).text == "Version one"


def test_missing_prompt(prompts):
    with pytest.raises(AppError) as err:
        registry.get_prompt("data", "clean", 7, root=prompts)
    assert err.value.details["available"] == [1, 2]
    with pytest.raises(AppError):
        registry.get_prompt("data", "../secrets", root=prompts)


def test_render_requires_exact_values(prompts):
    prompt = registry.get_prompt("data", "clean", root=prompts)
    assert prompt.render(column="region") == "Clean region values."
    with pytest.raises(AppError) as err:
        prompt.render()
    assert err.value.details == {"missing": ["column"], "unexpected": []}
    with pytest.raises(AppError):
        prompt.render(column="x", extra="y")


def test_registry_finds_the_real_module_prompts():
    assert registry.get_prompt("discovery", "interview").version_id == "discovery/interview.v1"
