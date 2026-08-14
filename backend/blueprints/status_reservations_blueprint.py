from flask import Blueprint

from backend.routes.status_reservations_routes import status_reservations_routes


status_reservations_bp = Blueprint(
    "status_reservations_bp",
    __name__,
    url_prefix="/status-reservations",
)
status_reservations_bp.register_blueprint(status_reservations_routes)
