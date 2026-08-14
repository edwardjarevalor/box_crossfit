from flask import Blueprint

from backend.routes.weekdays_routes import weekdays_routes


weekdays_bp = Blueprint("weekdays_bp", __name__, url_prefix="/weekdays")
weekdays_bp.register_blueprint(weekdays_routes)
