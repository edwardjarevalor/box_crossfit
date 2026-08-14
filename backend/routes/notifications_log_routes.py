from flask import Blueprint, request

from backend.controllers.notifications_log_controller import NotificationsLogController
from backend.utils.auth_utils import module_access_required


notifications_log_routes = Blueprint("notifications_log_routes", __name__)


@notifications_log_routes.route("", methods=["POST"])
@module_access_required("notifications", "write")
def create_notifications_log():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return NotificationsLogController.create_notification_log(data)


@notifications_log_routes.route("/<int:id_notification>", methods=["GET"])
@module_access_required("notifications", "read")
def get_notifications_log(id_notification):
    return NotificationsLogController.get_notification_log(id_notification)


@notifications_log_routes.route("", methods=["GET"])
@module_access_required("notifications", "read")
def list_notifications_log():
    def parse_int(value, field_name):
        if value in (None, ""):
            return None, None
        try:
            return int(value), None
        except ValueError:
            return None, {"error": f"{field_name} debe ser entero"}

    id_user, error = parse_int(request.args.get("id_user"), "id_user")
    if error:
        return error, 400

    id_type_notification, error = parse_int(
        request.args.get("id_type_notification"),
        "id_type_notification",
    )
    if error:
        return error, 400

    id_status_notification, error = parse_int(
        request.args.get("id_status_notification"),
        "id_status_notification",
    )
    if error:
        return error, 400

    timestamp_from = request.args.get("timestamp_from")
    timestamp_to = request.args.get("timestamp_to")

    return NotificationsLogController.list_notification_logs(
        id_user=id_user,
        id_type_notification=id_type_notification,
        id_status_notification=id_status_notification,
        timestamp_from=timestamp_from,
        timestamp_to=timestamp_to,
    )
