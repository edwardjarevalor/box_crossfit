from flask import Blueprint, request

from backend.controllers.cooldown_exercises_controller import CooldownExercisesController
from backend.utils.auth_utils import module_access_required


cooldown_exercises_routes = Blueprint("cooldown_exercises_routes", __name__)


@cooldown_exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_cooldown_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CooldownExercisesController.create_cooldown_exercise(data)


@cooldown_exercises_routes.route("/<int:id_cooldown_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_cooldown_exercise(id_cooldown_exercise):
    return CooldownExercisesController.get_cooldown_exercise(id_cooldown_exercise)


@cooldown_exercises_routes.route("/<int:id_cooldown_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_cooldown_exercise(id_cooldown_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return CooldownExercisesController.update_cooldown_exercise(id_cooldown_exercise, data)


@cooldown_exercises_routes.route("/<int:id_cooldown_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_cooldown_exercise(id_cooldown_exercise):
    return CooldownExercisesController.delete_cooldown_exercise(id_cooldown_exercise)


@cooldown_exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_cooldown_exercises():
    id_cooldown = request.args.get("id_cooldown")
    if id_cooldown in (None, ""):
        return CooldownExercisesController.list_cooldown_exercises(id_cooldown=None)

    try:
        id_cooldown_int = int(id_cooldown)
    except ValueError:
        return {"error": "id_cooldown debe ser entero"}, 400

    return CooldownExercisesController.list_cooldown_exercises(id_cooldown=id_cooldown_int)
