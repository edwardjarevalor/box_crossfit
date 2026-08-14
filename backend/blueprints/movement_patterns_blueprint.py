from flask import Blueprint

from backend.routes.movement_patterns_routes import movement_patterns_routes


movement_patterns_bp = Blueprint(
    "movement_patterns_bp",
    __name__,
    url_prefix="/movement-patterns",
)
movement_patterns_bp.register_blueprint(movement_patterns_routes)
