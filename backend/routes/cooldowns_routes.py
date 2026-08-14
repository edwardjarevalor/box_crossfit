from flask import Blueprint, request

from backend.controllers.cooldowns_controller import CooldownsController
from backend.utils.auth_utils import module_access_required


cooldowns_routes = Blueprint("cooldowns_routes", __name__)


@cooldowns_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_cooldown():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CooldownsController.create_cooldown(data)


@cooldowns_routes.route("/<int:id_cooldown>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_cooldown(id_cooldown):
    return CooldownsController.get_cooldown(id_cooldown)


@cooldowns_routes.route("/<int:id_cooldown>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_cooldown(id_cooldown):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CooldownsController.update_cooldown(id_cooldown, data)


@cooldowns_routes.route("/<int:id_cooldown>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_cooldown(id_cooldown):
    return CooldownsController.delete_cooldown(id_cooldown)


@cooldowns_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_cooldowns():
    return CooldownsController.list_cooldowns()
