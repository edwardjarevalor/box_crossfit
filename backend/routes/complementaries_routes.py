from flask import Blueprint, request

from backend.controllers.complementaries_controller import ComplementariesController
from backend.utils.auth_utils import module_access_required


complementaries_routes = Blueprint("complementaries_routes", __name__)


@complementaries_routes.route("", methods=["POST"])
@module_access_required("training_studio", "write")
def create_complementary():
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ComplementariesController.create_complementary(data)


@complementaries_routes.route("/<int:id_complementary>", methods=["GET"])
@module_access_required("training_studio", "read")
def get_complementary(id_complementary):
    return ComplementariesController.get_complementary(id_complementary)


@complementaries_routes.route("/<int:id_complementary>", methods=["PUT"])
@module_access_required("training_studio", "write")
def update_complementary(id_complementary):
    data = request.get_json()
    if data is None:
        return {"error": "Body JSON requerido"}, 400

    return ComplementariesController.update_complementary(id_complementary, data)


@complementaries_routes.route("/<int:id_complementary>", methods=["DELETE"])
@module_access_required("training_studio", "write")
def delete_complementary(id_complementary):
    return ComplementariesController.delete_complementary(id_complementary)


@complementaries_routes.route("", methods=["GET"])
@module_access_required("training_studio", "read")
def list_complementaries():
    return ComplementariesController.list_complementaries()
