from flask import Blueprint

from backend.routes.boxes_routes import boxes_routes


boxes_bp = Blueprint("boxes_bp", __name__, url_prefix="/boxes")
boxes_bp.register_blueprint(boxes_routes)
