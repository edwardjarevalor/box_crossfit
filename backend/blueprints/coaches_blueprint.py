from flask import Blueprint

from backend.routes.coaches_routes import coaches_routes


coaches_bp = Blueprint("coaches_bp", __name__, url_prefix="/coaches")
coaches_bp.register_blueprint(coaches_routes)
