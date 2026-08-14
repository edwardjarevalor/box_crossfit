from flask import Blueprint

from backend.routes.personal_records_routes import personal_records_routes


personal_records_bp = Blueprint(
    "personal_records_bp",
    __name__,
    url_prefix="/personal-records",
)
personal_records_bp.register_blueprint(personal_records_routes)
