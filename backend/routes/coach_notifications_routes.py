from flask import Blueprint, request

from backend.controllers.coach_notifications_controller import CoachNotificationsController
from backend.utils.auth_utils import module_access_required


coach_notifications_routes = Blueprint("coach_notifications_routes", __name__)


@coach_notifications_routes.route("", methods=["GET"])
@module_access_required("notifications", "read")
def list_coach_notifications():
    limit_raw = request.args.get("limit", "50")
    try:
        limit = int(limit_raw)
    except ValueError:
        return {"error": "limit debe ser entero"}, 400

    if limit <= 0:
        return {"error": "limit debe ser mayor que 0"}, 400

    if limit > 200:
        limit = 200

    return CoachNotificationsController.list_notifications(limit=limit)
