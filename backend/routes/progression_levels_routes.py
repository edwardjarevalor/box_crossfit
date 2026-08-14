from flask import Blueprint, request

from backend.controllers.progression_levels_controller import ProgressionLevelsController
from backend.utils.auth_utils import module_access_required


progression_levels_routes = Blueprint("progression_levels_routes", __name__)


@progression_levels_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_progression_level():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ProgressionLevelsController.create_level(data)


@progression_levels_routes.route("/<int:id_progression>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_progression_level(id_progression):
    return ProgressionLevelsController.get_level(id_progression)


@progression_levels_routes.route("/<int:id_progression>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_progression_level(id_progression):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ProgressionLevelsController.update_level(id_progression, data)


@progression_levels_routes.route("/<int:id_progression>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_progression_level(id_progression):
    return ProgressionLevelsController.delete_level(id_progression)


@progression_levels_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_progression_levels():
    return ProgressionLevelsController.list_levels()
