from flask import Blueprint, request

from backend.controllers.roles_controller import RolesController
from backend.utils.auth_utils import module_access_required


roles_routes = Blueprint("roles_routes", __name__)


@roles_routes.route("", methods=["POST"])
@module_access_required("box_manager", "write")
def create_role():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return RolesController.create_role(data)


@roles_routes.route("/<int:id_role>", methods=["GET"])
@module_access_required("box_manager", "read")
def get_role(id_role):
    return RolesController.get_role(id_role)


@roles_routes.route("/<int:id_role>", methods=["PUT"])
@module_access_required("box_manager", "write")
def update_role(id_role):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return RolesController.update_role(id_role, data)


@roles_routes.route("/<int:id_role>", methods=["DELETE"])
@module_access_required("box_manager", "write")
def delete_role(id_role):
    return RolesController.delete_role(id_role)


@roles_routes.route("", methods=["GET"])
@module_access_required("box_manager", "read")
def list_roles():
    return RolesController.list_roles()
