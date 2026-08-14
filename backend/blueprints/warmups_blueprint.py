from flask import Blueprint

from backend.routes.warmups_routes import warmups_routes


warmups_bp = Blueprint(
    "warmups_bp",
    __name__,
    url_prefix="/warmups",
)
warmups_bp.register_blueprint(warmups_routes)
