from flask import Blueprint

from backend.routes.skill_exercises_routes import skill_exercises_routes


skill_exercises_bp = Blueprint(
    "skill_exercises_bp",
    __name__,
    url_prefix="/skill-exercises",
)
skill_exercises_bp.register_blueprint(skill_exercises_routes)
