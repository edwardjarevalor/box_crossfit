from flask import Blueprint, request

from backend.controllers.classes_controller import ClassesController
from backend.utils.auth_utils import module_access_required


classes_routes = Blueprint("classes_routes", __name__)


@classes_routes.route("", methods=["POST"])
@module_access_required("class_scheduler", "write")
def create_class():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ClassesController.create_class(data)


@classes_routes.route("/<int:id_class>", methods=["GET"])
@module_access_required("class_scheduler", "read")
def get_class(id_class):
    return ClassesController.get_class(id_class)


@classes_routes.route("/<int:id_class>", methods=["PUT"])
@module_access_required("class_scheduler", "write")
def update_class(id_class):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ClassesController.update_class(id_class, data)


@classes_routes.route("/<int:id_class>", methods=["DELETE"])
@module_access_required("class_scheduler", "write")
def delete_class(id_class):
    return ClassesController.delete_class(id_class)


@classes_routes.route("", methods=["GET"])
@module_access_required("class_scheduler", "read")
def list_classes():
    return ClassesController.list_classes()
