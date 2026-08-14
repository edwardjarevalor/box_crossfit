from flask import Blueprint, request

from backend.controllers.box_status_controller import BoxStatusController
from backend.utils.auth_utils import module_access_required


box_status_routes = Blueprint("box_status_routes", __name__)


@box_status_routes.route("", methods=["POST"])
@module_access_required("platform_admin", "write")
def create_box_status():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BoxStatusController.create_status(data)


@box_status_routes.route("/<int:id_box_status>", methods=["GET"])
@module_access_required("platform_admin", "read")
def get_box_status(id_box_status):
    return BoxStatusController.get_status(id_box_status)


@box_status_routes.route("/<int:id_box_status>", methods=["PUT"])
@module_access_required("platform_admin", "write")
def update_box_status(id_box_status):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BoxStatusController.update_status(id_box_status, data)


@box_status_routes.route("/<int:id_box_status>", methods=["DELETE"])
@module_access_required("platform_admin", "write")
def delete_box_status(id_box_status):
    return BoxStatusController.delete_status(id_box_status)


@box_status_routes.route("", methods=["GET"])
@module_access_required("platform_admin", "read")
def list_box_statuses():
    return BoxStatusController.list_statuses()
