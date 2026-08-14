from flask import Blueprint

from backend.routes.exercise_categories_routes import exercise_categories_routes


exercise_categories_bp = Blueprint(
    "exercise_categories_bp",
    __name__,
    url_prefix="/exercise-categories",
)
exercise_categories_bp.register_blueprint(exercise_categories_routes)
