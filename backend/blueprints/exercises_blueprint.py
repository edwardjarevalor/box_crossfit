from flask import Blueprint

from backend.routes.exercises_routes import exercises_routes


exercises_bp = Blueprint(
    "exercises_bp",
    __name__,
    url_prefix="/exercises",
)
exercises_bp.register_blueprint(exercises_routes)
