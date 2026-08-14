from flask import Blueprint, request

from backend.controllers.strength_exercises_controller import StrengthExercisesController
from backend.utils.auth_utils import module_access_required


strength_exercises_routes = Blueprint("strength_exercises_routes", __name__)


@strength_exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_strength_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StrengthExercisesController.create_strength_exercise(data)


@strength_exercises_routes.route("/<int:id_strength_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_strength_exercise(id_strength_exercise):
    return StrengthExercisesController.get_strength_exercise(id_strength_exercise)


@strength_exercises_routes.route("/<int:id_strength_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_strength_exercise(id_strength_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return StrengthExercisesController.update_strength_exercise(id_strength_exercise, data)


@strength_exercises_routes.route("/<int:id_strength_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_strength_exercise(id_strength_exercise):
    return StrengthExercisesController.delete_strength_exercise(id_strength_exercise)


@strength_exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_strength_exercises():
    id_strength = request.args.get("id_strength")
    if id_strength in (None, ""):
        return StrengthExercisesController.list_strength_exercises(id_strength=None)

    try:
        id_strength_int = int(id_strength)
    except ValueError:
        return {"error": "id_strength debe ser entero"}, 400

    return StrengthExercisesController.list_strength_exercises(id_strength=id_strength_int)
