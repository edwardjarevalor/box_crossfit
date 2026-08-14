from flask import Blueprint, request

from backend.controllers.memberships_controller import MembershipsController
from backend.utils.auth_utils import module_access_required


memberships_routes = Blueprint("memberships_routes", __name__)


@memberships_routes.route("", methods=["POST"])
@module_access_required("membership_engine", "write")
def create_membership():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MembershipsController.create_membership(data)


@memberships_routes.route("/<int:id_membership>", methods=["GET"])
@module_access_required("membership_engine", "read")
def get_membership(id_membership):
    return MembershipsController.get_membership(id_membership)


@memberships_routes.route("/<int:id_membership>", methods=["PUT"])
@module_access_required("membership_engine", "write")
def update_membership(id_membership):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MembershipsController.update_membership(id_membership, data)


@memberships_routes.route("/<int:id_membership>/renew", methods=["PATCH"])
@module_access_required("membership_engine", "write")
def renew_membership(id_membership):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MembershipsController.renew_membership(id_membership, data)


@memberships_routes.route("/expiring", methods=["GET"])
@module_access_required("membership_engine", "read")
def list_expiring_memberships():
    days = request.args.get("days", default=7)
    return MembershipsController.list_expiring_memberships(days)


@memberships_routes.route("/expired", methods=["GET"])
@module_access_required("membership_engine", "read")
def list_expired_memberships():
    return MembershipsController.list_expired_memberships()


@memberships_routes.route("/<int:id_membership>", methods=["DELETE"])
@module_access_required("membership_engine", "write")
def delete_membership(id_membership):
    return MembershipsController.delete_membership(id_membership)


@memberships_routes.route("", methods=["GET"])
@module_access_required("membership_engine", "read")
def list_memberships():
    return MembershipsController.list_memberships()
