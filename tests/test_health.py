from fastapi.testclient import TestClient

from backend.app.api import health


def test_health_returns_service_status(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "sirlee-api",
        "version": "0.1.0",
    }


def test_readiness_fails_closed_without_database(client: TestClient) -> None:
    response = client.get("/ready")
    assert response.status_code == 503
    assert response.json()["detail"] == {
        "status": "not_ready",
        "database": "unavailable",
    }


def test_readiness_succeeds_when_database_check_passes(
    client: TestClient, monkeypatch
) -> None:
    monkeypatch.setattr(health, "database_is_ready", lambda database_url: True)
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "connected"}


def test_cors_allows_configured_frontend_origin(client: TestClient) -> None:
    response = client.options(
        "/health",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
