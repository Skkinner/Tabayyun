# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/llm.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.2 (Day 2)
#
# Purpose: The single LLM gateway every module uses (Claude API or local Ollama), with structured
#   outputs, vision, per-route effort, cost logging, prompt versioning and MOCK mode.
#
# Responsibilities:
#   - complete_structured(schema, prompt, images=[], route=..., effort=...) returns a validated
#     Pydantic model.
#   - Claude: anthropic Python SDK, model claude-opus-5-5, client.messages.parse() with the
#     module's Pydantic model.
#   - Effort per route: low (extraction, classification), medium (interview turns, vision), high
#     (report writing, script generation).
#   - Vision: images as content blocks, resized to ≤ 1568 px long edge, PII regions blurred when
#     detected.
#   - Check stop_reason before reading content (refusal, max_tokens); SDK retries 429/5xx; invalid
#     output → one retry then a clean AppError.
#   - Log input/output tokens + estimated cost to llm_calls; store the prompt version with every
#     output.
#   - LLM_MODE=mock: return the calling module's fixture labelled origin "simulated".
#   - LLM_PROVIDER=ollama: open multilingual + vision models through Ollama with JSON-schema
#     output and the same Pydantic validation.
#   - Tool calling (idea file + WBS coverage row "LangGraph, tool calling, human approval steps" →
#     1.2.2): complete_with_tools() lets agents expose plain-Python functions (e.g. Saudi rules,
#     data summaries, UI detector) as tools the model calls; tool results are validated and logged
#     like any other call.
#
# Implementation Steps:
#   1. Define the public function signature first and release a stub on D1 so M2/M4 can code
#      against it.
#   2. Implement mock mode (fixture lookup by module + route key).
#   3. Implement the Claude provider with messages.parse and the stop_reason checks.
#   4. Implement the image helper (resize, blur hook).
#   5. Implement cost logging.
#   6. Implement the Ollama provider behind the same interface.
#   7. Unit tests with a fake client; one manual live smoke call within the approved budget.
#
# Required Technologies:
#   - anthropic Python SDK (claude-opus-5-5)
#   - Ollama
#   - Pydantic v2
#   - Pillow (image resize; confirm with team)
#
# Expected Interfaces:
#   - complete_structured(schema: type[BaseModel], prompt: PromptRef | str, images: list[bytes] =
#     [], *, route: str, effort: "low"|"medium"|"high", module: str) -> BaseModel
#   - origin of result: "ai" (live) or "simulated" (mock)
#   - complete_with_tools(messages, tools: list[ToolSpec], *, route, effort, module) -> final
#     model output + tool-call trace (mock mode replays recorded tool calls)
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
#   - No API key → mock mode automatically.
#   - Image larger than limits → resize; unsupported type → VALIDATION.
#   - Ollama not reachable → UNKNOWN with retry hint.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Shared gateway, not an agent: language and vision calls for the
#     Discovery, Feasibility, Reporting, Workflow Analysis and Automation agents.
#   - Inputs → outputs: Pydantic schema + versioned prompt + optional images → validated Pydantic
#     instance + call log row.
#   - Prompting strategy: Prompts are versioned files resolved through core/prompts/registry.py
#     (e.g. modules/discovery/prompts/interview.v1.md).
#   - Structured output: messages.parse() with the module schema (Claude) / JSON-schema format
#     (Ollama); validation failure → one retry → AppError UNKNOWN.
#   - Model / algorithm selection (from WBS): claude-opus-5-5 for every call; Ollama open
#     multilingual/vision models for on-premises mode.
#   - Evaluation metrics: Same module evals run on both providers; quality differences documented
#     (risk R17).
#   - Human approval: None in the gateway; agents create HumanApprovalRequests.
#   - Failure and fallback: Refusal or max_tokens → clean error with retry hint; module may fall
#     back to a rule-based path.
#   - Mock-mode behaviour: Default in dev/CI; returns module fixtures with origin "simulated".
#   - LLM gateway integration: This file IS the gateway; modules never import the anthropic SDK
#     directly.
#   - Privacy and security: API key only from server settings; modules must mask PII (data rules /
#     vision blur) before calling; never log prompt bodies containing user data in production
#     logs.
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

"""The one LLM gateway every module uses. Modules never import ``anthropic`` or ``ollama``.

    from app.core.llm import complete_structured
    from app.core.prompts.registry import get_prompt

    result = complete_structured(
        InterviewTurn,
        get_prompt("discovery", "interview"),
        user=conversation_text,
        module="discovery",
        route="interview_turn",
        effort="medium",
    )
    result.output         # validated InterviewTurn
    result.origin         # "ai" (live) or "simulated" (mock) -> ApiSuccess.origin
    result.prompt_version # "discovery/interview.v1" -> store it with the output

Providers (settings only, module code never changes):
  * LLM_MODE=mock (default in dev/CI, forced when no API key): the module fixture
    ``app/modules/<module>/fixtures/llm/<route>.json`` validated against the schema.
  * LLM_PROVIDER=claude: ``claude-opus-5-5`` through ``beta.messages.parse`` (structured output),
    effort per route, server-side refusal fallback, SDK retries on 429/5xx.
  * LLM_PROVIDER=ollama: open local models with JSON-schema output and the same validation.

Every call writes an ``llm_calls`` row (tokens, estimated cost, prompt version, status).
"""

from __future__ import annotations

import base64
import io
import json
import logging
import time
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal, Protocol

import anthropic
import ollama
from PIL import Image, ImageFilter, UnidentifiedImageError
from pydantic import BaseModel, ValidationError
from sqlmodel import Session

from app.core.config import Settings, get_settings
from app.core.db import LlmCall, get_engine
from app.core.errors import AppError
from app.core.prompts.registry import MODULES_DIR, Prompt

log = logging.getLogger(__name__)

Effort = Literal["low", "medium", "high"]
Origin = Literal["ai", "simulated"]

DEFAULT_MAX_TOKENS = 16000  # non-streaming ceiling that stays under SDK HTTP timeouts
MAX_IMAGE_EDGE = 1568  # px, long edge
MAX_TOOL_STEPS = 8
REFUSAL_FALLBACK_BETA = "server-side-fallback-2026-07-01"

# USD per million tokens: input, output, cache write (5 min), cache read. Estimated cost only.
PRICES: dict[str, tuple[float, float, float, float]] = {
    "claude-opus-5-5": (4.0, 20.0, 5.0, 0.20),
    "claude-opus-5": (5.0, 25.0, 6.25, 0.50),
    "claude-opus-4-8": (5.0, 25.0, 6.25, 0.50),
}

_IMAGE_FORMATS = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp", "GIF": "image/gif"}


# ── Public types ─────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class ImageInput:
    """Image bytes plus regions to blur (x0, y0, x1, y1 in source pixels), e.g. detected PII."""

    data: bytes
    redact: Sequence[tuple[int, int, int, int]] = ()


@dataclass(frozen=True)
class PreparedImage:
    media_type: str
    data_b64: str
    width: int
    height: int


@dataclass(frozen=True)
class ToolSpec[A: BaseModel]:
    """A plain-Python function the model may call. ``args`` validates the model's input."""

    name: str
    description: str
    args: type[A]
    fn: Callable[[A], Any]


@dataclass(frozen=True)
class ToolCallRecord:
    name: str
    input: dict[str, Any]
    output: Any = None
    error: str | None = None


@dataclass(frozen=True)
class LlmResult[T: BaseModel]:
    output: T
    origin: Origin
    provider: str
    model: str
    prompt_version: str | None
    call_id: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    tool_calls: list[ToolCallRecord] = field(default_factory=list)


ChatTurn = dict[str, str]  # {"role": "user" | "assistant", "content": "..."}


# ── Images ───────────────────────────────────────────────────────────────────


def prepare_image(image: bytes | ImageInput, max_edge: int = MAX_IMAGE_EDGE) -> PreparedImage:
    """Validate, blur redacted regions, shrink to ``max_edge`` and re-encode for the model."""
    source = image if isinstance(image, ImageInput) else ImageInput(image)
    try:
        img = Image.open(io.BytesIO(source.data))
        img.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise AppError("VALIDATION", "The image could not be read.") from exc
    fmt = (img.format or "").upper()
    if fmt not in _IMAGE_FORMATS:
        raise AppError("VALIDATION", "Unsupported image type; use PNG, JPEG, WEBP or GIF.", {"format": fmt})

    if fmt == "GIF":  # first frame only, sent as PNG
        fmt = "PNG"
    if img.mode not in ("RGB", "RGBA", "L"):  # palette/1-bit images cannot be filtered
        img = img.convert("RGBA")
    for x0, y0, x1, y1 in source.redact:
        box = (max(0, x0), max(0, y0), min(img.width, x1), min(img.height, y1))
        if box[2] > box[0] and box[3] > box[1]:
            region = img.crop(box).filter(ImageFilter.GaussianBlur(radius=max(8, (box[2] - box[0]) // 4)))
            img.paste(region, box)
    if max(img.size) > max_edge:
        img.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)

    if fmt == "JPEG" and img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    out = io.BytesIO()
    img.save(out, format=fmt)
    return PreparedImage(
        media_type=_IMAGE_FORMATS[fmt],
        data_b64=base64.standard_b64encode(out.getvalue()).decode("ascii"),
        width=img.width,
        height=img.height,
    )


# ── Gateway ──────────────────────────────────────────────────────────────────


def complete_structured[T: BaseModel](
    schema: type[T],
    prompt: Prompt | str,
    images: Sequence[bytes | ImageInput] = (),
    *,
    module: str,
    route: str,
    effort: Effort = "medium",
    user: str | None = None,
    history: Sequence[ChatTurn] = (),
    variables: dict[str, object] | None = None,
    project_id: str | None = None,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    cache: bool = False,
) -> LlmResult[T]:
    """Ask the configured model for a ``schema`` instance.

    ``prompt`` is the system instruction: a registry Prompt (its version is logged and returned)
    or inline text. ``user`` is the user turn (data, latest message); ``history`` prior turns.
    ``cache`` adds a prompt-cache breakpoint, worth it for multi-turn routes with a long prefix.
    Invalid model output is retried once, then fails as UNKNOWN; refusals and max_tokens fail
    as UNKNOWN with ``details.reason`` so the module can fall back to its rule-based path.
    """
    return _run(
        schema,
        prompt,
        images,
        None,
        module,
        route,
        effort,
        user,
        history,
        variables,
        project_id,
        max_tokens,
        cache,
    )


def complete_with_tools[T: BaseModel](
    schema: type[T],
    prompt: Prompt | str,
    tools: Sequence[ToolSpec[Any]],
    *,
    module: str,
    route: str,
    effort: Effort = "medium",
    user: str | None = None,
    history: Sequence[ChatTurn] = (),
    variables: dict[str, object] | None = None,
    project_id: str | None = None,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    max_steps: int = MAX_TOOL_STEPS,
) -> LlmResult[T]:
    """Let the model call ``tools`` (validated, traced) and finish with a ``schema`` instance.

    Tool errors go back to the model as error results (no stack traces); ``result.tool_calls``
    is the trace. In mock mode the fixture ``{"toolCalls": [...], "output": {...}}`` is replayed:
    the listed tools really run, then the recorded output is returned.
    """
    if not tools:
        raise AppError("UNKNOWN", "complete_with_tools needs at least one tool.")
    names = [t.name for t in tools]
    if len(set(names)) != len(names):
        raise AppError("UNKNOWN", "Tool names must be unique.", {"tools": names})
    return _run(
        schema,
        prompt,
        (),
        (list(tools), max_steps),
        module,
        route,
        effort,
        user,
        history,
        variables,
        project_id,
        max_tokens,
        False,
    )


# ── Internals ────────────────────────────────────────────────────────────────


@dataclass
class _Call:
    """What one provider attempt produced, for the result and the llm_calls row."""

    model: str
    status: str = "ok"
    steps: int = 1
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0
    provider_request_id: str | None = None
    output: Any = None
    tool_calls: list[ToolCallRecord] = field(default_factory=list)


@dataclass(frozen=True)
class _Request:
    schema: type[BaseModel]
    system: str
    user: str | None
    history: Sequence[ChatTurn]
    images: list[PreparedImage]
    tools: list[ToolSpec[Any]] | None
    max_steps: int
    effort: Effort
    max_tokens: int
    cache: bool
    module: str
    route: str


class _Provider(Protocol):
    name: str

    def run(self, req: _Request, call: _Call) -> None: ...


def _run(
    schema,
    prompt,
    images,
    tools,
    module,
    route,
    effort,
    user,
    history,
    variables,
    project_id,
    max_tokens,
    cache,
):
    settings = get_settings()
    if isinstance(prompt, Prompt):
        system, prompt_version = prompt.render(**(variables or {})), prompt.version_id
    else:
        system, prompt_version = prompt, None
    req = _Request(
        schema=schema,
        system=system,
        user=user,
        history=list(history),
        images=[prepare_image(i) for i in images],
        tools=tools[0] if tools else None,
        max_steps=tools[1] if tools else 0,
        effort=effort,
        max_tokens=max_tokens,
        cache=cache,
        module=module,
        route=route,
    )
    if req.user is None and not req.history and not req.images:
        raise AppError("UNKNOWN", "An LLM call needs user content, history or images.")

    provider = _provider(settings)
    origin: Origin = "simulated" if provider.name == "mock" else "ai"
    call_id = f"llm_{uuid.uuid4().hex[:12]}"
    started = time.monotonic()
    call = _Call(model=_model_name(provider.name, settings, bool(req.images)))
    cost = 0.0

    def log_call(error: AppError | None) -> None:
        nonlocal cost
        cost = _cost(call)
        _log_call(
            call_id,
            call,
            provider.name,
            origin,
            module,
            route,
            effort,
            prompt_version,
            project_id,
            cost,
            int((time.monotonic() - started) * 1000),
            error,
        )

    try:
        provider.run(req, call)
    except AppError as exc:
        log_call(exc)
        raise
    except Exception:
        call.status = "error"
        log_call(None)
        raise
    log_call(None)
    return LlmResult(
        output=call.output,
        origin=origin,
        provider=provider.name,
        model=call.model,
        prompt_version=prompt_version,
        call_id=call_id,
        input_tokens=call.input_tokens,
        output_tokens=call.output_tokens,
        cost_usd=cost,
        tool_calls=call.tool_calls,
    )


def _provider(settings: Settings) -> _Provider:
    if settings.llm_mode == "mock":
        return MockProvider()
    if settings.llm_provider == "ollama":
        return OllamaProvider(settings)
    return ClaudeProvider(settings)


def _model_name(provider: str, settings: Settings, vision: bool) -> str:
    if provider == "mock":
        return "fixture"
    if provider == "ollama":
        return settings.ollama_vision_model if vision else settings.ollama_text_model
    return settings.llm_model


def _cost(call: _Call) -> float:
    prices = PRICES.get(call.model)
    if prices is None:
        return 0.0  # mock, local models, or an unpriced model
    p_in, p_out, p_write, p_read = prices
    total = (
        call.input_tokens * p_in
        + call.output_tokens * p_out
        + call.cache_write_tokens * p_write
        + call.cache_read_tokens * p_read
    )
    return round(total / 1_000_000, 6)


def _log_call(
    call_id,
    call: _Call,
    provider,
    origin,
    module,
    route,
    effort,
    prompt_version,
    project_id,
    cost,
    latency_ms,
    error: AppError | None,
) -> None:
    """Never let cost logging break the call itself."""
    row = LlmCall(
        id=call_id,
        module=module,
        route=route,
        project_id=project_id,
        provider=provider,
        model=call.model,
        prompt_version=prompt_version,
        effort=effort,
        origin=origin,
        status="error" if error is not None and call.status == "ok" else call.status,
        steps=call.steps,
        input_tokens=call.input_tokens,
        output_tokens=call.output_tokens,
        cache_read_tokens=call.cache_read_tokens,
        cache_write_tokens=call.cache_write_tokens,
        cost_usd=cost,
        latency_ms=latency_ms,
        provider_request_id=call.provider_request_id,
        error_code=error.code if error else None,
    )
    try:
        with Session(get_engine()) as session:
            session.add(row)
            session.commit()
    except Exception:  # noqa: BLE001
        log.warning("Could not write llm_calls row %s", call_id, exc_info=True)


def _fail(call: _Call, status: str, message: str, retryable: bool, **details: Any) -> AppError:
    call.status = status
    return AppError("UNKNOWN", message, {"reason": status, "retryable": retryable, **details})


def _tool_output(value: Any) -> str:
    if isinstance(value, BaseModel):
        return value.model_dump_json()
    return json.dumps(value, default=str, ensure_ascii=False)


def _run_tool(tools: dict[str, ToolSpec[Any]], name: str, raw_input: Any) -> ToolCallRecord:
    raw = raw_input if isinstance(raw_input, dict) else {}
    spec = tools.get(name)
    if spec is None:
        return ToolCallRecord(name, raw, error=f"Unknown tool '{name}'.")
    try:
        args = spec.args.model_validate(raw)
    except ValidationError as exc:
        fields = ", ".join(".".join(str(p) for p in e["loc"]) or "input" for e in exc.errors())
        return ToolCallRecord(name, raw, error=f"Invalid arguments: {fields}.")
    try:
        result = spec.fn(args)
    except AppError as exc:
        return ToolCallRecord(name, raw, error=exc.message)
    except Exception:  # noqa: BLE001 — the model gets a message, never a stack trace
        log.exception("Tool %s failed", name)
        return ToolCallRecord(name, raw, error="The tool failed.")
    return ToolCallRecord(name, raw, output=json.loads(_tool_output(result)))


def _validate(schema: type[BaseModel], text: str) -> BaseModel | None:
    try:
        return schema.model_validate_json(text)
    except ValidationError:
        return None


# ── Mock provider ────────────────────────────────────────────────────────────


class MockProvider:
    """Returns ``modules/<module>/fixtures/llm/<route>.json`` (origin "simulated")."""

    name = "mock"
    fixtures_root: Path = MODULES_DIR

    def run(self, req: _Request, call: _Call) -> None:
        path = self.fixtures_root / req.module / "fixtures" / "llm" / f"{req.route}.json"
        if not path.is_file():
            raise _fail(
                call,
                "error",
                "No mock response is recorded for this step.",
                False,
                fixture=f"{req.module}/fixtures/llm/{req.route}.json",
            )
        data = json.loads(path.read_text(encoding="utf-8"))
        if req.tools is not None:
            tools = {t.name: t for t in req.tools}
            for step in data.get("toolCalls", []):
                call.tool_calls.append(_run_tool(tools, step["name"], step.get("input", {})))
            call.steps = len(call.tool_calls) + 1
            data = data["output"]
        try:
            call.output = req.schema.model_validate(data)
        except ValidationError as exc:
            raise _fail(
                call,
                "invalid_output",
                "The mock response does not match the schema.",
                False,
                fixture=path.name,
            ) from exc


# ── Claude provider ──────────────────────────────────────────────────────────


@lru_cache(maxsize=4)
def _anthropic_client(api_key: str, max_retries: int) -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=api_key, max_retries=max_retries)


class ClaudeProvider:
    name = "claude"

    def __init__(self, settings: Settings) -> None:
        assert settings.anthropic_api_key is not None  # config forces mock mode without a key
        self.settings = settings
        self.client = _anthropic_client(
            settings.anthropic_api_key.get_secret_value(), settings.llm_max_retries
        )

    def _params(self, req: _Request) -> dict[str, Any]:
        params: dict[str, Any] = {
            "model": self.settings.llm_model,
            "max_tokens": req.max_tokens,
            "system": req.system,
            "output_config": {"effort": req.effort},
        }
        if self.settings.llm_refusal_fallback:
            params["betas"] = [REFUSAL_FALLBACK_BETA]
            params["fallbacks"] = "default"
        if req.cache:
            params["cache_control"] = {"type": "ephemeral"}
        return params

    def _messages(self, req: _Request) -> list[dict[str, Any]]:
        messages: list[dict[str, Any]] = [{"role": t["role"], "content": t["content"]} for t in req.history]
        content: list[dict[str, Any]] = [
            {"type": "image", "source": {"type": "base64", "media_type": i.media_type, "data": i.data_b64}}
            for i in req.images
        ]
        if req.user is not None:
            content.append({"type": "text", "text": req.user})
        if content:
            messages.append({"role": "user", "content": content})
        return messages

    def _record(self, call: _Call, response: Any) -> None:
        call.model = response.model
        call.provider_request_id = getattr(response, "_request_id", None)
        usage = response.usage
        call.input_tokens += usage.input_tokens or 0
        call.output_tokens += usage.output_tokens or 0
        call.cache_read_tokens += usage.cache_read_input_tokens or 0
        call.cache_write_tokens += usage.cache_creation_input_tokens or 0

    def _check_stop(self, call: _Call, response: Any) -> None:
        if response.stop_reason == "refusal":
            details = getattr(response, "stop_details", None)
            raise _fail(
                call,
                "refusal",
                "The AI model declined this request.",
                False,
                category=getattr(details, "category", None),
            )
        if response.stop_reason == "max_tokens":
            raise _fail(call, "max_tokens", "The AI answer was too long and got cut off. Please retry.", True)

    def _api(self, call: _Call, fn: Callable[[], Any]) -> Any:
        try:
            return fn()
        except anthropic.AuthenticationError as exc:
            log.error("Anthropic rejected the API key (check ANTHROPIC_API_KEY).")
            raise _fail(call, "error", "The AI service is not configured correctly.", False) from exc
        except anthropic.BadRequestError as exc:
            log.error("Anthropic bad request: %s", exc.message)
            raise _fail(call, "error", "The AI service rejected the request.", False) from exc
        except (anthropic.RateLimitError, anthropic.InternalServerError, anthropic.APIConnectionError) as exc:
            raise _fail(call, "error", "The AI service is busy or unreachable. Please retry.", True) from exc
        except anthropic.APIStatusError as exc:
            raise _fail(
                call, "error", "The AI service returned an error. Please retry.", exc.status_code >= 500
            ) from exc

    def run(self, req: _Request, call: _Call) -> None:
        if req.tools is not None:
            return self._run_tools(req, call)
        params, messages = self._params(req), self._messages(req)
        for attempt in (1, 2):  # invalid structured output: one retry
            call.steps = attempt
            try:
                response = self._api(
                    call,
                    lambda: self.client.beta.messages.parse(
                        **params, messages=messages, output_format=req.schema
                    ),
                )
            except ValidationError:
                log.warning("Invalid structured output on %s/%s (attempt %d)", req.module, req.route, attempt)
                continue
            self._record(call, response)
            self._check_stop(call, response)
            if response.parsed_output is not None:
                call.output = response.parsed_output
                return None
        raise _fail(
            call, "invalid_output", "The AI answer was not in the expected format. Please retry.", True
        )

    def _run_tools(self, req: _Request, call: _Call) -> None:
        assert req.tools is not None
        tools = {t.name: t for t in req.tools}
        params = self._params(req)
        params["output_config"] = {
            "effort": req.effort,
            "format": {"type": "json_schema", "schema": anthropic.transform_schema(req.schema)},
        }
        params["tools"] = [
            {"name": t.name, "description": t.description, "input_schema": t.args.model_json_schema()}
            for t in req.tools
        ]
        messages = self._messages(req)
        for step in range(1, req.max_steps + 1):
            call.steps = step
            response = self._api(call, lambda: self.client.beta.messages.create(**params, messages=messages))
            self._record(call, response)
            if response.stop_reason == "tool_use":
                # Pass the whole content back unchanged (thinking blocks included).
                messages.append({"role": "assistant", "content": response.content})
                results = []
                for block in response.content:
                    if block.type == "tool_use":
                        record = _run_tool(tools, block.name, block.input)
                        call.tool_calls.append(record)
                        results.append(
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": record.error or json.dumps(record.output, ensure_ascii=False),
                                "is_error": record.error is not None,
                            }
                        )
                messages.append({"role": "user", "content": results})  # all results in one message
                continue
            self._check_stop(call, response)
            text = "".join(b.text for b in response.content if b.type == "text")
            call.output = _validate(req.schema, text)
            if call.output is None:
                raise _fail(
                    call,
                    "invalid_output",
                    "The AI answer was not in the expected format. Please retry.",
                    True,
                )
            return None
        raise _fail(call, "error", "The AI used too many steps without finishing. Please retry.", True)


# ── Ollama provider ──────────────────────────────────────────────────────────


@lru_cache(maxsize=4)
def _ollama_client(host: str) -> ollama.Client:
    return ollama.Client(host=host)


class OllamaProvider:
    """Local open models. Effort has no equivalent here; JSON-schema output, same validation."""

    name = "ollama"

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = _ollama_client(settings.ollama_base_url)

    def _messages(self, req: _Request) -> list[dict[str, Any]]:
        messages: list[dict[str, Any]] = [{"role": "system", "content": req.system}]
        messages += [{"role": t["role"], "content": t["content"]} for t in req.history]
        if req.user is not None or req.images:
            turn: dict[str, Any] = {"role": "user", "content": req.user or ""}
            if req.images:
                turn["images"] = [i.data_b64 for i in req.images]
            messages.append(turn)
        return messages

    def _chat(self, call: _Call, **kwargs: Any) -> Any:
        if not call.model:
            raise _fail(call, "error", "No local model is configured.", False)
        try:
            response = self.client.chat(model=call.model, options={"temperature": 0}, **kwargs)
        except ollama.ResponseError as exc:
            log.error("Ollama error %s: %s", exc.status_code, exc.error)
            raise _fail(call, "error", "The local AI model returned an error. Please retry.", True) from exc
        except (ConnectionError, ollama.RequestError, OSError) as exc:
            raise _fail(call, "error", "The local AI model is not reachable. Please retry.", True) from exc
        call.steps += 1
        call.input_tokens += response.prompt_eval_count or 0
        call.output_tokens += response.eval_count or 0
        return response

    def run(self, req: _Request, call: _Call) -> None:
        call.steps = 0  # incremented per chat
        messages = self._messages(req)
        schema = req.schema.model_json_schema()
        if req.tools is not None:
            tools = {t.name: t for t in req.tools}
            specs = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.args.model_json_schema(),
                    },
                }
                for t in req.tools
            ]
            for _ in range(req.max_steps):
                message = self._chat(call, messages=messages, tools=specs).message
                if not message.tool_calls:
                    break
                messages.append(message.model_dump(exclude_none=True))
                for tc in message.tool_calls:
                    record = _run_tool(tools, tc.function.name, dict(tc.function.arguments))
                    call.tool_calls.append(record)
                    messages.append(
                        {
                            "role": "tool",
                            "tool_name": tc.function.name,
                            "content": record.error or json.dumps(record.output, ensure_ascii=False),
                        }
                    )
            else:
                raise _fail(
                    call, "error", "The AI used too many steps without finishing. Please retry.", True
                )
        for _ in (1, 2):  # final structured answer; one retry on invalid output
            text = self._chat(call, messages=messages, format=schema).message.content or ""
            call.output = _validate(req.schema, text)
            if call.output is not None:
                return
        raise _fail(
            call, "invalid_output", "The AI answer was not in the expected format. Please retry.", True
        )
