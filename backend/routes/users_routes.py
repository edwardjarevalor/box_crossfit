from flask import Blueprint, request
from backend.controllers.users_controller import UsersController
from backend.utils.auth_utils import module_access_required

# Este es el blueprint secundario
users_routes = Blueprint("users_routes", __name__)

@users_routes.route("", methods=["POST"])
@module_access_required("box_manager", "write")
def create_user():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return UsersController.create_user(data)

@users_routes.route("/<int:id_user>", methods=["GET"])
@module_access_required("box_manager", "read")
def get_user(id_user):
    return UsersController.get_user(id_user)

@users_routes.route("/<int:id_user>", methods=["PUT"])
@module_access_required("box_manager", "write")
def update_user(id_user):
    data = request.get_json()
    return UsersController.update_user(id_user, data)

@users_routes.route("/<int:id_user>", methods=["DELETE"])
@module_access_required("box_manager", "write")
def delete_user(id_user):
    return UsersController.delete_user(id_user)

@users_routes.route("", methods=["GET"])
@module_access_required("box_manager", "read")
def list_users():
    return UsersController.list_users()
