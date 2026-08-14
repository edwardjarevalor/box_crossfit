from flask import Blueprint, request

from backend.controllers.user_profiles_controller import UserProfilesController
from backend.utils.auth_utils import module_access_required


user_profiles_routes = Blueprint("user_profiles_routes", __name__)


@user_profiles_routes.route("", methods=["POST"])
@module_access_required("box_manager", "write")
def create_profile():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return UserProfilesController.create_profile(data)


@user_profiles_routes.route("/<int:id_profile>", methods=["GET"])
@module_access_required("box_manager", "read")
def get_profile(id_profile):
    return UserProfilesController.get_profile(id_profile)


@user_profiles_routes.route("/<int:id_profile>", methods=["PUT"])
@module_access_required("box_manager", "write")
def update_profile(id_profile):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return UserProfilesController.update_profile(id_profile, data)


@user_profiles_routes.route("/<int:id_profile>", methods=["DELETE"])
@module_access_required("box_manager", "write")
def delete_profile(id_profile):
    return UserProfilesController.delete_profile(id_profile)


@user_profiles_routes.route("", methods=["GET"])
@module_access_required("box_manager", "read")
def list_profiles():
    return UserProfilesController.list_profiles()
