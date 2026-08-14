from flask import Blueprint

from backend.routes.access_routes import access_routes


access_bp = Blueprint("access_bp", __name__, url_prefix="/auth")
access_bp.register_blueprint(access_routes)
