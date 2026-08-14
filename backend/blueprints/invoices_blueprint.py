from flask import Blueprint

from backend.routes.invoices_routes import invoices_routes


invoices_bp = Blueprint(
    "invoices_bp",
    __name__,
    url_prefix="/invoices",
)
invoices_bp.register_blueprint(invoices_routes)
