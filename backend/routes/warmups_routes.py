from flask import Blueprint, request

from backend.controllers.warmups_controller import WarmupsController
from backend.utils.auth_utils import module_access_required


warmups_routes = Blueprint("warmups_routes", __name__)


@warmups_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_warmup():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WarmupsController.create_warmup(data)


@warmups_routes.route("/<int:id_warmup>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_warmup(id_warmup):
    return WarmupsController.get_warmup(id_warmup)


@warmups_routes.route("/<int:id_warmup>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_warmup(id_warmup):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WarmupsController.update_warmup(id_warmup, data)


@warmups_routes.route("/<int:id_warmup>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_warmup(id_warmup):
    return WarmupsController.delete_warmup(id_warmup)


@warmups_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_warmups():
    return WarmupsController.list_warmups()
