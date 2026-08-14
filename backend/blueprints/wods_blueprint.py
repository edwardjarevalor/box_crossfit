from flask import Blueprint

from backend.routes.wods_routes import wods_routes


wods_bp = Blueprint(
    "wods_bp",
    __name__,
    url_prefix="/wods",
)
wods_bp.register_blueprint(wods_routes)
