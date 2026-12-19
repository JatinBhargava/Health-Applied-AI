import pytest
from flask import Flask
from flask.testing import FlaskClient

from health_ai.app import create_app
from health_ai.config import Settings


@pytest.fixture
def settings() -> Settings:
        return Settings(_env_file=None, environment="test", secret_key="test-secret")

@pytest.fixture
def app(settings: Settings) -> Flask:
    return create_app(settings)

@pytest.fixture
def client(app: Flask) -> FlaskClient:
    # Sends fake requests straight to the app, no server or port needed
    return app.test_client()