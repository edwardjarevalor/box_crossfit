from flask import Blueprint

from backend.routes.catalog_conditions_routes import catalog_conditions_routes


catalog_conditions_bp = Blueprint("catalog_conditions_bp", __name__, url_prefix="/catalog-conditions")
catalog_conditions_bp.register_blueprint(catalog_conditions_routes)
