from flask import Blueprint

from backend.routes.status_coaches_routes import status_coaches_routes


status_coaches_bp = Blueprint(
    "status_coaches_bp",
    __name__,
    url_prefix="/status-coaches",
)
status_coaches_bp.register_blueprint(status_coaches_routes)
