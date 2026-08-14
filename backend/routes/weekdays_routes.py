from flask import Blueprint, request

from backend.controllers.weekdays_controller import WeekdaysController
from backend.utils.auth_utils import module_access_required


weekdays_routes = Blueprint("weekdays_routes", __name__)


@weekdays_routes.route("", methods=["POST"])
@module_access_required("class_scheduler", "write")
def create_weekday():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WeekdaysController.create_weekday(data)


@weekdays_routes.route("/<int:id_weekday>", methods=["GET"])
@module_access_required("class_scheduler", "read")
def get_weekday(id_weekday):
    return WeekdaysController.get_weekday(id_weekday)


@weekdays_routes.route("/<int:id_weekday>", methods=["PUT"])
@module_access_required("class_scheduler", "write")
def update_weekday(id_weekday):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WeekdaysController.update_weekday(id_weekday, data)


@weekdays_routes.route("/<int:id_weekday>", methods=["DELETE"])
@module_access_required("class_scheduler", "write")
def delete_weekday(id_weekday):
    return WeekdaysController.delete_weekday(id_weekday)


@weekdays_routes.route("", methods=["GET"])
@module_access_required("class_scheduler", "read")
def list_weekdays():
    return WeekdaysController.list_weekdays()
