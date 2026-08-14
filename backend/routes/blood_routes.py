from flask import Blueprint, request

from backend.controllers.blood_controller import BloodController
from backend.utils.auth_utils import module_access_required


blood_routes = Blueprint("blood_routes", __name__)


@blood_routes.route("", methods=["POST"])
@module_access_required("athlete_hub", "write")
def create_blood():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BloodController.create_blood(data)


@blood_routes.route("/<int:id_blood>", methods=["GET"])
@module_access_required("athlete_hub", "read")
def get_blood(id_blood):
    return BloodController.get_blood(id_blood)


@blood_routes.route("/<int:id_blood>", methods=["PUT"])
@module_access_required("athlete_hub", "write")
def update_blood(id_blood):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return BloodController.update_blood(id_blood, data)


@blood_routes.route("/<int:id_blood>", methods=["DELETE"])
@module_access_required("athlete_hub", "write")
def delete_blood(id_blood):
    return BloodController.delete_blood(id_blood)


@blood_routes.route("", methods=["GET"])
@module_access_required("athlete_hub", "read")
def list_blood():
    return BloodController.list_blood()
