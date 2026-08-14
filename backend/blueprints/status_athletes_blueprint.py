from flask import Blueprint

from backend.routes.status_athletes_routes import status_athletes_routes


status_athletes_bp = Blueprint(
    "status_athletes_bp",
    __name__,
    url_prefix="/status-athletes",
)
status_athletes_bp.register_blueprint(status_athletes_routes)
