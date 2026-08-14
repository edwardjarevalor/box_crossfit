from flask import Blueprint

from backend.routes.payment_discounts_routes import payment_discounts_routes


payment_discounts_bp = Blueprint(
    "payment_discounts_bp",
    __name__,
    url_prefix="/payment-discounts",
)
payment_discounts_bp.register_blueprint(payment_discounts_routes)
