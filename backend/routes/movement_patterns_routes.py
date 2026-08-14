from flask import Blueprint, request

from backend.controllers.movement_patterns_controller import MovementPatternsController
from backend.utils.auth_utils import module_access_required


movement_patterns_routes = Blueprint("movement_patterns_routes", __name__)


@movement_patterns_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_movement_pattern():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MovementPatternsController.create_pattern(data)


@movement_patterns_routes.route("/<int:id_pattern>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_movement_pattern(id_pattern):
    return MovementPatternsController.get_pattern(id_pattern)


@movement_patterns_routes.route("/<int:id_pattern>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_movement_pattern(id_pattern):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MovementPatternsController.update_pattern(id_pattern, data)


@movement_patterns_routes.route("/<int:id_pattern>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_movement_pattern(id_pattern):
    return MovementPatternsController.delete_pattern(id_pattern)


@movement_patterns_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_movement_patterns():
    return MovementPatternsController.list_patterns()
