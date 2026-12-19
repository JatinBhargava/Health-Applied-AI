from flask import Flask

from health_ai.api.health import bp as health_bp
from health_ai.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> Flask:

    if settings is None:
        settings = get_settings()

    app = Flask(__name__)

    app.config["SECRET_KEY"] = settings.secret_key.get_secret_value()

    if settings.environment == "test":
        app.testing = True

    app.extensions["settings"] = settings
    app.register_blueprint(health_bp, url_prefix=settings.api_prefix)  # → /api/health

    return app
