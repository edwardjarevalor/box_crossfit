from flask import Blueprint

from backend.routes.notifications_config_routes import notifications_config_routes


notifications_config_bp = Blueprint(
    "notifications_config_bp",
    __name__,
    url_prefix="/notifications-config",
)
notifications_config_bp.register_blueprint(notifications_config_routes)
