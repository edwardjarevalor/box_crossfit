from flask import Blueprint

from backend.routes.pr_types_routes import pr_types_routes


pr_types_bp = Blueprint(
    "pr_types_bp",
    __name__,
    url_prefix="/pr-types",
)
pr_types_bp.register_blueprint(pr_types_routes)
