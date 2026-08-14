from flask import Blueprint, request

from backend.controllers.type_memberships_controller import TypeMembershipsController
from backend.utils.auth_utils import module_access_required


type_memberships_routes = Blueprint("type_memberships_routes", __name__)


@type_memberships_routes.route("", methods=["POST"])
@module_access_required("membership_engine", "write")
def create_type_membership():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return TypeMembershipsController.create_type(data)


@type_memberships_routes.route("/<int:id_type>", methods=["GET"])
@module_access_required("membership_engine", "read")
def get_type_membership(id_type):
    return TypeMembershipsController.get_type(id_type)


@type_memberships_routes.route("/<int:id_type>", methods=["PUT"])
@module_access_required("membership_engine", "write")
def update_type_membership(id_type):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return TypeMembershipsController.update_type(id_type, data)


@type_memberships_routes.route("/<int:id_type>", methods=["DELETE"])
@module_access_required("membership_engine", "write")
def delete_type_membership(id_type):
    return TypeMembershipsController.delete_type(id_type)


@type_memberships_routes.route("", methods=["GET"])
@module_access_required("membership_engine", "read")
def list_type_memberships():
    return TypeMembershipsController.list_types()
