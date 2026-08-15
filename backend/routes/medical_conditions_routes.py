from flask import Blueprint, request

from backend.controllers.medical_conditions_controller import MedicalConditionsController
from backend.utils.auth_utils import module_access_required


medical_conditions_routes = Blueprint("medical_conditions_routes", __name__)


@medical_conditions_routes.route("", methods=["POST"])
@module_access_required("athlete_hub", "write")
def create_medical_condition():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MedicalConditionsController.create_medical_condition(data)


@medical_conditions_routes.route("/<int:id_medical_condition>", methods=["GET"])
@module_access_required("athlete_hub", "read")
def get_medical_condition(id_medical_condition):
    return MedicalConditionsController.get_medical_condition(id_medical_condition)


@medical_conditions_routes.route("/<int:id_medical_condition>", methods=["PUT"])
@module_access_required("athlete_hub", "write")
def update_medical_condition(id_medical_condition):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MedicalConditionsController.update_medical_condition(id_medical_condition, data)


@medical_conditions_routes.route("/<int:id_medical_condition>", methods=["DELETE"])
@module_access_required("athlete_hub", "write")
def delete_medical_condition(id_medical_condition):
    return MedicalConditionsController.delete_medical_condition(id_medical_condition)


@medical_conditions_routes.route("/athlete/<int:id_athlete>", methods=["DELETE"])
@module_access_required("athlete_hub", "write")
def clear_athlete_medical_conditions(id_athlete):
    return MedicalConditionsController.clear_athlete_medical_conditions(id_athlete)


@medical_conditions_routes.route("/athlete/<int:id_athlete>", methods=["PUT"])
@module_access_required("athlete_hub", "write")
def update_athlete_medical_conditions(id_athlete):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MedicalConditionsController.update_athlete_medical_conditions(id_athlete, data)


@medical_conditions_routes.route("", methods=["GET"])
@module_access_required("athlete_hub", "read")
def list_medical_conditions():
    return MedicalConditionsController.list_medical_conditions()
