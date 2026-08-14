from flask import Blueprint, request

from backend.controllers.invoices_controller import InvoicesController
from backend.utils.auth_utils import module_access_required


invoices_routes = Blueprint("invoices_routes", __name__)


@invoices_routes.route("", methods=["POST"])
@module_access_required("billing_system", "write")
def create_invoice():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return InvoicesController.create_invoice(data)


@invoices_routes.route("/<int:id_invoice>", methods=["GET"])
@module_access_required("billing_system", "read")
def get_invoice(id_invoice):
    return InvoicesController.get_invoice(id_invoice)


@invoices_routes.route("/<int:id_invoice>", methods=["PUT"])
@module_access_required("billing_system", "write")
def update_invoice(id_invoice):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return InvoicesController.update_invoice(id_invoice, data)


@invoices_routes.route("/<int:id_invoice>", methods=["DELETE"])
@module_access_required("billing_system", "write")
def delete_invoice(id_invoice):
    return InvoicesController.delete_invoice(id_invoice)


@invoices_routes.route("", methods=["GET"])
@module_access_required("billing_system", "read")
def list_invoices():
    return InvoicesController.list_invoices()
