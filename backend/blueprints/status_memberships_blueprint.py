from flask import Blueprint

from backend.routes.status_memberships_routes import status_memberships_routes


status_memberships_bp = Blueprint(
    "status_memberships_bp",
    __name__,
    url_prefix="/status-memberships",
)
status_memberships_bp.register_blueprint(status_memberships_routes)
