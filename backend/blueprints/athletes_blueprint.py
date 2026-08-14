from flask import Blueprint

from backend.routes.athletes_routes import athletes_routes


athletes_bp = Blueprint("athletes_bp", __name__, url_prefix="/athletes")
athletes_bp.register_blueprint(athletes_routes)
