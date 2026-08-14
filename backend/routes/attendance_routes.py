from flask import Blueprint, request

from backend.controllers.attendance_controller import AttendanceController
from backend.utils.auth_utils import module_access_required


attendance_routes = Blueprint("attendance_routes", __name__)


@attendance_routes.route("", methods=["POST"])
@module_access_required("booking_attendance", "write")
def create_attendance():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return AttendanceController.create_attendance(data)


@attendance_routes.route("/<int:id_attendance>", methods=["GET"])
@module_access_required("booking_attendance", "read")
def get_attendance(id_attendance):
    return AttendanceController.get_attendance(id_attendance)


@attendance_routes.route("/<int:id_attendance>", methods=["PUT"])
@module_access_required("booking_attendance", "write")
def update_attendance(id_attendance):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return AttendanceController.update_attendance(id_attendance, data)


@attendance_routes.route("/<int:id_attendance>", methods=["DELETE"])
@module_access_required("booking_attendance", "write")
def delete_attendance(id_attendance):
    return AttendanceController.delete_attendance(id_attendance)


@attendance_routes.route("", methods=["GET"])
@module_access_required("booking_attendance", "read")
def list_attendance():
    return AttendanceController.list_attendance()
