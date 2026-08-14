from flask import Blueprint

from backend.routes.type_memberships_routes import type_memberships_routes


type_memberships_bp = Blueprint(
    "type_memberships_bp",
    __name__,
    url_prefix="/type-memberships",
)
type_memberships_bp.register_blueprint(type_memberships_routes)
