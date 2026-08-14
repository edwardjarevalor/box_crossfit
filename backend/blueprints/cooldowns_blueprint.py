from flask import Blueprint

from backend.routes.cooldowns_routes import cooldowns_routes


cooldowns_bp = Blueprint(
    "cooldowns_bp",
    __name__,
    url_prefix="/cooldowns",
)
cooldowns_bp.register_blueprint(cooldowns_routes)
