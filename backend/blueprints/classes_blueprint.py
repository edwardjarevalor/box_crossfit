from flask import Blueprint

from backend.routes.classes_routes import classes_routes


classes_bp = Blueprint("classes_bp", __name__, url_prefix="/classes")
classes_bp.register_blueprint(classes_routes)
