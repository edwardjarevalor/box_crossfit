from flask import Blueprint

from backend.routes.medical_evaluations_routes import medical_evaluations_routes


medical_evaluations_bp = Blueprint(
    "medical_evaluations_bp",
    __name__,
    url_prefix="/medical-evaluations",
)
medical_evaluations_bp.register_blueprint(medical_evaluations_routes)
