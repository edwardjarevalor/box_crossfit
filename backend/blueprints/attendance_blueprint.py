from flask import Blueprint

from backend.routes.attendance_routes import attendance_routes


attendance_bp = Blueprint("attendance_bp", __name__, url_prefix="/attendance")
attendance_bp.register_blueprint(attendance_routes)
