from flask import Blueprint

from backend.routes.box_status_routes import box_status_routes


box_status_bp = Blueprint(
    "box_status_bp",
    __name__,
    url_prefix="/box-status",
)
box_status_bp.register_blueprint(box_status_routes)
