from flask import Blueprint, request

from backend.controllers.schedules_controller import SchedulesController
from backend.utils.auth_utils import module_access_required


schedules_routes = Blueprint("schedules_routes", __name__)


@schedules_routes.route("", methods=["POST"])
@module_access_required("class_scheduler", "write")
def create_schedule():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return SchedulesController.create_schedule(data)


@schedules_routes.route("/<int:id_schedule>", methods=["GET"])
@module_access_required("class_scheduler", "read")
def get_schedule(id_schedule):
    return SchedulesController.get_schedule(id_schedule)


@schedules_routes.route("/<int:id_schedule>", methods=["PUT"])
@module_access_required("class_scheduler", "write")
def update_schedule(id_schedule):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return SchedulesController.update_schedule(id_schedule, data)


@schedules_routes.route("/<int:id_schedule>", methods=["DELETE"])
@module_access_required("class_scheduler", "write")
def delete_schedule(id_schedule):
    return SchedulesController.delete_schedule(id_schedule)


@schedules_routes.route("", methods=["GET"])
@module_access_required("class_scheduler", "read")
def list_schedules():
    return SchedulesController.list_schedules()
