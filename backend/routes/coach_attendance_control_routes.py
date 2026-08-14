from flask import Blueprint, request

from backend.controllers.coach_attendance_control_controller import CoachAttendanceControlController
from backend.utils.auth_utils import module_access_required


coach_attendance_control_routes = Blueprint("coach_attendance_control_routes", __name__)


@coach_attendance_control_routes.route("/register", methods=["POST"])
@module_access_required("attendance_control", "write")
def register_attendance():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400
    return CoachAttendanceControlController.register_attendance(data)


@coach_attendance_control_routes.route("/absence", methods=["POST"])
@module_access_required("attendance_control", "write")
def mark_absence():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400
    return CoachAttendanceControlController.mark_absence(data)


@coach_attendance_control_routes.route("/history/class/<int:id_class>", methods=["GET"])
@module_access_required("attendance_control", "read")
def history_by_class(id_class):
    return CoachAttendanceControlController.history_by_class(id_class)


@coach_attendance_control_routes.route("/history/athlete/<int:id_athlete>", methods=["GET"])
@module_access_required("attendance_control", "read")
def history_by_athlete(id_athlete):
    return CoachAttendanceControlController.history_by_athlete(id_athlete)
