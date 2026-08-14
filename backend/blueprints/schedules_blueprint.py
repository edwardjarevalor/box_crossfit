from flask import Blueprint

from backend.routes.schedules_routes import schedules_routes


schedules_bp = Blueprint("schedules_bp", __name__, url_prefix="/schedules")
schedules_bp.register_blueprint(schedules_routes)
