from flask import Blueprint

from backend.routes.warmup_exercises_routes import warmup_exercises_routes


warmup_exercises_bp = Blueprint(
    "warmup_exercises_bp",
    __name__,
    url_prefix="/warmup-exercises",
)
warmup_exercises_bp.register_blueprint(warmup_exercises_routes)
