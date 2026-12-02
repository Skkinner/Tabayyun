"""Day 1 (1.1.2) smoke tests: the app starts, /health answers, request ids flow, OpenAPI is on."""


def test_health_reports_mock_mode(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"ok": True, "environment": "test", "llmMode": "mock", "llmProvider": "claude"}


def test_request_id_is_generated_and_echoed(client):
    generated = client.get("/health").headers["X-Request-ID"]
    assert generated.startswith("req_")

    echoed = client.get("/health", headers={"X-Request-ID": "req_from_web"}).headers["X-Request-ID"]
    assert echoed == "req_from_web"


def test_openapi_lists_health(client):
    spec = client.get("/openapi.json").json()
    assert spec["info"]["title"] == "Tali'a API"
    assert "/health" in spec["paths"]


def test_live_mode_without_key_falls_back_to_mock(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setenv("LLM_MODE", "live")
    assert Settings().llm_mode == "mock"


def test_cors_allows_the_web_origin(client):
    response = client.options(
        "/health",
        headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"},
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
