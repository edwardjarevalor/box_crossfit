from flask import Blueprint, request

from backend.controllers.athletes_controller import AthletesController
from backend.utils.auth_utils import module_access_required


athletes_routes = Blueprint("athletes_routes", __name__)


@athletes_routes.route("/recalculate-status", methods=["POST"])
@module_access_required("athlete_hub", "write")
def recalculate_athlete_statuses():
    return AthletesController.recalculate_statuses()


@athletes_routes.route("/upload-photo", methods=["POST"])
@module_access_required("athlete_hub", "write")
def upload_athlete_photo():
    file_storage = request.files.get("photo")
    if not file_storage:
        return {"error": "Se requiere un archivo 'photo'"}, 400

    return AthletesController.upload_photo(file_storage)


@athletes_routes.route("", methods=["POST"])
@module_access_required("athlete_hub", "write")
def create_athlete():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return AthletesController.create_athlete(data)


@athletes_routes.route("/<int:id_athlete>", methods=["GET"])
@module_access_required("athlete_hub", "read")
def get_athlete(id_athlete):
    return AthletesController.get_athlete(id_athlete)


@athletes_routes.route("/<int:id_athlete>", methods=["PUT"])
@module_access_required("athlete_hub", "write")
def update_athlete(id_athlete):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return AthletesController.update_athlete(id_athlete, data)


@athletes_routes.route("/<int:id_athlete>", methods=["DELETE"])
@module_access_required("athlete_hub", "write")
def delete_athlete(id_athlete):
    return AthletesController.delete_athlete(id_athlete)


@athletes_routes.route("", methods=["GET"])
@module_access_required("athlete_hub", "read")
def list_athletes():
    return AthletesController.list_athletes()
