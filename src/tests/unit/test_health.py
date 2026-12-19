from flask import Flask
from flask.testing import FlaskClient

from health_ai.schemas.common import HealthResponse


def test_app_uses_test_settings(app: Flask) -> None:
    assert app.testing is True
    assert app.config["SECRET_KEY"] == "test-secret"  # real string, not '**********'
    assert app.extensions["settings"].environment == "test"


def test_health_returns_ok(client: FlaskClient) -> None:
    resp = client.get("/api/health")

    assert resp.status_code == 200
    assert resp.is_json
    assert resp.get_json() == {
        "status": "ok",
        "app_name": "Pengunie Health",
        "environment": "test",
    }


def test_health_matches_schema(client: FlaskClient) -> None:
    # If the response shape drifts from the Pydantic model, this raises ValidationError
    HealthResponse.model_validate(client.get("/api/health").get_json())


def test_health_needs_api_prefix(client: FlaskClient) -> None:
    assert client.get("/health").status_code == 404