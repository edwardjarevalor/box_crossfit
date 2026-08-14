from flask import Blueprint

from backend.routes.audit_log_json_routes import audit_log_json_routes


audit_log_json_bp = Blueprint(
    "audit_log_json_bp",
    __name__,
    url_prefix="/audit-log-json",
)
audit_log_json_bp.register_blueprint(audit_log_json_routes)
