from flask import Blueprint

from backend.routes.medical_conditions_routes import medical_conditions_routes


medical_conditions_bp = Blueprint(
    "medical_conditions_bp",
    __name__,
    url_prefix="/medical-conditions",
)
medical_conditions_bp.register_blueprint(medical_conditions_routes)
