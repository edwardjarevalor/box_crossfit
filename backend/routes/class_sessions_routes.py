from flask import Blueprint, request

from backend.controllers.class_sessions_controller import ClassSessionsController
from backend.utils.auth_utils import module_access_required


class_sessions_routes = Blueprint("class_sessions_routes", __name__)


@class_sessions_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_class_session():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ClassSessionsController.create_class_session(data)


@class_sessions_routes.route("/<int:id_class_session>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_class_session(id_class_session):
    return ClassSessionsController.get_class_session(id_class_session)


@class_sessions_routes.route("/<int:id_class_session>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_class_session(id_class_session):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ClassSessionsController.update_class_session(id_class_session, data)


@class_sessions_routes.route("/<int:id_class_session>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_class_session(id_class_session):
    return ClassSessionsController.delete_class_session(id_class_session)


@class_sessions_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_class_sessions():
    id_schedule = request.args.get("id_schedule")
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    id_schedule_int = None
    if id_schedule not in (None, ""):
        try:
            id_schedule_int = int(id_schedule)
        except ValueError:
            return {"error": "id_schedule debe ser entero"}, 400

    return ClassSessionsController.list_class_sessions(
        id_schedule=id_schedule_int,
        date_from=date_from or None,
        date_to=date_to or None,
    )
