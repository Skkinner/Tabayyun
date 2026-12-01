import uuid

from fastapi.responses import JSONResponse

STATUS_BY_CODE = {
    "VALIDATION": 422,
    "UNSUPPORTED_FILE": 415,
    "FILE_TOO_LARGE": 413,
    "UPLOAD_FAILED": 500,
    "NOT_FOUND": 404,
    "INSUFFICIENT_DATA": 422,
    "MISSING_TARGET": 422,
    "SANDBOX_FAILED": 500,
    "UNKNOWN": 503,
}


def request_id_of(request):
    value = getattr(request.state, "request_id", None)
    if value:
        return value
    return "req_" + uuid.uuid4().hex[:8]


def success(request, data, origin):
    return {"ok": True, "data": data, "origin": origin, "requestId": request_id_of(request)}


def failure(request, error):
    code = getattr(error, "code", "UNKNOWN")
    message = getattr(error, "message", str(error))
    details = getattr(error, "details", None)
    body = {"ok": False, "error": {"code": code, "message": message}, "requestId": request_id_of(request)}
    if details is not None:
        body["error"]["details"] = details
    return JSONResponse(status_code=STATUS_BY_CODE.get(code, 500), content=body)
