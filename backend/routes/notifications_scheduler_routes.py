from flask import Blueprint, request

from backend.controllers.notifications_scheduler_controller import NotificationsSchedulerController
from backend.utils.auth_utils import module_access_required


notifications_scheduler_routes = Blueprint("notifications_scheduler_routes", __name__)


@notifications_scheduler_routes.route("/run", methods=["POST"])
@module_access_required("notifications", "write")
def run_notifications_scheduler():
    data = request.get_json(silent=True)
    return NotificationsSchedulerController.run_scheduler(data)
