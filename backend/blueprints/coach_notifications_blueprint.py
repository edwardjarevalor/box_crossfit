from flask import Blueprint

from backend.routes.coach_notifications_routes import coach_notifications_routes


coach_notifications_bp = Blueprint(
    "coach_notifications_bp",
    __name__,
    url_prefix="/coach-notifications",
)
coach_notifications_bp.register_blueprint(coach_notifications_routes)
