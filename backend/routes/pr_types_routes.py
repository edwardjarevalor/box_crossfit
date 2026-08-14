from flask import Blueprint, request

from backend.controllers.pr_types_controller import PrTypesController
from backend.utils.auth_utils import module_access_required


pr_types_routes = Blueprint("pr_types_routes", __name__)


@pr_types_routes.route("", methods=["POST"])
@module_access_required("performance_tracker", "write")
def create_pr_type():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PrTypesController.create_pr_type(data)


@pr_types_routes.route("/<int:id_pr_type>", methods=["GET"])
@module_access_required("performance_tracker", "read")
def get_pr_type(id_pr_type):
    return PrTypesController.get_pr_type(id_pr_type)


@pr_types_routes.route("/<int:id_pr_type>", methods=["PUT"])
@module_access_required("performance_tracker", "write")
def update_pr_type(id_pr_type):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PrTypesController.update_pr_type(id_pr_type, data)


@pr_types_routes.route("/<int:id_pr_type>", methods=["DELETE"])
@module_access_required("performance_tracker", "write")
def delete_pr_type(id_pr_type):
    return PrTypesController.delete_pr_type(id_pr_type)


@pr_types_routes.route("", methods=["GET"])
@module_access_required("performance_tracker", "read")
def list_pr_types():
    return PrTypesController.list_pr_types()
