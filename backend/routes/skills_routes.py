from flask import Blueprint, request

from backend.controllers.skills_controller import SkillsController
from backend.utils.auth_utils import module_access_required


skills_routes = Blueprint("skills_routes", __name__)


@skills_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_skill():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return SkillsController.create_skill(data)


@skills_routes.route("/<int:id_skill>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_skill(id_skill):
    return SkillsController.get_skill(id_skill)


@skills_routes.route("/<int:id_skill>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_skill(id_skill):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return SkillsController.update_skill(id_skill, data)


@skills_routes.route("/<int:id_skill>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_skill(id_skill):
    return SkillsController.delete_skill(id_skill)


@skills_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_skills():
    return SkillsController.list_skills()
