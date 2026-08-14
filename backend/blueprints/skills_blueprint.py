from flask import Blueprint

from backend.routes.skills_routes import skills_routes


skills_bp = Blueprint(
    "skills_bp",
    __name__,
    url_prefix="/skills",
)
skills_bp.register_blueprint(skills_routes)
