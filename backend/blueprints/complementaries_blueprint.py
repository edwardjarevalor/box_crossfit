from flask import Blueprint

from backend.routes.complementaries_routes import complementaries_routes


complementaries_bp = Blueprint(
    "complementaries_bp",
    __name__,
    url_prefix="/complementary",
)
complementaries_bp.register_blueprint(complementaries_routes)
