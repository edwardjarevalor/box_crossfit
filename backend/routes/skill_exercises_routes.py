from flask import Blueprint, request

from backend.controllers.skill_exercises_controller import SkillExercisesController
from backend.utils.auth_utils import module_access_required


skill_exercises_routes = Blueprint("skill_exercises_routes", __name__)


@skill_exercises_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_skill_exercise():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return SkillExercisesController.create_skill_exercise(data)


@skill_exercises_routes.route("/<int:id_skill_exercise>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_skill_exercise(id_skill_exercise):
    return SkillExercisesController.get_skill_exercise(id_skill_exercise)


@skill_exercises_routes.route("/<int:id_skill_exercise>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_skill_exercise(id_skill_exercise):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return SkillExercisesController.update_skill_exercise(id_skill_exercise, data)


@skill_exercises_routes.route("/<int:id_skill_exercise>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_skill_exercise(id_skill_exercise):
    return SkillExercisesController.delete_skill_exercise(id_skill_exercise)


@skill_exercises_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_skill_exercises():
    id_skill = request.args.get("id_skill")
    if id_skill in (None, ""):
        return SkillExercisesController.list_skill_exercises(id_skill=None)

    try:
        id_skill_int = int(id_skill)
    except ValueError:
        return {"error": "id_skill debe ser entero"}, 400

    return SkillExercisesController.list_skill_exercises(id_skill=id_skill_int)
