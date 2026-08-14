from flask import Blueprint

from backend.routes.notifications_scheduler_routes import notifications_scheduler_routes


notifications_scheduler_bp = Blueprint(
    "notifications_scheduler_bp",
    __name__,
    url_prefix="/notifications-scheduler",
)
notifications_scheduler_bp.register_blueprint(notifications_scheduler_routes)
