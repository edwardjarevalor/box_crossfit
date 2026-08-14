from flask import Blueprint

from backend.routes.complementary_exercises_routes import complementary_exercises_routes


complementary_exercises_bp = Blueprint(
    "complementary_exercises_bp",
    __name__,
    url_prefix="/complementary-exercises",
)
complementary_exercises_bp.register_blueprint(complementary_exercises_routes)
