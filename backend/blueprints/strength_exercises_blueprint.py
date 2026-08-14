from flask import Blueprint

from backend.routes.strength_exercises_routes import strength_exercises_routes


strength_exercises_bp = Blueprint(
    "strength_exercises_bp",
    __name__,
    url_prefix="/strength-exercises",
)
strength_exercises_bp.register_blueprint(strength_exercises_routes)
