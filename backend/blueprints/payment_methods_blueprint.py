from flask import Blueprint

from backend.routes.payment_methods_routes import payment_methods_routes


payment_methods_bp = Blueprint(
    "payment_methods_bp",
    __name__,
    url_prefix="/payment-methods",
)
payment_methods_bp.register_blueprint(payment_methods_routes)
