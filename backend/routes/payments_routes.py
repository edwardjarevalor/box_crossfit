from flask import Blueprint, request

from backend.controllers.payments_controller import PaymentsController
from backend.utils.auth_utils import module_access_required


payments_routes = Blueprint("payments_routes", __name__)


@payments_routes.route("", methods=["POST"])
@module_access_required("billing_system", "write")
def create_payment():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PaymentsController.create_payment(data)


@payments_routes.route("/<int:id_payment>", methods=["GET"])
@module_access_required("billing_system", "read")
def get_payment(id_payment):
    return PaymentsController.get_payment(id_payment)


@payments_routes.route("/<int:id_payment>", methods=["PUT"])
@module_access_required("billing_system", "write")
def update_payment(id_payment):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PaymentsController.update_payment(id_payment, data)


@payments_routes.route("/<int:id_payment>", methods=["DELETE"])
@module_access_required("billing_system", "write")
def delete_payment(id_payment):
    return PaymentsController.delete_payment(id_payment)


@payments_routes.route("", methods=["GET"])
@module_access_required("billing_system", "read")
def list_payments():
    return PaymentsController.list_payments()
