from flask import Blueprint

from backend.routes.athlete_app_routes import athlete_app_routes


athlete_app_bp = Blueprint(
    "athlete_app_bp",
    __name__,
    url_prefix="/athlete-app",
)
athlete_app_bp.register_blueprint(athlete_app_routes)
