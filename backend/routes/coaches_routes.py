from flask import Blueprint, request

from backend.controllers.coaches_controller import CoachesController
from backend.utils.auth_utils import module_access_required


coaches_routes = Blueprint("coaches_routes", __name__)


@coaches_routes.route("", methods=["POST"])
@module_access_required("coach_center", "write")
def create_coach():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CoachesController.create_coach(data)


@coaches_routes.route("/<int:id_coach>", methods=["GET"])
@module_access_required("coach_center", "read")
def get_coach(id_coach):
    return CoachesController.get_coach(id_coach)


@coaches_routes.route("/<int:id_coach>", methods=["PUT"])
@module_access_required("coach_center", "write")
def update_coach(id_coach):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CoachesController.update_coach(id_coach, data)


@coaches_routes.route("/<int:id_coach>", methods=["DELETE"])
@module_access_required("coach_center", "write")
def delete_coach(id_coach):
    return CoachesController.delete_coach(id_coach)


@coaches_routes.route("", methods=["GET"])
@module_access_required("coach_center", "read")
def list_coaches():
    return CoachesController.list_coaches()
