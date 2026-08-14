from flask import Blueprint

from backend.routes.notifications_log_routes import notifications_log_routes


notifications_log_bp = Blueprint(
    "notifications_log_bp",
    __name__,
    url_prefix="/notifications-log",
)
notifications_log_bp.register_blueprint(notifications_log_routes)
