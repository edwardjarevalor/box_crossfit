from flask import Blueprint, request

from backend.controllers.notifications_config_controller import NotificationsConfigController
from backend.utils.auth_utils import module_access_required


notifications_config_routes = Blueprint("notifications_config_routes", __name__)


@notifications_config_routes.route("", methods=["POST"])
@module_access_required("system_settings", "write")
def create_notifications_config():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return NotificationsConfigController.create_config(data)


@notifications_config_routes.route("/<int:id_config>", methods=["GET"])
@module_access_required("system_settings", "read")
def get_notifications_config(id_config):
    return NotificationsConfigController.get_config(id_config)


@notifications_config_routes.route("/<int:id_config>", methods=["PUT"])
@module_access_required("system_settings", "write")
def update_notifications_config(id_config):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return NotificationsConfigController.update_config(id_config, data)


@notifications_config_routes.route("/<int:id_config>", methods=["DELETE"])
@module_access_required("system_settings", "write")
def delete_notifications_config(id_config):
    return NotificationsConfigController.delete_config(id_config)


@notifications_config_routes.route("", methods=["GET"])
@module_access_required("system_settings", "read")
def list_notifications_config():
    id_box = request.args.get("id_box")
    if id_box in (None, ""):
        parsed_id_box = None
    else:
        try:
            parsed_id_box = int(id_box)
        except ValueError:
            return {"error": "id_box debe ser entero"}, 400

    return NotificationsConfigController.list_configs(id_box=parsed_id_box)
