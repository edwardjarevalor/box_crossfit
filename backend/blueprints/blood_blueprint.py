from flask import Blueprint

from backend.routes.blood_routes import blood_routes


blood_bp = Blueprint("blood_bp", __name__, url_prefix="/blood")
blood_bp.register_blueprint(blood_routes)
