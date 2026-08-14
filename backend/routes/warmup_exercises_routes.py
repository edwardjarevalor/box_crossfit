from flask import Blueprint, request

from backend.controllers.warmup_exercises_controller import WarmupExercisesController
from backend.utils.auth_utils import module_access_required


warmup_exercises_routes = Blueprint("warmup_exercises_routes", __name__)


@warmup_exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_warmup_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WarmupExercisesController.create_warmup_exercise(data)


@warmup_exercises_routes.route("/<int:id_warmup_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_warmup_exercise(id_warmup_exercise):
    return WarmupExercisesController.get_warmup_exercise(id_warmup_exercise)


@warmup_exercises_routes.route("/<int:id_warmup_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_warmup_exercise(id_warmup_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WarmupExercisesController.update_warmup_exercise(id_warmup_exercise, data)


@warmup_exercises_routes.route("/<int:id_warmup_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_warmup_exercise(id_warmup_exercise):
    return WarmupExercisesController.delete_warmup_exercise(id_warmup_exercise)


@warmup_exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_warmup_exercises():
    id_warmup = request.args.get("id_warmup")
    if id_warmup in (None, ""):
        return WarmupExercisesController.list_warmup_exercises(id_warmup=None)

    try:
        id_warmup_int = int(id_warmup)
    except ValueError:
        return {"error": "id_warmup debe ser entero"}, 400

    return WarmupExercisesController.list_warmup_exercises(id_warmup=id_warmup_int)
