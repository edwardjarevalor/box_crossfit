from flask import Blueprint, request

from backend.controllers.status_coaches_controller import StatusCoachesController
from backend.utils.auth_utils import module_access_required


status_coaches_routes = Blueprint("status_coaches_routes", __name__)


@status_coaches_routes.route("", methods=["POST"])
@module_access_required("coach_center", "write")
def create_status_coach():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusCoachesController.create_status(data)


@status_coaches_routes.route("/<int:id_status_coach>", methods=["GET"])
@module_access_required("coach_center", "read")
def get_status_coach(id_status_coach):
    return StatusCoachesController.get_status(id_status_coach)


@status_coaches_routes.route("/<int:id_status_coach>", methods=["PUT"])
@module_access_required("coach_center", "write")
def update_status_coach(id_status_coach):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusCoachesController.update_status(id_status_coach, data)


@status_coaches_routes.route("/<int:id_status_coach>", methods=["DELETE"])
@module_access_required("coach_center", "write")
def delete_status_coach(id_status_coach):
    return StatusCoachesController.delete_status(id_status_coach)


@status_coaches_routes.route("", methods=["GET"])
@module_access_required("coach_center", "read")
def list_status_coaches():
    return StatusCoachesController.list_statuses()
