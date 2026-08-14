from flask import Blueprint, request

from backend.controllers.exercise_categories_controller import ExerciseCategoriesController
from backend.utils.auth_utils import module_access_required


exercise_categories_routes = Blueprint("exercise_categories_routes", __name__)


@exercise_categories_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_exercise_category():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ExerciseCategoriesController.create_category(data)


@exercise_categories_routes.route("/<int:id_category>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_exercise_category(id_category):
    return ExerciseCategoriesController.get_category(id_category)


@exercise_categories_routes.route("/<int:id_category>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_exercise_category(id_category):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ExerciseCategoriesController.update_category(id_category, data)


@exercise_categories_routes.route("/<int:id_category>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_exercise_category(id_category):
    return ExerciseCategoriesController.delete_category(id_category)


@exercise_categories_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_exercise_categories():
    return ExerciseCategoriesController.list_categories()
