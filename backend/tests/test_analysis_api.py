from fastapi.testclient import TestClient

from app.main import app


def test_analyze_rejects_invalid_scheme() -> None:
    with TestClient(app) as client:
        response = client.post("/api/v1/analyze", json={"url": "file:///etc/passwd"})

    assert response.status_code == 400
    assert "Unsupported URL scheme" in response.json()["detail"]


def test_analyze_rejects_private_localhost_outside_demo_allowlist() -> None:
    with TestClient(app) as client:
        response = client.post("/api/v1/analyze", json={"url": "http://127.0.0.1:8000/"})

    assert response.status_code == 400
    assert "Blocked unsafe IP address range" in response.json()["detail"]


def test_analyze_demo_fixture_persists_and_can_be_read() -> None:
    url = (
        "http://127.0.0.1:8081/phishing_like/hdfc_secure_verify/"
        "?session=secure-login&verify=account-update"
    )
    with TestClient(app) as client:
        response = client.post("/api/v1/analyze", json={"url": url})
        assert response.status_code == 200
        payload = response.json()
        assert payload["analysis_id"]
        assert payload["classification"] in {"SUSPICIOUS", "HIGH_RISK_PHISHING"}
        assert payload["target_brand"] == "HDFC Bank"
        assert payload["signals"]["ml"]["status"] == "not_evaluated"
        assert payload["signals"]["visual"]["status"] == "not_evaluated"
        assert payload["signals"]["ai_explanation"]["risk_scoring_enabled"] is False

        read_response = client.get(f"/api/v1/analysis/{payload['analysis_id']}")
        assert read_response.status_code == 200
        assert read_response.json()["analysis_id"] == payload["analysis_id"]


def test_history_endpoint_returns_list() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/history")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_brands_endpoint_returns_profiles() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/brands")

    assert response.status_code == 200
    brands = response.json()
    assert any(brand["brand_id"] == "hdfc_bank" for brand in brands)
