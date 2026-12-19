from flask import Blueprint, current_app

from health_ai.config import Settings
from health_ai.schemas.common import HealthResponse

bp = Blueprint("health",__name__)

@bp.get("/health") 
def health() -> dict:

    settings:Settings = current_app.extensions["settings"]
    body = HealthResponse(app_name=settings.app_name, environment=settings.environment)
    return body.model_dump()