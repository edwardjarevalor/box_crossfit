from flask import Blueprint

from backend.routes.wod_types_routes import wod_types_routes


wod_types_bp = Blueprint(
    "wod_types_bp",
    __name__,
    url_prefix="/wod-types",
)
wod_types_bp.register_blueprint(wod_types_routes)
