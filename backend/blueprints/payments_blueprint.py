from flask import Blueprint

from backend.routes.payments_routes import payments_routes


payments_bp = Blueprint(
    "payments_bp",
    __name__,
    url_prefix="/payments",
)
payments_bp.register_blueprint(payments_routes)
