from flask import Blueprint, request

from backend.controllers.payment_methods_controller import PaymentMethodsController
from backend.utils.auth_utils import module_access_required


payment_methods_routes = Blueprint("payment_methods_routes", __name__)


@payment_methods_routes.route("", methods=["POST"])
@module_access_required("billing_system", "write")
def create_payment_method():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PaymentMethodsController.create_payment_method(data)


@payment_methods_routes.route("/<int:id_payment_method>", methods=["GET"])
@module_access_required("billing_system", "read")
def get_payment_method(id_payment_method):
    return PaymentMethodsController.get_payment_method(id_payment_method)


@payment_methods_routes.route("/<int:id_payment_method>", methods=["PUT"])
@module_access_required("billing_system", "write")
def update_payment_method(id_payment_method):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PaymentMethodsController.update_payment_method(id_payment_method, data)


@payment_methods_routes.route("/<int:id_payment_method>", methods=["DELETE"])
@module_access_required("billing_system", "write")
def delete_payment_method(id_payment_method):
    return PaymentMethodsController.delete_payment_method(id_payment_method)


@payment_methods_routes.route("", methods=["GET"])
@module_access_required("billing_system", "read")
def list_payment_methods():
    return PaymentMethodsController.list_payment_methods()
