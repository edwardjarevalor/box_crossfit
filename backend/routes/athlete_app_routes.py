from flask import Blueprint, request

from backend.controllers.athlete_app_controller import AthleteAppController
from backend.utils.auth_utils import module_access_required


athlete_app_routes = Blueprint("athlete_app_routes", __name__)


@athlete_app_routes.route("/home", methods=["GET"])
@module_access_required("athlete_home", "read")
def athlete_home():
    return AthleteAppController.athlete_home(date_value=request.args.get("date"))


@athlete_app_routes.route("/class-booking/availability", methods=["GET"])
@module_access_required("class_booking", "read")
def class_booking_availability():
    return AthleteAppController.class_booking_availability(date_value=request.args.get("date"))


@athlete_app_routes.route("/class-booking/reserve", methods=["POST"])
@module_access_required("class_booking", "write")
def reserve_class():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400
    return AthleteAppController.reserve_class(data)


@athlete_app_routes.route("/class-booking/cancel/<int:id_reservation>", methods=["PUT"])
@module_access_required("class_booking", "write")
def cancel_reservation(id_reservation):
    return AthleteAppController.cancel_reservation(id_reservation)


@athlete_app_routes.route("/class-booking/history", methods=["GET"])
@module_access_required("class_booking", "read")
def booking_history():
    return AthleteAppController.booking_history()


@athlete_app_routes.route("/my-membership", methods=["GET"])
@module_access_required("my_membership", "read")
def my_membership():
    return AthleteAppController.my_membership()


@athlete_app_routes.route("/payments", methods=["POST"])
@module_access_required("payments", "write")
def register_payment():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400
    return AthleteAppController.register_payment(data)


@athlete_app_routes.route("/payments", methods=["GET"])
@module_access_required("payments", "read")
def list_my_payments():
    return AthleteAppController.list_my_payments()


@athlete_app_routes.route("/my-performance", methods=["GET"])
@module_access_required("my_performance", "read")
def my_performance():
    return AthleteAppController.my_performance()


@athlete_app_routes.route("/my-health", methods=["GET"])
@module_access_required("my_health", "read")
def my_health():
    return AthleteAppController.my_health()


@athlete_app_routes.route("/notifications", methods=["GET"])
@module_access_required("notifications", "read")
def my_notifications():
    limit_raw = request.args.get("limit", "50")
    try:
        limit = int(limit_raw)
    except ValueError:
        return {"error": "limit debe ser entero"}, 400

    if limit <= 0:
        return {"error": "limit debe ser mayor que 0"}, 400

    if limit > 200:
        limit = 200

    return AthleteAppController.my_notifications(limit=limit)


@athlete_app_routes.route("/my-profile", methods=["GET"])
@module_access_required("my_profile", "read")
def my_profile():
    return AthleteAppController.my_profile()


@athlete_app_routes.route("/my-profile", methods=["PUT"])
@module_access_required("my_profile", "write")
def update_my_profile():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400
    return AthleteAppController.update_my_profile(data)
