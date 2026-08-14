from flask import Blueprint, request

from backend.controllers.status_memberships_controller import StatusMembershipsController
from backend.utils.auth_utils import module_access_required


status_memberships_routes = Blueprint("status_memberships_routes", __name__)


@status_memberships_routes.route("", methods=["POST"])
@module_access_required("membership_engine", "write")
def create_status_membership():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusMembershipsController.create_status(data)


@status_memberships_routes.route("/<int:id_status_membership>", methods=["GET"])
@module_access_required("membership_engine", "read")
def get_status_membership(id_status_membership):
    return StatusMembershipsController.get_status(id_status_membership)


@status_memberships_routes.route("/<int:id_status_membership>", methods=["PUT"])
@module_access_required("membership_engine", "write")
def update_status_membership(id_status_membership):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusMembershipsController.update_status(id_status_membership, data)


@status_memberships_routes.route("/<int:id_status_membership>", methods=["DELETE"])
@module_access_required("membership_engine", "write")
def delete_status_membership(id_status_membership):
    return StatusMembershipsController.delete_status(id_status_membership)


@status_memberships_routes.route("", methods=["GET"])
@module_access_required("membership_engine", "read")
def list_status_memberships():
    return StatusMembershipsController.list_statuses()
