from flask import Blueprint, request

from backend.controllers.reservations_controller import ReservationsController
from backend.utils.auth_utils import module_access_required


reservations_routes = Blueprint("reservations_routes", __name__)


@reservations_routes.route("", methods=["POST"])
@module_access_required("booking_attendance", "write")
def create_reservation():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ReservationsController.create_reservation(data)


@reservations_routes.route("/<int:id_reservation>", methods=["GET"])
@module_access_required("booking_attendance", "read")
def get_reservation(id_reservation):
    return ReservationsController.get_reservation(id_reservation)


@reservations_routes.route("/<int:id_reservation>", methods=["PUT"])
@module_access_required("booking_attendance", "write")
def update_reservation(id_reservation):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ReservationsController.update_reservation(id_reservation, data)


@reservations_routes.route("/<int:id_reservation>/cancel", methods=["PATCH"])
@module_access_required("booking_attendance", "write")
def cancel_reservation(id_reservation):
    return ReservationsController.cancel_reservation(id_reservation)


@reservations_routes.route("/<int:id_reservation>", methods=["DELETE"])
@module_access_required("booking_attendance", "write")
def delete_reservation(id_reservation):
    return ReservationsController.delete_reservation(id_reservation)


@reservations_routes.route("", methods=["GET"])
@module_access_required("booking_attendance", "read")
def list_reservations():
    return ReservationsController.list_reservations()
