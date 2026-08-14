from flask import Blueprint

from backend.routes.cooldown_exercises_routes import cooldown_exercises_routes


cooldown_exercises_bp = Blueprint(
    "cooldown_exercises_bp",
    __name__,
    url_prefix="/cooldown-exercises",
)
cooldown_exercises_bp.register_blueprint(cooldown_exercises_routes)
