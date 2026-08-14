from flask import Blueprint, request

from backend.controllers.coach_dashboard_controller import CoachDashboardController
from backend.utils.auth_utils import module_access_required


coach_dashboard_routes = Blueprint("coach_dashboard_routes", __name__)


@coach_dashboard_routes.route("/summary", methods=["GET"])
@module_access_required("coach_dashboard", "read")
def coach_dashboard_summary():
    date_value = request.args.get("date")
    return CoachDashboardController.dashboard_summary(date_value=date_value)


@coach_dashboard_routes.route("/my-classes", methods=["GET"])
@module_access_required("my_classes", "read")
def coach_dashboard_my_classes():
    mode = (request.args.get("mode") or "day").strip().lower()
    date_value = request.args.get("date")
    return CoachDashboardController.my_classes(mode=mode, date_value=date_value)


@coach_dashboard_routes.route("/class-tools", methods=["GET"])
@module_access_required("class_tools", "read")
def coach_dashboard_class_tools():
    date_value = request.args.get("date")
    return CoachDashboardController.class_tools(date_value=date_value)
