# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/errors.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.1 (Day 2)
#
# Purpose: Error model and handlers mapping exceptions to the ApiError envelope with ErrorCode;
#   LLM failures return UNKNOWN with a retry hint, never a raw stack trace.
#
# Responsibilities:
#   - Define an application exception carrying ErrorCode (VALIDATION, UNSUPPORTED_FILE,
#     FILE_TOO_LARGE, UPLOAD_FAILED, NOT_FOUND, INSUFFICIENT_DATA, MISSING_TARGET, SANDBOX_FAILED,
#     UNKNOWN) and optional details.
#   - Handlers for app exceptions, RequestValidationError (→ VALIDATION) and unhandled errors (→
#     UNKNOWN).
#   - Always include requestId.
#
# Implementation Steps:
#   1. Define the exception type.
#   2. Write the three handlers.
#   3. Register them in main.py.
#   4. pytest each mapping.
#
# Required Technologies:
#   - FastAPI exception handlers
#
# Expected Interfaces:
#   - AppError(code, message, details=None)
#   - register_error_handlers(app)
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Never echo file contents or PII in error messages.
#
# Acceptance Criteria:
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#
# Testing Instructions:
#   - [WBS 1.2.1] pytest for CRUD and errors.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""ApiError envelope for every failure: app errors, validation errors, HTTP errors and crashes.

Messages are written for the UI; they never carry a stack trace, file contents or request input.
"""

import logging
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.schemas.common import ApiError, ApiErrorBody, ErrorCode

log = logging.getLogger(__name__)

REQUEST_ID_HEADER = "X-Request-ID"

STATUS_BY_CODE: dict[str, int] = {
    "VALIDATION": 422,
    "UNSUPPORTED_FILE": 415,
    "FILE_TOO_LARGE": 413,
    "UPLOAD_FAILED": 400,
    "NOT_FOUND": 404,
    "INSUFFICIENT_DATA": 422,
    "MISSING_TARGET": 422,
    "SANDBOX_FAILED": 502,
    "UNKNOWN": 500,
}


class AppError(Exception):
    """Raise anywhere in a request to answer with the ApiError envelope."""

    def __init__(
        self,
        code: ErrorCode,
        message: str,
        details: dict[str, Any] | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details
        self.status_code = status_code or STATUS_BY_CODE[code]


class NotFoundError(AppError):
    def __init__(self, resource: str, resource_id: str) -> None:
        super().__init__("NOT_FOUND", f"{resource} not found.", {"resource": resource, "id": resource_id})


def get_request_id(request: Request) -> str:
    """The id set by the request-id middleware (or a fresh one if it did not run)."""
    rid = getattr(request.state, "request_id", None)
    if not rid:
        rid = request.headers.get(REQUEST_ID_HEADER) or f"req_{uuid.uuid4().hex[:12]}"
        request.state.request_id = rid
    return rid


def error_response(
    request: Request,
    code: ErrorCode,
    message: str,
    status_code: int,
    details: dict[str, Any] | None = None,
) -> JSONResponse:
    rid = get_request_id(request)
    body = ApiError(error=ApiErrorBody(code=code, message=message, details=details), request_id=rid)
    content = body.model_dump(by_alias=True, mode="json")
    if details is None:
        del content["error"]["details"]  # optional in the TS contract: omit rather than send null
    return JSONResponse(
        status_code=status_code,
        content=content,
        headers={REQUEST_ID_HEADER: rid},
    )


async def _app_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return error_response(request, exc.code, exc.message, exc.status_code, exc.details)


async def _validation_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    # Location + reason only: the rejected input may hold PII, so it is never echoed back.
    fields = [
        {
            "loc": [str(part) for part in err.get("loc", ())],
            "msg": err.get("msg", ""),
            "type": err.get("type", ""),
        }
        for err in exc.errors()
    ]
    return error_response(request, "VALIDATION", "The request is not valid.", 422, {"fields": fields})


async def _http_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    if exc.status_code == 404:
        return error_response(request, "NOT_FOUND", "Resource not found.", 404)
    if exc.status_code < 500:
        message = exc.detail if isinstance(exc.detail, str) else "The request is not valid."
        return error_response(request, "VALIDATION", message, exc.status_code)
    return error_response(request, "UNKNOWN", "Something went wrong. Please try again.", exc.status_code)


async def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
    rid = get_request_id(request)
    log.exception("Unhandled error (requestId=%s) on %s %s", rid, request.method, request.url.path)
    return error_response(
        request, "UNKNOWN", "Something went wrong. Please try again.", 500, {"retryable": True}
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, _app_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_exception_handler(StarletteHTTPException, _http_error)
    app.add_exception_handler(Exception, unhandled_error)
