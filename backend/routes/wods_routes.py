from flask import Blueprint, request

from backend.controllers.wods_controller import WodsController
from backend.utils.auth_utils import module_access_required


wods_routes = Blueprint("wods_routes", __name__)


@wods_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_wod():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WodsController.create_wod(data)


@wods_routes.route("/<int:id_wod>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_wod(id_wod):
    return WodsController.get_wod(id_wod)


@wods_routes.route("/<int:id_wod>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_wod(id_wod):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WodsController.update_wod(id_wod, data)


@wods_routes.route("/<int:id_wod>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_wod(id_wod):
    return WodsController.delete_wod(id_wod)


@wods_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_wods():
    return WodsController.list_wods()
