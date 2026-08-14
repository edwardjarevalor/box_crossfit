from flask import Blueprint, request

from backend.controllers.wod_types_controller import WodTypesController
from backend.utils.auth_utils import module_access_required


wod_types_routes = Blueprint("wod_types_routes", __name__)


@wod_types_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_wod_type():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WodTypesController.create_wod_type(data)


@wod_types_routes.route("/<int:id_wod_type>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_wod_type(id_wod_type):
    return WodTypesController.get_wod_type(id_wod_type)


@wod_types_routes.route("/<int:id_wod_type>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_wod_type(id_wod_type):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WodTypesController.update_wod_type(id_wod_type, data)


@wod_types_routes.route("/<int:id_wod_type>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_wod_type(id_wod_type):
    return WodTypesController.delete_wod_type(id_wod_type)


@wod_types_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_wod_types():
    return WodTypesController.list_wod_types()
