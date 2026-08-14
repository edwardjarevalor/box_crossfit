from flask import Blueprint, request

from backend.controllers.medical_evaluations_controller import MedicalEvaluationsController
from backend.utils.auth_utils import module_access_required


medical_evaluations_routes = Blueprint("medical_evaluations_routes", __name__)


@medical_evaluations_routes.route("", methods=["POST"])
@module_access_required("athlete_hub", "write")
def create_medical_evaluation():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MedicalEvaluationsController.create_medical_evaluation(data)


@medical_evaluations_routes.route("/<int:id_medical_evaluation>", methods=["GET"])
@module_access_required("athlete_hub", "read")
def get_medical_evaluation(id_medical_evaluation):
    return MedicalEvaluationsController.get_medical_evaluation(id_medical_evaluation)


@medical_evaluations_routes.route("/<int:id_medical_evaluation>", methods=["PUT"])
@module_access_required("athlete_hub", "write")
def update_medical_evaluation(id_medical_evaluation):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return MedicalEvaluationsController.update_medical_evaluation(id_medical_evaluation, data)


@medical_evaluations_routes.route("/<int:id_medical_evaluation>", methods=["DELETE"])
@module_access_required("athlete_hub", "write")
def delete_medical_evaluation(id_medical_evaluation):
    return MedicalEvaluationsController.delete_medical_evaluation(id_medical_evaluation)


@medical_evaluations_routes.route("", methods=["GET"])
@module_access_required("athlete_hub", "read")
def list_medical_evaluations():
    return MedicalEvaluationsController.list_medical_evaluations()
