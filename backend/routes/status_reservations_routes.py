from flask import Blueprint, request

from backend.controllers.status_reservations_controller import StatusReservationsController
from backend.utils.auth_utils import module_access_required


status_reservations_routes = Blueprint("status_reservations_routes", __name__)


@status_reservations_routes.route("", methods=["POST"])
@module_access_required("booking_attendance", "write")
def create_status_reservation():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusReservationsController.create_status(data)


@status_reservations_routes.route("/<int:id_status_reservation>", methods=["GET"])
@module_access_required("booking_attendance", "read")
def get_status_reservation(id_status_reservation):
    return StatusReservationsController.get_status(id_status_reservation)


@status_reservations_routes.route("/<int:id_status_reservation>", methods=["PUT"])
@module_access_required("booking_attendance", "write")
def update_status_reservation(id_status_reservation):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StatusReservationsController.update_status(id_status_reservation, data)


@status_reservations_routes.route("/<int:id_status_reservation>", methods=["DELETE"])
@module_access_required("booking_attendance", "write")
def delete_status_reservation(id_status_reservation):
    return StatusReservationsController.delete_status(id_status_reservation)


@status_reservations_routes.route("", methods=["GET"])
@module_access_required("booking_attendance", "read")
def list_status_reservations():
    return StatusReservationsController.list_statuses()
