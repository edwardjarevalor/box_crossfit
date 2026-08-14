from flask import Blueprint, request

from backend.controllers.strengths_controller import StrengthsController
from backend.utils.auth_utils import module_access_required


strengths_routes = Blueprint("strengths_routes", __name__)


@strengths_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_strength():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StrengthsController.create_strength(data)


@strengths_routes.route("/<int:id_strength>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_strength(id_strength):
    return StrengthsController.get_strength(id_strength)


@strengths_routes.route("/<int:id_strength>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_strength(id_strength):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StrengthsController.update_strength(id_strength, data)


@strengths_routes.route("/<int:id_strength>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_strength(id_strength):
    return StrengthsController.delete_strength(id_strength)


@strengths_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_strengths():
    return StrengthsController.list_strengths()
