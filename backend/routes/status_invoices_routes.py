from flask import Blueprint, request

from backend.controllers.status_invoices_controller import StatusInvoicesController
from backend.utils.auth_utils import module_access_required


status_invoices_routes = Blueprint("status_invoices_routes", __name__)


@status_invoices_routes.route("", methods=["POST"])
@module_access_required("billing_system", "write")
def create_status_invoice():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusInvoicesController.create_status(data)


@status_invoices_routes.route("/<int:id_status>", methods=["GET"])
@module_access_required("billing_system", "read")
def get_status_invoice(id_status):
    return StatusInvoicesController.get_status(id_status)


@status_invoices_routes.route("/<int:id_status>", methods=["PUT"])
@module_access_required("billing_system", "write")
def update_status_invoice(id_status):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusInvoicesController.update_status(id_status, data)


@status_invoices_routes.route("/<int:id_status>", methods=["DELETE"])
@module_access_required("billing_system", "write")
def delete_status_invoice(id_status):
    return StatusInvoicesController.delete_status(id_status)


@status_invoices_routes.route("", methods=["GET"])
@module_access_required("billing_system", "read")
def list_status_invoices():
    return StatusInvoicesController.list_statuses()
