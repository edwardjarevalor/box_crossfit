from flask import Blueprint, request

from backend.controllers.exercise_types_controller import ExerciseTypesController
from backend.utils.auth_utils import module_access_required


exercise_types_routes = Blueprint("exercise_types_routes", __name__)


@exercise_types_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_exercise_type():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ExerciseTypesController.create_type(data)


@exercise_types_routes.route("/<int:id_type>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_exercise_type(id_type):
    return ExerciseTypesController.get_type(id_type)


@exercise_types_routes.route("/<int:id_type>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_exercise_type(id_type):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ExerciseTypesController.update_type(id_type, data)


@exercise_types_routes.route("/<int:id_type>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_exercise_type(id_type):
    return ExerciseTypesController.delete_type(id_type)


@exercise_types_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_exercise_types():
    return ExerciseTypesController.list_types()
