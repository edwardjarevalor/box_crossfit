from flask import Blueprint

from backend.routes.status_invoices_routes import status_invoices_routes


status_invoices_bp = Blueprint(
    "status_invoices_bp",
    __name__,
    url_prefix="/status-invoices",
)
status_invoices_bp.register_blueprint(status_invoices_routes)
