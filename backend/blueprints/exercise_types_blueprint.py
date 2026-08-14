from flask import Blueprint

from backend.routes.exercise_types_routes import exercise_types_routes


exercise_types_bp = Blueprint(
    "exercise_types_bp",
    __name__,
    url_prefix="/exercise-types",
)
exercise_types_bp.register_blueprint(exercise_types_routes)
