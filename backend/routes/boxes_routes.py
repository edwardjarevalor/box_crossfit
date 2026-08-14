from flask import Blueprint, request

from backend.controllers.boxes_controller import BoxesController
from backend.utils.auth_utils import module_access_required


boxes_routes = Blueprint("boxes_routes", __name__)


@boxes_routes.route("", methods=["POST"])
@module_access_required("platform_admin", "write")
def create_box():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BoxesController.create_box(data)


@boxes_routes.route("/<int:id_box>", methods=["GET"])
@module_access_required("platform_admin", "read")
def get_box(id_box):
    return BoxesController.get_box(id_box)


@boxes_routes.route("/<int:id_box>", methods=["PUT"])
@module_access_required("platform_admin", "write")
def update_box(id_box):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BoxesController.update_box(id_box, data)


@boxes_routes.route("/<int:id_box>", methods=["DELETE"])
@module_access_required("platform_admin", "write")
def delete_box(id_box):
    return BoxesController.delete_box(id_box)


@boxes_routes.route("", methods=["GET"])
@module_access_required("platform_admin", "read")
def list_boxes():
    return BoxesController.list_boxes()
