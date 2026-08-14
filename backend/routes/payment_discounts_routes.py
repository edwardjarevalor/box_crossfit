from flask import Blueprint, request

from backend.controllers.payment_discounts_controller import PaymentDiscountsController
from backend.utils.auth_utils import module_access_required


payment_discounts_routes = Blueprint("payment_discounts_routes", __name__)


@payment_discounts_routes.route("", methods=["POST"])
@module_access_required("discount_manager", "write")
def create_payment_discount():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PaymentDiscountsController.create_payment_discount(data)


@payment_discounts_routes.route("/<int:id_payment_discount>", methods=["GET"])
@module_access_required("discount_manager", "read")
def get_payment_discount(id_payment_discount):
    return PaymentDiscountsController.get_payment_discount(id_payment_discount)


@payment_discounts_routes.route("/<int:id_payment_discount>", methods=["PUT"])
@module_access_required("discount_manager", "write")
def update_payment_discount(id_payment_discount):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PaymentDiscountsController.update_payment_discount(id_payment_discount, data)


@payment_discounts_routes.route("/<int:id_payment_discount>", methods=["DELETE"])
@module_access_required("discount_manager", "write")
def delete_payment_discount(id_payment_discount):
    return PaymentDiscountsController.delete_payment_discount(id_payment_discount)


@payment_discounts_routes.route("", methods=["GET"])
@module_access_required("discount_manager", "read")
def list_payment_discounts():
    id_payment = request.args.get("id_payment")
    if id_payment in (None, ""):
        return PaymentDiscountsController.list_payment_discounts(id_payment=None)

    try:
        id_payment_int = int(id_payment)
    except ValueError:
        return {"error": "id_payment debe ser entero"}, 400

    return PaymentDiscountsController.list_payment_discounts(id_payment=id_payment_int)
