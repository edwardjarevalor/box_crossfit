from flask import Blueprint

from backend.routes.coach_dashboard_routes import coach_dashboard_routes


coach_dashboard_bp = Blueprint(
    "coach_dashboard_bp",
    __name__,
    url_prefix="/coach-dashboard",
)
coach_dashboard_bp.register_blueprint(coach_dashboard_routes)
