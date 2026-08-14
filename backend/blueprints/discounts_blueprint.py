from flask import Blueprint

from backend.routes.discounts_routes import discounts_routes


discounts_bp = Blueprint(
    "discounts_bp",
    __name__,
    url_prefix="/discounts",
)
discounts_bp.register_blueprint(discounts_routes)
