from flask import Blueprint

from backend.routes.reservations_routes import reservations_routes


reservations_bp = Blueprint("reservations_bp", __name__, url_prefix="/reservations")
reservations_bp.register_blueprint(reservations_routes)
