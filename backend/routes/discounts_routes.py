from flask import Blueprint, request

from backend.controllers.discounts_controller import DiscountsController
from backend.utils.auth_utils import module_access_required


discounts_routes = Blueprint("discounts_routes", __name__)


@discounts_routes.route("", methods=["POST"])
@module_access_required("discount_manager", "write")
def create_discount():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return DiscountsController.create_discount(data)


@discounts_routes.route("/<int:id_discount>", methods=["GET"])
@module_access_required("discount_manager", "read")
def get_discount(id_discount):
    return DiscountsController.get_discount(id_discount)


@discounts_routes.route("/<int:id_discount>", methods=["PUT"])
@module_access_required("discount_manager", "write")
def update_discount(id_discount):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return DiscountsController.update_discount(id_discount, data)


@discounts_routes.route("/<int:id_discount>", methods=["DELETE"])
@module_access_required("discount_manager", "write")
def delete_discount(id_discount):
    return DiscountsController.delete_discount(id_discount)


@discounts_routes.route("", methods=["GET"])
@module_access_required("discount_manager", "read")
def list_discounts():
    def parse_int(value, field_name):
        if value in (None, ""):
            return None, None
        try:
            return int(value), None
        except ValueError:
            return None, {"error": f"{field_name} debe ser entero"}

    def parse_bool(value):
        if value in (None, ""):
            return False, None
        normalized = str(value).strip().lower()
        if normalized in {"1", "true", "t", "yes", "y", "si"}:
            return True, None
        if normalized in {"0", "false", "f", "no", "n"}:
            return False, None
        return False, {"error": "active_only debe ser booleano"}

    id_box, error = parse_int(request.args.get("id_box"), "id_box")
    if error:
        return error, 400

    active_only, error = parse_bool(request.args.get("active_only"))
    if error:
        return error, 400

    application_rule = request.args.get("application_rule")
    on_date = request.args.get("on_date")

    return DiscountsController.list_discounts(
        id_box=id_box,
        application_rule=application_rule,
        active_only=active_only,
        on_date=on_date,
    )
