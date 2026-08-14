from flask import Blueprint

from backend.routes.body_measurements_routes import body_measurements_routes


body_measurements_bp = Blueprint(
    "body_measurements_bp",
    __name__,
    url_prefix="/body-measurements",
)
body_measurements_bp.register_blueprint(body_measurements_routes)
