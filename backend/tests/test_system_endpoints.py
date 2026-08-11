from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["app_name"] == "PhishGuard AI"
    assert payload["api_version"] == "v1"


def test_model_info_is_honest_before_training() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/model/info")

    assert response.status_code == 200
    payload = response.json()
    assert payload["model_version"] == "not_available"
    assert payload["model_available"] is False
    assert payload["model_type"] == "Not evaluated"


def test_ai_provider_status_does_not_expose_secret() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/ai/provider")

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "nvidia"
    assert payload["model"] == "openai/gpt-oss-20b"
    assert payload["risk_scoring_enabled"] is False
    assert "api_key" not in response.text.lower()
    assert "nvapi" not in response.text.lower()


def test_ai_probe_is_safe_when_disabled() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/ai/probe")

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "nvidia"
    assert payload["model"] == "openai/gpt-oss-20b"
    assert payload["ready"] is False
    assert "api_key" not in response.text.lower()
    assert "nvapi" not in response.text.lower()
