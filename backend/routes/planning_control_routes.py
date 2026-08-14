from flask import Blueprint, request

from backend.controllers.planning_control_controller import PlanningControlController
from backend.utils.auth_utils import module_access_required


planning_control_routes = Blueprint("planning_control_routes", __name__)


@planning_control_routes.route("", methods=["POST"])
@module_access_required("planning_engine", "write")
def create_planning_item():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PlanningControlController.create_planning_item(data)


@planning_control_routes.route("/<int:id_planning>", methods=["GET"])
@module_access_required("planning_engine", "read")
def get_planning_item(id_planning):
    return PlanningControlController.get_planning_item(id_planning)


@planning_control_routes.route("/<int:id_planning>", methods=["PUT"])
@module_access_required("planning_engine", "write")
def update_planning_item(id_planning):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return PlanningControlController.update_planning_item(id_planning, data)


@planning_control_routes.route("/<int:id_planning>", methods=["DELETE"])
@module_access_required("planning_engine", "write")
def delete_planning_item(id_planning):
    return PlanningControlController.delete_planning_item(id_planning)


@planning_control_routes.route("", methods=["GET"])
@module_access_required("planning_engine", "read")
def list_planning_items():
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")
    return PlanningControlController.list_planning_items(date_from=date_from, date_to=date_to)


@planning_control_routes.route("/<int:id_planning>/validate", methods=["GET"])
@module_access_required("planning_engine", "read")
def validate_planning_item(id_planning):
    return PlanningControlController.validate_planning_item(id_planning)
