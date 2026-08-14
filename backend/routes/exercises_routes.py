from flask import Blueprint, request

from backend.controllers.exercises_controller import ExercisesController
from backend.utils.auth_utils import module_access_required


exercises_routes = Blueprint("exercises_routes", __name__)


@exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ExercisesController.create_exercise(data)


@exercises_routes.route("/<int:id_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_exercise(id_exercise):
    return ExercisesController.get_exercise(id_exercise)


@exercises_routes.route("/<int:id_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_exercise(id_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ExercisesController.update_exercise(id_exercise, data)


@exercises_routes.route("/<int:id_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_exercise(id_exercise):
    return ExercisesController.delete_exercise(id_exercise)


@exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_exercises():
    return ExercisesController.list_exercises()


@exercises_routes.route("/import-catalog", methods=["POST"])
@module_access_required("training_studio", "write")
def import_exercise_catalog():
    return ExercisesController.import_catalog()
