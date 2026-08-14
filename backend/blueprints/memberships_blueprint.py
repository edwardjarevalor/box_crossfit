from flask import Blueprint

from backend.routes.memberships_routes import memberships_routes


memberships_bp = Blueprint("memberships_bp", __name__, url_prefix="/memberships")
memberships_bp.register_blueprint(memberships_routes)
