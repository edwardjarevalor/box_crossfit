from flask import Blueprint, request

from backend.controllers.status_classes_controller import StatusClassesController
from backend.utils.auth_utils import module_access_required


status_classes_routes = Blueprint("status_classes_routes", __name__)


@status_classes_routes.route("", methods=["POST"])
@module_access_required("class_scheduler", "write")
def create_status_class():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusClassesController.create_status(data)


@status_classes_routes.route("/<int:id_status_class>", methods=["GET"])
@module_access_required("class_scheduler", "read")
def get_status_class(id_status_class):
    return StatusClassesController.get_status(id_status_class)


@status_classes_routes.route("/<int:id_status_class>", methods=["PUT"])
@module_access_required("class_scheduler", "write")
def update_status_class(id_status_class):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusClassesController.update_status(id_status_class, data)


@status_classes_routes.route("/<int:id_status_class>", methods=["DELETE"])
@module_access_required("class_scheduler", "write")
def delete_status_class(id_status_class):
    return StatusClassesController.delete_status(id_status_class)


@status_classes_routes.route("", methods=["GET"])
@module_access_required("class_scheduler", "read")
def list_status_classes():
    return StatusClassesController.list_statuses()
