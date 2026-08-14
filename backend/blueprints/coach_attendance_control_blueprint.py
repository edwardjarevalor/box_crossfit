from flask import Blueprint

from backend.routes.coach_attendance_control_routes import coach_attendance_control_routes


coach_attendance_control_bp = Blueprint(
    "coach_attendance_control_bp",
    __name__,
    url_prefix="/coach-attendance-control",
)
coach_attendance_control_bp.register_blueprint(coach_attendance_control_routes)
