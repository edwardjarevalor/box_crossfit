from flask import Blueprint

from backend.routes.status_classes_routes import status_classes_routes


status_classes_bp = Blueprint(
    "status_classes_bp",
    __name__,
    url_prefix="/status-classes",
)
status_classes_bp.register_blueprint(status_classes_routes)
