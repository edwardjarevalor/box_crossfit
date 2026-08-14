from flask import Blueprint, request

from backend.controllers.complementary_exercises_controller import ComplementaryExercisesController
from backend.utils.auth_utils import module_access_required


complementary_exercises_routes = Blueprint("complementary_exercises_routes", __name__)


@complementary_exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_complementary_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ComplementaryExercisesController.create_complementary_exercise(data)


@complementary_exercises_routes.route("/<int:id_complementary_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_complementary_exercise(id_complementary_exercise):
    return ComplementaryExercisesController.get_complementary_exercise(id_complementary_exercise)


@complementary_exercises_routes.route("/<int:id_complementary_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_complementary_exercise(id_complementary_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ComplementaryExercisesController.update_complementary_exercise(id_complementary_exercise, data)


@complementary_exercises_routes.route("/<int:id_complementary_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_complementary_exercise(id_complementary_exercise):
    return ComplementaryExercisesController.delete_complementary_exercise(id_complementary_exercise)


@complementary_exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_complementary_exercises():
    id_complementary = request.args.get("id_complementary")
    if id_complementary in (None, ""):
        return ComplementaryExercisesController.list_complementary_exercises(id_complementary=None)

    try:
        id_complementary_int = int(id_complementary)
    except ValueError:
        return {"error": "id_complementary debe ser entero"}, 400

    return ComplementaryExercisesController.list_complementary_exercises(id_complementary=id_complementary_int)
