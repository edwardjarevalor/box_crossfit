from flask import Blueprint

from backend.routes.strengths_routes import strengths_routes


strengths_bp = Blueprint(
    "strengths_bp",
    __name__,
    url_prefix="/strengths",
)
strengths_bp.register_blueprint(strengths_routes)
