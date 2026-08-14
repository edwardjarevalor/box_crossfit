from flask import Blueprint

from backend.routes.roles_routes import roles_routes


roles_bp = Blueprint("roles_bp", __name__, url_prefix="/roles")
roles_bp.register_blueprint(roles_routes)
