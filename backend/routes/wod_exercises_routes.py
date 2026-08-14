from flask import Blueprint, request

from backend.controllers.wod_exercises_controller import WodExercisesController
from backend.utils.auth_utils import module_access_required


wod_exercises_routes = Blueprint("wod_exercises_routes", __name__)


@wod_exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_wod_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WodExercisesController.create_wod_exercise(data)


@wod_exercises_routes.route("/<int:id_wod_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_wod_exercise(id_wod_exercise):
    return WodExercisesController.get_wod_exercise(id_wod_exercise)


@wod_exercises_routes.route("/<int:id_wod_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_wod_exercise(id_wod_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return WodExercisesController.update_wod_exercise(id_wod_exercise, data)


@wod_exercises_routes.route("/<int:id_wod_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_wod_exercise(id_wod_exercise):
    return WodExercisesController.delete_wod_exercise(id_wod_exercise)


@wod_exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_wod_exercises():
    id_wod = request.args.get("id_wod")
    if id_wod in (None, ""):
        return WodExercisesController.list_wod_exercises(id_wod=None)

    try:
        id_wod_int = int(id_wod)
    except ValueError:
        return {"error": "id_wod debe ser entero"}, 400

    return WodExercisesController.list_wod_exercises(id_wod=id_wod_int)
